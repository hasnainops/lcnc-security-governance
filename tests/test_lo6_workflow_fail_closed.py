"""Regression tests for transactional training and routing."""

import ast
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

import pytest

ROOT = Path(__file__).resolve().parents[1]

tree = ast.parse(
    (ROOT / "governance-api/app/workflow.py").read_text()
)

helper = next(
    n for n in tree.body
    if isinstance(n, ast.FunctionDef)
    and n.name == "reconcile_training_in_transaction"
)

workflow = next(
    n for n in tree.body
    if isinstance(n, ast.FunctionDef)
    and n.name == "run_governance_workflow"
)

routing = next(
    n for n in ast.walk(workflow)
    if isinstance(n, ast.If)
    and ast.unparse(n.test) == "not training_ready"
)

namespace = {}

exec(
    compile(
        ast.Module(body=[helper], type_ignores=[]),
        "<production helper>", "exec"
    ),
    namespace,
)

reconcile = namespace["reconcile_training_in_transaction"]

route_code = compile(
    ast.Module(body=[routing], type_ignores=[]),
    "<production routing gate>", "exec"
)


@pytest.mark.parametrize(
    "result,raises,success",
    [
        ({"status": "evaluated"}, False, True),
        (None, False, False),
        ({}, False, False),
        ({"status": "assignment_error"}, False, False),
        ({"status": "checked"}, False, False),
        (None, True, False),
    ],
)
def test_transaction_and_routing_gate(result, raises, success):

    events = []
    app = uuid4()

    class Connection:

        @contextmanager
        def transaction(self):
            events.append("savepoint")
            try:
                yield
            except Exception:
                events.append("rollback")
                raise
            else:
                events.append("release")

        def execute(self, query, params):
            assert "governance_status = 'stale'" in query
            assert params == (app,)
            events.append("stale")

    db = Connection()

    def assign(application_id, *, connection):
        assert application_id == app
        assert connection is db
        events.append("assign")
        if raises:
            raise RuntimeError("Synthetic failure")
        return result

    response, ready = reconcile(db, app, assign)

    assert ready is success

    def route(application_id):
        assert application_id == app
        events.append("route")
        return {"status": "routed"}

    state = {
        "training_ready": ready,
        "application_id": app,
        "route_governance_approval": route,
    }

    exec(route_code, state)

    if success:
        assert response == result
        assert events == [
            "savepoint", "assign", "release", "route"
        ]
    else:
        assert response == {"status": "assignment_error"}
        assert events == [
            "savepoint", "assign", "rollback", "stale"
        ]
        assert state["approval_automation"]["status"] == "pending"


def test_stale_state_failure_propagates():

    class Connection:

        @contextmanager
        def transaction(self):
            yield

        def execute(self, query, params):
            raise RuntimeError("Synthetic database failure")

    def assign(*args, **kwargs):
        raise ValueError("Synthetic training failure")

    with pytest.raises(RuntimeError, match="database failure"):
        reconcile(Connection(), uuid4(), assign)
