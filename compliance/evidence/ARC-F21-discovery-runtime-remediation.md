# ARC-F21 - Discovery Runtime Source Remediation

## Disposition

CLOSED within the verified deployment scope.

Acceptance date: 2026-11-25 UTC.

Architecture checkpoint: 4570a8dcf22426eb812c6c0ecc93f2a5200d2bfa

## Original finding

The running Appsmith Discovery source lacked the
release-manifest reader and before/after digest checks.

Original runtime source SHA-256:

df94bb75d59c2d014f22f6832bc1deb3b90b35d32fc4e2eb9c4a0a4ad182d974

The exact historical source commit was not identified.
The inspected Vault credential functions were unchanged.

## Remediation

The original image was preserved for rollback.
A candidate was derived by replacing only the affected
Python file with the committed source.
Candidate syntax and source integrity were verified.
Only Discovery was recreated.

Original image:

sha256:9dc9acbc431f845bbf75d51b7b09d2b442938128bb9fe590586cf9a34ee068b9

Rollback tag:

lcnc-discovery-arc-f21-rollback:20261125T134034Z

Candidate tag:

lcnc-discovery-arc-f21-candidate:20261125T134034Z

Deployed image:

sha256:102ce299875af42aa6f1083a998dad158df8b782ef1af7dd136119f34c24e341

Verified deployed source SHA-256:

92ab3384c835e2fb23c4aa3cbc45950f0928a6fd04cf3c166480308e06d69f88

## Operational acceptance

- Discovery health: healthy.
- Completed discovery cycles: 2.
- Applications discovered per cycle: 9.
- Known applications per cycle: 9.
- New shadow applications per cycle: 0.
- Workflow observation markers: 18.
- Stored observation markers: 18.
- Detected error markers: 0.
- Detected tracebacks: 0.
- Other container identities and start times preserved: 19/19.

ML-PENDING and CLASSIFICATION-PENDING do not establish
completed AI assessment for every application.

## Evidence integrity

Functional receipt SHA-256:

edf6a7a28e8e9fa5b7d86d28ea4f69e7c8603c15ac6c4750d41a69fed956a3aa

Deployment receipt SHA-256:

8ad95505090c0c6f31daa4848896d015782e8b86909083338a187c8d0defc3b4

Deployment override SHA-256:

a11c066152b6c692b7a94f5fc1ecb41043c7596555bf6e56d4208744e6b4f680

Verification timestamp:

2026-11-25T13:42:58.058247+00:00

Local operational evidence directory:

.git/arc-f21-discovery-rollout/

Future controlled deployments must preserve both the
Discovery override and the existing LO6 override.

## Acceptance boundaries

- Source-only image correction, not a clean Dockerfile rebuild.
- Existing runtime dependencies preserved.
- No new vulnerability assessment performed.
- No database migration or deliberate credential rotation.
- Native release-manifest retrieval was not independently tested.
- Separate native Appsmith deployment boundary remains.
- Complete image provenance and portable release packaging remain outstanding.
- Existing AG-series architecture gaps remain unchanged.

## Retained functional acceptance receipt

    {
      "finding": "ARC-F21",
      "checkpoint": "4570a8dcf22426eb812c6c0ecc93f2a5200d2bfa",
      "container_id": "58c61ecd1c40875dbc36798db32ec305160235fbc25c892a584ffdb722e2f287",
      "image_id": "sha256:102ce299875af42aa6f1083a998dad158df8b782ef1af7dd136119f34c24e341",
      "health": "healthy",
      "completed_cycles": [
        {
          "cycle": "2026-11-25T13:41:38.906846+00:00 ===",
          "discovered": 9,
          "known": 9,
          "shadow": 0,
          "workflow_observations": 9,
          "stored_observations": 9,
          "error_markers": {},
          "traceback_detected": false,
          "pipeline_markers": {
            "DATASOURCE-ENUMERATED": 1,
            "KNOWN": 9,
            "DATASOURCE-RECONCILED": 9,
            "INLINE-API-OBSERVED": 9,
            "WORKFLOW-OBSERVED": 9,
            "OBSERVATION-STORED": 9,
            "RISK-ASSESSMENT": 9,
            "ML-PENDING": 2,
            "CLASSIFICATION-PENDING": 20,
            "COMPLIANCE-ASSESSMENT": 9,
            "GOVERNANCE": 9,
            "ML-CLASSIFY": 10
          }
        },
        {
          "cycle": "2026-11-25T13:42:41.071938+00:00 ===",
          "discovered": 9,
          "known": 9,
          "shadow": 0,
          "workflow_observations": 9,
          "stored_observations": 9,
          "error_markers": {},
          "traceback_detected": false,
          "pipeline_markers": {
            "DATASOURCE-ENUMERATED": 1,
            "KNOWN": 9,
            "DATASOURCE-RECONCILED": 9,
            "INLINE-API-OBSERVED": 9,
            "WORKFLOW-OBSERVED": 9,
            "OBSERVATION-STORED": 9,
            "RISK-ASSESSMENT": 9,
            "ML-PENDING": 2,
            "CLASSIFICATION-PENDING": 4,
            "COMPLIANCE-ASSESSMENT": 9,
            "GOVERNANCE": 9,
            "ML-CLASSIFY": 5
          }
        }
      ],
      "verified_at": "2026-11-25T13:42:58.058247+00:00",
      "scope": "Normal operational discovery cycles",
      "native_release_manifest_endpoint_tested": false
    }

## Conclusion

ARC-F21 is closed for the identified source mismatch
and bounded normal operational discovery acceptance.

This does not establish universal native publication
enforcement or close unrelated architecture gaps.
