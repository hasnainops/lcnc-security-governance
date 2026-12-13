BEGIN;

ALTER TABLE access_decisions
    ADD COLUMN IF NOT EXISTS preflight_governance_decision_id UUID,
    ADD COLUMN IF NOT EXISTS preflight_release_sha256 TEXT,
    ADD COLUMN IF NOT EXISTS proxy_publish_verified_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS proxy_publish_http_status INTEGER;

ALTER TABLE access_decisions
    ADD CONSTRAINT ck_access_proxy_publish_success
    CHECK (
        (proxy_publish_verified_at IS NULL AND proxy_publish_http_status IS NULL)
        OR (
            proxy_publish_verified_at IS NOT NULL
            AND proxy_publish_http_status = 200
            AND proxy_publish_verified_at >= evaluated_at
            AND proxy_publish_verified_at <= evaluated_at + INTERVAL '2 minutes'
            AND requested_action = 'publish_preflight'
            AND subject_id = 'appsmith-proxy'
            AND role = 'service'
            AND policy_version = 'appsmith-publish-preflight-v1'
            AND allowed = TRUE AND decision = 'allow'
            AND preflight_governance_decision_id IS NOT NULL
            AND preflight_release_sha256 ~ '^[0-9a-f]{64}$'
        )
    );

COMMENT ON COLUMN access_decisions.proxy_publish_verified_at IS
'Final Appsmith HTTP 200 observed by the trusted Caddy proxy and reconciled with this preflight receipt and approved release digest.';

COMMIT;
