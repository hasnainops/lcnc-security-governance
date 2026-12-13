"""Snapshot inference must persist only verified, fresh model evidence."""

from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app import snapshot_assessment as snapshot


class SnapshotConnection:
    def __init__(self, application, source):
        self.application = application
        self.source = source
        self.statements = []
        self.current = ""

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, statement, parameters):
        self.current = statement
        self.statements.append((statement, parameters))
        return self

    def fetchone(self):
        if "FROM applications" in self.current:
            return self.application
        if "FROM discovery_observations" in self.current:
            return self.source
        if "FROM ml_assessments" in self.current:
            return None
        raise AssertionError(f"Unexpected query: {self.current}")


@pytest.fixture
def observed_snapshot(monkeypatch):
    application_id = uuid4()
    source = {"id": uuid4(), "observed_at": datetime.now(timezone.utc), "payload": {}}
    application = {
        "changes_last_24h": None,
        "ml_anomaly_status": "stale",
        "ml_model_version": None,
        "discovery_feature_evidence": None,
    }
    connection = SnapshotConnection(application, source)
    monkeypatch.setattr(snapshot, "get_connection", lambda: connection)
    monkeypatch.setattr(snapshot.AppsmithObservation, "model_validate", lambda _: object())
    monkeypatch.setattr(snapshot, "assemble_governed_features", lambda *a, **kw: {
        "features": dict.fromkeys(snapshot.NAMES, 0),
        "evidence": {"semantic_sha256": "e" * 64, "pending_reasons": []},
    })
    monkeypatch.setattr(snapshot, "persist_current_features", lambda *a, **kw: {
        "action": "persisted", "changed": True,
    })
    return application_id, connection


def test_verified_snapshot_is_recorded(observed_snapshot, monkeypatch):
    application_id, connection = observed_snapshot
    identity = {"model_version": "snapshot-v1", "model_sha256": "a" * 64}
    calls = []

    def inference(_method, path, **kwargs):
        calls.append(path)
        if path == "/snapshot-model":
            return identity
        assert path == "/analyze-snapshot"
        assert kwargs["json"] == dict.fromkeys(snapshot.NAMES, 0)
        return {**identity, "analysis_type": "configuration-snapshot", "authority": "advisory",
                "features_evaluated": list(snapshot.NAMES), "anomalous": False,
                "raw_decision_score": 0.2}

    monkeypatch.setattr(snapshot, "_request", inference)
    result = snapshot.assess_snapshot_if_needed(application_id)
    assert result["action"] == "assessed"
    assert result["temporal_history_evaluated"] is False
    assert calls == ["/snapshot-model", "/analyze-snapshot"]
    assert any("INSERT INTO ml_assessments" in sql for sql, _ in connection.statements)
    assert any("UPDATE applications" in sql for sql, _ in connection.statements)


@pytest.mark.parametrize("invalid", [
    {"anomalous": "false"},
    {"model_sha256": "b" * 64},
    {"raw_decision_score": float("nan")},
])
def test_invalid_inference_does_not_update_application(observed_snapshot, monkeypatch, invalid):
    application_id, connection = observed_snapshot
    identity = {"model_version": "snapshot-v1", "model_sha256": "a" * 64}

    def inference(_method, path, **_kwargs):
        if path == "/snapshot-model":
            return identity
        return {**identity, "analysis_type": "configuration-snapshot", "authority": "advisory",
                "features_evaluated": list(snapshot.NAMES), "anomalous": False,
                "raw_decision_score": 0.2, **invalid}

    monkeypatch.setattr(snapshot, "_request", inference)
    assert snapshot.assess_snapshot_if_needed(application_id) == {
        "action": "pending", "reason": "snapshot_inference_unavailable",
    }
    assert not any("INSERT INTO ml_assessments" in sql or "UPDATE applications" in sql
                   for sql, _ in connection.statements)
