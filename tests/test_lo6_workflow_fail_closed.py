"""LO6.1 regression tests for actual governance routing logic."""

import ast
import copy
from pathlib import Path
from uuid import uuid4

import pytest


APPLICATION_ID = uuid4()

WORKFLOW_PATH = (
    Path(__file__).resolve().parents[1]
    / "governance-api"
    / "app"
    / "workflow.py"
)


def load_production_gate():
    """Compile the actual assignment/routing AST block."""

    source = WORKFLOW_PATH.read_text()
    tree = ast.parse(source, filename=str(WORKFLOW_PATH))

    functions = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "run_governance_workflow"
    ]

    assert len(functions) == 1
    function = functions[0]

    matches = []

    for parent in ast.walk(function):
        statements = getattr(parent, "body", None)

        if not isinstance(statements, list):
            continue

        for index in range(len(statements) - 1):
            first = statements[index]
            second = statements[index + 1]

            if not (
                isinstance(first, ast.Try)
                and isinstance(second, ast.If)
            ):
                continue

            def has_call(node, name):
                return any(
                    isinstance(child, ast.Call)
                    and isinstance(child.func, ast.Name)
                    and child.func.id == name
                    for child in ast.walk(node)
                )

            if (
                has_call(first, "assign_required_training")
                and has_call(second, "route_governance_approval")
            ):
                matches.append((first, second))

    assert len(matches) == 1, (
        "Expected exactly one training/approval gate."
    )

    training, gate = matches[0]

    assert training.lineno < gate.lineno

    module = ast.Module(
        body=[
            copy.deepcopy(training),
            copy.deepcopy(gate),
        ],
        type_ignores=[],
    )

    ast.fix_missing_locations(module)

    return compile(
        module,
        str(WORKFLOW_PATH),
        "exec",
    )


GATE_CODE = load_production_gate()


def execute_gate(
    result=None,
    assignment_error=False,
    database_error=False,
):
    events = []
    statements = []

    class FakeConnection:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            return False

        def execute(self, sql, values):
            events.append("mark_stale")
            statements.append(sql)

            assert values == (APPLICATION_ID,)
            assert "UPDATE applications" in sql
            assert "governance_status = 'stale'" in sql

    def assign(application_id):
        assert application_id == APPLICATION_ID
        events.append("assign")

        if assignment_error:
            raise RuntimeError("Simulated training outage")

        return result

    def route(application_id):
        assert application_id == APPLICATION_ID
        events.append("route")
        return {"status": "routed"}

    def connection():
        events.append("get_connection")

        if database_error:
            raise RuntimeError("Simulated database outage")

        return FakeConnection()

    namespace = {
        "application_id": APPLICATION_ID,
        "assign_required_training": assign,
        "route_governance_approval": route,
        "get_connection": connection,
    }

    exec(GATE_CODE, namespace)

    return namespace, events, statements


def test_successful_assignment_routes_only_after_assignment():
    state, events, statements = execute_gate(
        result={"status": "evaluated"}
    )

    assert events == ["assign", "route"]
    assert statements == []

    assert state["approval_automation"] == {
        "status": "routed"
    }


@pytest.mark.parametrize(
    "result",
    [
        None,
        {},
        {"status": "assignment_error"},
        {"status": "checked"},
    ],
)
def test_non_successful_assignment_never_routes(result):
    state, events, statements = execute_gate(
        result=result
    )

    assert events == [
        "assign",
        "get_connection",
        "mark_stale",
    ]

    assert len(statements) == 1

    assert state["approval_automation"] == {
        "status": "pending",
        "reason": "training_assignment_failed",
    }


def test_training_exception_never_routes():
    state, events, statements = execute_gate(
        assignment_error=True
    )

    assert events == [
        "assign",
        "get_connection",
        "mark_stale",
    ]

    assert len(statements) == 1

    assert state["training_automation"] == {
        "status": "assignment_error"
    }

    assert state["approval_automation"]["status"] == "pending"


def test_stale_state_database_failure_cannot_route():
    # If even the fail-closed state update fails,
    # approval routing must still not occur.
    events = []

    class DatabaseUnavailable(Exception):
        pass

    def assign(_):
        events.append("assign")
        raise RuntimeError("Training unavailable")

    def route(_):
        events.append("route")
        raise AssertionError("Must never route approval")

    def connection():
        events.append("database_failure")
        raise DatabaseUnavailable()

    namespace = {
        "application_id": APPLICATION_ID,
        "assign_required_training": assign,
        "route_governance_approval": route,
        "get_connection": connection,
    }

    with pytest.raises(DatabaseUnavailable):
        exec(GATE_CODE, namespace)

    assert events == [
        "assign",
        "database_failure",
    ]
