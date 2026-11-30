
import ast
import hashlib
import importlib
import secrets

from uuid import uuid4

import pytest
from fastapi import HTTPException

from lo1_classification_support import ROOT
from test_lo1_classification_postgres import (
    database_connection,
    scenario,
)


MODULE = "integration-security"
OWNER_A = "owner@example.test"
OWNER_B = "new-owner@example.test"


@pytest.fixture
def fixture(scenario, monkeypatch):

    services, connect, app, _, token_a, _, save, _ = scenario

    package = services.owner_context.__package__

    from functools import partial
    import prometheus_client

    registry = prometheus_client.CollectorRegistry()

    # Register real metrics in a dedicated fixture registry.
    # Restore the original constructors immediately afterward.
    with monkeypatch.context() as scoped:

        scoped.setattr(
            prometheus_client,
            "Counter",
            partial(
                prometheus_client.Counter,
                registry=registry,
            ),
        )

        scoped.setattr(
            prometheus_client,
            "Histogram",
            partial(
                prometheus_client.Histogram,
                registry=registry,
            ),
        )

        importlib.import_module(package + ".metrics")

    training = importlib.import_module(package + ".training")
    publish = importlib.import_module(package + ".appsmith_publish")

    with connect() as db:

        db.autocommit = True

        db.execute(
            (
                ROOT / "database/migrations/"
                "016_training_assignments.sql"
            ).read_text()
        )

    save()

    monkeypatch.setattr(
        training, "get_connection", connect
    )

    monkeypatch.setattr(
        publish, "get_connection", connect
    )

    monkeypatch.setattr(
        publish, "evaluate_and_persist",
        lambda *a, **k: {"allowed": True},
    )

    monkeypatch.setattr(
        publish, "evaluate_publish_policy",
        lambda facts: {"allow": True, "reasons": []},
    )

    guidance = {
        "application_name": "Ownership regression fixture",
        "security_score": 80,
        "badge": "silver",
        "recommended_training": [
            {
                "module_id": MODULE,
                "trigger_control": "CTRL-03",
                "control_status": "fail",
                "reason": "Synthetic required training",
            }
        ],
    }

    monkeypatch.setattr(
        training, "build_guidance",
        lambda *a, **k: guidance,
    )

    # Execute the real approval gate against PostgreSQL
    # without starting the service or its workers.

    tree = ast.parse(
        (
            ROOT / "governance-automation/app/main.py"
        ).read_text()
    )

    node = next(
        n for n in tree.body
        if isinstance(n, ast.FunctionDef)
        and n.name == "get_training_gate"
    )

    ns = {}

    exec(
        compile(
            ast.Module(body=[node], type_ignores=[]),
            "<actual approval gate>",
            "exec",
        ),
        ns,
    )

    token_b = "lo1_" + secrets.token_urlsafe(32)

    with connect() as db:

        db.execute(
            """
            INSERT INTO application_owner_credentials (
                id, application_id, token_sha256,
                subject_id, owner_name, owner_email,
                issued_by, expires_at
            )
            VALUES (
                %s,%s,%s,'new-owner','New owner',%s,
                'isolated-test',NOW()+INTERVAL '1 day'
            )
            """,
            (
                uuid4(), app,
                hashlib.sha256(token_b.encode()).hexdigest(),
                OWNER_B,
            ),
        )

        external = db.execute(
            "SELECT external_id FROM applications WHERE id=%s",
            (app,),
        ).fetchone()["external_id"]

    return (
        training, publish, connect, app, external,
        token_a, token_b, ns["get_training_gate"], guidance
    )


def complete(training, app, owner, token):

    return training.complete_training(
        app,
        training.TrainingCompletionRequest(
            subject_id=owner,
            module_id=MODULE,
        ),
        authorization="Bearer " + token,
    )


def owner_change(connect, app, owner):

    # Simulate an authorized operator ownership change.
    # Owner-context authorization is tested separately in AUD-05.

    with connect() as db:

        db.execute(
            "UPDATE applications SET owner_email=%s WHERE id=%s",
            (owner, app),
        )


