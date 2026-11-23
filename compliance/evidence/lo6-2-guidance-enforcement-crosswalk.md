# LO6.2 — Secure Development Enforcement Crosswalk

Generated: 2026-11-23 04:12 UTC

## Scope

This evidence maps the seven existing citizen-developer training controls to the secure-development guide and identifies applicable governance functions.

Source-code references identify traceability. A reference alone does not establish that a scanner or policy actively enforces the control.

## Control traceability

| Control | Training module | Practices | Other production references |
|---|---|---:|---|
| CTRL-01 | `ownership-basics` | 3 | `governance-api/app/dynamic_compliance.py:11`, `governance-api/app/dynamic_compliance.py:232`, `governance-api/app/dynamic_compliance.py:240` |
| CTRL-02 | `data-classification` | 3 | `governance-api/app/dynamic_compliance.py:19`, `governance-api/app/dynamic_compliance.py:256`, `governance-api/app/dynamic_compliance.py:268` |
| CTRL-03 | `integration-security` | 3 | `governance-api/app/dynamic_compliance.py:27`, `governance-api/app/dynamic_compliance.py:284`, `governance-api/app/dynamic_compliance.py:325` |
| CTRL-04 | `secure-lcnc-development` | 3 | `governance-api/app/dynamic_compliance.py:35`, `governance-api/app/dynamic_compliance.py:333`, `governance-api/app/dynamic_compliance.py:370` |
| CTRL-05 | `dlp-egress-protection` | 3 | `governance-api/app/dynamic_compliance.py:43`, `governance-api/app/dynamic_compliance.py:378`, `governance-api/app/dynamic_compliance.py:492` |
| CTRL-06 | `least-privilege-access` | 3 | `governance-api/app/appsmith_publish.py:298`, `governance-api/app/dynamic_compliance.py:51`, `governance-api/app/dynamic_compliance.py:500`, `governance-api/app/dynamic_compliance.py:539` |
| CTRL-07 | `governance-workflow` | 3 | `governance-api/app/dynamic_compliance.py:59`, `governance-api/app/dynamic_compliance.py:547`, `governance-api/app/dynamic_compliance.py:639` |

## Existing governance mechanisms

| Mechanism | Implementation | Verification boundary |
|---|---|---|
| Control-triggered recommendations | `governance-api/app/citizen_guidance.py` | Source implementation present |
| Assignment and completion tracking | `governance-api/app/training.py` | Covered by existing LO6.1 tests |
| Training-aware workflow routing | `governance-api/app/workflow.py` | Covered by isolated regression tests |
| Training approval gate | `governance-automation/app/main.py` | Database integration verification outstanding |

## LO6.2 assessment boundary

The source-aligned development guide establishes documented secure-development practices.

Existing governance functions provide training, completion tracking and approval-gate mechanisms.

This crosswalk does not independently establish that each of the seven practices is technically enforced by a scanner, policy engine or deployment gate.

Full LO6.2 acceptance requires focused evidence that the relevant security controls reject or block noncompliant configurations, or an explicit documented MVP limitation where enforcement is advisory.

## Scope exclusions

- No changes to application runtime behavior.
- No new identity provider, LMS or database schema.
- No production deployment or live integration claim.
