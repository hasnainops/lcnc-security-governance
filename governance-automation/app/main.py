from typing import Annotated
import logging
from html import escape
import os

from datetime import datetime, timedelta, timezone
from threading import Event, Thread
from typing import Literal
from uuid import UUID, uuid4

import psycopg
from fastapi import FastAPI, Header, HTTPException, Query
from fastapi.encoders import jsonable_encoder
from fastapi.responses import HTMLResponse
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from pydantic import BaseModel, Field

from .reviewer_identity import (
    ReviewerAccessError,
    verified_reviewer,
    reviewer_policy_for_role,
)
from .database import get_connection


from .jit import (
    jit_router,
    start_jit_expiry_worker,
    stop_jit_expiry_worker,
)

app = FastAPI(
    title="LCNC Governance Automation",
    version="0.1.0",
)


app.include_router(jit_router)

SECURITY_REVIEWER_ROLE = "Security/GRC Reviewer"
APPROVAL_NOT_FOUND = "Approval request not found."
LOCK_APPLICATION_FOR_REVIEW_SQL = "SELECT public.lock_application_for_review(%s::uuid)"


ESCALATION_INTERVAL_SECONDS = int(
    os.getenv(
        "ESCALATION_INTERVAL_SECONDS",
        "30",
    )
)


class HumanDecision(BaseModel):
    decision: Literal[
        "approve",
        "reject",
        "request_changes",
    ]

    actor: str = Field(
        min_length=1,
        max_length=255,
    )

    reason: str = Field(
        min_length=1,
        max_length=2000,
    )


def route_settings(
    outcome: str,
    required_role: str | None,
):
    if outcome == "AUTO_APPROVE":
        return {
            "route_type": "human_confirmation",
            "required_role": (
                "Business Application Owner"
            ),
            "due_hours": 24,
        }

    if outcome == "BUSINESS_REVIEW":
        return {
            "route_type": "business_review",
            "required_role": (
                required_role
                or "Business Application Owner"
            ),
            "due_hours": 24,
        }

    if outcome == "SECURITY_REVIEW":
        return {
            "route_type": "security_review",
            "required_role": (
                required_role
                or SECURITY_REVIEWER_ROLE
            ),
            "due_hours": 8,
        }

    if outcome == "BLOCK":
        return {
            "route_type": (
                "security_remediation_review"
            ),
            "required_role": (
                SECURITY_REVIEWER_ROLE
            ),
            "due_hours": 4,
        }

    raise HTTPException(
        status_code=400,
        detail=(
            f"Unsupported governance outcome: "
            f"{outcome}"
        ),
    )


def insert_event(
    connection,
    approval_request_id,
    event_type,
    actor=None,
    details=None,
):
    connection.execute(
        """
        INSERT INTO approval_events (
            id,
            approval_request_id,
            event_type,
            actor,
            details
        )
        VALUES (%s, %s, %s, %s, %s);
        """,
        (
            uuid4(),
            approval_request_id,
            event_type,
            actor,
            Jsonb(details or {}),
        ),
    )


def get_training_gate(
    connection,
    application_id,
):
    blocking = connection.execute(
        """
        SELECT
            id,
            module_id,
            subject_id,
            trigger_control,
            trigger_status,
            status,
            due_at
        FROM training_assignments
        WHERE application_id = %s
          AND required = TRUE
          AND (
              status NOT IN ('completed', 'not_required')
              OR (
                  status = 'completed'
                  AND (
                      subject_id IS NULL
                      OR subject_id IS DISTINCT FROM (
                          SELECT owner_email
                          FROM applications
                          WHERE applications.id =
                              training_assignments.application_id
                      )
                  )
              )
          )
        ORDER BY due_at ASC;
        """,
        (application_id,),
    ).fetchall()

    return {
        "approval_ready": len(blocking) == 0,
        "required_incomplete_count": len(blocking),
        "blocking_assignments": blocking,
    }