def state(connect, app):

    with connect() as db:

        assignment = db.execute(
            "SELECT * FROM training_assignments "
            "WHERE application_id=%s AND module_id=%s",
            (app, MODULE),
        ).fetchone()

        completions = db.execute(
            "SELECT * FROM training_completions "
            "WHERE application_id=%s ORDER BY subject_id",
            (app,),
        ).fetchall()

        events = db.execute(
            "SELECT * FROM training_events "
            "WHERE training_assignment_id=%s ORDER BY created_at",
            (assignment["id"],),
        ).fetchall()

    return assignment, completions, events


def assert_gates(fixture, ready):

    training, publish, connect, app, external, _, _, gate, _ = fixture

    public = training.get_public_training_status(app)

    assert (
        public["required_incomplete_count"] == 0
    ) is ready

    with connect() as db:

        approval = gate(db, app)

        assert approval["approval_ready"] is ready

    result = publish.check_publish(
        external,
        record_receipt=False,
    )

    assert (
        "required_training_incomplete" not in result["reasons"]
    ) is ready


def test_owner_transfer_requires_new_completion(fixture):

    training, _, connect, app, _, token_a, token_b, _, _ = fixture

    training.assign_required_training(app)

    complete(training, app, OWNER_A, token_a)

    original, history, _ = state(connect, app)

    assert original["status"] == "completed"
    assert len(history) == 1

    assert_gates(fixture, True)

    owner_change(connect, app, OWNER_B)

    # All three gates must block before reconciliation.
    assert_gates(fixture, False)

    result = training.assign_required_training(app)

    assert result["approval_ready"] is False

    current, retained, events = state(connect, app)

    assert current["subject_id"] == OWNER_B
    assert current["status"] == "assigned"
    assert current["completed_at"] is None
    assert current["assigned_at"] >= original["assigned_at"]
    assert current["due_at"] >= original["due_at"]
    assert retained == history

    reassignments = [
        event for event in events
        if event["event_type"] == "training_reassigned"
    ]

    assert len(reassignments) == 1

    details = reassignments[0]["details"]

    assert details["previous_subject_id"] == OWNER_A
    assert details["previous_status"] == "completed"
    assert details["previous_completed_at"]
    assert details["ownership_changed"] is True

    # Former owner credentials cannot complete the new assignment.

    with pytest.raises(HTTPException) as exc:
        complete(training, app, OWNER_A, token_a)

    assert exc.value.status_code == 403

    training.assign_required_training(app)

    assert len([
        event for event in state(connect, app)[2]
        if event["event_type"] == "training_reassigned"
    ]) == 1

    complete(training, app, OWNER_B, token_b)

    final, completions, _ = state(connect, app)

    assert final["status"] == "completed"
    assert final["subject_id"] == OWNER_B

    assert {row["subject_id"] for row in completions} == {
        OWNER_A, OWNER_B
    }

    assert next(
        row for row in completions
        if row["subject_id"] == OWNER_A
    ) == history[0]

    assert_gates(fixture, True)


def test_missing_owner_does_not_inherit_completion(fixture):

    training, _, connect, app, _, token_a, _, _, _ = fixture

    training.assign_required_training(app)

    complete(training, app, OWNER_A, token_a)

    _, history, _ = state(connect, app)

    owner_change(connect, app, None)

    assert_gates(fixture, False)

    training.assign_required_training(app)

    assignment, retained, _ = state(connect, app)

    assert assignment["subject_id"] is None
    assert assignment["status"] == "unassigned"
    assert retained == history

    assert_gates(fixture, False)


def test_obsolete_requirement_does_not_block_indefinitely(fixture):

    training, _, connect, app, _, token_a, _, _, guidance = fixture

    training.assign_required_training(app)

    complete(training, app, OWNER_A, token_a)

    _, history, _ = state(connect, app)

    owner_change(connect, app, OWNER_B)

    assert_gates(fixture, False)

    guidance["recommended_training"] = []

    training.assign_required_training(app)

    assignment, retained, _ = state(connect, app)

    assert assignment["status"] == "not_required"
    assert retained == history

    assert_gates(fixture, True)


