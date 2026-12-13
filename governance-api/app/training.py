from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from fastapi import HTTPException
from pydantic import BaseModel, Field
from psycopg.types.json import Jsonb

from .citizen_guidance import (
    TRAINING_CATALOG,
    build_guidance,
)
from .database import get_connection
from .owner_context import token_digest


TRAINING_DUE_DAYS = 7


class TrainingCompletionRequest(BaseModel):
    subject_id: str = Field(
        min_length=1,
        max_length=255,
    )

    module_id: str = Field(
        min_length=1,
        max_length=100,
    )


def verify_training_owner(
    application_id: UUID,
    authorization: str | None,
    *,
    connection=None,
):
    """Verify a revocable owner credential for training reads."""
    digest = token_digest(authorization)

    borrowed = connection is not None

    with (nullcontext(connection) if borrowed
          else get_connection()) as connection:
        # Serialize with the existing credential revocation helper.
        connection.execute(
            "SELECT pg_advisory_xact_lock("
            "hashtextextended(%s, 0));",
            (digest,),
        )

        credential = connection.execute(
            """
            SELECT application_id, owner_email
            FROM application_owner_credentials
            WHERE token_sha256 = %s
              AND revoked_at IS NULL
              AND expires_at > clock_timestamp();
            """,
            (digest,),
        ).fetchone()

        if credential is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid, expired or revoked owner credential.",
            )

        if credential["application_id"] != application_id:
            raise HTTPException(
                status_code=403,
                detail="Owner credential does not cover this application.",
            )

        application = connection.execute(
            """
            SELECT id, owner_email
            FROM applications
            WHERE id = %s FOR UPDATE;
            """,
            (application_id,),
        ).fetchone()

        if application is None:
            raise HTTPException(
                status_code=404,
                detail="Application not found",
            )

        owner_email = credential["owner_email"]

        if (
            not owner_email
            or application["owner_email"] != owner_email
        ):
            raise HTTPException(
                status_code=403,
                detail="Credential does not match the current owner.",
            )

        if borrowed:
            active = connection.execute(
                """
                SELECT application_id
                FROM application_owner_credentials
                WHERE token_sha256 = %s
                  AND revoked_at IS NULL
                  AND expires_at > clock_timestamp();
                """,
                (digest,),
            ).fetchone()

            if active is None:
                raise HTTPException(
                    401, "Owner credential expired or revoked."
                )

    return owner_email


@contextmanager
def verified_training_read(application_id, authorization):
    # Reject malformed credentials before opening a connection.
    token_digest(authorization)

    with get_connection() as connection:
        owner_email = verify_training_owner(
            application_id,
            authorization,
            connection=connection,
        )

        yield connection, owner_email


def insert_training_event(
    connection,
    assignment_id,
    event_type,
    actor=None,
    details=None,
):
    connection.execute(
        """
        INSERT INTO training_events (
            id,
            training_assignment_id,
            event_type,
            actor,
            details
        )
        VALUES (%s, %s, %s, %s, %s);
        """,
        (
            uuid4(),
            assignment_id,
            event_type,
            actor,
            Jsonb(details or {}),
        ),
    )


def refresh_overdue_assignments(
    application_id: UUID | None = None,
    *,
    connection=None,
):
    now = datetime.now(timezone.utc)

    borrowed = connection is not None

    with (nullcontext(connection) if borrowed
          else get_connection()) as connection:
        if application_id is None:
            overdue = connection.execute(
                """
                UPDATE training_assignments
                SET
                    status = 'overdue',
                    updated_at = %s
                WHERE required = TRUE
                  AND status = 'assigned'
                  AND due_at <= %s
                RETURNING *;
                """,
                (
                    now,
                    now,
                ),
            ).fetchall()
        else:
            overdue = connection.execute(
                """
                UPDATE training_assignments
                SET
                    status = 'overdue',
                    updated_at = %s
                WHERE application_id = %s
                  AND required = TRUE
                  AND status = 'assigned'
                  AND due_at <= %s
                RETURNING *;
                """,
                (
                    now,
                    application_id,
                    now,
                ),
            ).fetchall()

        for assignment in overdue:
            insert_training_event(
                connection,
                assignment["id"],
                "training_overdue",
                actor="governance-automation",
                details={
                    "module_id": (
                        assignment["module_id"]
                    ),
                    "subject_id": (
                        assignment["subject_id"]
                    ),
                    "due_at": (
                        assignment[
                            "due_at"
                        ].isoformat()
                    ),
                },
            )

        if not borrowed:
            connection.commit()

    return len(overdue)


