
import sys
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4
from contextlib import contextmanager

import httpx
import pytest
from fastapi import HTTPException

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "governance-api"),
)

from app import integration


@pytest.mark.parametrize(
    "scenario",
    [
        "valid_allow",
        "valid_block",
        "contradictory_decision",
        "non_boolean_permission",
        "wrong_application",
        "wrong_destination_trust",
        "missing_dlp",
        "missing_engine_version",
        "invalid_count",
        "inconsistent_detection",
        "inconsistent_types",
        "understated_sensitivity",
        "restricted_allow",
        "unknown_classification_allow",
        "unapproved_destination_allow",
        "http_allow",
        "missing_reasons",
        "invalid_json",
        "non_json_gateway_error",
    ],
)
def test_gateway_contract(monkeypatch, scenario):

    app_id = uuid4()

    application = {
        "name": "Synthetic audit fixture",
        "data_classification": "internal",
    }

    trust = "approved_external"
    protocol = "https"

    result = {
        "gateway_version": "gateway-v1",
        "application_id": str(app_id),
        "application_name": application["name"],
        "destination_trust": trust,
        "allowed": True,
        "decision": "allow",
        "effective_sensitivity": "internal",
        "reasons": ["policy_requirements_satisfied"],
        "dlp": {
            "engine_version": "dlp-v1",
            "sensitive_data_detected": False,
            "finding_count": 0,
            "highest_sensitivity": None,
            "detected_types": [],
        },
    }

    dlp = result["dlp"]

    if scenario == "valid_block":
        result.update(
            allowed=False,
            decision="block",
            reasons=["restricted_data_external_transfer"],
            effective_sensitivity="restricted",
        )
        dlp.update(
            sensitive_data_detected=True,
            finding_count=1,
            highest_sensitivity="restricted",
            detected_types=["synthetic_restricted_type"],
        )

    elif scenario == "contradictory_decision":
        result["decision"] = "block"

    elif scenario == "non_boolean_permission":
        result["allowed"] = "true"

    elif scenario == "wrong_application":
        result["application_id"] = str(uuid4())

    elif scenario == "wrong_destination_trust":
        result["destination_trust"] = "internal"

    elif scenario == "missing_dlp":
        del result["dlp"]

    elif scenario == "missing_engine_version":
        del dlp["engine_version"]

    elif scenario == "invalid_count":
        dlp["finding_count"] = True

    elif scenario == "inconsistent_detection":
        dlp["sensitive_data_detected"] = True

    elif scenario == "inconsistent_types":
        dlp["detected_types"] = ["synthetic_type"]

    elif scenario in (
        "understated_sensitivity",
        "restricted_allow",
    ):
        dlp.update(
            sensitive_data_detected=True,
            finding_count=1,
            highest_sensitivity="restricted",
            detected_types=["synthetic_restricted_type"],
        )

        if scenario == "restricted_allow":
            result["effective_sensitivity"] = "restricted"

    elif scenario == "unknown_classification_allow":
        application["data_classification"] = "unknown"
        result["effective_sensitivity"] = "public"

    elif scenario == "unapproved_destination_allow":
        trust = "unapproved_external"
        result["destination_trust"] = trust

    elif scenario == "http_allow":
        protocol = "http"

    elif scenario == "missing_reasons":
        del result["reasons"]

    writes = []

    class Connection:

        def execute(self, query, params):

            if "FROM applications" in query:
                return SimpleNamespace(
                    fetchone=lambda: application
                )

            assert "INSERT INTO integration_transfer_events" in query

            writes.append(params)

            return SimpleNamespace(
                fetchone=lambda: {"evaluated_at": None}
            )

    @contextmanager
    def connection():
        yield Connection()

    monkeypatch.setattr(
        integration,
        "get_connection",
        connection,
    )

    monkeypatch.setattr(
        integration,
        "_classify_destination",
        lambda *_args: (
            SimpleNamespace(
                scheme=protocol,
                hostname="example.invalid",
            ),
            trust,
            (),
        ),
    )

    request = httpx.Request(
        "POST",
        "http://gateway.invalid/evaluate-transfer",
    )

    def fake_gateway(*args, **kwargs):

        if scenario == "invalid_json":
            return httpx.Response(
                200,
                content=b"invalid JSON",
                request=request,
            )

        if scenario == "non_json_gateway_error":
            return httpx.Response(
                502,
                content=b"upstream error",
                request=request,
            )

        return httpx.Response(
            200,
            json=result,
            request=request,
        )

    monkeypatch.setattr(
        integration.httpx,
        "post",
        fake_gateway,
    )

    def forbidden_send(**kwargs):
        pytest.fail("Invalid evaluation reached outbound execution")

    monkeypatch.setattr(
        integration,
        "_send_pinned_request",
        forbidden_send,
    )

    payload = integration.ControlledEgressRequest(
        destination_url=(
            protocol + "://example.invalid/receive"
        ),
        content="synthetic audit test",
    )

    if scenario in ("valid_allow", "valid_block"):

        evaluation = integration.evaluate_and_persist(
            app_id, payload
        )

        assert len(writes) == 1
        assert evaluation["allowed"] == (
            scenario == "valid_allow"
        )

    else:

        with pytest.raises(HTTPException) as exc:

            integration.execute_controlled_egress(
                app_id, payload
            )

        assert exc.value.status_code == 502

        expected_reason = (
            "gateway_error"
            if scenario == "non_json_gateway_error"
            else "gateway_invalid_response"
        )

        assert exc.value.detail["reason"] == expected_reason
        assert writes == []
