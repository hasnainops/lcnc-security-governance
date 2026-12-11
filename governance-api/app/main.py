from typing import Annotated
from uuid import UUID, uuid4

from fastapi import FastAPI, Header, HTTPException, status
from psycopg.errors import UniqueViolation

from app.database import get_connection
from app.models import ApplicationCreate


app = FastAPI(
    title="LCNC Security Governance API",
    description="Governance control plane for low-code/no-code applications",
    version="0.2.0"
)

from .status_routes import router as status_router

app.include_router(status_router)

from .owner_context_routes import router as owner_context_router

app.include_router(owner_context_router)

from .appsmith_publish import router as appsmith_publish_router

app.include_router(appsmith_publish_router)


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "governance-api",
        "version": "0.2.0"
    }


@app.post("/applications", status_code=status.HTTP_201_CREATED)
def create_application(application: ApplicationCreate):
    application_id = uuid4()

    query = """
        INSERT INTO applications (
            id,
            external_id,
            name,
            platform,
            owner_name,
            owner_email,
            business_unit,
            business_purpose,
            registration_status,
            lifecycle_status,
            data_classification,
            internet_exposed,
            external_integration,
            integration_approved,
            credential_type,
            data_fields,
            connector_metadata
        )
        VALUES (
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s,
            %s, %s
        )
        RETURNING *;
    """

    values = (
        application_id,
        application.external_id,
        application.name,
        application.platform,
        application.owner_name,
        application.owner_email,
        application.business_unit,
        application.business_purpose,
        application.registration_status,
        application.lifecycle_status,
        application.data_classification,
        application.internet_exposed,
        application.external_integration,
        application.integration_approved,
        application.credential_type,
        application.data_fields,
        application.connector_metadata,
    )

    try:
        with get_connection() as connection:
            result = connection.execute(query, values).fetchone()

    except UniqueViolation:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Application with this external_id already exists"
        )

    return result


@app.get("/applications")
def list_applications():
    with get_connection() as connection:
        applications = connection.execute(
            """
            SELECT *
            FROM applications
            ORDER BY first_discovered_at DESC;
            """
        ).fetchall()

    return applications


@app.get("/applications/{application_id}")
def get_application(application_id: UUID):
    with get_connection() as connection:
        application = connection.execute(
            """
            SELECT *
            FROM applications
            WHERE id = %s;
            """,
            (application_id,)
        ).fetchone()

    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )

    return application


from .discovery_presence import AppsmithSeenRequest, persist_application_seen


@app.patch("/applications/{application_id}/seen")
def mark_application_seen(
    application_id: UUID,
    payload: AppsmithSeenRequest | None = None,
):
    return persist_application_seen(application_id, payload)


from .assessment import assess_and_persist as assess_risk_and_persist
from .metrics import RISK_ASSESSMENTS_TOTAL, RISK_SCORE


@app.post("/applications/{application_id}/assess")
def assess_application_risk(application_id: UUID):
    result = assess_risk_and_persist(application_id)
    RISK_ASSESSMENTS_TOTAL.labels(level=result["level"]).inc()
    RISK_SCORE.observe(result["score"])
    return result


from .risk_orchestration import assess_risk_if_needed


@app.post("/applications/{application_id}/assess-if-needed")
def assess_application_risk_if_needed(application_id: UUID):
    return assess_risk_if_needed(application_id)


from .models import ApplicationUpdate


@app.patch("/applications/{application_id}")
def update_application(
    application_id: UUID,
    update: ApplicationUpdate
):
    changes = update.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No application fields supplied"
        )

    assignments = ", ".join(
        f"{field} = %s"
        for field in changes
    )

    values = list(changes.values())
    values.append(application_id)

    with get_connection() as connection:
        application = connection.execute(
            f"""
            UPDATE applications
            SET
                {assignments},
                risk_status = 'stale',
                risk_score = NULL,
                risk_level = NULL,
                risk_model_version = NULL,
                risk_assessed_at = NULL,
                ml_anomaly_status = 'stale',
                ml_anomalous = NULL,
                ml_decision_score = NULL,
                ml_model_version = NULL,
                ml_assessed_at = NULL,
                shadow_it_candidate = FALSE,
                ml_classification_status = 'stale',
                ml_suggested_classification = NULL,
                ml_classification_confidence = NULL,
                ml_classification_review_required = NULL,
                ml_classification_model_version = NULL,
                ml_classified_at = NULL,
                security_scan_status = 'stale',
                security_finding_count = NULL,
                security_highest_severity = NULL,
                security_scan_passed = NULL,
                security_scanner_version = NULL,
                security_scanned_at = NULL,
                governance_status = 'stale',
                governance_outcome = NULL,
                governance_decided_at = NULL,
                updated_at = NOW()
            WHERE id = %s
            RETURNING *;
            """,
            values
        ).fetchone()

    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )

    return application