def assign_required_training(
    application_id: UUID,
    *,
    connection=None,
):
    now = datetime.now(timezone.utc)

    default_due_at = now + timedelta(
        days=TRAINING_DUE_DAYS
    )

    borrowed = connection is not None

    with (nullcontext(connection) if borrowed
          else get_connection()) as connection:
        application = connection.execute(
            """
            SELECT
                id,
                name,
                owner_name,
                owner_email
            FROM applications
            WHERE id = %s FOR UPDATE;
            """,
            (application_id,),
        ).fetchone()

        if application is None:
            raise HTTPException(
                status_code=404,
                detail="Application not found",
            )

        guidance = build_guidance(
            application_id,
            connection=connection,
        )

        recommendations = guidance["recommended_training"]

        subject_id = application[
            "owner_email"
        ]

        existing_rows = connection.execute(
            """
            SELECT *
            FROM training_assignments
            WHERE application_id = %s;
            """,
            (application_id,),
        ).fetchall()

        existing = {
            row["module_id"]: row
            for row in existing_rows
        }

        recommended_ids = {
            item["module_id"]
            for item in recommendations
        }

        for module_id, row in existing.items():
            if (
                module_id not in recommended_ids
                and (
                    row["status"] in {
                        "assigned",
                        "unassigned",
                        "overdue",
                    }
                    or (
                        row["status"] == "completed"
                        and (
                            not subject_id
                            or row["subject_id"] != subject_id
                        )
                    )
                )
            ):
                connection.execute(
                    """
                    UPDATE training_assignments
                    SET
                        status = 'not_required',
                        updated_at = %s
                    WHERE id = %s;
                    """,
                    (
                        now,
                        row["id"],
                    ),
                )

                insert_training_event(
                    connection,
                    row["id"],
                    "training_not_required",
                    actor="governance-automation",
                    details={
                        "module_id": module_id,
                        "reason": (
                            "Triggering control "
                            "no longer requires "
                            "training."
                        ),
                    },
                )

        for item in recommendations:
            module_id = item[
                "module_id"
            ]

            current = existing.get(
                module_id
            )

            desired_status = (
                "assigned"
                if subject_id
                else "unassigned"
            )

            if current is None:
                assignment_id = uuid4()

                assignment = (
                    connection.execute(
                        """
                        INSERT INTO training_assignments (
                            id,
                            application_id,
                            subject_id,
                            module_id,
                            trigger_control,
                            trigger_status,
                            trigger_reason,
                            status,
                            required,
                            assigned_at,
                            due_at,
                            updated_at
                        )
                        VALUES (
                            %s, %s, %s, %s,
                            %s, %s, %s, %s,
                            TRUE, %s, %s, %s
                        )
                        RETURNING *;
                        """,
                        (
                            assignment_id,
                            application_id,
                            subject_id,
                            module_id,
                            item[
                                "trigger_control"
                            ],
                            item[
                                "control_status"
                            ],
                            item["reason"],
                            desired_status,
                            now,
                            default_due_at,
                            now,
                        ),
                    ).fetchone()
                )

                insert_training_event(
                    connection,
                    assignment_id,
                    (
                        "training_assigned"
                        if subject_id
                        else "training_owner_missing"
                    ),
                    actor="governance-automation",
                    details={
                        "module_id": module_id,
                        "trigger_control": (
                            item[
                                "trigger_control"
                            ]
                        ),
                        "subject_id": subject_id,
                        "due_at": (
                            default_due_at.isoformat()
                        ),
                    },
                )

                existing[
                    module_id
                ] = assignment

                continue

            if (
                current["status"] == "completed"
                and subject_id
                and current["subject_id"] == subject_id
            ):
                connection.execute(
                    """
                    UPDATE training_assignments
                    SET
                        trigger_control = %s,
                        trigger_status = %s,
                        trigger_reason = %s,
                        updated_at = %s
                    WHERE id = %s;
                    """,
                    (
                        item[
                            "trigger_control"
                        ],
                        item[
                            "control_status"
                        ],
                        item["reason"],
                        now,
                        current["id"],
                    ),
                )

                continue

            if (
                current["status"] == "not_required"
                or current["subject_id"] != subject_id
                or (
                    current["status"] == "completed"
                    and not subject_id
                )
            ):
                connection.execute(
                    """
                    UPDATE training_assignments
                    SET
                        subject_id = %s,
                        trigger_control = %s,
                        trigger_status = %s,
                        trigger_reason = %s,
                        status = %s,
                        assigned_at = %s,
                        due_at = %s,
                        completed_at = NULL,
                        required = TRUE,
                        updated_at = %s
                    WHERE id = %s;
                    """,
                    (
                        subject_id,
                        item[
                            "trigger_control"
                        ],
                        item[
                            "control_status"
                        ],
                        item["reason"],
                        desired_status,
                        now,
                        default_due_at,
                        now,
                        current["id"],
                    ),
                )

                insert_training_event(
                    connection,
                    current["id"],
                    "training_reassigned",
                    actor="governance-automation",
                    details={
                        "module_id": module_id,
                        "subject_id": subject_id,
                        "previous_subject_id": current["subject_id"],
                        "previous_status": current["status"],
                        "previous_completed_at": (
                            current["completed_at"].isoformat()
                            if current["completed_at"] else None
                        ),
                        "ownership_changed": (
                            current["subject_id"] != subject_id
                        ),
                        "due_at": (
                            default_due_at.isoformat()
                        ),
                    },
                )

                continue

            effective_status = (
                "unassigned"
                if not subject_id
                else (
                    "overdue"
                    if current[
                        "due_at"
                    ] <= now
                    else "assigned"
                )
            )

            connection.execute(
                """
                UPDATE training_assignments
                SET
                    subject_id = %s,
                    trigger_control = %s,
                    trigger_status = %s,
                    trigger_reason = %s,
                    status = %s,
                    updated_at = %s
                WHERE id = %s;
                """,
                (
                    subject_id,
                    item[
                        "trigger_control"
                    ],
                    item[
                        "control_status"
                    ],
                    item["reason"],
                    effective_status,
                    now,
                    current["id"],
                ),
            )

            if (
                effective_status == "overdue"
                and current["status"] != "overdue"
            ):
                insert_training_event(
                    connection,
                    current["id"],
                    "training_overdue",
                    actor="governance-automation",
                    details={
                        "module_id": module_id,
                        "subject_id": subject_id,
                        "due_at": current["due_at"].isoformat(),
                    },
                )

        assignments = get_training_assignments(
            application_id,
            connection=connection,
        )

        if not borrowed:
            connection.commit()

    active_required = [
        item
        for item in assignments["assignments"]
        if (
            item["required"]
            and item["status"]
            in {
                "assigned",
                "unassigned",
                "overdue",
            }
        )
    ]

    return {
        "status": "evaluated",
        "application_id": application_id,
        "application_name": (
            guidance["application_name"]
        ),
        "subject_id": subject_id,
        "recommended_training_count": (
            len(recommendations)
        ),
        "required_incomplete_count": (
            len(active_required)
        ),
        "approval_ready": (
            len(active_required) == 0
        ),
        "assignments": (
            assignments["assignments"]
        ),
    }