def escalate_overdue():
    now = datetime.now(timezone.utc)

    with get_connection() as connection:
        overdue = connection.execute(
            """
            SELECT *
            FROM approval_requests
            WHERE status = 'pending'
              AND due_at <= %s
              AND escalation_level = 0
            ORDER BY application_id, id;
            """,
            (now,),
        ).fetchall()

        escalated_count = 0

        for candidate in overdue:
            connection.execute(
                LOCK_APPLICATION_FOR_REVIEW_SQL,
                (candidate["application_id"],),
            )

            request = connection.execute(
                """
                SELECT * FROM approval_requests
                WHERE id = %s
                  AND status = 'pending'
                  AND due_at <= %s
                  AND escalation_level = 0
                """,
                (candidate["id"], now),
            ).fetchone()

            if not request:
                continue
            if request["route_type"] in (
                "security_review",
                "security_remediation_review",
            ):
                escalated_role = (
                    "Senior Security/GRC Reviewer"
                )
            else:
                escalated_role = (
                    "Business Unit Approver"
                )

            connection.execute(
                """
                UPDATE approval_requests
                SET
                    status = 'escalated',
                    required_role = %s,
                    escalation_level = 1,
                    escalated_at = %s,
                    updated_at = %s
                WHERE id = %s;
                """,
                (
                    escalated_role,
                    now,
                    now,
                    request["id"],
                ),
            )

            escalated_count += 1

            insert_event(
                connection,
                request["id"],
                "approval_escalated",
                actor="governance-automation",
                details={
                    "previous_role": (
                        request["required_role"]
                    ),
                    "escalated_role": (
                        escalated_role
                    ),
                    "reason": (
                        "Approval SLA expired."
                    ),
                },
            )

        connection.commit()

    return escalated_count


_stop_event = Event()


def escalation_worker():
    logger = logging.getLogger("uvicorn.error")
    failed = False

    while not _stop_event.wait(
        ESCALATION_INTERVAL_SECONDS
    ):
        try:
            escalate_overdue()

        except Exception as error:
            # Exception messages and tracebacks can contain credentials.
            logger.error("Background worker failed: worker=approval_escalation error=%s", type(error).__name__)
            failed = True

        else:
            if failed:
                logger.info(
                    "Background worker recovered: worker=approval_escalation"
                )
                failed = False


@app.on_event("startup")
def start_escalation_worker():
    thread = Thread(
        target=escalation_worker,
        daemon=True,
    )
    thread.start()

    start_jit_expiry_worker()


@app.on_event("shutdown")
def stop_escalation_worker():
    _stop_event.set()
    stop_jit_expiry_worker()


