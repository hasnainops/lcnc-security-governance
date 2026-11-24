# CR-002 — LO6 Authenticated PostgreSQL Acceptance

## Verification metadata

- Evidence recorded: 2026-11-24T04:01:54.343726+00:00
- Branch: `audit/learning-objective-assurance`
- Verified source commit: `44a1da5b2cf5d6f53ef91f86382a1bdd051aa1c8`
- Acceptance steps: 178A and 178B
- Evidence basis: operator-supplied terminal results
- Environment: disposable PostgreSQL and Governance API containers
- Network: isolated internal Docker network
- Production deployment: No
- Backend acceptance: PASS
- Final LO6 acceptance: Pending

## Execution history

Step 178 stopped during disposable database initialization
because a prerequisite approval table was missing.

Step 178A corrected the migration sequence and successfully
initialized database/init.sql and migrations 014 through 028.

The API source-to-image comparison passed.

Step 178A verified authenticated training delivery and
all 25 negative authentication and authorization checks.

The first authenticated completion returned HTTP 200.
The acceptance script subsequently stopped because it
expected subject_id in the completion response object.

Step 178B corrected the test expectation without modifying
application code.

The actual completion response contains:

- id
- module_id
- completed_at

Subject identity was independently verified through the
assignment, PostgreSQL completion record and audit event.

Step 178B completed successfully.

## LO6.1 — Authenticated training lifecycle

| Acceptance criterion | Result |
|---|---|
| Control-derived training assignments | PASS: six required assignments |
| Authenticated training catalog | PASS: HTTP 200 |
| Authenticated assignment retrieval | PASS: HTTP 200 |
| Authenticated private training status | PASS: HTTP 200 |
| Verified owner completion | PASS: HTTP 200 |
| PostgreSQL completion persistence | PASS: six records |
| Completion attribution | PASS: verified owner |
| Credential-linked audit events | PASS: six events |
| Duplicate completion prevention | PASS: HTTP 409 |
| Duplicate database mutations | None observed |
| Training readiness transition | PASS |

The acceptance fixture invoked the implemented training
assignment function directly against real PostgreSQL.

This demonstrates assignment generation and the authenticated
API lifecycle. It does not independently demonstrate a
scheduled automation trigger or browser interaction.

## Authentication and authorization checks

Step 178A tested four operations:

- Training catalog retrieval
- Training assignment retrieval
- Private training status retrieval
- Training completion

| Credential condition | Expected and observed | Checks |
|---|---|---:|
| Missing credential | HTTP 401 | 4 |
| Malformed credential | HTTP 401 | 4 |
| Cross-application credential | HTTP 403 | 4 |
| Expired credential | HTTP 401 | 4 |
| Revoked credential | HTTP 401 | 4 |
| Former-owner credential | HTTP 403 | 4 |
| Forged completion subject | HTTP 403 | 1 |
| Total | PASS | 25 |

Rejected requests caused no changes to completion records,
completion events or assignment completion state.

## LO6.3 — Gamification and training readiness

| Parameter | Before | After |
|---|---|---|
| Security score | 50 | 50 |
| Security badge | needs_attention | needs_attention |
| Training completion rate | 0 percent | 100 percent |
| Achievement | training_pending | security_progress |
| Required incomplete count | 6 | 0 |
| Training approval readiness | false | true |
| Persisted completions | 0 | 6 |
| Completion audit events | 0 | 6 |

The unchanged security score and badge are expected.

Training completion alone does not remediate unresolved
application security controls.

The application did not receive an unearned secure_builder
achievement.

Training readiness does not represent overall deployment
approval or clearance of other mandatory governance gates.

## Step 178B evidence identifiers

- Application ID:
  `d9aa249f-aa74-4da4-a52f-56043ad30712`

- Disposable database:
  `lcnc_lo1_test_lo6_22d9a828865b`

- First verified completion ID:
  `6e855d88-5922-4c12-98dd-240666e26f66`

- First verified completion audit event ID:
  `74166ee1-7be1-4b1e-86c2-3628d162e1d8`

- Completion type: `self_attested`
- Persisted completion count: 6
- Persisted completion event count: 6
- Duplicate completion prevented: true
- Final execution result: PASS

Each completion event was verified against its associated
assignment, module, owner identity, authenticated credential
identifier and completion type.

The disposable database was used for acceptance testing.
These identifiers are historical verification references,
not records claimed to remain in the operational database.

## Source correspondence

The operator verified source-to-image correspondence for
main.py, training.py, citizen_guidance.py and owner_context.py.

The following SHA-256 values identify repository files at
the verified source checkpoint when this report was recorded.

| Source file | SHA-256 |
|---|---|
| `governance-api/app/main.py` | `d84757166d01a98721db847ea4486a825917b83539dcd2033df85070e3805008` |
| `governance-api/app/training.py` | `95edc56aae0560f7ad5a85b99c5d651887b26ce96179ed4427ba678f6fd00700` |
| `governance-api/app/citizen_guidance.py` | `5ca40fa8c52f16f25306eb50e2b96631822815480d6af675de993f6a3afe3c5a` |
| `governance-api/app/owner_context.py` | `c5f97e0ed643092671b65b4139394ba126f186374675ee71aaae49c574086835` |
| `database/init.sql` | `4d5e6d23dea9f88f9e6cd259d34998c851ae9ee04ba0edeaac194d77ff270edf` |
| `database/migrations/016_training_assignments.sql` | `5086739c38c3fbf461c87c74763bc1d6f7ebd0939ff30b46642a5221e023c93d` |
| `database/migrations/022_owner_context_classification.sql` | `b88b5f011850f40413dd0163b3ea41c81998d4f9fd34144f4ae847a5992e02ca` |
| `tests/test_lo6_training_security.py` | `f148f36cc02de11db52d742cd8f97ae70371ce7da30d44ede7f95e5dd48840a3` |
| `tests/test_lo6_training_assignments_auth.py` | `dcce342a1de78bb06aab4f981b902ddbf13fc14a9e14c1d9f8876538278adf2e` |
| `tests/test_lo6_gamification_awards.py` | `bcedb6be7439c25aa91af14045d78b0eb99fa14a94b3bb8e3b7766e140467bbf` |

## Scope and remaining acceptance

LO6.1:

- Authenticated API and PostgreSQL lifecycle: PASS.
- Developer-facing browser delivery and completion:
  verification remaining.
- Operational deployment correspondence:
  verification remaining.

LO6.2:

- Existing secure development guidelines and enforcement
  evidence remain applicable.
- This report does not replace or extend the earlier
  LO6.2 enforcement test results.

LO6.3:

- Backend security_progress achievement transition: PASS.
- Prevention of an unearned secure_builder award: PASS.
- Developer-facing achievement visibility:
  verification remaining.
- Positive secure_builder conditions remain covered by
  earlier regression tests; this execution did not exercise
  a fully compliant application earning that achievement.

Completion is self-attested. It is not independent proof
of learning, examination performance or course attendance.

This report is a consolidated summary of observed terminal
results, not a raw database export or independently
signed execution receipt.

No production database writes, operational container changes,
application code changes or deployments were performed.

Temporary environment cleanup was invoked and Step 178B
reported successful temporary network removal.

Final LO6 and CR-002 acceptance remain pending.