def get_training_assignments(
    application_id: UUID,
    *,
    connection=None,
):
    with (nullcontext(connection) if connection is not None
          else get_connection()) as connection:

        refresh_overdue_assignments(
            application_id,
            connection=connection,
        )
        application = connection.execute(
            """
            SELECT id, name
            FROM applications
            WHERE id = %s;
            """,
            (application_id,),
        ).fetchone()

        if application is None:
            raise HTTPException(
                status_code=404,
                detail="Application not found",
            )

        assignments = connection.execute(
            """
            SELECT *
            FROM training_assignments
            WHERE application_id = %s
            ORDER BY assigned_at DESC;
            """,
            (application_id,),
        ).fetchall()

    return {
        "application_id": application_id,
        "application_name": (
            application["name"]
        ),
        "count": len(assignments),
        "assignments": assignments,
    }


def get_public_training_status(
    application_id: UUID,
):
    """Read-only, application-level training gate summary.

    The public dashboard must not reveal individual assignments,
    accept a claimed subject as authorization, or refresh state.
    """
    with get_connection() as connection:
        application = connection.execute(
            """
            SELECT id
            FROM applications
            WHERE id = %s;
            """,
            (application_id,),
        ).fetchone()

        if application is None:
            raise HTTPException(
                status_code=404,
                detail="Application not found",
            )

        result = connection.execute(
            """
            SELECT COUNT(*) AS required_incomplete_count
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
          );
            """,
            (application_id,),
        ).fetchone()

    return {
        "required_incomplete_count": int(
            result["required_incomplete_count"]
        ),
    }