@app.get("/", response_class=HTMLResponse)
def dashboard():
    with get_connection() as connection:
        counts = connection.execute(
            """
            SELECT
                COUNT(*) FILTER (
                    WHERE status = 'pending'
                ) AS pending,
                COUNT(*) FILTER (
                    WHERE status = 'escalated'
                ) AS escalated,
                COUNT(*) FILTER (
                    WHERE status IN (
                        'approved',
                        'rejected',
                        'changes_requested'
                    )
                ) AS decided
            FROM approval_requests;
            """
        ).fetchone()

        latest = connection.execute(
            """
            SELECT
                ar.*,
                a.name AS application_name
            FROM approval_requests ar
            JOIN applications a
              ON a.id = ar.application_id
            ORDER BY ar.created_at DESC
            LIMIT 1;
            """
        ).fetchone()

    app_name = (
        latest["application_name"]
        if latest
        else "None"
    )

    status = (
        latest["status"]
        if latest
        else "None"
    )

    role = (
        latest["required_role"]
        if latest
        else "None"
    )

    outcome = (
        latest["governance_outcome"]
        if latest
        else "None"
    )

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>LCNC Governance Automation</title>
        <meta http-equiv="refresh" content="10">

        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 40px;
                max-width: 900px;
            }}

            .card {{
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 18px;
                margin-bottom: 16px;
            }}

            a {{
                margin-right: 18px;
            }}
        </style>
    </head>

    <body>
        <h1>LCNC Governance Automation</h1>

        <div class="card">
            <strong>Status:</strong> Healthy<br>
            <strong>Pending approvals:</strong>
            {escape(str(counts["pending"]))}<br>
            <strong>Escalated:</strong>
            {escape(str(counts["escalated"]))}<br>
            <strong>Decided:</strong>
            {escape(str(counts["decided"]))}
        </div>

        <div class="card">
            <h3>Latest Approval</h3>
            <strong>Application:</strong>
            {escape(str(app_name))}<br>
            <strong>Governance outcome:</strong>
            {escape(str(outcome))}<br>
            <strong>Status:</strong>
            {escape(str(status))}<br>
            <strong>Required role:</strong>
            {escape(str(role))}
        </div>

        <div class="card">
            <a href="/approvals">Approvals</a>
            <a href="/escalations">Escalations</a>
            <a href="/docs">API Documentation</a>
            <a href="/health">Health</a>
        </div>
    </body>
    </html>
    """


@app.get("/health")
def health():
    with get_connection() as connection:
        connection.execute("SELECT 1").fetchone()

    return {
        "status": "healthy",
        "service": "governance-automation",
        "version": "governance-automation-v1",
        "human_in_the_loop": True,
        "automatic_escalation": True,
    }


@app.get("/approvals")
def approvals(
    limit: int = Query(
        default=50,
        ge=1,
        le=500,
    ),
):
    with get_connection() as connection:
        records = connection.execute(
            """
            SELECT
                ar.*,
                a.name AS application_name
            FROM approval_requests ar
            JOIN applications a
              ON a.id = ar.application_id
            ORDER BY ar.created_at DESC
            LIMIT %s;
            """,
            (limit,),
        ).fetchall()

    return {
        "count": len(records),
        "approvals": records,
    }


@app.get("/executive-summary")
def executive_summary():
    """Current portfolio analytics, separate from event counters."""

    with get_connection() as connection:
        return connection.execute(
            """
            WITH risk_status_counts AS (
                SELECT COALESCE(risk_status, 'unknown') AS key,
                       COUNT(*) AS value
                FROM applications
                GROUP BY 1
            ),
            risk_level_counts AS (
                SELECT COALESCE(risk_level, 'unknown') AS key,
                       COUNT(*) AS value
                FROM applications
                WHERE risk_status = 'assessed'
                GROUP BY 1
            ),
            governance_status_counts AS (
                SELECT COALESCE(governance_status, 'unknown') AS key,
                       COUNT(*) AS value
                FROM applications
                GROUP BY 1
            ),
            governance_outcome_counts AS (
                SELECT CASE
                    WHEN governance_status IN ('stale', 'not_evaluated')
                    THEN 'not_current'
                    ELSE COALESCE(governance_outcome, 'not_evaluated')
                END AS key,
                COUNT(*) AS value
                FROM applications
                GROUP BY 1
            ),
            approval_status_counts AS (
                SELECT COALESCE(status, 'unknown') AS key,
                       COUNT(*) AS value
                FROM approval_requests
                GROUP BY 1
            )
            SELECT
                statement_timestamp() AS snapshot_at,

                (SELECT COUNT(*) FROM applications)
                    AS inventory_total,

                (SELECT COUNT(*) FROM approval_requests)
                    AS approval_total,

                COALESCE(
                    (SELECT jsonb_object_agg(key, value)
                     FROM risk_status_counts),
                    '{}'::jsonb
                ) AS risk_status,

                COALESCE(
                    (SELECT jsonb_object_agg(key, value)
                     FROM risk_level_counts),
                    '{}'::jsonb
                ) AS risk_levels,

                COALESCE(
                    (SELECT jsonb_object_agg(key, value)
                     FROM governance_status_counts),
                    '{}'::jsonb
                ) AS governance_status,

                COALESCE(
                    (SELECT jsonb_object_agg(key, value)
                     FROM governance_outcome_counts),
                    '{}'::jsonb
                ) AS governance_outcomes,

                COALESCE(
                    (SELECT jsonb_object_agg(key, value)
                     FROM approval_status_counts),
                    '{}'::jsonb
                ) AS approval_status,

                (SELECT COUNT(*) FROM approval_requests
                 WHERE status = 'pending'
                   AND due_at <= statement_timestamp())
                    AS pending_overdue;
            """
        ).fetchone()


@app.get("/escalations")
def escalations():
    with get_connection() as connection:
        records = connection.execute(
            """
            SELECT
                ar.*,
                a.name AS application_name
            FROM approval_requests ar
            JOIN applications a
              ON a.id = ar.application_id
            WHERE ar.escalation_level > 0
               OR ar.status = 'escalated'
            ORDER BY ar.updated_at DESC;
            """
        ).fetchall()

    return {
        "count": len(records),
        "escalations": records,
    }


@app.post(
    "/applications/{application_id}/route",
    status_code=201,
    responses={409: {"description": 'Application state conflict'}},
)
def route_application(
    application_id: UUID,
):
    now = datetime.now(timezone.utc)

    with get_connection() as connection:
        # The approval DB role may read, but cannot update, applications. Use
        # the narrowly granted function to acquire the same application lock
        # used by API writers; do not grant this service application writes.
        connection.execute(
            LOCK_APPLICATION_FOR_REVIEW_SQL, (application_id,),
        )
        current = connection.execute(
            "SELECT governance_status FROM applications WHERE id=%s",
            (application_id,),
        ).fetchone()
        if not current or current["governance_status"] in ("stale", "not_evaluated"):
            raise HTTPException(409, "Current governance evaluation required before routing.")
        decision = connection.execute(
            """
            SELECT
                gd.*,
                ra.level AS risk_level,
                a.name AS application_name
            FROM governance_decisions gd
            JOIN applications a
              ON a.id = gd.application_id
            LEFT JOIN risk_assessments ra
              ON ra.id = gd.risk_assessment_id
            WHERE gd.application_id = %s
            ORDER BY gd.created_at DESC
            LIMIT 1;
            """,
            (application_id,),
        ).fetchone()

        if not decision:
            raise HTTPException(
                status_code=404,
                detail=(
                    "No governance decision exists "
                    "for this application."
                ),
            )

        existing = connection.execute(
            """
            SELECT *
            FROM approval_requests
            WHERE governance_decision_id = %s;
            """,
            (decision["id"],),
        ).fetchone()

        if existing:
            return existing

        superseded = connection.execute(
            """
            WITH active_requests AS (
                SELECT
                    id,
                    status
                FROM approval_requests
                WHERE application_id = %s
                  AND governance_decision_id <> %s
                  AND status IN (
                      'pending',
                      'escalated'
                  )
                FOR UPDATE
            )
            UPDATE approval_requests ar
            SET
                status = 'superseded',
                updated_at = %s
            FROM active_requests
            WHERE ar.id = active_requests.id
            RETURNING
                ar.id,
                ar.governance_decision_id,
                active_requests.status
                    AS previous_status;
            """,
            (
                application_id,
                decision["id"],
                now,
            ),
        ).fetchall()

        for request in superseded:
            insert_event(
                connection,
                request["id"],
                "approval_superseded",
                actor="governance-automation",
                details={
                    "previous_status": (
                        request["previous_status"]
                    ),
                    (
                        "superseded_by_"
                        "governance_decision_id"
                    ): str(decision["id"]),
                },
            )

        routing = route_settings(
            decision["outcome"],
            decision["required_role"],
        )

        approval_id = uuid4()

        due_at = now + timedelta(
            hours=routing["due_hours"]
        )

        approval = connection.execute(
            """
            INSERT INTO approval_requests (
                id,
                application_id,
                governance_decision_id,
                route_type,
                status,
                required_role,
                risk_level,
                governance_outcome,
                due_at
            )
            VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s
            )
            RETURNING *;
            """,
            (
                approval_id,
                application_id,
                decision["id"],
                routing["route_type"],
                "pending",
                routing["required_role"],
                decision["risk_level"],
                decision["outcome"],
                due_at,
            ),
        ).fetchone()

        insert_event(
            connection,
            approval_id,
            "approval_routed",
            actor="governance-automation",
            details={
                "application_name": (
                    decision["application_name"]
                ),
                "governance_outcome": (
                    decision["outcome"]
                ),
                "risk_level": (
                    decision["risk_level"]
                ),
                "required_role": (
                    routing["required_role"]
                ),
                "due_at": due_at.isoformat(),
            },
        )

        connection.commit()

    return approval


@app.post(
    "/approvals/{approval_id}/decision",
    responses={404: {"description": 'Approval request not found'}, 409: {"description": 'Approval state conflict'}},
)
def record_decision(
    approval_id: UUID,
    payload: HumanDecision,
    authorization: Annotated[str | None, Header()] = None,
):
    now = datetime.now(timezone.utc)

    with get_connection() as connection:
        # Use the same application-first lock order as automatic evaluation/routing.
        target = connection.execute(
            "SELECT application_id FROM approval_requests WHERE id=%s", (approval_id,),
        ).fetchone()
        if not target:
            raise HTTPException(404, APPROVAL_NOT_FOUND)
        connection.execute(
            LOCK_APPLICATION_FOR_REVIEW_SQL, (target["application_id"],),
        )
        current = connection.execute(
            "SELECT * FROM applications WHERE id=%s", (target["application_id"],),
        ).fetchone()
        approval = connection.execute(
            """
            SELECT *
            FROM approval_requests
            WHERE id = %s;
            """,
            (approval_id,),
        ).fetchone()

        if not approval:
            raise HTTPException(
                status_code=404,
                detail=APPROVAL_NOT_FOUND,
            )

        actor = payload.actor
        verified_policy = None
        if (
            approval["route_type"] in (
                "security_review", "security_remediation_review"
            )
            or approval["required_role"] in (
                SECURITY_REVIEWER_ROLE, "Senior Security/GRC Reviewer"
            )
        ):
            try:
                verified_policy = reviewer_policy_for_role(
                    approval["required_role"]
                )
                actor = verified_reviewer(
                    authorization,
                    approval["assigned_to"],
                    approval["required_role"],
                )
            except ReviewerAccessError as exc:
                raise HTTPException(exc.status, str(exc)) from None

        latest = connection.execute(
            "SELECT id FROM governance_decisions WHERE application_id=%s "
            "ORDER BY created_at DESC, id DESC LIMIT 1", (approval["application_id"],),
        ).fetchone()
        if (not current or current["governance_status"] in ("stale", "not_evaluated")
            or not latest or latest["id"] != approval["governance_decision_id"]):
            raise HTTPException(409, "Application evidence changed; current governance review required.")
        if current["platform"].lower() == "appsmith":
            observed = connection.execute(
                "SELECT observed_at FROM discovery_observations WHERE application_id=%s "
                "AND source='appsmith' ORDER BY observed_at DESC LIMIT 1",
                (approval["application_id"],),
            ).fetchone()
            if not observed or not now-timedelta(minutes=3) <= observed["observed_at"] <= now:
                raise HTTPException(409, "Fresh discovery evidence required for human review.")

        if approval["status"] in (
            "approved",
            "rejected",
            "changes_requested",
            "superseded",
        ):
            raise HTTPException(
                status_code=409,
                detail=(
                    "Approval request is already "
                    "decided or no longer active."
                ),
            )

        if (
            approval["governance_outcome"]
            == "BLOCK"
            and payload.decision == "approve"
        ):
            raise HTTPException(
                status_code=409,
                detail=(
                    "A hard policy BLOCK cannot "
                    "be overridden by human approval. "
                    "Remediate the application and "
                    "re-run governance."
                ),
            )

        if payload.decision == "approve":
            training_gate = get_training_gate(
                connection,
                approval["application_id"],
            )

            if not training_gate["approval_ready"]:
                insert_event(
                    connection,
                    approval_id,
                    "approval_blocked_training",
                    actor=actor,
                    details={
                        "required_incomplete_count": (
                            training_gate[
                                "required_incomplete_count"
                            ]
                        ),
                        "blocking_modules": [
                            item["module_id"]
                            for item in training_gate[
                                "blocking_assignments"
                            ]
                        ],
                    },
                )

                connection.commit()

                raise HTTPException(
                    status_code=409,
                    detail={
                        "reason": (
                            "required_training_incomplete"
                        ),
                        "message": (
                            "Required citizen-developer "
                            "training must be completed "
                            "before approval."
                        ),
                        **jsonable_encoder(training_gate),
                    },
                )

        status_map = {
            "approve": "approved",
            "reject": "rejected",
            "request_changes": (
                "changes_requested"
            ),
        }

        updated = connection.execute(
            """
            UPDATE approval_requests
            SET
                status = %s,
                human_decision = %s,
                decided_by = %s,
                verified_reviewer_policy = %s,
                decision_reason = %s,
                decided_at = %s,
                updated_at = %s
            WHERE id = %s
            RETURNING *;
            """,
            (
                status_map[payload.decision],
                payload.decision,
                actor,
                verified_policy,
                payload.reason,
                now,
                now,
                approval_id,
            ),
        ).fetchone()

        insert_event(
            connection,
            approval_id,
            "human_decision_recorded",
            actor=actor,
            details={
                "decision": payload.decision,
                "reason": payload.reason,
            },
        )

        connection.commit()

    return updated


@app.post("/escalations/run")
def run_escalations():
    count = escalate_overdue()

    return {
        "status": "completed",
        "escalated_requests": count,
    }


@app.get(
    "/approvals/{approval_id}/training-gate"
)
def approval_training_gate(
    approval_id: UUID,
):
    with get_connection() as connection:
        approval = connection.execute(
            """
            SELECT
                ar.*,
                a.name AS application_name
            FROM approval_requests ar
            JOIN applications a
              ON a.id = ar.application_id
            WHERE ar.id = %s;
            """,
            (approval_id,),
        ).fetchone()

        if not approval:
            raise HTTPException(
                status_code=404,
                detail=APPROVAL_NOT_FOUND,
            )

        gate = get_training_gate(
            connection,
            approval["application_id"],
        )

    return {
        "approval_id": approval_id,
        "application_id": (
            approval["application_id"]
        ),
        "application_name": (
            approval["application_name"]
        ),
        **gate,
    }
