
import importlib
import sys
import types
import time

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from queue import Queue
from uuid import uuid4

import pytest
from fastapi import HTTPException

from lo1_classification_support import ROOT
from test_lo1_classification_postgres import database_connection


SUBJECT = "vault:" + str(uuid4())
REVIEWER_A = "vault:" + str(uuid4())
REVIEWER_B = "vault:" + str(uuid4())


@pytest.fixture
def fixture(database_connection, monkeypatch):

    package_name = "_aud06_" + uuid4().hex

    package = types.ModuleType(package_name)
    package.__path__ = [
        str(ROOT / "governance-automation/app")
    ]

    monkeypatch.setitem(
        sys.modules, package_name, package
    )

    jit = importlib.import_module(
        package_name + ".jit"
    )

    connect = database_connection

    with connect() as db:

        db.autocommit = True

        db.execute(
            (
                ROOT / "database/migrations/"
                "015_jit_privileges.sql"
            ).read_text()
        )

    app_id = uuid4()

    with connect() as db:

        db.execute(
            """
            INSERT INTO applications
                (id, external_id, name, platform)
            VALUES (%s,%s,%s,%s)
            """,
            (
                app_id,
                "aud06-" + app_id.hex,
                "Synthetic privilege fixture",
                "appsmith",
            ),
        )

    monkeypatch.setattr(
        jit, "get_connection", connect
    )

    def reviewer(authorization, actor):

        assert authorization == "Bearer isolated-fixture"

        assert actor in (
            SUBJECT, REVIEWER_A, REVIEWER_B
        )

        return actor

    monkeypatch.setattr(
        jit, "_verified_jit_actor", reviewer
    )

    monkeypatch.setattr(
        jit,
        "verified_access_principal",
        lambda _: {
            "subject_id": SUBJECT,
            "role": "security_admin",
        },
    )

    request = jit.create_privilege_request(
        jit.PrivilegeRequestCreate(
            application_id=app_id,
            subject_id=SUBJECT,
            base_role="security_admin",
            requested_action="export",
            justification="Isolated concurrency regression",
            requested_duration_minutes=5,
        ),
        authorization="Bearer isolated-fixture",
    )

    yield jit, connect, request["id"]

    with connect() as db:

        db.execute(
            "DELETE FROM applications WHERE id=%s",
            (app_id,),
        )


def decide(jit, request_id, decision, actor):

    return jit.decide_privilege_request(
        request_id,
        jit.PrivilegeDecision(
            decision=decision,
            actor=actor,
            reason="Synthetic decision",
        ),
        authorization="Bearer isolated-fixture",
    )


def revoke(jit, grant_id, actor):

    return jit.revoke_privilege_grant(
        grant_id,
        jit.PrivilegeRevocation(
            actor=actor,
            reason="Synthetic revocation",
        ),
        authorization="Bearer isolated-fixture",
    )


def invoke(operation):

    try:
        operation()
        return 200

    except HTTPException as exc:
        return exc.status_code


def race(jit, connect, monkeypatch, table, identity, operations):

    assert table in (
        "privilege_requests",
        "privilege_grants",
    )

    pids = Queue()

    def worker_connection():

        connection = connect()

        pids.put(connection.info.backend_pid)

        return connection

    monkeypatch.setattr(
        jit, "get_connection", worker_connection
    )

    with ThreadPoolExecutor(max_workers=2) as executor:

        with connect() as holder:

            holder.execute(
                f"SELECT id FROM {table} WHERE id=%s FOR UPDATE",
                (identity,),
            )

            futures = [
                executor.submit(invoke, operation)
                for operation in operations
            ]

            worker_pids = [
                pids.get(timeout=10)
                for _ in operations
            ]

            deadline = time.monotonic() + 10

            # Both competing operations must wait for a
            # row lock before reading mutable state.

            with connect() as observer:

                observer.autocommit = True

                while True:

                    waiting = observer.execute(
                        """
                        SELECT pid, wait_event_type, query
                        FROM pg_stat_activity
                        WHERE pid = ANY(%s)
                        """,
                        (worker_pids,),
                    ).fetchall()

                    if (
                        len(waiting) == 2
                        and all(
                            row["wait_event_type"] == "Lock"
                            for row in waiting
                        )
                    ):
                        assert all(
                            "FOR UPDATE" in row["query"].upper()
                            for row in waiting
                        )
                        break

                    if time.monotonic() >= deadline:
                        pytest.fail(
                            "Competing transactions did not "
                            "reach the expected locking boundary"
                        )

                    time.sleep(0.02)

        results = [
            future.result(timeout=10)
            for future in futures
        ]

    monkeypatch.setattr(
        jit, "get_connection", connect
    )

    assert sorted(results) == [200, 409]


