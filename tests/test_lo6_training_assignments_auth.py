from contextlib import contextmanager
"""Owner-scoped assignment retrieval regression tests."""

import ast
import copy
from pathlib import Path
from typing import Annotated
from uuid import UUID, uuid4

import pytest
from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

from test_training_governance import (
    APPLICATION_ID,
    SUBJECT_ID,
    FakeResult,
    ScriptedConnection,
    training,
)


AUTHORIZATION = "Bearer lo1_" + "A" * 43
ROOT = Path(__file__).resolve().parents[1]
MAIN_PATH = ROOT / "governance-api" / "app" / "main.py"


def credential(application_id=APPLICATION_ID):
    return {
        "application_id": application_id,
        "owner_email": SUBJECT_ID,
    }


def install_connection(monkeypatch, results):
    connection = ScriptedConnection(results)
    monkeypatch.setattr(
        training,
        "get_connection",
        lambda: connection,
    )
    return connection


@pytest.mark.parametrize(
    "authorization",
    [None, "Bearer invalid", "Basic invalid"],
)
def test_invalid_identity_does_not_access_database(
    monkeypatch,
    authorization,
):
    def forbidden_connection():
        raise AssertionError(
            "Unauthenticated caller accessed the database."
        )

    monkeypatch.setattr(
        training,
        "get_connection",
        forbidden_connection,
    )

    with pytest.raises(HTTPException) as exc:
        training.verify_training_owner(
            APPLICATION_ID,
            authorization,
        )

    assert exc.value.status_code == 401


def test_inactive_credential_rejected(monkeypatch):
    connection = install_connection(
        monkeypatch,
        [
            FakeResult(),
            FakeResult(one=None),
        ],
    )

    with pytest.raises(HTTPException) as exc:
        training.verify_training_owner(
            APPLICATION_ID,
            AUTHORIZATION,
        )

    assert exc.value.status_code == 401

    sql = "\n".join(
        call["sql"] for call in connection.calls
    )

    assert "application_owner_credentials" in sql
    assert "revoked_at IS NULL" in sql
    assert "expires_at > clock_timestamp()" in sql


def test_other_application_credential_rejected(monkeypatch):
    install_connection(
        monkeypatch,
        [
            FakeResult(),
            FakeResult(
                one=credential(uuid4())
            ),
        ],
    )

    with pytest.raises(HTTPException) as exc:
        training.verify_training_owner(
            APPLICATION_ID,
            AUTHORIZATION,
        )

    assert exc.value.status_code == 403


def test_changed_application_owner_rejected(monkeypatch):
    install_connection(
        monkeypatch,
        [
            FakeResult(),
            FakeResult(one=credential()),
            FakeResult(
                one={
                    "id": APPLICATION_ID,
                    "owner_email": "new-owner@example.com",
                }
            ),
        ],
    )

    with pytest.raises(HTTPException) as exc:
        training.verify_training_owner(
            APPLICATION_ID,
            AUTHORIZATION,
        )

    assert exc.value.status_code == 403


def test_verified_current_owner_accepted(monkeypatch):
    connection = install_connection(
        monkeypatch,
        [
            FakeResult(),
            FakeResult(one=credential()),
            FakeResult(
                one={
                    "id": APPLICATION_ID,
                    "owner_email": SUBJECT_ID,
                }
            ),
        ],
    )

    owner = training.verify_training_owner(
        APPLICATION_ID,
        AUTHORIZATION,
    )

    assert owner == SUBJECT_ID

    sql = "\n".join(
        call["sql"] for call in connection.calls
    )

    assert "pg_advisory_xact_lock" in sql
    assert "application_owner_credentials" in sql


def make_client(events):
    source = MAIN_PATH.read_text()
    tree = ast.parse(source)

    functions = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "get_application_training_assignments"
    ]

    assert len(functions) == 1

    node = copy.deepcopy(functions[0])
    node.decorator_list = []

    module = ast.Module(
        body=[node],
        type_ignores=[],
    )

    ast.fix_missing_locations(module)

    def verify(application_id, authorization):
        events.append(("verify", authorization))

        if authorization != AUTHORIZATION:
            raise HTTPException(
                status_code=401,
                detail="Owner credential required.",
            )

        return SUBJECT_ID

    def retrieve(application_id, *, connection):
        events.append(("retrieve", application_id))

        return {
            "application_id": application_id,
            "application_name": "Fixture",
            "count": 2,
            "assignments": [
                {
                    "subject_id": SUBJECT_ID,
                    "module_id": "integration-security",
                },
                {
                    "subject_id": "former-owner@example.com",
                    "module_id": "data-classification",
                },
            ],
        }

    @contextmanager
    def verified_read(application_id, authorization):
        owner = verify(application_id, authorization)
        yield object(), owner

    namespace = {
        "UUID": UUID,
        "Header": Header,
        "Annotated": Annotated,
        "verified_training_read": verified_read,
        "get_training_assignments": retrieve,
    }

    exec(
        compile(module, str(MAIN_PATH), "exec"),
        namespace,
    )

    app = FastAPI()

    app.get(
        "/applications/{application_id}/training/assignments"
    )(
        namespace["get_application_training_assignments"]
    )

    return TestClient(app)


def test_missing_auth_cannot_retrieve_assignments():
    events = []
    client = make_client(events)

    response = client.get(
        f"/applications/{APPLICATION_ID}/training/assignments"
    )

    assert response.status_code == 401
    assert events == [("verify", None)]


def test_verified_owner_sees_only_own_assignments():
    events = []
    client = make_client(events)

    response = client.get(
        f"/applications/{APPLICATION_ID}/training/assignments",
        headers={
            "Authorization": AUTHORIZATION,
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["count"] == 1
    assert len(body["assignments"]) == 1
    assert body["assignments"][0]["subject_id"] == SUBJECT_ID

    assert events == [
        ("verify", AUTHORIZATION),
        ("retrieve", APPLICATION_ID),
    ]


def test_existing_appsmith_status_route_unchanged():
    source = MAIN_PATH.read_text()
    tree = ast.parse(source)

    functions = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "get_application_training_status"
    ]

    assert len(functions) == 1

    assert [
        arg.arg for arg in functions[0].args.args
    ] == [
        "application_id",
        "subject_id",
    ]
