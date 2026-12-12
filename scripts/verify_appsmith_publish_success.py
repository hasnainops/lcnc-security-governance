"""Reconcile trusted Caddy access logs with Appsmith publish preflight receipts.

Run on the Compose host after a real Appsmith Deploy. This consumes only the
appsmith-proxy container's logs and stores no tokens or response bodies.
"""
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from uuid import UUID


PUBLISH_URI = re.compile(r"/api/v1/applications/publish/([0-9a-f]{24})(?:\?)?\Z")
DIGEST = re.compile(r"[0-9a-f]{64}\Z")


def success_event(line, now):
    try:
        event = json.loads(line)
        request = event["request"]
        match = PUBLISH_URI.fullmatch(request["uri"])
        decision = str(UUID(event["lcnc_publish_decision"]))
        digest = event["lcnc_approved_release_sha256"]
        observed = datetime.fromtimestamp(event["ts"], timezone.utc)
        if (
            not str(event.get("logger", "")).startswith("http.log.access.")
            or event["status"] != 200
            or request["method"] != "POST"
            or not match
            or event.get("lcnc_upstream_host") not in ("appsmith", "appsmith:80")
            or not isinstance(digest, str) or not DIGEST.fullmatch(digest)
            or not (observed <= now and now - observed <= timedelta(minutes=60))
        ):
            return None
        return decision, digest, match[1], observed
    except (ValueError, KeyError, TypeError, OverflowError):
        return None


SQL = """
WITH matched AS (
    SELECT receipt.id
    FROM access_decisions AS receipt
    JOIN applications AS app ON app.id = receipt.application_id
    JOIN governance_decisions AS governance
      ON governance.id = receipt.preflight_governance_decision_id
     AND governance.application_id = app.id
    WHERE receipt.id = :'decision'::uuid
      AND receipt.subject_id = 'appsmith-proxy'
      AND receipt.role = 'service'
      AND receipt.requested_action = 'publish_preflight'
      AND receipt.policy_version = 'appsmith-publish-preflight-v1'
      AND receipt.allowed = TRUE AND receipt.decision = 'allow'
      AND receipt.preflight_release_sha256 = :'digest'
      AND app.external_id = :'external_id' AND LOWER(app.platform) = 'appsmith'
      AND app.governance_decided_at = governance.created_at
      AND governance.source_evidence->>'manifest_version' = 'appsmith-release-manifest-v1'
      AND governance.source_evidence->>'release_sha256' = :'digest'
      AND (SELECT observation.payload->>'release_sha256'
           FROM discovery_observations AS observation
           WHERE observation.application_id = app.id AND observation.source = 'appsmith'
           ORDER BY observation.observed_at DESC, observation.received_at DESC
           LIMIT 1) = :'digest'
      AND receipt.evaluated_at <= :'observed'::timestamptz
      AND :'observed'::timestamptz <= receipt.evaluated_at + INTERVAL '2 minutes'
      AND receipt.proxy_publish_verified_at IS NULL
)
UPDATE access_decisions AS receipt
SET proxy_publish_verified_at = :'observed'::timestamptz,
    proxy_publish_http_status = 200
FROM matched WHERE receipt.id = matched.id
RETURNING receipt.id;
"""


def reconcile(event):
    decision, digest, external_id, observed = event
    command = [
        "docker", "compose", "exec", "-T", "postgres", "sh", "-c",
        'exec psql -X -U "$POSTGRES_USER" -d "$POSTGRES_DB" '
        '-v ON_ERROR_STOP=1 -At "$@"', "sh",
        "-v", f"decision={decision}", "-v", f"digest={digest}",
        "-v", f"external_id={external_id}",
        "-v", f"observed={observed.isoformat()}",
    ]
    result = subprocess.run(command, input=SQL, text=True, capture_output=True, check=False)
    if result.returncode:
        raise RuntimeError("Database reconciliation failed; details withheld")
    return decision in result.stdout.splitlines()


def main():
    now = datetime.now(timezone.utc)
    result = subprocess.run(
        ["docker", "compose", "logs", "--no-color", "--no-log-prefix",
         "--since", "60m", "appsmith-proxy"],
        text=True, capture_output=True, check=False,
    )
    if result.returncode:
        raise RuntimeError("Unable to read trusted proxy logs; details withheld")
    verified = []
    for line in result.stdout.splitlines():
        event = success_event(line, now)
        if event and reconcile(event):
            verified.append(event[0])
    print(f"Verified completed Appsmith publishes: {len(verified)}")
    for decision in verified:
        print("Verified decision:", decision)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1) from None
