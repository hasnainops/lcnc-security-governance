"""LO6.1 authenticated training delivery contracts."""

import ast
from copy import deepcopy
from html.parser import HTMLParser
from pathlib import Path
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient


ROOT = Path(__file__).resolve().parents[1]


class Elements(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == "id":
                self.ids.append(value)


def test_training_page_elements():
    html = (
        ROOT / "governance-portal/owner-context.html"
    ).read_text()

    parser = Elements()
    parser.feed(html)

    assert parser.ids.count("trainingStatus") == 1
    assert parser.ids.count("trainingModules") == 1


def test_training_completion_requires_attestation():
    js = (
        ROOT / "governance-portal/owner-context.js"
    ).read_text()

    assert 'checkbox.type = "checkbox"' in js
    assert "if (!checkbox.checked) return;" in js
    assert "submit.disabled = true;" in js
    assert 'method: "POST"' in js
    assert "/training/complete" in js
    assert "subject_id: status.subject_id" in js
    assert "module_id: assignment.module_id" in js


def test_training_requests_are_owner_authenticated():
    js = (
        ROOT / "governance-portal/owner-context.js"
    ).read_text()

    section = js.split(
        "  function renderTrainingModules(", 1
    )[1].split(
        "  function selectionChanged()", 1
    )[0]

    assert "validateCredential(current, applicationId)" in section
    assert "Authorization: `Bearer ${current.token}`" in js
    assert "ticket !== achievementGeneration" in section
    assert "current !== credential" in section
    assert "textContent" in section
    assert "innerHTML" not in section
    assert "localStorage" not in section


def test_catalog_route_enforces_owner_credential():
    source = (
        ROOT / "governance-api/app/main.py"
    ).read_text()

    tree = ast.parse(source)

    functions = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "get_application_training_catalog"
    ]

    assert len(functions) == 1

    function = deepcopy(functions[0])
    function.decorator_list = []

    catalog_source = (
        ROOT / "governance-api/app/citizen_guidance.py"
    ).read_text()

    catalog_tree = ast.parse(catalog_source)

    catalog_nodes = [
        node.value
        for node in catalog_tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name)
            and target.id == "TRAINING_CATALOG"
            for target in node.targets
        )
    ]

    assert len(catalog_nodes) == 1
    catalog = ast.literal_eval(catalog_nodes[0])

    def verify(application_id, authorization):
        if authorization is None:
            raise HTTPException(401, "Owner credential required")

        if authorization != "Bearer valid-owner":
            raise HTTPException(403, "Owner credential rejected")

        return "owner@example.test"

    namespace = {
        "UUID": UUID,
        "Header": Header,
        "Annotated": Annotated,
        "TRAINING_CATALOG": catalog,
        "verify_training_owner": verify,
    }

    module = ast.fix_missing_locations(
        ast.Module(
            body=[function],
            type_ignores=[],
        )
    )

    exec(
        compile(module, "training_catalog_route", "exec"),
        namespace,
    )

    app = FastAPI()

    app.get(
        "/applications/{application_id}/training/catalog"
    )(
        namespace["get_application_training_catalog"]
    )

    client = TestClient(app)
    app_id = uuid4()

    endpoint = (
        f"/applications/{app_id}/training/catalog"
    )

    missing = client.get(endpoint)
    assert missing.status_code == 401

    wrong = client.get(
        endpoint,
        headers={"Authorization": "Bearer wrong-owner"},
    )
    assert wrong.status_code == 403

    valid = client.get(
        endpoint,
        headers={"Authorization": "Bearer valid-owner"},
    )

    assert valid.status_code == 200

    payload = valid.json()

    assert payload["application_id"] == str(app_id)
    assert len(payload["modules"]) == len(catalog) == 7

    for item in payload["modules"]:
        assert item["module_id"]
        assert item["title"]
        assert item["guidance"]


def test_existing_training_completion_route_is_preserved():
    source = (
        ROOT / "governance-api/app/main.py"
    ).read_text()

    assert '"/applications/{application_id}/training/complete"' in source
    assert "authorization=authorization" in source