def get_training_status(
    application_id: UUID,
    subject_id: str,
    *,
    connection=None,
):
    options = (
        {"connection": connection}
        if connection is not None else {}
    )

    guidance = build_guidance(
        application_id,
        **options,
    )

    refresh_overdue_assignments(
        application_id,
        **options,
    )

    with (nullcontext(connection) if connection is not None
          else get_connection()) as connection:
        completed = connection.execute(
            """
            SELECT
                module_id,
                completed_at
            FROM training_completions
            WHERE application_id = %s
              AND subject_id = %s
            ORDER BY completed_at DESC;
            """,
            (
                application_id,
                subject_id,
            ),
        ).fetchall()

        assignments = connection.execute(
            """
            SELECT *
            FROM training_assignments
            WHERE application_id = %s
              AND subject_id = %s
            ORDER BY assigned_at DESC;
            """,
            (
                application_id,
                subject_id,
            ),
        ).fetchall()

    completed_ids = {
        row["module_id"]
        for row in completed
    }

    recommended_ids = {
        item["module_id"]
        for item in guidance[
            "recommended_training"
        ]
    }

    outstanding_ids = {
        row.get("module_id")
        for row in assignments
        if row["required"]
        and row["status"] in {"assigned", "overdue", "unassigned"}
    }

    completed_recommended = (
        (completed_ids - outstanding_ids)
        & recommended_ids
    )

    if recommended_ids:
        completion_rate = round(
            (
                len(completed_recommended)
                / len(recommended_ids)
            )
            * 100
        )
    else:
        completion_rate = 100

    security_score = guidance[
        "security_score"
    ]

    active_required = [
        row
        for row in assignments
        if (
            row["required"]
            and row["status"]
            in {
                "assigned",
                "overdue",
                "unassigned",
            }
        )
    ]

    # Award recognition only for verified security state.
    # No outstanding required training may remain.
    if (
        security_score == 100
        and completion_rate == 100
        and not active_required
    ):
        achievement = "secure_builder"

    elif completed_ids:
        achievement = "security_progress"

    else:
        achievement = "training_pending"

    return {
        "application_id": application_id,
        "application_name": (
            guidance["application_name"]
        ),
        "subject_id": subject_id,
        "security_score": security_score,
        "badge": guidance["badge"],
        "recommended_training_count": (
            len(recommended_ids)
        ),
        "completed_recommended_count": (
            len(completed_recommended)
        ),
        "completion_rate": completion_rate,
        "achievement": achievement,
        "required_incomplete_count": (
            len(active_required)
        ),
        "approval_ready": (
            len(active_required) == 0
        ),
        "completed_modules": completed,
        "assignments": assignments,
    }


