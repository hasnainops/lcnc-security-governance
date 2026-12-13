# CR-002 — LO6 Developer-Facing Browser Acceptance

## Verification metadata

- Recorded at: 2026-11-24T04:42:20.275223+00:00
- Verified implementation: `44a1da5b2cf5d6f53ef91f86382a1bdd051aa1c8`
- Previous evidence checkpoint: `b7b4ac7`
- Acceptance steps: 180A through 180E
- Application ID: `a6c13c78-cae4-4a38-9560-19105763c290`
- Environment: disposable PostgreSQL, Governance API and Governance Portal
- Portal exposure: localhost only
- Browser: Safari
- Evidence basis: operator interaction, screenshots and PostgreSQL receipt
- Interface acceptance: PASS
- Operational deployment acceptance: Pending
- Final LO6 acceptance: Pending

## Evidence sequence

### Step 180A — Isolated environment

The disposable database and application services were initialized.
The portal reverse proxy reached the isolated Governance API.

Served owner-context.html and owner-context.js matched the
repository source by SHA-256 comparison.

A synthetic application and temporary application-scoped owner
credential were created.

The training assignment function was invoked to establish the
controlled fixture. This does not independently establish
scheduled automation-trigger execution.

### Step 180B — Authenticated training delivery

The operator loaded the application-scoped credential.

The developer-facing interface displayed six required modules,
training guidance, deadlines and the initial security achievements.

An older credential associated with a different application was
rejected by the interface's credential-to-application check.

The correct credential enabled authenticated training retrieval.

The owner classification declaration was not required to access
or complete the training.

### Step 180C — Initial completion

The operator completed the first training module through the
browser.

Training completion changed from 0 of 6 to 1 of 6 (17 percent).

The displayed achievement changed from Training Pending to
Security Progress.

### Step 180D — Complete training lifecycle

The operator completed the remaining five modules through
the developer-facing interface.

The screenshots showed all six required modules completed,
100 percent training completion and zero outstanding training.

### Step 180E — Independent database verification

A read-only PostgreSQL inspection verified six completion
records, six completed assignments and six credential-linked
training completion events.

The authenticated API status agreed with the browser state.

Each event was linked to its assignment, module, verified
owner identity and credential identifier.

Completion kind: self_attested.

## Verified training modules

| Module | Status |
|---|---|
| Data Classification for Citizen Apps | Completed |
| Secure Integration Practices | Completed |
| Secure Low-Code Development | Completed |
| DLP and Safe Data Sharing | Completed |
| Least Privilege and Access Control | Completed |
| Citizen App Governance Workflow | Completed |

## Verified state transitions

| Parameter | Initial | First completion | Final |
|---|---|---|---|
| Completed training | 0/6 | 1/6 | 6/6 |
| Completion rate | 0 percent | 17 percent | 100 percent |
| Outstanding training | 6 | 5 | 0 |
| Achievement | training_pending | security_progress | security_progress |
| Security score | 50 | 50 | 50 |
| Badge | needs_attention | needs_attention | needs_attention |
| Training gate readiness | false | Not independently queried | true |

The security score and badge remained unchanged because training
completion does not itself remediate application security controls.

An unearned secure_builder achievement was not awarded.

Training readiness is not overall deployment approval.

## Learning-objective evidence

### LO6.1

Authenticated developer-facing training delivery, instructions,
deadlines, self-attested completion and persisted audit attribution
were demonstrated successfully.

### LO6.2

The interface displayed secure development guidance concerning
classification, integration security, vulnerability remediation,
DLP, least privilege and governance workflows.

Enforcement evidence remains documented separately in the
existing LO6.2 regression and control-traceability records.

Displaying guidance is not itself proof of control enforcement.

### LO6.3

Developer-visible achievement progression and completion tracking
were demonstrated.

The interface correctly distinguished training progress from
application security posture.

The positive secure_builder case was not exercised in this
browser fixture.

## Evidence integrity

Machine-readable receipt:

`lo6-browser-acceptance-receipt.json`

SHA-256:

`9888d1e90659422d636b64a275f598ba8ac15e7d8968b3e73a0a6418d8addb15`

The receipt contains actual extracted records from the disposable
acceptance database.

The operator screenshots were reviewed during acceptance.
They are not embedded in this report or represented as committed
screenshot artifacts.

No credential token or forbidden secret field is included
in the preserved receipt.

## Scope and limitations

The fixture was synthetic and isolated from the operational MVP.

Training completion was self-attested and does not certify mastery.

This acceptance does not establish production-scale operation,
external certification or universal LCNC vendor coverage.

No operational database or container modifications were performed.

Operational deployment correspondence and final learning-objective
assurance review remain pending.