def test_returning_owner_requires_current_assignment_completion(fixture):

    training, _, connect, app, _, token_a, token_b, _, _ = fixture

    training.assign_required_training(app)
    complete(training, app, OWNER_A, token_a)

    owner_change(connect, app, OWNER_B)

    training.assign_required_training(app)
    complete(training, app, OWNER_B, token_b)

    owner_change(connect, app, OWNER_A)

    training.assign_required_training(app)

    progress = training.get_training_status(
        app, OWNER_A
    )

    assert progress["completion_rate"] == 0
    assert progress["approval_ready"] is False

    assert_gates(fixture, False)


def aud15_make_overdue(fixture):

    training, _, connect, app, *_ = fixture

    training.assign_required_training(app)

    with connect() as db:

        db.execute(
            """
            UPDATE training_assignments
            SET due_at=NOW()-INTERVAL '1 day'
            WHERE application_id=%s
            """,
            (app,),
        )


def test_aud15_reconciliation_records_one_overdue_event(fixture):

    training, _, connect, app, *_ = fixture

    aud15_make_overdue(fixture)

    training.assign_required_training(app)

    assignment, _, events = state(connect, app)

    assert assignment["status"] == "overdue"

    overdue = [
        event for event in events
        if event["event_type"] == "training_overdue"
    ]

    assert len(overdue) == 1
    assert overdue[0]["details"]["module_id"] == MODULE
    assert overdue[0]["details"]["subject_id"] == OWNER_A

    training.assign_required_training(app)
    training.refresh_overdue_assignments(app)

    assert len([
        event for event in state(connect, app)[2]
        if event["event_type"] == "training_overdue"
    ]) == 1


def test_aud15_overdue_event_failure_rolls_back(
    fixture, monkeypatch
):

    training, _, connect, app, *_ = fixture

    aud15_make_overdue(fixture)

    before = state(connect, app)

    original = training.insert_training_event

    def fail_event(connection, assignment_id, event_type, **kwargs):

        original(
            connection, assignment_id, event_type, **kwargs
        )

        if event_type == "training_overdue":
            raise RuntimeError("Synthetic audit persistence failure")

    monkeypatch.setattr(
        training, "insert_training_event", fail_event
    )

    with pytest.raises(
        RuntimeError, match="Synthetic audit persistence failure"
    ):
        training.assign_required_training(app)

    assert state(connect, app) == before
    assert state(connect, app)[0]["status"] == "assigned"


def test_aud15_private_read_holds_authorization_locks(fixture):

    from psycopg.errors import LockNotAvailable

    training, _, connect, app, _, token_a, *_ = fixture

    training.assign_required_training(app)

    digest = hashlib.sha256(token_a.encode()).hexdigest()

    with training.verified_training_read(
        app, "Bearer " + token_a
    ) as (connection, owner):

        assert owner == OWNER_A

        result = training.get_training_status(
            app, owner, connection=connection
        )

        assert result["subject_id"] == OWNER_A

        # A second transaction cannot acquire the credential lock.
        with connect() as observer:

            lock = observer.execute(
                """
                SELECT pg_try_advisory_xact_lock(
                    hashtextextended(%s,0)
                ) AS acquired
                """,
                (digest,),
            ).fetchone()

            assert lock["acquired"] is False

        # Nor can it acquire the application ownership lock.
        with pytest.raises(LockNotAvailable):

            with connect() as observer:

                observer.execute(
                    "SELECT id FROM applications WHERE id=%s "
                    "FOR UPDATE NOWAIT",
                    (app,),
                )

        assignments = training.get_training_assignments(
            app, connection=connection
        )

        assert assignments["assignments"]

    owner_change(connect, app, OWNER_B)

    with pytest.raises(HTTPException) as exc:

        with training.verified_training_read(
            app, "Bearer " + token_a
        ):
            pytest.fail("Former owner obtained private training access")

    assert exc.value.status_code == 403