@pytest.mark.parametrize(
    "decisions",
    [
        ("approve", "approve"),
        ("approve", "reject"),
        ("reject", "reject"),
    ],
)
def test_concurrent_privilege_decisions(
    fixture, monkeypatch, decisions
):

    jit, connect, request_id = fixture

    race(
        jit, connect, monkeypatch,
        "privilege_requests", request_id,
        [
            lambda: decide(
                jit, request_id, decisions[0], REVIEWER_A
            ),
            lambda: decide(
                jit, request_id, decisions[1], REVIEWER_B
            ),
        ],
    )

    with connect() as db:

        request = db.execute(
            "SELECT * FROM privilege_requests WHERE id=%s",
            (request_id,),
        ).fetchone()

        grants = db.execute(
            """
            SELECT * FROM privilege_grants
            WHERE privilege_request_id=%s
            """,
            (request_id,),
        ).fetchall()

        events = db.execute(
            """
            SELECT event_type FROM privilege_events
            WHERE privilege_request_id=%s
              AND event_type IN (
                'privilege_granted',
                'privilege_rejected'
              )
            """,
            (request_id,),
        ).fetchall()

        assert len(events) == 1

        if request["status"] == "approved":
            assert len(grants) == 1
            assert events[0]["event_type"] == "privilege_granted"
        else:
            assert request["status"] == "rejected"
            assert grants == []
            assert events[0]["event_type"] == "privilege_rejected"


def test_concurrent_revocations(fixture, monkeypatch):

    jit, connect, request_id = fixture

    grant = decide(
        jit, request_id, "approve", REVIEWER_A
    )["grant"]

    grant_id = grant["id"]

    race(
        jit, connect, monkeypatch,
        "privilege_grants", grant_id,
        [
            lambda: revoke(jit, grant_id, REVIEWER_A),
            lambda: revoke(jit, grant_id, REVIEWER_B),
        ],
    )

    with connect() as db:

        record = db.execute(
            "SELECT * FROM privilege_grants WHERE id=%s",
            (grant_id,),
        ).fetchone()

        events = db.execute(
            """
            SELECT * FROM privilege_events
            WHERE privilege_grant_id=%s
              AND event_type='privilege_revoked'
            """,
            (grant_id,),
        ).fetchall()

        assert record["status"] == "revoked"
        assert len(events) == 1
        assert events[0]["actor"] == record["revoked_by"]


def test_self_approval_denied(fixture):

    jit, connect, request_id = fixture

    with pytest.raises(HTTPException) as exc:

        decide(jit, request_id, "approve", SUBJECT)

    assert exc.value.status_code == 403

    with connect() as db:

        row = db.execute(
            "SELECT status FROM privilege_requests WHERE id=%s",
            (request_id,),
        ).fetchone()

        assert row["status"] == "pending"

        assert not db.execute(
            """
            SELECT id FROM privilege_grants
            WHERE privilege_request_id=%s
            """,
            (request_id,),
        ).fetchall()


def test_expiry_and_revocation_boundary(fixture):

    jit, connect, request_id = fixture

    grant_id = decide(
        jit, request_id, "approve", REVIEWER_A
    )["grant"]["id"]

    with connect() as db:

        db.execute(
            """
            UPDATE privilege_grants
            SET expires_at=%s
            WHERE id=%s
            """,
            (
                datetime.now(timezone.utc)
                - timedelta(seconds=1),
                grant_id,
            ),
        )

    with pytest.raises(HTTPException) as exc:

        revoke(jit, grant_id, REVIEWER_B)

    assert exc.value.status_code == 409

    assert jit.expire_grants() == 1
    assert jit.expire_grants() == 0

    with connect() as db:

        row = db.execute(
            "SELECT status FROM privilege_grants WHERE id=%s",
            (grant_id,),
        ).fetchone()

        assert row["status"] == "expired"

        events = db.execute(
            """
            SELECT event_type FROM privilege_events
            WHERE privilege_grant_id=%s
              AND event_type IN (
                'privilege_expired',
                'privilege_revoked'
              )
            """,
            (grant_id,),
        ).fetchall()

        assert events == [
            {"event_type": "privilege_expired"}
        ]


def test_audit_failure_rolls_back_grant(
    fixture, monkeypatch
):

    jit, connect, request_id = fixture

    def fail_event(*args, **kwargs):
        raise RuntimeError("Synthetic audit failure")

    monkeypatch.setattr(
        jit, "insert_privilege_event", fail_event
    )

    with pytest.raises(
        RuntimeError, match="Synthetic audit failure"
    ):

        decide(jit, request_id, "approve", REVIEWER_A)

    with connect() as db:

        row = db.execute(
            "SELECT status FROM privilege_requests WHERE id=%s",
            (request_id,),
        ).fetchone()

        assert row["status"] == "pending"

        assert not db.execute(
            """
            SELECT id FROM privilege_grants
            WHERE privilege_request_id=%s
            """,
            (request_id,),
        ).fetchall()