from .policy import evaluate_and_persist as evaluate_policy_and_persist


@app.post("/applications/{application_id}/policy-evaluate")
def evaluate_application_policy(application_id: UUID):
    return evaluate_policy_and_persist(application_id)


from .workflow import run_governance_workflow


@app.post("/applications/{application_id}/governance-evaluate")
def evaluate_application_governance(application_id: UUID):
    return run_governance_workflow(application_id)


from .history import get_application_history


@app.get("/applications/{application_id}/history")
def application_history(application_id: UUID):
    return get_application_history(application_id)


from fastapi.responses import Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest


@app.get("/metrics")
def prometheus_metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )


from .compliance import (
    get_application_compliance_evidence,
    get_controls,
)


@app.get("/compliance/controls")
def compliance_controls():
    return get_controls()


@app.get("/applications/{application_id}/compliance-evidence")
def application_compliance_evidence(application_id: UUID):
    return get_application_compliance_evidence(application_id)


from .ml import analyze_and_persist as analyze_ml_and_persist


@app.post("/applications/{application_id}/ml-analyze")
def analyze_application_ml(application_id: UUID):
    return analyze_ml_and_persist(application_id)


from .classification import classify_and_persist


@app.post("/applications/{application_id}/ml-classify")
def classify_application_ml(application_id: UUID):
    from .automatic_classification import classify_if_needed
    return classify_if_needed(application_id)


from .security_scan import scan_and_persist


@app.post("/applications/{application_id}/security-scan")
def scan_application_security(application_id: UUID):
    return scan_and_persist(application_id)


from .integration import (
    ControlledEgressRequest,
    TransferEvaluationRequest,
    evaluate_and_persist as evaluate_transfer_and_persist,
    execute_controlled_egress,
)


@app.post(
    "/applications/{application_id}/evaluate-transfer"
)
def evaluate_application_transfer(
    application_id: UUID,
    payload: TransferEvaluationRequest,
):
    return evaluate_transfer_and_persist(
        application_id,
        payload,
    )


@app.post(
    "/applications/{application_id}/controlled-egress",
    responses={403: {"description": 'Controlled egress denied'}},
)
def execute_application_controlled_egress(
    application_id: UUID,
    payload: ControlledEgressRequest,
    authorization: Annotated[str | None, Header()] = None,
):
    """Authorize the caller before evaluating or executing egress."""

    # LO4.3: Never trust caller-supplied subject or role claims.
    # Both values are derived from the verified Vault identity.
    try:
        principal = verified_access_principal(
            authorization
        )
    except ReviewerAccessError as exc:
        raise HTTPException(
            status_code=exc.status,
            detail=str(exc),
        ) from None

    export_request = AccessRequest(
        subject_id=principal["subject_id"],
        role=principal["role"],
        action="export",
    )

    # Existing LO4.2 access policy, including OPA authorization.
    access_decision = authorize_and_persist(
        application_id,
        export_request,
        authorization=authorization,
    )

    if (
        not isinstance(access_decision, dict)
        or access_decision.get("allowed") is not True
    ):
        raise HTTPException(
            status_code=403,
            detail="Export access authorization denied.",
        )

    # LO4.3 requires a JIT export grant even when the ordinary
    # access policy permits export based on the caller's role.
    #
    # The existing JIT service verifies the bearer identity
    # and scopes the grant to application, subject and action.
    jit = check_jit_privilege(
        application_id,
        export_request,
        authorization=authorization,
    )

    if (
        not isinstance(jit, dict)
        or jit.get("active") is not True
        or jit.get("granted_action") != "export"
        or not jit.get("grant_id")
    ):
        raise HTTPException(
            status_code=403,
            detail=(
                "An active application-scoped JIT export "
                "grant is required for controlled egress."
            ),
        )

    # Preserve the existing application-governance OPA gate.
    policy = evaluate_policy_and_persist(application_id)

    if policy.get("allowed") is not True:
        raise HTTPException(
            status_code=403,
            detail="OPA governance policy blocked controlled egress",
        )

    # Only authorized callers can reach the existing DLP,
    # destination validation and actual outbound execution.
    return execute_controlled_egress(
        application_id,
        payload,
    )


