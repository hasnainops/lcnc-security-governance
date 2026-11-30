from time import perf_counter
from uuid import UUID, uuid4

from fastapi import HTTPException
from psycopg.types.json import Jsonb

from .approval_automation import route_governance_approval
from .assessment import assess_and_persist
from .database import get_connection
from .metrics import (
    GOVERNANCE_OUTCOMES_TOTAL,
    GOVERNANCE_WORKFLOW_DURATION,
    POLICY_DECISIONS_TOTAL,
    RISK_ASSESSMENTS_TOTAL,
    RISK_SCORE,
)
from .policy import evaluate_and_persist
from .training import assign_required_training


SECURITY_GRC_REVIEWER_ROLE = "Security/GRC Reviewer"


def determine_outcome(
    assessment,
    policy,
    application,
):
    if not policy["allowed"]:
        return {
            "outcome": "BLOCK",
            "status": "blocked",
            "required_role": SECURITY_GRC_REVIEWER_ROLE,
            "reasons": policy["reasons"],
        }

    if application.get("ml_classification_review_required") is True:
        return {
            "outcome": "SECURITY_REVIEW", "status": "pending_review",
            "required_role": SECURITY_GRC_REVIEWER_ROLE,
            "reasons": ["Advisory classification requires Security/GRC review; "
                        "the governed classification is unchanged."],
        }

    # Cold-start ML is diagnostic, not fully certified.
    # Preserve hard policy blocks and require human review.
    if application.get("ml_anomaly_status") == "diagnostic":
        return {
            "outcome": "SECURITY_REVIEW",
            "status": "pending_review",
            "required_role": SECURITY_GRC_REVIEWER_ROLE,
            "reasons": [
                "Cold-start ML assessment has partial historical "
                "coverage; Security/GRC review required."
            ],
        }

    if (
        application.get("ml_anomaly_status")
        == "assessed"
        and application.get("ml_anomalous") is True
    ):
        return {
            "outcome": "SECURITY_REVIEW",
            "status": "pending_review",
            "required_role": SECURITY_GRC_REVIEWER_ROLE,
            "reasons": [
                (
                    "AI anomaly assessment requires "
                    "security/GRC review; AI is advisory "
                    "and does not override policy."
                )
            ],
        }

    risk_level = assessment["level"].lower()

    if risk_level == "low":
        return {
            "outcome": "AUTO_APPROVE",
            "status": "completed",
            "required_role": None,
            "reasons": [
                "Low risk assessment and all hard governance policies passed."
            ],
        }

    if risk_level == "medium":
        return {
            "outcome": "BUSINESS_REVIEW",
            "status": "pending_review",
            "required_role": "Business Application Owner",
            "reasons": [
                "Medium risk requires business owner review."
            ],
        }

    return {
        "outcome": "SECURITY_REVIEW",
        "status": "pending_review",
        "required_role": SECURITY_GRC_REVIEWER_ROLE,
        "reasons": [
            f"{risk_level.title()} risk requires security/GRC review."
        ],
    }


def review_reasons(app, source=None):
    reasons = []
    if source is not None and source['payload'].get('collection_complete') is not True:
        reasons.append('Discovery evidence is incomplete.')
    if app.get('ml_classification_status') != 'assessed':
        reasons.append('Current classification assessment is unavailable.')
    if app.get('data_classification') in (None, 'unknown'):
        reasons.append('Authoritative data classification requires review.')
    if app.get('ml_anomaly_status') != 'assessed':
        reasons.append('Current AI configuration/anomaly assessment is unavailable.')
    if app.get('security_scan_status') != 'scanned' or app.get('security_scan_passed') is not True:
        reasons.append('Security scanning is incomplete or has unresolved findings.')
    return reasons


def determine_guarded_outcome(assessment, policy, application, source=None):
    """Apply mandatory policy and evidence safeguards consistently."""

    outcome = determine_outcome(assessment, policy, application)

    if not policy["allowed"]:
        return outcome

    incomplete = review_reasons(application, source)

    if incomplete:
        return {
            "outcome": "SECURITY_REVIEW",
            "status": "pending_review",
            "required_role": SECURITY_GRC_REVIEWER_ROLE,
            "reasons": list(dict.fromkeys(incomplete + (
                outcome["reasons"]
                if outcome["outcome"] == "SECURITY_REVIEW"
                else []
            ))),
        }

    return outcome


