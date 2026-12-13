#!/usr/bin/env python3
"""Issue/revoke an application-scoped MVP credential using the local DB operator.

No raw credential is printed or placed in process arguments. Issuance records
the operator's assignment of a named subject; it does not claim SSO identity.
"""
import argparse
import base64
from datetime import datetime, timedelta, timezone
import getpass
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
from uuid import UUID, uuid4


ROOT = Path(__file__).resolve().parents[1]


def database_json(statement):
    result = subprocess.run(
        ["docker", "compose", "exec", "-T", "postgres", "sh", "-eu", "-c",
         'exec psql -X -q -A -t -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"'],
        cwd=ROOT, input=statement, capture_output=True, text=True, timeout=30,
    )
    if result.returncode:
        raise RuntimeError("Database operation failed; raw SQL and credentials withheld")
    return json.loads(result.stdout.strip())


def sql_document(document):
    encoded = base64.b64encode(json.dumps(document).encode()).decode("ascii")
    return f"SELECT convert_from(decode('{encoded}', 'base64'), 'UTF8')::jsonb AS value"



def issue_statement(document, transfer_owner=False):
    transfer = "TRUE" if transfer_owner else "FALSE"

    return f"""
BEGIN;

DO $issue$
DECLARE
    doc jsonb;
    app_id uuid;
    app_row record;
    old_subject text;
    old_digest text;
    changing boolean;
BEGIN
    SELECT value INTO doc
    FROM ({sql_document(document)}) AS decoded;

    app_id := (doc->>'application_id')::uuid;

    -- Serialize concurrent issuance for the same application.
    PERFORM pg_advisory_xact_lock(
        19305, hashtext(app_id::text)
    );

    -- Use the existing credential lock protocol.
    -- Lock credentials before the application row to avoid
    -- reversing the existing authorization lock order.
    FOR old_digest IN
        SELECT token_sha256
        FROM public.application_owner_credentials
        WHERE application_id = app_id
          AND revoked_at IS NULL
        ORDER BY token_sha256
    LOOP
        PERFORM pg_advisory_xact_lock(
            hashtextextended(old_digest, 0)
        );
    END LOOP;

    SELECT * INTO app_row
    FROM public.applications
    WHERE id = app_id AND platform = 'appsmith'
    FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Existing Appsmith application required';
    END IF;

    IF app_row.owner_context_id IS NOT NULL THEN
        SELECT subject_id INTO old_subject
        FROM public.application_owner_contexts
        WHERE id = app_row.owner_context_id;
    END IF;

    changing := (
        NULLIF(app_row.owner_email, '') IS NOT NULL
        OR app_row.owner_context_id IS NOT NULL
    ) AND (
        app_row.owner_email IS DISTINCT FROM doc->>'owner_email'
    );

    IF changing AND NOT {transfer} THEN
        RAISE EXCEPTION 'Explicit ownership transfer required';
    END IF;

    -- Training subjects use email addresses in this MVP.
    -- Do not silently replace identities sharing that address.
    IF NOT changing
       AND old_subject IS NOT NULL
       AND old_subject IS DISTINCT FROM doc->>'subject_id'
    THEN
        RAISE EXCEPTION 'Owner subject identity mismatch';
    END IF;

    UPDATE public.application_owner_credentials
    SET revoked_at = clock_timestamp()
    WHERE application_id = app_id
      AND revoked_at IS NULL;

    IF changing THEN

        -- Preserve historical declarations, but remove their
        -- authority over the newly assigned owner.
        UPDATE public.applications
        SET owner_context_id = NULL,
            owner_name = doc->>'owner_name',
            owner_email = doc->>'owner_email',
            business_purpose = NULL,
            data_fields = NULL,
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
            ml_classification_status = 'stale',
            ml_suggested_classification = NULL,
            ml_classification_confidence = NULL,
            ml_classification_review_required = NULL,
            ml_classification_model_version = NULL,
            ml_classified_at = NULL,
            ml_classification_input_sha256 = NULL,
            ml_classification_provenance = NULL,
            ml_classification_lease_id = NULL,
            ml_classification_lease_until = NULL,
            ml_classification_pending_reasons =
                '["owner_attestation_required"]'::jsonb,
            security_scan_status = 'stale',
            security_scan_passed = NULL,
            security_finding_count = NULL,
            security_highest_severity = NULL,
            security_scanner_version = NULL,
            security_scanned_at = NULL,
            governance_status = 'stale',
            governance_outcome = NULL,
            governance_decided_at = NULL,
            updated_at = clock_timestamp()
        WHERE id = app_id;

        -- Preserve prior assignment state before resetting it.
        -- Historical training completions are not deleted.
        INSERT INTO public.training_events (
            id, training_assignment_id, event_type,
            actor, details
        )
        SELECT gen_random_uuid(), id,
               'training_reassigned',
               doc->>'issued_by',
               jsonb_build_object(
                   'module_id', module_id,
                   'previous_subject_id', subject_id,
                   'previous_status', status,
                   'previous_completed_at', completed_at,
                   'subject_id', doc->>'owner_email',
                   'ownership_changed', TRUE
               )
        FROM public.training_assignments
        WHERE application_id = app_id
          AND required = TRUE
          AND status <> 'not_required';

        UPDATE public.training_assignments
        SET subject_id = doc->>'owner_email',
            status = 'assigned',
            completed_at = NULL,
            assigned_at = clock_timestamp(),
            due_at = clock_timestamp() + INTERVAL '7 days',
            updated_at = clock_timestamp()
        WHERE application_id = app_id
          AND required = TRUE
          AND status <> 'not_required';

    END IF;

    INSERT INTO public.application_owner_credentials (
        id, application_id, token_sha256, subject_id,
        owner_name, owner_email, issued_by, expires_at
    )
    VALUES (
        (doc->>'id')::uuid,
        app_id,
        doc->>'token_sha256',
        doc->>'subject_id',
        doc->>'owner_name',
        doc->>'owner_email',
        doc->>'issued_by',
        (doc->>'expires_at')::timestamptz
    );
END
$issue$;

SELECT json_build_object('issued', 1);

COMMIT;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--application-id", type=UUID)
    parser.add_argument("--subject-id")
    parser.add_argument("--owner-name")
    parser.add_argument("--owner-email")
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--revoke", type=UUID)
    parser.add_argument(
        "--transfer-owner",
        action="store_true",
        help="Explicitly authorize transfer to a different owner email",
    )
    args = parser.parse_args()
    if args.revoke:
        result = database_json(
            "BEGIN; SELECT pg_advisory_xact_lock(hashtextextended(token_sha256, 0)) "
            f"FROM application_owner_credentials WHERE id = '{args.revoke}'::uuid; "
            "WITH changed AS (UPDATE application_owner_credentials SET revoked_at = NOW() "
            f"WHERE id = '{args.revoke}'::uuid AND revoked_at IS NULL RETURNING id) "
            "SELECT json_build_object('revoked', COUNT(*)) FROM changed; COMMIT;"
        )
        print("Credentials revoked:", result["revoked"])
        return
    if not all((args.application_id, args.subject_id, args.owner_name, args.owner_email)):
        parser.error("application-id, subject-id, owner-name and owner-email are required")
    if not 1 <= args.days <= 30:
        parser.error("days must be between 1 and 30")
    for value in (args.subject_id, args.owner_name, args.owner_email):
        if not value.strip() or len(value) > 255 or any(ord(c) < 32 for c in value):
            parser.error("Identity fields must be nonempty text up to 255 characters")
    if "@" not in args.owner_email:
        parser.error("Supply the assigned owner's email address")
    credential_id = uuid4()
    token = "lo1_" + secrets.token_urlsafe(32)
    expires = datetime.now(timezone.utc) + timedelta(days=args.days)
    document = {
        "id": str(credential_id), "application_id": str(args.application_id),
        "subject_id": args.subject_id.strip(), "owner_name": args.owner_name.strip(),
        "owner_email": args.owner_email.strip(), "issued_by": getpass.getuser(),
        "expires_at": expires.isoformat(), "token_sha256": hashlib.sha256(token.encode()).hexdigest(),
    }
    output = args.output or ROOT / ".runtime-secrets/owner-context" / f"{credential_id}.json"
    output = output.expanduser().absolute()
    output.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "w") as handle:
            json.dump({"application_id": str(args.application_id), "credential_id": str(credential_id),
                       "token": token, "expires_at": expires.isoformat()}, handle)
            handle.write("\n")
        result = database_json(
            issue_statement(
                document,
                transfer_owner=args.transfer_owner,
            )
        )
        if result["issued"] != 1:
            raise RuntimeError("An existing Appsmith inventory application is required")
    except BaseException:
        output.unlink(missing_ok=True)
        raise
    print("Issued owner-context credential for:", args.application_id)
    print("Credential ID (for revocation):", credential_id)
    print("Expires:", expires.isoformat())
    print("Private credential file:", output)
    print("Load this file in the portal's Owner context page. Do not share its contents.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
        print("STOP: owner credential operation failed (" + type(exc).__name__ + ").")
        raise SystemExit(1)
