"""LO6.1 manual automation API authorization tests."""

import ast
import copy
from pathlib import Path
from typing import Annotated
from uuid import UUID, uuid4

import pytest
from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient


ROOT = Path(__file__).resolve().parents[1]

MAIN_PATH = (
    ROOT / "governance-api" / "app" / "main.py"
)

APPLICATION_ID = uuid4()


class ReviewerAccessError(Exception):
    def __init__(self, status, message):
        self.status = status
        super().__init__(message)


def create_client(events):
    """Execute the actual production route with stubbed dependencies."""

    source = MAIN_PATH.read_text()
    tree = ast.parse(source, filename=str(MAIN_PATH))

    matches = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "run_application_training_automation"
    ]

    assert len(matches) == 1

    node = copy.deepcopy(matches[0])

    # FastAPI will register this exact production function
    # on an isolated application instead of importing
    # the entire governance service.
    node.decorator_list = []

    module = ast.Module(
        body=[node],
        type_ignores=[],
    )

    ast.fix_missing_locations(module)

    def verify_principal(authorization):
        events.append(("verify", authorization))

        if authorization is None:
            raise ReviewerAccessError(
                401,
                "An access bearer credential is required.",
            )

        if authorization == "Bearer admin-test":
            return {
                "subject_id": "vault:test-admin",
                "role": "security_admin",
            }

        if authorization == "Bearer developer-test":
            return {
                "subject_id": "vault:test-developer",
                "role": "developer",
            }

        if authorization == "Bearer viewer-test":
            return {
                "subject_id": "vault:test-viewer",
                "role": "viewer",
            }

        raise ReviewerAccessError(
            403,
            "Access credential refused.",
        )

    def assign_training(application_id):
        events.append(("assign", application_id))

        return {
            "status": "evaluated",
            "application_id": str(application_id),
        }

    namespace = {
        "UUID": UUID,
        "Header": Header,
        "Annotated": Annotated,
        "HTTPException": HTTPException,
        "ReviewerAccessError": ReviewerAccessError,
        "verified_access_principal": verify_principal,
        "assign_required_training": assign_training,
    }

    exec(
        compile(module, str(MAIN_PATH), "exec"),
        namespace,
    )

    app = FastAPI()

    app.post(
        "/applications/{application_id}/training/automation/run"
    )(
        namespace["run_application_training_automation"]
    )

    return TestClient(app)


@pytest.mark.parametrize(
    "authorization,expected_status",
    [
        (None, 401),
        ("Bearer invalid-test", 403),
        ("Bearer developer-test", 403),
        ("Bearer viewer-test", 403),
    ],
)
def test_unauthorized_manual_training_cannot_assign(
    authorization,
    expected_status,
):
    events = []
    client = create_client(events)

    headers = {}

    if authorization is not None:
        headers["Authorization"] = authorization

    response = client.post(
        f"/applications/{APPLICATION_ID}"
        "/training/automation/run",
        headers=headers,
    )

    assert response.status_code == expected_status

    assert not any(
        event[0] == "assign"
        for event in events
    )


def test_verified_security_admin_can_trigger_assignment():
    events = []
    client = create_client(events)

    response = client.post(
        f"/applications/{APPLICATION_ID}"
        "/training/automation/run",
        headers={
            "Authorization": "Bearer admin-test",
        },
    )

    assert response.status_code == 200

    assert response.json() == {
        "status": "evaluated",
        "application_id": str(APPLICATION_ID),
    }

    assert events == [
        ("verify", "Bearer admin-test"),
        ("assign", APPLICATION_ID),
    ]


def test_public_training_status_route_is_unchanged():
    """Compatibility guard until Appsmith auth is integrated."""

    source = MAIN_PATH.read_text()
    tree = ast.parse(source)

    matches = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "get_application_training_status"
    ]

    assert len(matches) == 1

    assert [
        arg.arg for arg in matches[0].args.args
    ] == [
        "application_id",
        "subject_id",
    ]
