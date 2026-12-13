
import ast
import json
import logging

from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "filename,function,event,interval,operation,label",
    [
        (
            "governance-automation/app/main.py",
            "escalation_worker",
            "_stop_event",
            "ESCALATION_INTERVAL_SECONDS",
            "escalate_overdue",
            "approval_escalation",
        ),
        (
            "governance-automation/app/jit.py",
            "jit_expiry_worker",
            "_jit_stop_event",
            "JIT_EXPIRY_INTERVAL_SECONDS",
            "expire_grants",
            "jit_expiry",
        ),
    ],
)
def test_worker_failure_visibility_and_recovery(
    caplog, filename, function, event,
    interval, operation, label
):

    tree = ast.parse((ROOT / filename).read_text())

    node = next(
        n for n in tree.body
        if isinstance(n, ast.FunctionDef)
        and n.name == function
    )

    waits = iter([False, False, False, True])
    attempts = []

    def run():
        attempts.append(True)
        if len(attempts) == 1:
            raise RuntimeError("SYNTHETIC_SENSITIVE_VALUE")

    namespace = {
        "logging": logging,
        event: SimpleNamespace(wait=lambda _: next(waits)),
        interval: 1,
        operation: run,
    }

    exec(
        compile(
            ast.Module(body=[node], type_ignores=[]),
            "<actual worker>",
            "exec",
        ),
        namespace,
    )

    with caplog.at_level(logging.INFO, logger="uvicorn.error"):
        namespace[function]()

    assert len(attempts) == 3

    messages = [record.getMessage() for record in caplog.records]

    assert sum(
        "worker failed:" in message for message in messages
    ) == 1

    assert sum(
        "worker recovered:" in message for message in messages
    ) == 1

    assert any("RuntimeError" in message for message in messages)
    assert any(label in message for message in messages)

    assert "SYNTHETIC_SENSITIVE_VALUE" not in caplog.text

    assert all(
        record.exc_info is None for record in caplog.records
    )


def test_dashboard_monitors_all_configured_targets():

    dashboard = json.loads(
        (
            ROOT / "monitoring/grafana/dashboards/"
            "lcnc-governance.json"
        ).read_text()
    )

    panels = {
        panel["id"]: panel
        for panel in dashboard["panels"]
    }

    query = panels[8]["targets"][0]["expr"]

    for target in (
        "governance-api-a:8000",
        "governance-api-b:8000",
        "opa:8181",
        "integration-gateway:8005",
        "localhost:9090",
    ):
        assert target in query

    assert "integration-gateway:8005" in (
        ROOT / "monitoring/prometheus.yml"
    ).read_text()


def test_duration_query_excludes_empty_observation_population():

    dashboard = json.loads(
        (
            ROOT / "monitoring/grafana/dashboards/"
            "lcnc-governance.json"
        ).read_text()
    )

    panel = next(
        p for p in dashboard["panels"] if p["id"] == 7
    )

    assert panel["targets"][0]["expr"] == (
        "sum(lcnc_governance_workflow_duration_seconds_sum) / "
        "(sum(lcnc_governance_workflow_duration_seconds_count) > 0)"
    )

    assert panel["fieldConfig"]["defaults"]["noValue"] == (
        "No observations"
    )
