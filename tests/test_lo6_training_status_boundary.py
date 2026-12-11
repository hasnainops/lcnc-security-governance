from contextlib import contextmanager
"""LO6.1 training-status disclosure and mutation boundary."""

import ast
import copy
from pathlib import Path
from typing import Annotated
from uuid import UUID

import pytest
from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

from test_training_governance import (
    APPLICATION_ID,
    FakeResult,
    ScriptedConnection,
    training,
)


ROOT = Path(__file__).resolve().parents[1]
MAIN_PATH = ROOT / "governance-api" / "app" / "main.py"

TOKEN = "Bearer lo1_" + "A" * 43


def test_public_summary_is_read_only_and_minimal(monkeypatch):
    connection = ScriptedConnection([
        FakeResult(one={"id": APPLICATION_ID}),
        FakeResult(
            one={"required_incomplete_count": 2}
        ),
    ])

    monkeypatch.setattr(
        training,
        "get_connection",
        lambda: connection,
    )

    def forbidden_refresh(_):
        raise AssertionError(
            "Public status must not refresh training state."
        )

    monkeypatch.setattr(
        training,
        "refresh_overdue_assignments",
        forbidden_refresh,
    )

    result = training.get_public_training_status(
        APPLICATION_ID
    )

    assert result == {
        "required_incomplete_count": 2,
    }

    assert connection.committed is False
    assert len(connection.calls) == 2

    for call in connection.calls:
        sql = call["sql"].strip().upper()

        assert sql.startswith("SELECT")
        assert call["values"] == (APPLICATION_ID,)

    query = connection.calls[1]["sql"]

    assert "required = TRUE" in query
    assert "status NOT IN ('completed', 'not_required')" in query
    assert "status = 'completed'" in query
    assert "subject_id IS NULL" in query
    assert "subject_id IS DISTINCT FROM" in query
    assert "SELECT owner_email" in query
    assert "training_assignments.application_id" in query


def test_public_summary_handles_unknown_application(monkeypatch):
    connection = ScriptedConnection([
        FakeResult(one=None),
    ])

    monkeypatch.setattr(
        training,
        "get_connection",
        lambda: connection,
    )

    with pytest.raises(HTTPException) as error:
        training.get_public_training_status(
            APPLICATION_ID
        )

    assert error.value.status_code == 404
    assert len(connection.calls) == 1
    assert connection.committed is False


def build_client(events):
    source = MAIN_PATH.read_text()
    tree = ast.parse(source)

    names = {
        "get_application_training_status",
        "get_application_training_status_detail",
    }

    functions = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name in names
    ]

    assert {node.name for node in functions} == names

    copied = []

    for node in functions:
        item = copy.deepcopy(node)
        item.decorator_list = []
        copied.append(item)

    module = ast.Module(
        body=copied,
        type_ignores=[],
    )

    ast.fix_missing_locations(module)

    def public_status(application_id):
        events.append(("public", application_id))

        return {
            "required_incomplete_count": 2,
        }

    def verify_owner(application_id, authorization):
        events.append(("verify", authorization))

        if authorization != TOKEN:
            raise HTTPException(
                status_code=401,
                detail="Owner credential required.",
            )

        return "verified-owner@example.com"

    def private_status(application_id, subject_id, *, connection):
        events.append(("private", subject_id))

        assert subject_id == "verified-owner@example.com"

        return {
            "subject_id": subject_id,
            "completed_modules": [
                {"module_id": "integration-security"}
            ],
        }

    @contextmanager
    def verified_read(application_id, authorization):
        owner = verify_owner(application_id, authorization)
        yield object(), owner

    namespace = {
        "UUID": UUID,
        "Header": Header,
        "Annotated": Annotated,
        "get_public_training_status": public_status,
        "verified_training_read": verified_read,
        "get_training_status": private_status,
    }

    exec(
        compile(module, str(MAIN_PATH), "exec"),
        namespace,
    )

    app = FastAPI()

    app.get(
        "/applications/{application_id}/training/status"
    )(
        namespace["get_application_training_status"]
    )

    app.get(
        "/applications/{application_id}/training/status/detail"
    )(
        namespace["get_application_training_status_detail"]
    )

    return TestClient(app)


@pytest.mark.parametrize(
    "claimed_subject",
    [
        "owner@example.com",
        "other-person@example.com",
    ],
)
def test_public_status_ignores_claimed_subject(
    claimed_subject,
):
    events = []
    client = build_client(events)

    response = client.get(
        f"/applications/{APPLICATION_ID}/training/status",
        params={
            "subject_id": claimed_subject,
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "required_incomplete_count": 2,
    }

    assert events == [
        ("public", APPLICATION_ID),
    ]


def test_private_status_requires_owner_credential():
    events = []
    client = build_client(events)

    response = client.get(
        f"/applications/{APPLICATION_ID}"
        "/training/status/detail"
    )

    assert response.status_code == 401
    assert events == [("verify", None)]


def test_private_status_uses_verified_identity():
    events = []
    client = build_client(events)

    response = client.get(
        f"/applications/{APPLICATION_ID}"
        "/training/status/detail",
        headers={
            "Authorization": TOKEN,
        },
    )

    assert response.status_code == 200

    assert response.json() == {
        "subject_id": "verified-owner@example.com",
        "completed_modules": [
            {"module_id": "integration-security"}
        ],
    }

    assert events == [
        ("verify", TOKEN),
        ("private", "verified-owner@example.com"),
    ]
