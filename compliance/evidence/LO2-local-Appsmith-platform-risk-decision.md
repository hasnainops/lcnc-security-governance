# LO2 local Appsmith platform risk decision

Decision recorded: 2026-12-07T08:24:44+00:00
Latest expiry: 2026-12-14T08:24:44+00:00
Decision owner: Husnain Sheikh
Independent reviewer: None
Status: Self-accepted for the bounded local MVP rehearsal, conditional on the controls below. This is not independent organizational approval or production authorization.

## Scope and residual risk

The scope is the local Appsmith v2.2 rehearsal and its disposable candidate. The accepted base image is `sha256:49eb0d0968011fbd455913876db70a26ff466e735053cab0a8cac349bbd40b29`; the packaged native-draft candidate is `sha256:137f39c5a647b988f2918fba3ed700d79532f03b01854303cd163883154353af`.

The Trivy reports at decision time each contained 305 HIGH/CRITICAL finding occurrences and 95 distinct advisory/package pairs. The packaged image introduced zero new pairs relative to this base. These findings remain unresolved; the comparison is not a clean scan or proof that any finding is unreachable. The existing operational base already carries this risk.

Operational Appsmith runs as `uid=0(root)`. Root is an explicitly accepted vendor-runtime limitation for this local rehearsal; non-root execution is not claimed.

## Conditions for use

- Synthetic demo data only; no customer or production data.
- Appsmith has no published host port and remains solely on Docker's internal `appsmith_restricted` network. The Appsmith proxy publishes only to `127.0.0.1:8080`. Verify these boundaries after recreation.
- Keep Appsmith authentication enabled. Do not share the demo account as evidence of independent RBAC review.
- Confirm the container cannot reach the public Internet before activating the draft route.
- Record reachability assessment of relevant findings. Until assessed, mark reachability **unknown**; never describe all 95 pairs as unreachable.
- Keep `LCNC_APPSMITH_DRAFT_CREATE_ENABLED=false` on both governance API replicas until the packaged native Appsmith image, network boundaries, and publish-denial path are verified.
- This decision does not change or pass the normal zero-finding CI gate.

## Stop and renewal

This decision ends at the **earlier** of the final interview/rehearsal period ending or 2026-12-14T08:24:44+00:00. Stop use immediately if the service becomes reachable beyond loopback, real data enters the demo, the image or network scope changes, or a required guard fails.

If rehearsals continue after expiry: pause use under this decision, re-scan the exact images, recheck the network, data scope, root runtime and guards, then record a new dated risk decision with its own maximum seven-day period. Do not extend or backdate this record.

## Runtime and component triage — 2026-12-07T08:29:41+00:00

The operational Appsmith container had no default route in `/proc/net/route`.
A direct `curl --noproxy '*'` request to `http://1.1.1.1/` returned HTTP
`000`, exit `7` (connection failed). This supports **no direct public
Internet route** at the time tested; it does not establish that every
possible indirect path through another service is impossible.

The process snapshot showed Caddy and Java running. It did not show the
bundled MongoDB command-line tools running. No process labelled `node`
appeared; `MainThread` was not identified. These observations do not
prove package-level or vulnerable code-path unreachability.

The accompanying [95-pair triage](LO2-Appsmith-v22-finding-triage.csv)
records every advisory/package pair from the packaged-image scan. Server
findings are treated as potentially exposed; other component reachability
remains unknown. No pair is marked not affected or cleared. Recheck the
network, processes, authentication and publish denial after recreating
Appsmith with the packaged image.