from .access import (
    AccessRequest,
    authorize_and_persist,
    check_jit_privilege,
)
from .access_identity import (
    ReviewerAccessError,
    verified_access_principal,
)


@app.post(
    "/applications/{application_id}/authorize",
    responses={403: {"description": 'Authorization denied'}},
)
def authorize_application_action(
    application_id: UUID,
    payload: AccessRequest,
    authorization: Annotated[str | None, Header()] = None,
):
    try:
        principal = verified_access_principal(
            authorization
        )
    except ReviewerAccessError as exc:
        raise HTTPException(
            status_code=exc.status,
            detail=str(exc),
        ) from None

    if (
        payload.subject_id != principal["subject_id"]
        or payload.role != principal["role"]
    ):
        raise HTTPException(
            status_code=403,
            detail=(
                "Access identity and role must match "
                "the authenticated Vault principal."
            ),
        )

    return authorize_and_persist(
        application_id,
        payload,
        authorization=authorization,
    )


from .dynamic_compliance import (
    evaluate_dynamic_compliance,
)


@app.get(
    "/applications/{application_id}/compliance/dynamic"
)
def get_dynamic_compliance(
    application_id: UUID,
):
    return evaluate_dynamic_compliance(
        application_id
    )


from .compliance_assessment import (
    assess_and_persist as assess_compliance_and_persist,
)


@app.post(
    "/applications/{application_id}/compliance/dynamic/assess"
)
def assess_application_compliance(
    application_id: UUID,
):
    return assess_compliance_and_persist(
        application_id
    )



from .compliance_assessment import (
    assess_if_needed as assess_compliance_if_needed,
)


@app.post(
    "/applications/{application_id}/compliance/dynamic/assess-if-needed"
)
def assess_application_compliance_if_needed(
    application_id: UUID,
):
    return assess_compliance_if_needed(
        application_id
    )


from .citizen_guidance import (
    TRAINING_CATALOG,
    build_guidance,
)


@app.get(
    "/applications/{application_id}/citizen-guidance"
)
def get_citizen_guidance(
    application_id: UUID,
):
    return build_guidance(
        application_id
    )


from .training import (
    TrainingCompletionRequest,
    assign_required_training,
    complete_training,
    get_training_assignments,
    get_public_training_status,
    verify_training_owner,
    verified_training_read,
    get_training_status,
)


@app.post(
    "/applications/{application_id}/training/complete"
)
def complete_application_training(
    application_id: UUID,
    payload: TrainingCompletionRequest,
    authorization: Annotated[str | None, Header()] = None,
):
    return complete_training(
        application_id,
        payload,
        authorization=authorization,
    )


@app.get(
    "/applications/{application_id}/training/assignments"
)
def get_application_training_assignments(
    application_id: UUID,
    authorization: Annotated[str | None, Header()] = None,
):
    # Hold credential and application locks through retrieval.
    with verified_training_read(
        application_id, authorization
    ) as (connection, owner_email):
        result = get_training_assignments(
            application_id,
            connection=connection,
        )

    # Do not disclose assignments belonging to other subjects,
    # including historical owners of the same application.
    visible = [
        assignment
        for assignment in result["assignments"]
        if assignment.get("subject_id") == owner_email
    ]

    return {
        **result,
        "count": len(visible),
        "assignments": visible,
    }


@app.post(
    "/applications/{application_id}/training/automation/run",
    responses={403: {"description": 'Training automation denied'}},
)
def run_application_training_automation(
    application_id: UUID,
    authorization: Annotated[str | None, Header()] = None,
):
    # Manual assignment automation is a privileged operation.
    # Internal governance workflows call the training service
    # directly and are unaffected by this API authorization.
    try:
        principal = verified_access_principal(
            authorization
        )
    except ReviewerAccessError as exc:
        raise HTTPException(
            status_code=exc.status,
            detail=str(exc),
        ) from None

    if (
        not isinstance(principal, dict)
        or principal.get("role") != "security_admin"
    ):
        raise HTTPException(
            status_code=403,
            detail=(
                "Security administrator role required "
                "for manual training automation."
            ),
        )

    return assign_required_training(
        application_id
    )



@app.get(
    "/applications/{application_id}/training/status"
)
def get_application_training_status(
    application_id: UUID,
    subject_id: str,
):
    # Keep the existing Appsmith request contract.
    # subject_id is deliberately not trusted or queried.
    return get_public_training_status(
        application_id
    )


