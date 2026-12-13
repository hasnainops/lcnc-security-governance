-- Preserve the original evaluation and distinguish final rejection.
-- No historical transfer records are rewritten.

BEGIN;

ALTER TABLE public.integration_transfer_events
    DROP CONSTRAINT IF EXISTS ck_transfer_enforcement_receipt,
    DROP CONSTRAINT IF EXISTS ck_transfer_enforcement_receipt_complete;

ALTER TABLE public.integration_transfer_events
    ADD CONSTRAINT ck_transfer_enforcement_receipt_complete
    CHECK ((
        (
            enforcement_outcome IS NULL
            AND enforced_at IS NULL
            AND upstream_status_code IS NULL
        )
        OR (
            enforcement_outcome = 'blocked_before_send'
            AND allowed = FALSE
            AND enforced_at IS NOT NULL
            AND upstream_status_code IS NULL
        )
        OR (
            enforcement_outcome = 'rejected_after_allow'
            AND allowed = TRUE
            AND decision = 'allow'
            AND enforced_at IS NOT NULL
            AND upstream_status_code IS NULL
        )
        OR (
            enforcement_outcome = 'forwarded_upstream'
            AND allowed = TRUE
            AND enforced_at IS NOT NULL
            AND upstream_status_code BETWEEN 100 AND 599
        )
        OR (
            enforcement_outcome = 'delivery_unconfirmed'
            AND allowed = TRUE
            AND enforced_at IS NOT NULL
            AND upstream_status_code IS NULL
        )
    ) IS TRUE);

COMMIT;
