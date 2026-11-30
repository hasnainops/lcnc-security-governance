-- Bind scan persistence to current scanner-relevant evidence.
-- Preserve historical scans and findings.

BEGIN;

DO $migration$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_catalog.pg_attribute
        WHERE attrelid = 'public.applications'::regclass
          AND attname = 'security_scan_revision'
          AND NOT attisdropped
    ) THEN
        ALTER TABLE public.applications
            ADD COLUMN security_scan_revision
            BIGINT NOT NULL DEFAULT 0;

        -- Historical current results predate revision binding.
        UPDATE public.applications
        SET security_scan_status = 'stale',
            security_finding_count = NULL,
            security_highest_severity = NULL,
            security_scan_passed = NULL,
            security_scanner_version = NULL,
            security_scanned_at = NULL
        WHERE security_scan_status = 'scanned';
    END IF;
END
$migration$;

CREATE OR REPLACE FUNCTION public.invalidate_security_scan()
RETURNS trigger
LANGUAGE plpgsql
SECURITY INVOKER
SET search_path = pg_catalog
AS $function$
BEGIN
    NEW.security_scan_revision := OLD.security_scan_revision;

    IF ROW(
        NEW.registration_status,
        NEW.owner_name,
        NEW.owner_email,
        NEW.data_classification,
        NEW.internet_exposed,
        NEW.external_integration_count,
        NEW.unapproved_integration_count,
        NEW.credential_type,
        NEW.connector_metadata,
        NEW.workflow_security_metadata
    ) IS DISTINCT FROM ROW(
        OLD.registration_status,
        OLD.owner_name,
        OLD.owner_email,
        OLD.data_classification,
        OLD.internet_exposed,
        OLD.external_integration_count,
        OLD.unapproved_integration_count,
        OLD.credential_type,
        OLD.connector_metadata,
        OLD.workflow_security_metadata
    )
    OR (
        NEW.security_scan_status = 'stale'
        AND OLD.security_scan_status IS DISTINCT FROM 'stale'
    )
    THEN
        NEW.security_scan_revision :=
            OLD.security_scan_revision + 1;

        NEW.security_scan_status := 'stale';
        NEW.security_finding_count := NULL;
        NEW.security_highest_severity := NULL;
        NEW.security_scan_passed := NULL;
        NEW.security_scanner_version := NULL;
        NEW.security_scanned_at := NULL;
    END IF;

    RETURN NEW;
END;
$function$;

DROP TRIGGER IF EXISTS trg_invalidate_security_scan
ON public.applications;

CREATE TRIGGER trg_invalidate_security_scan
BEFORE UPDATE ON public.applications
FOR EACH ROW
EXECUTE FUNCTION public.invalidate_security_scan();

COMMIT;