def complete_training(
    application_id: UUID,
    payload: TrainingCompletionRequest,
    authorization: str | None = None,
):
    valid_module_ids = {
        item["module_id"]
        for item in TRAINING_CATALOG.values()
    }

    if payload.module_id not in valid_module_ids:
        raise HTTPException(
            status_code=422,
            detail="Unknown citizen-developer training module.",
        )

    # Validate the bearer format before opening a database connection.
    # The database then verifies its hash, expiry and revocation.
    digest = token_digest(authorization)
    now = datetime.now(timezone.utc)

    with get_connection() as connection:
        # Serialize against the existing owner-token revocation helper.
        connection.execute(
            "SELECT pg_advisory_xact_lock("
            "hashtextextended(%s, 0));",
            (digest,),
        )

        credential = connection.execute(
            """
            SELECT
                id,
                application_id,
                subject_id,
                owner_email
            FROM application_owner_credentials
            WHERE token_sha256 = %s
              AND revoked_at IS NULL
              AND expires_at > clock_timestamp();
            """,
            (digest,),
        ).fetchone()

        if credential is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid, expired or revoked owner credential.",
            )

        if credential["application_id"] != application_id:
            raise HTTPException(
                status_code=403,
                detail="Owner credential does not cover this application.",
            )

        application = connection.execute(
            """
            SELECT id, owner_email
            FROM applications
            WHERE id = %s
            FOR UPDATE;
            """,
            (application_id,),
        ).fetchone()

        if application is None:
            raise HTTPException(
                status_code=404,
                detail="Application not found",
            )

        # Training assignments currently use the application owner's
        # email as their subject. Bind it to the verified credential,
        # never to an independently asserted request identity.
        owner_email = credential["owner_email"]

        if (
            not owner_email
            or payload.subject_id != owner_email
            or application["owner_email"] != owner_email
        ):
            raise HTTPException(
                status_code=403,
                detail="Training identity does not match the verified owner.",
            )

        assignment = connection.execute(
            """
            SELECT id
            FROM training_assignments
            WHERE application_id = %s
              AND subject_id = %s
              AND module_id = %s
              AND required = TRUE
              AND status IN ('assigned', 'overdue')
            FOR UPDATE;
            """,
            (
                application_id,
                owner_email,
                payload.module_id,
            ),
        ).fetchone()

        if assignment is None:
            raise HTTPException(
                status_code=409,
                detail="No active required training assignment exists.",
            )

        completion = connection.execute(
            """
            INSERT INTO training_completions (
                id,
                application_id,
                subject_id,
                module_id
            )
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (
                application_id,
                subject_id,
                module_id
            )
            DO UPDATE SET
                completed_at = NOW()
            RETURNING
                id,
                module_id,
                completed_at;
            """,
            (
                uuid4(),
                application_id,
                owner_email,
                payload.module_id,
            ),
        ).fetchone()

        updated_assignment = connection.execute(
            """
            UPDATE training_assignments
            SET
                status = 'completed',
                completed_at = %s,
                updated_at = %s
            WHERE id = %s
              AND application_id = %s
              AND subject_id = %s
              AND module_id = %s
              AND required = TRUE
              AND status IN ('assigned', 'overdue')
            RETURNING *;
            """,
            (
                now,
                now,
                assignment["id"],
                application_id,
                owner_email,
                payload.module_id,
            ),
        ).fetchone()

        if updated_assignment is None:
            raise HTTPException(
                status_code=409,
                detail="Training assignment changed before completion.",
            )

        insert_training_event(
            connection,
            updated_assignment["id"],
            "training_completed",
            actor=credential["subject_id"],
            details={
                "module_id": payload.module_id,
                "subject_id": owner_email,
                "credential_id": str(credential["id"]),
                "completion_kind": "self_attested",
            },
        )

        status = get_training_status(
            application_id,
            owner_email,
            connection=connection,
        )

        connection.commit()

    return {
        "completion": completion,
        "assignment": updated_assignment,
        "training_status": status,
    }