@app.get(
    "/applications/{application_id}/training/catalog"
)
def get_application_training_catalog(
    application_id: UUID,
    authorization: Annotated[str | None, Header()] = None,
):
    # Authenticate before returning developer training content.
    verify_training_owner(
        application_id,
        authorization,
    )

    return {
        "application_id": application_id,
        "modules": [
            {
                "module_id": module["module_id"],
                "title": module["title"],
                "guidance": module["guidance"],
            }
            for module in TRAINING_CATALOG.values()
        ],
    }


@app.get(
    "/applications/{application_id}/training/status/detail"
)
def get_application_training_status_detail(
    application_id: UUID,
    authorization: Annotated[str | None, Header()] = None,
):
    with verified_training_read(
        application_id, authorization
    ) as (connection, owner_email):
        return get_training_status(
            application_id,
            owner_email,
            connection=connection,
        )


from .enterprise_handoff import (
    EnterpriseDiscoveryHandoff,
    persist_enterprise_discovery_handoff,
)


@app.post("/enterprise-discovery/handoff")
def enterprise_discovery_handoff(
    payload: EnterpriseDiscoveryHandoff,
):
    return persist_enterprise_discovery_handoff(
        payload.model_dump()
    )


from .workflow_evidence import (
    WorkflowSecurityMetadata,
    persist_workflow_security_metadata,
)


@app.post(
    "/applications/{application_id}/observed-workflow-security"
)
def ingest_observed_workflow_security(
    application_id: UUID,
    payload: WorkflowSecurityMetadata,
):
    return persist_workflow_security_metadata(
        application_id,
        payload,
    )


from .discovery_observation import AppsmithObservation
from .observation_store import persist_discovery_observation


from .feature_assembly import assemble_features


@app.post("/applications/{application_id}/discovery-observations")
def ingest_discovery_observation(
    application_id: UUID,
    payload: AppsmithObservation,
):
    stored = persist_discovery_observation(
        application_id,
        payload,
    )

    from datetime import timedelta
    from .database import get_connection
    from .feature_assembly import verified_changes_from_history

    cutoff = payload.observed_at - timedelta(hours=24)

    with get_connection() as connection:
        baseline = connection.execute(
            """
            SELECT payload
            FROM discovery_observations
            WHERE application_id = %s
              AND source = %s
              AND observed_at < %s
            ORDER BY observed_at DESC
            LIMIT 1;
            """,
            (application_id, payload.source, cutoff),
        ).fetchone()

        recent = connection.execute(
            """
            SELECT payload
            FROM discovery_observations
            WHERE application_id = %s
              AND source = %s
              AND observed_at >= %s
              AND observed_at <= %s
            ORDER BY observed_at ASC;
            """,
            (
                application_id,
                payload.source,
                cutoff,
                payload.observed_at,
            ),
        ).fetchall()

    rows = ([baseline] if baseline else []) + list(recent)

    observations = [
        AppsmithObservation.model_validate(row["payload"])
        for row in rows
    ]

    verified_changes = verified_changes_from_history(
        observations,
        payload.observed_at,
    )

    from .destination_policy import assemble_governed_features

    feature_result = assemble_governed_features(
        payload, stored["id"],
        verified_changes_24h=verified_changes,
    )

    from .feature_persistence import persist_current_features

    persistence = persist_current_features(
        application_id, stored["id"], feature_result["features"],
        evidence=feature_result["evidence"],
    )
    feature_result["feature_columns_updated"] = persistence["changed"]
    feature_result["feature_persistence"] = persistence
    if persistence["action"] in {"superseded", "stale_observation"}:
        feature_result["ready_for_ml"] = False
        feature_result["ml_execution"] = {"action": persistence["action"]}
        return {**stored, "feature_assembly": feature_result}

    feature_result["ml_execution"] = {
        "action": "pending_evidence"
    }

    if feature_result["ready_for_ml"]:
        from .ml import analyze_ml_if_needed

        feature_result["ml_execution"] = (
            analyze_ml_if_needed(application_id)
        )

    if not feature_result["ready_for_ml"]:
        from .snapshot_assessment import assess_snapshot_if_needed
        feature_result["initial_assessment"] = assess_snapshot_if_needed(application_id)

    return {
        **stored,
        "feature_assembly": feature_result,
    }


from .automatic_governance import evaluate_governance_if_needed

@app.post("/applications/{application_id}/governance-evaluate-if-needed")
def automatic_application_governance(application_id: UUID):
    return evaluate_governance_if_needed(application_id)