def reconcile_training_in_transaction(
    connection, application_id, assign
):
    try:
        with connection.transaction():
            result = assign(
                application_id,
                connection=connection,
            )

            if (
                not isinstance(result, dict)
                or result.get("status") != "evaluated"
            ):
                raise ValueError("Training reconciliation incomplete")

    except Exception:
        connection.execute(
            "UPDATE applications SET governance_status = 'stale', "
            "updated_at = NOW() WHERE id = %s",
            (application_id,),
        )
        return {"status": "assignment_error"}, False

    return result, True


def run_governance_workflow(application_id: UUID):
    started_at = perf_counter()

    try:
        from .automatic_governance import evaluate_governance_if_needed

        result = evaluate_governance_if_needed(
            application_id, manual_response=True
        )

        if result.get("action") == "pending":
            raise HTTPException(
                status_code=409,
                detail="Fresh discovery evidence required",
            )

        if result.get("action") != "skipped":
            return result

        assessment = assess_and_persist(application_id)

        RISK_ASSESSMENTS_TOTAL.labels(
            level=assessment["level"]
        ).inc()

        RISK_SCORE.observe(
            assessment["score"]
        )

        policy = evaluate_and_persist(application_id)

        POLICY_DECISIONS_TOTAL.labels(
            action=policy["action"]
        ).inc()

        with get_connection() as connection:
            application = connection.execute(
                """
                SELECT *
                FROM applications
                WHERE id = %s;
                """,
                (application_id,),
            ).fetchone()

        governance = determine_guarded_outcome(
            assessment,
            policy,
            application or {},
        )

        governance_id = uuid4()

        with get_connection() as connection:
            decision = connection.execute(
                """
                INSERT INTO governance_decisions (
                    id,
                    application_id,
                    risk_assessment_id,
                    policy_decision_id,
                    outcome,
                    status,
                    required_role,
                    reasons
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING *;
                """,
                (
                    governance_id,
                    application_id,
                    assessment["assessment_id"],
                    policy["decision_id"],
                    governance["outcome"],
                    governance["status"],
                    governance["required_role"],
                    Jsonb(governance["reasons"]),
                ),
            ).fetchone()

            connection.execute(
                """
                UPDATE applications
                SET
                    governance_status = %s,
                    governance_outcome = %s,
                    governance_decided_at = NOW(),
                    updated_at = NOW()
                WHERE id = %s;
                """,
                (
                    governance["status"],
                    governance["outcome"],
                    application_id,
                ),
            )

            training_automation, training_ready = (
                reconcile_training_in_transaction(
                    connection,
                    application_id,
                    assign_required_training,
                )
            )

        GOVERNANCE_OUTCOMES_TOTAL.labels(
            outcome=governance["outcome"],
            status=governance["status"],
        ).inc()

        if not training_ready:
            approval_automation = {
                "status": "pending",
                "reason": "training_assignment_failed",
            }
        else:
            approval_automation = route_governance_approval(
                application_id
            )

        return {
            "application_id": application_id,
            "application_name": assessment["application_name"],
            "risk": {
                "score": assessment["score"],
                "level": assessment["level"],
                "model_version": assessment["model_version"],
                "factors": assessment["factors"],
            },
            "policy": {
                "action": policy["action"],
                "allowed": policy["allowed"],
                "reasons": policy["reasons"],
                "policy_version": policy["policy_version"],
            },
            "governance": {
                "decision_id": decision["id"],
                "outcome": decision["outcome"],
                "status": (
                    decision["status"]
                    if training_ready else "stale"
                ),
                "required_role": decision["required_role"],
                "reasons": decision["reasons"],
                "created_at": decision["created_at"],
            },
            "approval_automation": approval_automation,
            "training_automation": training_automation,
        }

    finally:
        GOVERNANCE_WORKFLOW_DURATION.observe(
            perf_counter() - started_at
        )
