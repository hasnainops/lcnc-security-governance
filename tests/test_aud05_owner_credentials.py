
import hashlib
import runpy
import secrets

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import psycopg
import pytest

from fastapi import HTTPException

from lo1_classification_support import ROOT, declaration
from test_lo1_classification_postgres import (
    database_connection,
    scenario,
)


ISSUER = runpy.run_path(
    str(ROOT / "scripts/issue-owner-context-credential.py")
)["issue_statement"]


@pytest.fixture
def fixture(scenario):

    services, connect, app, old_id, old_token, _, save, _ = scenario

    with connect() as db:
        db.autocommit = True
        db.execute(
            (
                ROOT / "database/migrations/"
                "016_training_assignments.sql"
            ).read_text()
        )

    return services.owner_context, connect, app, old_id, old_token, save


def document(app, email, subject):

    token = "lo1_" + secrets.token_urlsafe(32)

    return {
        "id": str(uuid4()),
        "application_id": str(app),
        "token_sha256": hashlib.sha256(token.encode()).hexdigest(),
        "subject_id": subject,
        "owner_name": "Synthetic owner",
        "owner_email": email,
        "issued_by": "isolated-test-operator",
        "expires_at": (
            datetime.now(timezone.utc) + timedelta(days=1)
        ).isoformat(),
    }, token


def issue(connect, doc, transfer=False, timeout=False):

    with connect() as db:
        db.autocommit = True

        if timeout:
            db.execute("SET lock_timeout = '200ms'")

        db.execute(ISSUER(doc, transfer))


def submit(service, app, token):

    return service.save_owner_context(
        app,
        service.OwnerContextRequest.model_validate(declaration()),
        "Bearer " + token,
    )


def read_state(connect, app):

    with connect() as db:

        current = db.execute(
            "SELECT * FROM applications WHERE id=%s",
            (app,),
        ).fetchone()

        credentials = db.execute(
            "SELECT * FROM application_owner_credentials "
            "WHERE application_id=%s ORDER BY issued_at,id",
            (app,),
        ).fetchall()

        contexts = db.execute(
            "SELECT * FROM application_owner_contexts "
            "WHERE application_id=%s ORDER BY declared_at,id",
            (app,),
        ).fetchall()

    return current, credentials, contexts


@pytest.mark.parametrize("already_declared", [False, True])
def test_rotation_revokes_previous_credential(
    fixture, already_declared
):

    service, connect, app, old_id, old_token, save = fixture

    if already_declared:
        save()

    doc, token = document(
        app, "owner@example.test", "test-owner"
    )

    issue(connect, doc)

    with pytest.raises(HTTPException) as exc:
        submit(service, app, old_token)

    assert exc.value.status_code == 401

    result = submit(service, app, token)

    assert result["action"] == (
        "unchanged" if already_declared else "saved"
    )

    current, credentials, contexts = read_state(connect, app)

    assert current["owner_email"] == "owner@example.test"
    assert len(contexts) == 1

    assert next(
        row for row in credentials if row["id"] == old_id
    )["revoked_at"] is not None

    assert [
        str(row["id"]) for row in credentials
        if row["revoked_at"] is None
    ] == [doc["id"]]


def test_implicit_transfer_is_rejected_atomically(fixture):

    service, connect, app, _, old_token, save = fixture

    save()

    before = read_state(connect, app)

    doc, _ = document(
        app, "new-owner@example.test", "new-owner"
    )

    with pytest.raises(psycopg.errors.RaiseException):
        issue(connect, doc)

    assert read_state(connect, app) == before
    assert submit(service, app, old_token)["action"] == "unchanged"


