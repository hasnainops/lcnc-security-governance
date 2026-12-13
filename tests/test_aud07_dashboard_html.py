
import importlib
import sys
import types

from html import escape
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load_service(service):

    name = "aud07_" + service.replace("-", "_")

    package = types.ModuleType(name)
    package.__path__ = [str(ROOT / service / "app")]

    sys.modules[name] = package

    return importlib.import_module(name + ".main")


@pytest.fixture(scope="module")
def discovery():
    return load_service("enterprise-discovery")


@pytest.fixture(scope="module")
def automation():
    return load_service("governance-automation")


class Result:

    def __init__(self, row):
        self.row = row

    def fetchone(self):
        return self.row


class Connection:

    def __init__(self, row):
        self.row = row

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def cursor(self):
        return self

    def execute(self, query, params=None):

        if "COUNT(*)" in query:
            return Result({
                "pending": 2,
                "escalated": 1,
                "decided": 3,
                "count": 6,
            })

        return Result(self.row)

    def fetchone(self):
        return {"count": 6}


@pytest.mark.parametrize(
    "value",
    [
        "Finance & Operations",
        "<b>Untrusted metadata</b>",
        '"quoted" & \'single quoted\'',
        "Normal application name",
        "",
    ],
)
def test_discovery_dashboard_escapes_metadata(
    discovery, monkeypatch, value
):

    fields = [
        "name",
        "source",
        "authorization_status",
        "handoff_status",
        "ml_status",
    ]

    latest = {
        field: field + ":" + value
        for field in fields
    }

    latest["ml_result"] = {
        "anomalous": "anomalous:" + value,
        "raw_decision_score": "score:" + value,
        "model_version": "model:" + value,
    }

    monkeypatch.setattr(
        discovery,
        "get_latest_discovery",
        lambda: latest,
    )

    monkeypatch.setattr(
        discovery,
        "get_connection",
        lambda: Connection(None),
    )

    body = discovery.dashboard()

    for item in (
        [latest[field] for field in fields]
        + list(latest["ml_result"].values())
    ):

        assert escape(item) in body

        if escape(item) != item:
            assert item not in body

    assert "Persistent discoveries:</strong> 6" in body


@pytest.mark.parametrize(
    "value",
    [
        "Finance & Operations",
        "<b>Untrusted metadata</b>",
        '"quoted" & \'single quoted\'',
        "Normal application name",
        "",
    ],
)
def test_automation_dashboard_escapes_metadata(
    automation, monkeypatch, value
):

    latest = {
        field: field + ":" + value
        for field in (
            "application_name",
            "status",
            "required_role",
            "governance_outcome",
        )
    }

    monkeypatch.setattr(
        automation,
        "get_connection",
        lambda: Connection(latest),
    )

    body = automation.dashboard()

    for item in latest.values():

        assert escape(item) in body

        if escape(item) != item:
            assert item not in body


def test_discovery_empty_dashboard(
    discovery, monkeypatch
):

    monkeypatch.setattr(
        discovery,
        "get_latest_discovery",
        lambda: None,
    )

    monkeypatch.setattr(
        discovery,
        "get_connection",
        lambda: Connection(None),
    )

    assert "Latest Discovery" in discovery.dashboard()


def test_automation_empty_dashboard(
    automation, monkeypatch
):

    monkeypatch.setattr(
        automation,
        "get_connection",
        lambda: Connection(None),
    )

    assert "Latest Approval" in automation.dashboard()
