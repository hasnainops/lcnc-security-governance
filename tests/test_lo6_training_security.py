"""LO6.1 security regression tests without live infrastructure."""

import ast
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi import HTTPException

from test_training_governance import (
    APPLICATION_ID,
    SUBJECT_ID,
    FakeResult,
    ScriptedConnection,
    training,
)


MODULE = "integration-security"
AUTHORIZATION = "Bearer lo1_" + "A" * 43


def payload(subject_id=SUBJECT_ID):
    return training.TrainingCompletionRequest(
        subject_id=subject_id,
        module_id=MODULE,
    )


def credential(
    application_id=APPLICATION_ID,
    owner_email=SUBJECT_ID,
):
    return {
        "id": uuid4(),
        "application_id": application_id,
        "subject_id": "verified-owner-identity",
        "owner_email": owner_email,
    }


def application(owner_email=SUBJECT_ID):
    return {
        "id": APPLICATION_ID,
        "owner_email": owner_email,
    }


def install_connection(monkeypatch, results):
    connection = ScriptedConnection(results)

    monkeypatch.setattr(
        training,
        "get_connection",
        lambda: connection,
    )

    return connection


def assert_no_completion_writes(connection):
    sql = "\n".join(
        call["sql"]
        for call in connection.calls
    )

    assert "INSERT INTO training_completions" not in sql
    assert "UPDATE training_assignments" not in sql
    assert "INSERT INTO training_events" not in sql
    assert connection.committed is False


@pytest.mark.parametrize(
    "authorization",
    [
        None,
        "Bearer invalid",
        "Basic invalid",
    ],
)
def test_missing_or_malformed_identity_never_opens_database(
    monkeypatch,
    authorization,
):
    def forbidden_connection():
        raise AssertionError(
            "Unauthenticated requests must not open a DB connection."
        )

    monkeypatch.setattr(
        training,
        "get_connection",
        forbidden_connection,
    )

    with pytest.raises(HTTPException) as error:
        training.complete_training(
            APPLICATION_ID,
            payload(),
            authorization=authorization,
        )

    assert error.value.status_code == 401


def test_inactive_owner_credential_is_denied(monkeypatch):
    connection = install_connection(
        monkeypatch,
        [
            FakeResult(),
            FakeResult(one=None),
        ],
    )

    with pytest.raises(HTTPException) as error:
        training.complete_training(
            APPLICATION_ID,
            payload(),
            authorization=AUTHORIZATION,
        )

    assert error.value.status_code == 401

    sql = "\n".join(
        call["sql"]
        for call in connection.calls
    )

    assert "application_owner_credentials" in sql
    assert "revoked_at IS NULL" in sql
    assert "expires_at > clock_timestamp()" in sql

    assert_no_completion_writes(connection)


def test_cross_application_credential_is_denied(monkeypatch):
    connection = install_connection(
        monkeypatch,
        [
            FakeResult(),
            FakeResult(
                one=credential(application_id=uuid4())
            ),
        ],
    )

    with pytest.raises(HTTPException) as error:
        training.complete_training(
            APPLICATION_ID,
            payload(),
            authorization=AUTHORIZATION,
        )

    assert error.value.status_code == 403
    assert_no_completion_writes(connection)


def test_caller_cannot_complete_another_subject(monkeypatch):
    connection = install_connection(
        monkeypatch,
        [
            FakeResult(),
            FakeResult(one=credential()),
            FakeResult(one=application()),
        ],
    )

    with pytest.raises(HTTPException) as error:
        training.complete_training(
            APPLICATION_ID,
            payload("different-developer@example.com"),
            authorization=AUTHORIZATION,
        )

    assert error.value.status_code == 403
    assert_no_completion_writes(connection)


def test_stale_owner_identity_is_denied(monkeypatch):
    connection = install_connection(
        monkeypatch,
        [
            FakeResult(),
            FakeResult(one=credential()),
            FakeResult(
                one=application(
                    owner_email="new-owner@example.com"
                )
            ),
        ],
    )

    with pytest.raises(HTTPException) as error:
        training.complete_training(
            APPLICATION_ID,
            payload(),
            authorization=AUTHORIZATION,
        )

    assert error.value.status_code == 403
    assert_no_completion_writes(connection)


def test_missing_active_assignment_is_denied(monkeypatch):
    connection = install_connection(
        monkeypatch,
        [
            FakeResult(),
            FakeResult(one=credential()),
            FakeResult(one=application()),
            FakeResult(one=None),
        ],
    )

    with pytest.raises(HTTPException) as error:
        training.complete_training(
            APPLICATION_ID,
            payload(),
            authorization=AUTHORIZATION,
        )

    assert error.value.status_code == 409

    sql = "\n".join(
        call["sql"]
        for call in connection.calls
    )

    assert "FROM training_assignments" in sql
    assert "required = TRUE" in sql
    assert "status IN ('assigned', 'overdue')" in sql
    assert "FOR UPDATE" in sql

    assert_no_completion_writes(connection)


def test_authenticated_owner_completion_is_audited(
    monkeypatch,
):
    identity = credential()
    assignment_id = uuid4()
    completed_at = datetime.now(timezone.utc)

    completion = {
        "id": uuid4(),
        "module_id": MODULE,
        "completed_at": completed_at,
    }

    updated_assignment = {
        "id": assignment_id,
        "application_id": APPLICATION_ID,
        "subject_id": SUBJECT_ID,
        "module_id": MODULE,
        "required": True,
        "status": "completed",
    }

    connection = install_connection(
        monkeypatch,
        [
            FakeResult(),
            FakeResult(one=identity),
            FakeResult(one=application()),
            FakeResult(one={"id": assignment_id}),
            FakeResult(one=completion),
            FakeResult(one=updated_assignment),
            FakeResult(),
        ],
    )

    expected_status = {
        "approval_ready": True,
        "completion_rate": 100,
    }

    monkeypatch.setattr(
        training,
        "get_training_status",
        lambda application_id, subject_id, **kwargs: expected_status,
    )

    result = training.complete_training(
        APPLICATION_ID,
        payload(),
        authorization=AUTHORIZATION,
    )

    assert result["completion"] == completion
    assert result["assignment"] == updated_assignment
    assert result["training_status"] == expected_status
    assert connection.committed is True

    sql = "\n".join(
        call["sql"]
        for call in connection.calls
    )

    assert "INSERT INTO training_completions" in sql
    assert "UPDATE training_assignments" in sql
    assert "INSERT INTO training_events" in sql

    event = next(
        call for call in connection.calls
        if "INSERT INTO training_events" in call["sql"]
    )

    assert event["values"][1] == assignment_id
    assert event["values"][2] == "training_completed"
    assert event["values"][3] == identity["subject_id"]

    # The audit event retains the verified credential identity.
    details = event["values"][4].obj

    assert details["subject_id"] == SUBJECT_ID
    assert details["credential_id"] == str(identity["id"])
    assert details["completion_kind"] == "self_attested"


def test_completion_route_forwards_authorization_header():
    root = Path(__file__).resolve().parents[1]
    source = (
        root / "governance-api" / "app" / "main.py"
    ).read_text()

    tree = ast.parse(source)

    functions = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "complete_application_training"
    ]

    assert len(functions) == 1

    function = functions[0]

    assert "authorization" in [
        argument.arg for argument in function.args.args
    ]

    body = ast.get_source_segment(source, function)

    assert "Annotated[str | None, Header()] = None" in body
    assert "authorization=authorization" in body