def test_explicit_transfer_preserves_history(fixture):

    service, connect, app, _, old_token, save = fixture

    save()

    assignment_id = uuid4()

    with connect() as db:

        db.execute(
            """
            INSERT INTO training_assignments (
                id, application_id, subject_id, module_id,
                trigger_control, trigger_status, status,
                due_at, completed_at
            )
            VALUES (
                %s,%s,'owner@example.test',
                'integration-security','CTRL-03','fail',
                'completed',NOW()+INTERVAL '1 day',NOW()
            )
            """,
            (assignment_id, app),
        )

        db.execute(
            """
            INSERT INTO training_completions (
                id,application_id,subject_id,module_id
            )
            VALUES (
                %s,%s,'owner@example.test','integration-security'
            )
            """,
            (uuid4(), app),
        )

    _, _, old_contexts = read_state(connect, app)

    doc, token = document(
        app, "new-owner@example.test", "new-owner"
    )

    issue(connect, doc, transfer=True)

    current, credentials, contexts = read_state(connect, app)

    assert current["owner_email"] == "new-owner@example.test"
    assert current["owner_context_id"] is None
    assert current["governance_status"] == "stale"
    assert current["security_scan_status"] == "stale"
    assert contexts == old_contexts

    with pytest.raises(HTTPException) as exc:
        submit(service, app, old_token)

    assert exc.value.status_code == 401

    with connect() as db:

        assignment = db.execute(
            "SELECT * FROM training_assignments WHERE id=%s",
            (assignment_id,),
        ).fetchone()

        assert assignment["subject_id"] == "new-owner@example.test"
        assert assignment["status"] == "assigned"
        assert assignment["completed_at"] is None

        history = db.execute(
            "SELECT * FROM training_completions WHERE application_id=%s",
            (app,),
        ).fetchall()

        assert len(history) == 1
        assert history[0]["subject_id"] == "owner@example.test"

        event = db.execute(
            "SELECT * FROM training_events "
            "WHERE training_assignment_id=%s",
            (assignment_id,),
        ).fetchone()

        assert event["event_type"] == "training_reassigned"
        assert event["details"]["previous_status"] == "completed"

    assert submit(service, app, token)["action"] == "saved"

    _, _, contexts = read_state(connect, app)

    assert len(contexts) == 2
    assert contexts[0] == old_contexts[0]

    # Transfer back without an intervening training cycle.
    back, _ = document(
        app, "owner@example.test", "test-owner"
    )

    issue(connect, back, transfer=True)

    with connect() as db:

        assignment = db.execute(
            "SELECT * FROM training_assignments WHERE id=%s",
            (assignment_id,),
        ).fetchone()

        assert assignment["subject_id"] == "owner@example.test"
        assert assignment["status"] == "assigned"
        assert assignment["completed_at"] is None


@pytest.mark.parametrize(
    "email,subject",
    [
        ("different@example.test", "test-owner"),
        ("owner@example.test", "different-subject"),
    ],
)
def test_valid_but_wrong_identity_cannot_change_owner(
    fixture, email, subject
):

    service, connect, app, _, _, save = fixture

    save()

    doc, token = document(app, email, subject)

    # Simulate a historically issued credential that remains active.

    with connect() as db:

        db.execute(
            """
            INSERT INTO application_owner_credentials (
                id,application_id,token_sha256,subject_id,
                owner_name,owner_email,issued_by,expires_at
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            (
                doc["id"], app, doc["token_sha256"],
                subject, doc["owner_name"], email,
                doc["issued_by"], doc["expires_at"],
            ),
        )

    before = read_state(connect, app)

    with pytest.raises(HTTPException) as exc:
        submit(service, app, token)

    assert exc.value.status_code == 403
    assert read_state(connect, app) == before


def test_rotation_waits_for_existing_authorization_lock(fixture):

    service, connect, app, _, old_token, save = fixture

    save()

    before = read_state(connect, app)

    doc, _ = document(
        app, "owner@example.test", "test-owner"
    )

    digest = hashlib.sha256(old_token.encode()).hexdigest()

    with ThreadPoolExecutor(max_workers=1) as executor:

        with connect() as holder:

            holder.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s,0))",
                (digest,),
            )

            future = executor.submit(
                issue, connect, doc, False, True
            )

            with pytest.raises(psycopg.errors.LockNotAvailable):
                future.result(timeout=10)

    assert read_state(connect, app) == before

    issue(connect, doc)

    with pytest.raises(HTTPException) as exc:
        submit(service, app, old_token)

    assert exc.value.status_code == 401
