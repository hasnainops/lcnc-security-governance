"""Focused log parser checks; database matching is enforced by the SQL update."""
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


def verifier():
    path = Path(__file__).resolve().parents[1] / "scripts/verify_appsmith_publish_success.py"
    spec = importlib.util.spec_from_file_location("publish_success_verifier", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_only_completed_native_publish_is_candidate():
    check = verifier().success_event
    now = datetime.now(timezone.utc)
    event = {
        "logger": "http.log.access.log0", "ts": now.timestamp(), "status": 200,
        "request": {"method": "POST", "uri": "/api/v1/applications/publish/" + "a" * 24},
        "lcnc_publish_decision": str(uuid4()),
        "lcnc_approved_release_sha256": "b" * 64,
        "lcnc_upstream_host": "appsmith:80",
    }
    assert check(json.dumps(event), now)
    assert check(json.dumps({**event, "lcnc_upstream_host": "appsmith"}), now)
    for mutation in (
        {"status": 204}, {"status": 403},
        {"lcnc_upstream_host": "governance-api:8000"},
        {"lcnc_publish_decision": "missing"},
        {"request": {"method": "GET", "uri": event["request"]["uri"]}},
        {"request": {"method": "POST", "uri": event["request"]["uri"] + "?x=y"}},
    ):
        assert check(json.dumps({**event, **mutation}), now) is None
