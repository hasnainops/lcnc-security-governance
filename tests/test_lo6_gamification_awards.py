"""Verify real LO6.3 achievement-award decisions."""

import ast
from contextlib import contextmanager
from pathlib import Path
from uuid import UUID, uuid4

import pytest


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "governance-api/app/training.py"


def run_status(
    *,
    score=100,
    completed=None,
    recommended=None,
    assignments=None,
):
    """Execute the production function with an isolated DB stub."""

    completed = [] if completed is None else completed
    recommended = [] if recommended is None else recommended
    assignments = [] if assignments is None else assignments

    tree = ast.parse(SOURCE.read_text())

    functions = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "get_training_status"
    ]

    assert len(functions) == 1

    module = ast.Module(
        body=functions,
        type_ignores=[],
    )

    namespace = {
        "UUID": UUID,
        "build_guidance": lambda app_id: {
            "application_id": app_id,
            "application_name": "LO6 Fixture",
            "security_score": score,
            "badge": "gold" if score >= 90 else "bronze",
            "recommended_training": [
                {"module_id": item}
                for item in recommended
            ],
        },
        "refresh_overdue_assignments": lambda app_id: None,
    }

    class Connection:
        def execute(self, query, params):
            if "FROM training_completions" in query:
                self.rows = [
                    {"module_id": item}
                    for item in completed
                ]
            elif "FROM training_assignments" in query:
                self.rows = assignments
            else:
                raise AssertionError(
                    "Unexpected SQL statement"
                )

            return self

        def fetchall(self):
            return self.rows

    @contextmanager
    def connection():
        yield Connection()

    namespace["get_connection"] = connection

    exec(
        compile(module, str(SOURCE), "exec"),
        namespace,
    )

    return namespace["get_training_status"](
        uuid4(),
        "developer@example.test",
    )


def required_assignment(status="assigned"):
    return {
        "required": True,
        "status": status,
    }


def test_secure_builder_requires_no_outstanding_training():
    result = run_status(
        score=100,
        completed=["training-1"],
        recommended=["training-1"],
        assignments=[required_assignment()],
    )

    assert result["completion_rate"] == 100
    assert result["required_incomplete_count"] == 1
    assert result["approval_ready"] is False
    assert result["achievement"] != "secure_builder"


@pytest.mark.parametrize(
    "status",
    ["assigned", "overdue", "unassigned"],
)
def test_all_active_required_states_block_secure_builder(status):
    result = run_status(
        score=100,
        completed=["training-1"],
        assignments=[required_assignment(status)],
    )

    assert result["achievement"] != "secure_builder"
    assert result["approval_ready"] is False


def test_perfect_security_without_open_requirements_earns_award():
    result = run_status(
        score=100,
        assignments=[],
    )

    assert result["achievement"] == "secure_builder"
    assert result["approval_ready"] is True


def test_no_training_does_not_create_false_progress():
    result = run_status(
        score=50,
        completed=[],
        recommended=[],
    )

    assert result["completion_rate"] == 100
    assert result["achievement"] == "training_pending"


def test_recorded_training_completion_earns_progress():
    result = run_status(
        score=75,
        completed=["training-1"],
        recommended=["training-1", "training-2"],
    )

    assert result["completion_rate"] == 50
    assert result["achievement"] == "security_progress"


def test_high_score_below_perfect_not_secure_builder():
    result = run_status(
        score=93,
        completed=[],
        recommended=[],
    )

    assert result["achievement"] != "secure_builder"


def test_completed_required_assignment_no_longer_blocks():
    result = run_status(
        score=100,
        completed=["training-1"],
        recommended=["training-1"],
        assignments=[required_assignment("completed")],
    )

    assert result["required_incomplete_count"] == 0
    assert result["approval_ready"] is True
    assert result["achievement"] == "secure_builder"
