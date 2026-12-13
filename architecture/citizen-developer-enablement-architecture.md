# LCNC Security Governance - Citizen Developer Enablement Architecture

## 1. Purpose and baseline

This document describes the implemented citizen developer
enablement, dynamic compliance, contextual guidance,
authenticated training and gamification architecture.

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Architecture checkpoint:
1096978dcf1532b2e9908102fdd969c6b5087a8f

Accepted LO6 implementation:
44a1da5b2cf5d6f53ef91f86382a1bdd051aa1c8

Scoped LO6 acceptance:
c527834e3d2674443838f2539793cfd2435cb953

STRIDE is the sole threat-modelling framework.

CAP-02 represents dynamic compliance.

CAP-06 represents owner context, guidance and training.

The six views elaborate WF-06 and the applicable
identity, database and governance approval boundaries.

No new runtime service, database table or enterprise
learning-management system is introduced.

## 2. CE-01 - End-to-end citizen developer enablement

```mermaid
flowchart TD

    APP["CMP-01 Appsmith citizen application"]
    DISC["CMP-02 Appsmith Discovery"]
    ROUTE["CMP-12 Governance API routing"]
    API["CMP-05 / CMP-11 Governance API"]

    DB[("CMP-03 Governance evidence")]

    COMP["CAP-02 Dynamic compliance"]
    GUIDE["CAP-06 Contextual guidance and scoring"]

    AUTO["Applicable governance orchestration"]
    ASSIGN["CAP-06 Required-training reconciliation"]

    PORTAL["CMP-07 Governance Portal"]
    OWNER["Application owner"]
    AUTH{"Applicable scoped owner identity verified?"}

    DENY["Reject unauthorized private operation"]
    COMPLETE["Authenticated completion operation"]
    PROGRESS["Subject-specific training status"]

    REVIEW["CMP-16 Governance Automation"]
    GATE{"Application-wide training gate satisfied?"}

    HOLD["Applicable approval remains blocked"]
    READY["Eligible for remaining approval checks"]

    DISC -->|"Metadata request"| APP
    APP -->|"Observed metadata"| DISC

    DISC --> ROUTE --> API
    API --> DB

    PORTAL -->|"Applicable API requests"| ROUTE
    API -->|"Applicable public and private responses via routing"| PORTAL

    API --> COMP
    DB -->|"Applicable evidence"| COMP

    COMP --> GUIDE
    GUIDE -->|"Guidance response within API"| API

    AUTO --> ASSIGN
    ASSIGN -->|"Obtain applicable recommendations"| GUIDE
    GUIDE -->|"Recommendation result"| ASSIGN
    ASSIGN --> DB

    OWNER -->|"Scoped credential for private operations"| PORTAL
    API -->|"Applicable private training request"| AUTH

    AUTH -->|"No"| DENY
    AUTH -->|"Verified completion request"| COMPLETE --> DB
    AUTH -->|"Verified status request"| PROGRESS

    DB --> PROGRESS
    PROGRESS --> API

    REVIEW --> GATE
    DB -->|"Required-training evidence"| GATE

    GATE -->|"No"| HOLD
    GATE -->|"Yes"| READY
```

CAP-02 and CAP-06 are capabilities implemented within
the Governance API, not independent network services.

The Governance Portal presents applicable public
application summaries and authenticated owner details.

Training assignment is integrated with the applicable
governance orchestration paths.

Guidance retrieval by itself does not establish that
an assignment was created.

The assignment operation invokes guidance generation
as part of its applicable reconciliation process.

The ordinary guidance request does not independently
trigger required-training assignment.

The Portal-to-API exchanges use the existing API
routing component.

The diagram abstracts internal API processing.
It does not imply that every Portal request traverses
the private owner-authentication branch.

Detailed endpoint authorization remains defined in
Section 8.

Completion does not automatically remediate the
underlying application security deficiency.

The training gate is only one of the applicable
approval and publication requirements.

## 3. CE-02 - Dynamic compliance assessment

```mermaid
flowchart TD

    APP[("Application inventory and current state")]
    SCAN[("Security scan and finding evidence")]
    TRANSFER[("Transfer evaluation and enforcement evidence")]
    ACCESS[("Access decision and proxy-denial evidence")]
    GOV[("Governance decisions and approval evidence")]

    EVAL["CAP-02 Evaluate applicable control evidence"]
    RELEASE["Applicable read-only release eligibility check"]

    CONTROLS["Seven individual control results"]
    AGG{"Any failed control?"}
    UNKNOWN{"Any not-assessed control?"}

    FAIL["Overall fail"]
    PENDING["Overall not_assessed"]
    PASS["Overall pass"]

    RESULT["Control summary, evidence and remediation"]

    MODE{"Applicable assessment entry point"}
    LIVE["Return evaluated result"]
    COMPARE{"Matching prior assessment reusable?"}
    REUSE["Return matching historical assessment"]
    INSERT["Persist new assessment"]
    SAVEOK{"Assessment persistence successful?"}
    ERROR["Assessment operation unsuccessful"]
    HISTORY[("Dynamic compliance assessment history")]
    STORED["Return newly persisted assessment result"]

    APP --> EVAL
    SCAN --> EVAL
    TRANSFER --> EVAL
    ACCESS --> EVAL
    GOV --> EVAL

    EVAL -->|"Where applicable"| RELEASE
    RELEASE -->|"Read-only eligibility result"| EVAL

    EVAL --> CONTROLS --> AGG

    AGG -->|"Yes"| FAIL --> RESULT
    AGG -->|"No"| UNKNOWN

    UNKNOWN -->|"Yes"| PENDING --> RESULT
    UNKNOWN -->|"No"| PASS --> RESULT

    RESULT --> MODE

    MODE -->|"Read-only evaluation"| LIVE
    MODE -->|"Explicit assessment"| INSERT
    MODE -->|"Assess if needed"| COMPARE

    COMPARE -->|"Yes"| REUSE
    COMPARE -->|"No"| INSERT

    INSERT --> SAVEOK

    SAVEOK -->|"No"| ERROR
    SAVEOK -->|"Yes"| HISTORY --> STORED
```

### Dynamic compliance control responsibilities

| Control | Responsibility | Evidence boundary |
|---|---|---|
| CTRL-01 | Accountable ownership | Application owner metadata |
| CTRL-02 | Established classification | Authoritative classification |
| CTRL-03 | Approved external integrations | Observed integration and approval evidence |
| CTRL-04 | Acceptable security scanning | Applicable current scan state and verdict |
| CTRL-05 | Sensitive-data egress protection | Applicable integration and verified transfer evidence |
| CTRL-06 | Access enforcement | Correlated verified publication-proxy denial evidence |
| CTRL-07 | Current governance decision | Applicable current governance and reviewed-release evidence |

Each control produces pass, fail or not_assessed.

An explicitly failed control takes precedence in the
aggregate compliance outcome.

If no control fails but a control remains not assessed,
the aggregate outcome remains not_assessed.

The overall result is pass only when the applicable
control evaluation satisfies all seven controls.

### Enforcement evidence boundaries

An access-policy decision alone does not establish
verified operation-level enforcement.

CTRL-06 uses the scoped verified proxy-denial evidence
contract rather than treating any OPA response as proof
of enforcement.

The inspected contract correlates the applicable
application, proxy service identity, publication-preflight
action, denial decision, policy version, HTTP 403 evidence,
registration state and classification.

The receipt must satisfy the applicable time-validity
conditions.

Missing, stale or contradictory evidence cannot
establish a verified enforcement pass.

CTRL-05 distinguishes unknown integration coverage,
applicable non-external cases and verified transfer
enforcement evidence.

A recorded transfer ALLOW alone does not establish
successful outbound execution.

For a known zero-external-integration case, CTRL-05
requires the applicable supporting integration metadata
before reporting external DLP as not applicable.

For applicable external integration cases, the
inspected logic examines the latest transfer record
and its correlated enforcement evidence.

A historical transfer evaluation is not universal
proof of current application-wide egress enforcement.

CTRL-07 has an applicable reviewed-release verification
path for current Appsmith governance evidence.

The read-only compliance verification does not create
a new publication receipt or commit an Appsmith release.

The implementation supports evaluation using an existing
database connection and applicable transaction isolation
for reviewed-release checks.

The reviewed-release helper applies to the specific
Appsmith SECURITY_REVIEW and pending_review state.

It can reuse the caller's database connection and
uses an applicable savepoint to isolate errors in
the optional review verification.

This avoids treating the compliance helper as a
second independent publication operation.

Successful release eligibility evaluation remains
distinct from native publication completion.

The historical LO2 acceptance must not be interpreted as
simultaneous permanent passage of all seven controls
for every application.

TM-21 is corrected in source and migration 029; final
deployment and receipt persistence require verification.

### Assessment persistence

Evaluation and persisted assessment history are distinct.

The explicit assessment paths can persist versioned
control results, summaries and assessment timestamps.

The assessment-if-needed implementation compares
applicable prior evidence and may reuse an existing
matching assessment.

A successful read-only evaluation is not independently
proof of a new persisted assessment.

Historical records are structured evidence, not an
immutable or independently retained audit ledger.

### Standards traceability

The existing secure development standard and compliance
mapping reference ISO/IEC 27001:2022, ISO/IEC 27002:2022
and OWASP ASVS 5.0 security topics.

These references establish conceptual control traceability.

They do not establish ISO certification or complete
OWASP ASVS verification.

STRIDE remains the sole threat-modelling framework.

## 4. CE-03 - Contextual security guidance and remediation

```mermaid
flowchart TD

    EVAL["Current dynamic compliance result"]
    INIT["Initialize empty recommendation list"]
    NEXT{"More control results?"}

    CONTROL["Evaluate next control result"]
    STATUS{"Control passed?"}

    OMIT["Skip passed control"]
    CATALOG{"Mapped training module exists?"}
    UNMAPPED["Skip unmapped control"]

    GUIDE["Module and secure development practices"]
    CONTEXT["Attach control status, evidence and remediation"]
    APPEND["Append recommendation"]

    RECS["Return guidance, score and recommendation list"]
    REQUIRED{"Recommendations present?"}

    EMPTY["No current recommended module"]
    OWNER["Present applicable guidance to citizen developer or owner"]
    REMEDIATE["Applicable configuration or development correction"]
    RESCAN["Applicable rediscovery, scan and governance reassessment"]

    EVAL --> INIT --> NEXT

    NEXT -->|"Yes"| CONTROL --> STATUS
    STATUS -->|"Yes"| OMIT --> NEXT
    STATUS -->|"No"| CATALOG

    CATALOG -->|"No"| UNMAPPED --> NEXT
    CATALOG -->|"Yes"| GUIDE --> CONTEXT --> APPEND --> NEXT

    NEXT -->|"No"| RECS --> REQUIRED

    REQUIRED -->|"No"| EMPTY
    REQUIRED -->|"Yes"| OWNER

    OWNER -.-> REMEDIATE
    REMEDIATE -.-> RESCAN
    RESCAN -.-> EVAL
```

The guidance implementation is deterministic.

It derives recommendations from the applicable
non-pass control results.

The recommendation contains the module identity,
title, practices, triggering control, control status,
evidence reason and remediation information.

The recommendation list may legitimately be empty.

An empty list does not prevent the API from returning
the current security score and compliance summary.

It also does not independently establish that historical
required assignments have already been reconciled.

Guidance is not generated by a language model.

Advisory ML results can influence upstream application
assessment but do not replace deterministic training
recommendation and scoring rules.

### Exact source-defined training catalog

| Control | Module identity | Module title | Practices |
|---|---|---|---:|
| CTRL-01 | `ownership-basics` | Application Ownership Basics | 3 |
| CTRL-02 | `data-classification` | Data Classification for Citizen Apps | 3 |
| CTRL-03 | `integration-security` | Secure Integration Practices | 3 |
| CTRL-04 | `secure-lcnc-development` | Secure Low-Code Development | 3 |
| CTRL-05 | `dlp-egress-protection` | DLP and Safe Data Sharing | 3 |
| CTRL-06 | `least-privilege-access` | Least Privilege and Access Control | 3 |
| CTRL-07 | `governance-workflow` | Citizen App Governance Workflow | 3 |

### Secure development practices

The following 21 practices are extracted directly
from the committed training catalog.

### CTRL-01 - Application Ownership Basics

1. Assign a named accountable owner.
2. Keep owner contact information current.
3. Define who approves security and business changes.

### CTRL-02 - Data Classification for Citizen Apps

1. Identify the most sensitive data handled by the app.
2. Classify data before enabling external integrations.
3. Escalate restricted or regulated data for review.

### CTRL-03 - Secure Integration Practices

1. Use only approved integrations and destinations.
2. Remove unused or unapproved connectors.
3. Use encrypted HTTPS connections for external services.

### CTRL-04 - Secure Low-Code Development

1. Resolve high-severity scanner findings before release.
2. Avoid embedded credentials in application configuration.
3. Rescan after security-relevant application changes.

### CTRL-05 - DLP and Safe Data Sharing

1. Route sensitive outbound transfers through the DLP gateway.
2. Do not send restricted data to external destinations without approval.
3. Use only the minimum data required for the business purpose.

### CTRL-06 - Least Privilege and Access Control

1. Request only the permissions required for the task.
2. Use role-based access rather than shared privileged accounts.
3. Route sensitive actions through the OPA authorization control.

### CTRL-07 - Citizen App Governance Workflow

1. Re-run governance after material application changes.
2. Resolve denied or stale controls before production use.
3. Keep risk, policy, and compliance evidence current.

### Guidance versus technical enforcement

The practices describe expected secure behavior.

They must not each be described as independently
implemented blocking controls.

Technical enforcement belongs to the applicable
scanner, OPA policy, release preflight, controlled
egress, access or approval operation.

The citizen developer or application owner must
perform applicable remediation.

Training completion is not a substitute for
configuration correction or renewed security evidence.

The secure development standard, guidance enforcement
crosswalk and historical acceptance documents retain
the detailed LO6.2 evidence boundaries.

## 5. CE-04 - Training assignment and authenticated completion

```mermaid
flowchart TD

    TRIGGER["Applicable automatic or authorized manual assignment"]
    REC["Build current guidance recommendations"]
    EXISTING["Load current owner and existing assignments"]
    RECON["Reconcile recommendations and assignments"]

    OBSOLETE["Outstanding assignment no longer recommended"]
    NOTREQUIRED["Set not_required and retain applicable event"]

    CURRENT["Recommended module"]
    STATE{"Existing assignment state"}

    NEW["Create required assignment with seven-day deadline"]
    RETAIN["Retain completed state and refresh trigger evidence"]
    REACTIVATE["Reactivate not_required with new deadline"]
    REFRESH["Refresh active assignment and retain existing deadline"]

    SAVE["Commit applicable assignment changes"]
    SAVEOK{"Assignment transaction successful?"}
    ASSIGNFAIL["Assignment operation unsuccessful"]

    DB[("Training assignments, completions and events")]

    OWNER["Application owner"]
    PORTAL["Owner training interface"]
    READOK{"Owner credential verified for private retrieval?"}
    PRIVATE["Return applicable private training content"]

    SUBMIT["Submit completion attestation"]
    AUTH{"Completion credential and current owner verified?"}
    DENY["Reject unauthorized operation"]

    MATCH{"Matching required assigned or overdue module?"}
    CONFLICT["Reject invalid or duplicate completion"]

    TX["Lock and persist completion, assignment update and event"]
    COMMIT{"Completion transaction committed?"}

    ERROR["Completion transaction unsuccessful"]
    STATUS["Refresh subject-specific training status"]
    STATUSOK{"Status refresh successful?"}

    RESULT["Return completion and updated status"]
    POSTERROR["Completion committed; subsequent response unsuccessful"]

    TRIGGER --> REC --> EXISTING --> RECON

    RECON -->|"Outstanding module no longer recommended"| OBSOLETE
    OBSOLETE --> NOTREQUIRED --> SAVE

    RECON -->|"Recommended module"| CURRENT --> STATE

    STATE -->|"No existing assignment"| NEW --> SAVE
    STATE -->|"Completed"| RETAIN --> SAVE
    STATE -->|"Not required"| REACTIVATE --> SAVE
    STATE -->|"Other outstanding state"| REFRESH --> SAVE

    RECON -->|"No applicable changes"| SAVE

    SAVE --> SAVEOK
    SAVEOK -->|"No"| ASSIGNFAIL
    SAVEOK -->|"Yes"| DB

    OWNER --> PORTAL --> READOK

    READOK -->|"No"| DENY
    READOK -->|"Yes"| PRIVATE
    DB -->|"Applicable subject-filtered evidence"| PRIVATE

    PRIVATE -->|"Owner chooses applicable module"| SUBMIT --> AUTH

    AUTH -->|"No"| DENY
    AUTH -->|"Yes"| MATCH

    MATCH -->|"No"| CONFLICT
    MATCH -->|"Yes"| TX --> COMMIT

    COMMIT -->|"No"| ERROR
    COMMIT -->|"Yes"| DB
    COMMIT -->|"Yes"| STATUS --> STATUSOK

    STATUSOK -->|"Yes"| RESULT
    STATUSOK -->|"No"| POSTERROR
```

The assignment reconciliation operates over both
current recommendations and existing assignments.

An application with no recommended module does not
necessarily receive a new assignment.

Existing outstanding assignments may instead be
reconciled to not_required.

### Assignment identity and lifecycle

Training assignments are unique by application and module.

Training completions are unique by application,
subject and module.

The assignment subject is the application's owner email.

The default training deadline is 7 days.

Missing owner identity produces an unassigned
required-training state.

The implemented assignment status vocabulary includes:

- assigned
- unassigned
- overdue
- completed
- not_required

Applicable new assignments and lifecycle changes
produce training event records.

An existing not_required assignment can be reactivated
when its module becomes recommended again.

New and reactivated assignments derive assigned or
unassigned state from the applicable owner email.

Reactivated assignments receive a new seven-day deadline.

Other outstanding assignments preserve their existing
deadline and are refreshed to assigned, overdue or
unassigned according to owner availability and time.

The completed-assignment branch retains its existing
subject and completed state while updating trigger
evidence.

The assignment reconciliation computes guidance before
its assignment-write transaction.

This does not establish an atomic snapshot of all
upstream compliance and ownership evidence.

The ordinary refresh branch can set an overdue state
without the same explicit event insertion performed
by the dedicated overdue-refresh operation.

Therefore complete event coverage for every possible
assignment state transition is not established.

The implementation can refresh overdue assignments.

This does not establish a separate guaranteed
training scheduler or notification delivery service.

### Owner authentication

The completion request is bound to the applicable
owner credential rather than an independently
trusted caller-supplied subject.

The credential digest is used for the applicable
database verification.

The completion transaction obtains the digest-related
advisory transaction lock and applicable application
row lock.

The verification checks the credential application,
expiry, revocation and current application owner.

The requested training subject must match the
verified owner email.

An unknown module or missing applicable assignment
does not establish successful completion.

Cross-application, expired, revoked and former-owner
credentials remain distinct rejection cases.

### Completion persistence

The completion path applies the applicable
assignment locking and validation.

Only a matching required assignment in assigned
or overdue state is eligible for completion.

The applicable application, verified owner email
and requested module must match.

The completion insert uses an upsert keyed by
application, subject and module.

The conditional assignment update must succeed
before the completion transaction can commit.

The training_completed event records the applicable
credential identity and self_attested completion kind.

The completion record and assignment event are
different evidence objects.

It persists the completion, assignment update
and lifecycle event within the completion transaction.

Successful persistence is distinct from the
subsequent status-refresh response.

A failure during a later status refresh must not
automatically be interpreted as rollback of the
already committed completion transaction.

The accepted completion method is authenticated
self-attestation.

The MVP does not independently verify that the owner
has mastered the training material.

An immediate repeat completion for an already completed
assignment is rejected because no matching active
required assignment remains.

The historical acceptance demonstrated HTTP 409
without duplicate completion records or events.

This must not be generalized into a claim that the
upsert can never update an existing completion timestamp
under any future reassignment lifecycle.

### Open lifecycle assurance concern

The inspected assignment reconciliation retains an
existing completed assignment and updates its trigger
evidence when that module remains recommended.

Assignment identity is application plus module,
whereas completion identity also includes subject.

Ownership changes therefore require targeted
lifecycle reconciliation.

The assurance question is whether an existing
completed application-level assignment can leave
the application-wide required-training gate satisfied
after ownership changes while the new owner has
no matching subject-specific completion.

This is a source-level lifecycle concern requiring
targeted confirmation.

It is not a confirmed runtime authorization bypass.

The relevant STRIDE scenarios are TM-20 and TM-23.

Carry the concern into Step 192 and resolve any
confirmed MVP requirement defect before Step 194.

The targeted assurance must distinguish:

1. A completed required module for the original owner.
2. A subsequent change of accountable owner.
3. Reconciliation while the same module remains recommended.
4. Former-owner credential rejection.
5. New-owner assignment and completion state.
6. Subject-specific readiness versus application-wide readiness.
7. The actual applicable governance approval gate.
8. Preservation of historical completion and event evidence.

The expected security requirement is that a genuinely
outstanding current-owner training obligation cannot
be silently satisfied by another subject's completion.

The assessment must establish the intended ownership
and reassignment contract before changing implementation.

If the suspected inconsistency is confirmed, the
remediation must preserve historical subject attribution,
prevent premature approval and allow legitimate
current-owner training completion.

Repeated recommendations, reactivation and overdue-event
coverage must also be considered in the same lifecycle
assurance review.

Do not close this concern using documentation checks
or historical acceptance from a different fixture.

No change to assignment or completion semantics is
made by this architecture documentation step.

## 6. CE-05 - Security scoring, badges and achievements

```mermaid
flowchart TD

    CONTROLS["Current compliance control results"]
    SCORE["Calculate deterministic security score"]

    BADGE["Apply score threshold"]
    LABEL["Gold, Silver, Bronze or Needs Attention"]

    REC["Current recommended module IDs"]
    DONE["Verified subject's completion records"]
    REQUIRED["Subject-specific outstanding required assignments"]

    RATE["Calculate recommended completion percentage"]
    AWARD{"Score 100, completion 100 and no active required assignments?"}

    BUILDER["secure_builder"]
    ANY{"Any recorded completion for subject?"}
    PROGRESS["security_progress"]
    PENDING["training_pending"]

    PRIVATE["Authenticated owner achievement view"]

    CONTROLS --> SCORE --> BADGE --> LABEL
    REC --> RATE
    DONE --> RATE

    SCORE --> AWARD
    RATE --> AWARD
    REQUIRED --> AWARD

    AWARD -->|"Yes"| BUILDER --> PRIVATE
    AWARD -->|"No"| ANY

    DONE --> ANY

    ANY -->|"Yes"| PROGRESS --> PRIVATE
    ANY -->|"No"| PENDING --> PRIVATE

    LABEL --> PRIVATE
```

### Exact score calculation

Each passed control contributes one point.

Each not_assessed control contributes half a point.

A failed control contributes zero points.

The score is rounded from:

100 * (passed + 0.5 * not_assessed) / total_controls

An empty control list returns zero.

The implemented dynamic assessment normally supplies
seven control results.

This security score is distinct from the deterministic
application risk score and ML anomaly assessment.

It is not a probability of compromise or formal
risk-acceptance decision.

### Source-defined badge thresholds

| Badge | Threshold |
|---|---|
| gold | Score at least 90 |
| silver | Score at least 75, below 90 |
| bronze | Score at least 60, below 75 |
| needs_attention | Score below 60 |

A not_assessed result can contribute score points
without establishing compliance passage.

Therefore a Gold badge cannot independently establish
that every compliance control passed.

### Source-defined completion rate

Recommended completion is based on the intersection
between the subject's completed module IDs and the
current recommended module IDs.

The completion percentage is rounded from:

100 * completed_recommended / recommended_count

If the recommendation set is empty, the completion
rate is defined as 100.

This empty-set behavior is not proof of a newly
completed training module.

### Source-defined achievement conditions

| Achievement | Required condition |
|---|---|
| secure_builder | Security score equals 100, completion rate equals 100 and no subject-specific active required assignments |
| security_progress | At least one recorded subject completion when Secure Builder conditions are not satisfied |
| training_pending | Neither of the preceding conditions is satisfied |

The achievement calculation is subject-specific.

It must not be substituted for the application-wide
approval gate.

### Historical acceptance example

The retained LO6 operational acceptance demonstrates
the transition from incomplete required training to
completed required training.

The accepted fixture had six applicable required modules.

The historical evidence includes six persisted completions
and six credential-linked completion events.

The training readiness changed from false to true.

The achievement progressed to security_progress.

The retained security score remained 50.

Training completion did not artificially improve the
underlying compliance score.

The positive Secure Builder branch is supported by
the applicable regression evidence.

The historical browser acceptance does not independently
establish that every possible achievement state was
demonstrated through the operational browser.

### Incentive limitations

Scores, badges and achievements provide deterministic
recognition of applicable security and training progress.

The MVP does not establish an enterprise reward-payment
system, organization-wide leaderboard or formal
professional security certification.

## 7. CE-06 - Training readiness and approval integration

```mermaid
flowchart TD

    GOV["Applicable current governance decision"]
    ASSIGN["Reconcile required training"]
    ASSIGNOK{"Required assignment operation successful?"}

    STALE["Applicable stale or unsuccessful routing state"]
    RETRY["Subsequent authorized governance retry"]

    ROUTE["Applicable approval routing"]
    ROUTEOK{"Routing operation successful?"}
    ROUTEFAIL["Routing unsuccessful; applicable retry required"]
    REQUESTOK{"Applicable human approval request available?"}
    NOREQUEST["No human approval progression through this path"]
    REQUEST["Current human approval request"]

    REVIEW["Applicable reviewer and current decision checks"]
    VALID{"Review operation eligible?"}
    REJECT["Reject invalid or unauthorized decision"]

    ACTION{"Requested human decision"}
    OTHER["Applicable reject or request-changes transition"]

    COUNT["Check application-wide outstanding required assignments"]
    GATE{"Required incomplete count equals zero?"}
    HOLD["Reject premature approval"]

    POLICY["Apply remaining mandatory governance restrictions"]
    ALLOW{"Approval requirements satisfied?"}
    BLOCK["Reject prohibited approval"]
    APPROVE["Persist applicable approval transition"]

    RELEASE["Independent publication eligibility checks"]

    GOV --> ASSIGN --> ASSIGNOK

    ASSIGNOK -->|"No"| STALE --> RETRY
    RETRY -.-> GOV

    ASSIGNOK -->|"Yes"| ROUTE --> ROUTEOK

    ROUTEOK -->|"No"| ROUTEFAIL
    ROUTEOK -->|"Yes"| REQUESTOK

    ROUTEFAIL -.->|"Applicable routing retry"| ROUTE

    REQUESTOK -->|"No"| NOREQUEST
    REQUESTOK -->|"Yes"| REQUEST

    REQUEST --> REVIEW --> VALID

    VALID -->|"No"| REJECT
    VALID -->|"Yes"| ACTION

    ACTION -->|"Reject or request changes"| OTHER
    ACTION -->|"Approve"| COUNT --> GATE

    GATE -->|"No"| HOLD
    GATE -->|"Yes"| POLICY --> ALLOW

    ALLOW -->|"No"| BLOCK
    ALLOW -->|"Yes"| APPROVE

    APPROVE -.-> RELEASE
```

The diagram describes applicable governance approval
responsibilities, not a complete replacement for WF-03.

A governance decision may already have been committed
before required-training assignment and approval routing.

In the applicable automatic path, an assignment failure
produces the documented stale and unsuccessful routing
boundary.

The assignment failure must not be treated as
successful training-aware approval routing.

The automatic path expects the applicable evaluated
assignment result before continuing to approval routing.

A successful assignment result does not mean that
all required training is complete.

Routing can subsequently fail independently.

Not every governance outcome establishes an eligible
human approval request.

The manual and automatic workflows retain their own
failure and retry contracts.

The diagram represents the applicable training-aware
approval responsibilities rather than asserting an
identical transaction sequence for every entry point.

### Application-wide gate

The application-wide gate counts required assignments
in assigned, overdue or unassigned state.

The gate is independent of a single owner's
subject-specific completion percentage.

The application-wide gate is evaluated from the
persisted required assignment states.

It does not directly require that every completed
assignment has a corresponding completion record
for the application's current owner.

This distinction motivates the retained ownership-change
assurance concern.

The private training-status approval_ready field is
computed from subject-filtered assignments.

It must not be used as a substitute for the
application-wide approval gate.

An unassigned required module can remain a blocker
even when it does not appear in a particular owner's
subject-filtered training status.

No outstanding required assignments does not
independently prove that current application
compliance, policy, reviewer or release requirements
have been satisfied.

### Approval and publication distinctions

| Mechanism | Authority |
|---|---|
| Guidance recommendation | Advisory remediation and training direction |
| Training completion | Verified owner self-attestation |
| Subject training readiness | Subject-specific status |
| Application training gate | Application-wide required-training readiness |
| Human approval | Applicable authorized governance lifecycle |
| Publication preflight | Independent current release eligibility |

The reviewer cannot override a mandatory governance
BLOCK merely because training is complete.

Publication still requires applicable current release
binding, review eligibility and mandatory policy checks.

The isolated native Appsmith acceptance remains a
separate enforcement boundary.

## 8. Portal and API access boundaries

The Governance Portal presents application summaries,
control evidence and guidance using the applicable
Governance API endpoints.

The six inspected compliance and guidance route
handlers do not establish a universal authenticated
API boundary.

The public training summary is intentionally narrower
than authenticated subject-specific training detail.

The public summary must not disclose private owner
completion history or credential information.

The authenticated training detail and completion paths
use the scoped owner identity contract.

Applicable private assignment and catalog retrieval
also require the implemented owner verification.

Manual assignment automation uses the applicable
security-administrator authorization boundary.

### Training API contract

The following paths are relative to
/applications/{application_id}/training.

| Method | Path suffix | Authorization and responsibility |
|---|---|---|
| GET | /status | Public read-only application-level incomplete required count |
| GET | /status/detail | Verified current owner; subject-specific status and achievements |
| GET | /assignments | Verified current owner; refresh and retrieve applicable subject-filtered assignments |
| GET | /catalog | Verified current owner; training catalog |
| POST | /complete | Verified owner; transactional completion of matching required assignment |
| POST | /automation/run | Verified security_admin; manual assignment reconciliation |

The public status route retains a subject_id request
parameter for compatibility but does not trust or
query it as a subject identity.

Its public result contains the application-level
required_incomplete_count.

It does not refresh overdue state.

Private assignment and status retrieval can refresh
overdue state before returning applicable results.

The assignment retrieval path performs applicable
application-level refresh and subsequently filters
the response to the verified owner.

The owner-authenticated read path verifies identity
before retrieving the applicable detail.

The completion path separately verifies identity
within its applicable transaction.

The read verification and subsequent status retrieval
do not establish one universally locked authorization
snapshot across every possible ownership change.

These are distinct API security contracts.

The catalog is also represented in the existing
public guidance recommendations where applicable;
owner authentication of the catalog endpoint does
not establish that all module guidance is private.

The existing owner-context browser implementation
handles credentials in memory for its current session.

It uses applicable request freshness and selection
generation safeguards to reduce stale-result display.

These safeguards do not establish enterprise browser
session isolation or complete concurrency assurance.

Credential expiry and revocation remain authoritative
server-side requirements.

The current UI does not establish a guaranteed
immediate client-side expiry timer.

## 9. Persistence and evidence ownership

| Data entity | Responsibility |
|---|---|
| applications | Current inventory, owner and application security state |
| application_owner_credentials | Scoped credential digest and validity |
| application_owner_contexts | Authenticated owner declaration evidence |
| dynamic_compliance_assessments | Historical control assessments |
| training_assignments | Application-module required-training lifecycle |
| training_completions | Subject-specific module completion |
| training_events | Assignment-linked lifecycle evidence |
| governance_decisions | Deterministic governance outcome |
| approval_requests | Applicable human review lifecycle |
| approval_events | Human approval transition evidence |

Governance API owns the applicable training and
guidance operations.

Governance Automation consumes the relevant
application-wide training gate evidence.

PostgreSQL constraints and application transactions
support consistency and accountability.

They do not independently establish immutable
training history or cryptographic non-repudiation.

## 10. Historical LO6 acceptance

The accepted LO6 implementation was deployed to
Governance API A/B and Governance Portal.

The closure record preserves the scoped functional
acceptance for LO6.1, LO6.2 and LO6.3.

Historical evidence includes:

| Evidence | Recorded result or boundary |
|---|---|
| Dedicated PostgreSQL governance handoff | 24 passed, zero failed or skipped |
| LO6.2 isolated regression | 109 passed, zero failed or skipped |
| LO6.2 database integration in that regression | Not enabled |
| Authenticated owner completion | Scoped API and PostgreSQL acceptance |
| Browser training delivery | Verified in Safari |
| Operational acceptance | 80 recorded checks |
| Persisted completions | Six |
| Credential-linked completion events | Six |
| Training readiness | False to true |

The 109-test isolated suite and 24-test PostgreSQL
suite have different verification boundaries.

The 80 operational checks must not be presented
as 80 independent HTTP test requests.

The retained operational acceptance comprises 52 HTTP
checks and 28 associated assertions.

The evidence demonstrates the accepted scoped fixture
behavior rather than universal lifecycle correctness.

The ownership-change concern identified during the
architecture review remains separately open.

The historical acceptance remains attributable to
its recorded implementation, fixtures and deployment.

No acceptance test has been repeated by this
architecture step.

## 11. STRIDE and trust-boundary traceability

| Threat | Enablement treatment |
|---|---|
| TM-01 | Distinguish public summaries from authenticated owner operations |
| TM-04 | Required-training and independent policy gates |
| TM-08 | Current governance and release evidence requirements |
| TM-15 | Structured completion and lifecycle evidence |
| TM-18 | Applicable reviewer identity and approval authority |
| TM-20 | Assignment, authenticated completion and application-wide readiness |
| TM-23 | Application-scoped credential and current owner verification |

| Boundary | Enablement significance |
|---|---|
| TB-01 | Public and authenticated user-facing operations |
| TB-03 | Governance API processing |
| TB-05 | PostgreSQL evidence and transaction boundaries |
| TB-06 | Upstream application evidence |
| TB-08 | Owner identity, training and human approval |
| TB-10 | Trusted local credential issuance |
| TB-11 | Separate native publication acceptance |

Existing shared threat and trust-boundary identities
are preserved.

TM-21 deployment verification remains outstanding.

The owner-change lifecycle concern is retained
under the applicable existing threats rather than
silently creating an unsupported closure verdict.

## 12. Learning-objective traceability

| Objective | Enablement architecture contribution |
|---|---|
| LO1 | Discovered application and classification evidence |
| LO2 | Dynamic compliance, configuration guidance and enforcement |
| LO3 | Training-aware governance and human approval |
| LO4 | Secure data handling and least-privilege practices |
| LO5 | Secure-development and credential-management practices |
| LO6 | Automated training, guidance and gamification |

### Official LO6 requirement mapping

| Requirement | Implemented responsibility |
|---|---|
| LO6.1 | Control-triggered assignment, authenticated training delivery and completion |
| LO6.2 | Secure development standard, contextual guidance and applicable enforcement |
| LO6.3 | Security scores, badges, achievements and authenticated progress |

These are architecture mappings.

The existing learning-objective assurance matrix
and retained acceptance artifacts remain authoritative
for demonstrated scope and remaining limitations.

## 13. Design justification and residual limitations

The enablement architecture connects security evidence
to actionable guidance and required training.

Deterministic rules make the recommendation and
achievement calculations explainable.

Scoped owner credentials reduce unauthorized
completion and subject impersonation.

Application-wide approval gating connects training
requirements to applicable governance enforcement.

The design avoids introducing an additional enterprise
learning-management system for the scoped MVP.

Remaining limitations include:

- Authenticated self-attestation rather than verified mastery.
- Application-owner identity rather than enterprise SSO.
- No guaranteed separate training notification scheduler.
- Subject-specific status distinct from application-wide gates.
- Ownership-change and repeated-recommendation lifecycle concerns.
- Advisory guidance not universally enforced per individual practice.
- No immutable or independently retained training ledger.
- No enterprise incentive-payment or certification system.

Confirmed defects affecting mandatory MVP acceptance
must be remediated and successfully revalidated.

Production-only limitations must remain separately
identified.

## 14. Exact source provenance

| Tracked source | SHA-256 |
|---|---|
| `compliance/evidence/CR-002-LO6-training-enablement-acceptance.md` | `193f767fbf8e9896374a1e64588f69177ce8d4ef42dd697fa1af91301b35795d` |
| `compliance/evidence/lo6-1-security-training-verification.md` | `9b373bb0348e30d32fa7404c2cb7a738f69ee1fdddc64416109e2b913664264d` |
| `compliance/evidence/lo6-2-enforcement-test-results.md` | `6aa747d83110d9871e1d0099840bab88f7566fd11e35ad0dc4caeb3b087c3635` |
| `compliance/evidence/lo6-2-guidance-enforcement-crosswalk.md` | `9d5dd0daf4e53f3bd2a9232afc70e56735f7724081432a42653614f7b9ee3496` |
| `compliance/evidence/lo6-authenticated-postgres-acceptance.md` | `8b550afb43506274700fa42234043653aa6dc6eb24657bfb7d85ab9fbe8e7738` |
| `compliance/evidence/lo6-browser-acceptance-receipt.json` | `9888d1e90659422d636b64a275f598ba8ac15e7d8968b3e73a0a6418d8addb15` |
| `compliance/evidence/lo6-browser-acceptance.md` | `ce6eb90775dbed1ee0bfe64fedb3514796fccc012b6afc897ae0deed5e729bd9` |
| `compliance/evidence/lo6-operational-acceptance-receipt.json` | `84db22b0a48a8af25e9572c44f64372ce423dbbd08c81b975a14f90ff9bf6763` |
| `compliance/guidance/lo6-2-citizen-developer-secure-practices.md` | `ad1243eeefc1fa35354b701e6fef1c9be0ec17565eb018611c5dc73b4c07d251` |
| `compliance/learning-objective-assurance-matrix.md` | `32161072d7b85420cc98ad5206080321a7bfadf26500ada40138b2ea90cd4d69` |
| `compliance/requirement-validation-matrix.md` | `0a9e4ae6a7c3a4b07150370c36088ae3fa6b349a1946358525ce2ee73817f406` |
| `database/migrations/011_dynamic_compliance_assessments.sql` | `0c6b17ee3148dbc75c3444c2d084d5d80f9ad82b131da943a1a8783fee429378` |
| `database/migrations/012_training_completions.sql` | `70e8ebbfbea742c8294ee458a33d17bd3d079c7eedbaa4ad415227b611bbcb6f` |
| `database/migrations/014_governance_approvals.sql` | `e996f72c5c699f0ede28fa57b81c5b8b447d5ea3b51cdd304d9e1b1f1905bb5a` |
| `database/migrations/016_training_assignments.sql` | `5086739c38c3fbf461c87c74763bc1d6f7ebd0939ff30b46642a5221e023c93d` |
| `database/migrations/022_owner_context_classification.sql` | `b88b5f011850f40413dd0163b3ea41c81998d4f9fd34144f4ae847a5992e02ca` |
| `governance-api/app/approval_automation.py` | `b9f71d52511fa28b5895c4f337dabd3a9962b00bd3d85f8faf19c6b3f72684de` |
| `governance-api/app/appsmith_publish.py` | `ce62866e9225e955d410ae109c69d76d957a4a1d08900295de1bdb181bb44aa4` |
| `governance-api/app/automatic_governance.py` | `47d801a712633dfd1aa4448cf50fdca64a02b09ecad03e3aeb1a7adddceedf81` |
| `governance-api/app/citizen_guidance.py` | `5ca40fa8c52f16f25306eb50e2b96631822815480d6af675de993f6a3afe3c5a` |
| `governance-api/app/compliance.py` | `6a70fef0e7fa744f1832b2618241bbaa8d4fc625eae2099fc1a648a415dffbd3` |
| `governance-api/app/compliance_assessment.py` | `5fc380314945bd6205660e59dbf62fea878853cc1816a8fd79bdd3ff9330557e` |
| `governance-api/app/dynamic_compliance.py` | `d041bd378eaf9c6a0da07d624f34a9c4bc6e858d3b2e75c97586d4d2346c1b4a` |
| `governance-api/app/main.py` | `d84757166d01a98721db847ea4486a825917b83539dcd2033df85070e3805008` |
| `governance-api/app/owner_context.py` | `c5f97e0ed643092671b65b4139394ba126f186374675ee71aaae49c574086835` |
| `governance-api/app/owner_context_routes.py` | `fbdfeea1264168a2321d3782ccf2512c56bd7fb027cc4bbdf7986b7102c6f2b0` |
| `governance-api/app/training.py` | `95edc56aae0560f7ad5a85b99c5d651887b26ce96179ed4427ba678f6fd00700` |
| `governance-api/app/workflow.py` | `468f068fcdcced2133f08b22dafbdf9bdc112a42c04dacafe283001aaf85c350` |
| `governance-api/tests/test_citizen_guidance.py` | `c6e4ef9a273bc25b4881823684750c6a19bdc66e8565d7e30f3c557f5a8700f0` |
| `governance-automation/app/main.py` | `dd74fb5e11846877263b966437ef91416bc662eea033e25f7af1b319cb5d96d1` |
| `governance-portal/app.js` | `8eb47653b4410dbb275a3f0d4e49c49be0dd22958e23b51e900b4e88e90198bf` |
| `governance-portal/index.html` | `435b1ea3a71056d42d7046193ea67910b2d63aeee681f5e27337336478e062aa` |
| `governance-portal/owner-context.css` | `ee29535c94e362cf381a58d4ea6658437c67f38a698a5b3477e58c0032434b4c` |
| `governance-portal/owner-context.html` | `85797e937e8aab8cc3255c8c380b83c518512f4932ff4cf84fcb75268ef366f7` |
| `governance-portal/owner-context.js` | `e47a64a7e16a5b68c2fdc4ea5676db746c6b09c9b6b0c7c149404282f6be46b1` |
| `governance/citizen-developer-security-standard.md` | `fc8b8809bb5545e1a94ea3a77983120b155789cb328db9e4e922f8b8d11f4c08` |
| `scripts/issue-owner-context-credential.py` | `ce3d4777587168a6c77e9c893114beeed9e044ba48dda83873b12c28fcd5e8c1` |
| `tests/test_lo2_compliance_control_states.py` | `5f1fa9d34ae20d7eae24a5d6b0cb2845a331b9a14f0cb07d0708cc678897393c` |
| `tests/test_lo2_compliance_enforcement.py` | `3188f31b4d1b945975032f8e0c5c8f0f9f3e147876d3a280a8ec407e8caed10f` |
| `tests/test_lo2_compliance_transaction_lifecycle.py` | `987e9a6e69ffebdb14f7f64f16c2865c9e202bd4954c3e2d30581c35c17fa7b4` |
| `tests/test_lo6_gamification_awards.py` | `bcedb6be7439c25aa91af14045d78b0eb99fa14a94b3bb8e3b7766e140467bbf` |
| `tests/test_lo6_training_assignments_auth.py` | `dcce342a1de78bb06aab4f981b902ddbf13fc14a9e14c1d9f8876538278adf2e` |
| `tests/test_lo6_training_automation_auth.py` | `1056aa4726a60dadc0950da57b2c6df5dc9dc89113c4e0f74d3391f891184873` |
| `tests/test_lo6_training_delivery_ui.py` | `6a1e0d0ec0dd0d1aec2728a2abc722566b53b9e6559f38ce5ea1bd4862a17ee1` |
| `tests/test_lo6_training_security.py` | `f148f36cc02de11db52d742cd8f97ae70371ce7da30d44ede7f95e5dd48840a3` |
| `tests/test_lo6_training_status_boundary.py` | `96b515181b4df629ef92e26ac651c2d24eba7edc855cb86a2924a0d82d2d157b` |
| `tests/test_lo6_workflow_fail_closed.py` | `567faba12fe9eca9ac32146ded87919878c695b07e27915dbaa4900bd28b7b92` |
| `tests/test_owner_context_portal.cjs` | `269a23e49b092505a7e73cfdbcdfeba2404d3fc6e2816f1b8f4c52b146fc26f1` |
| `tests/test_training_governance.py` | `233cfc4389bba273395326e4201fcd78a2cb9eeff109dd476530374f25bcf309` |

Source hashes identify the committed implementation
and evidence anchors inspected by this documentation
step.

They are not proof of newly executed runtime tests.

## 15. Implementation and evidence references

- ../compliance/evidence/CR-002-LO6-training-enablement-acceptance.md
- ../compliance/evidence/lo6-1-security-training-verification.md
- ../compliance/evidence/lo6-2-enforcement-test-results.md
- ../compliance/evidence/lo6-2-guidance-enforcement-crosswalk.md
- ../compliance/evidence/lo6-authenticated-postgres-acceptance.md
- ../compliance/evidence/lo6-browser-acceptance-receipt.json
- ../compliance/evidence/lo6-browser-acceptance.md
- ../compliance/evidence/lo6-operational-acceptance-receipt.json
- ../compliance/guidance/lo6-2-citizen-developer-secure-practices.md
- ../compliance/learning-objective-assurance-matrix.md
- ../compliance/requirement-validation-matrix.md
- ../database/migrations/011_dynamic_compliance_assessments.sql
- ../database/migrations/012_training_completions.sql
- ../database/migrations/014_governance_approvals.sql
- ../database/migrations/016_training_assignments.sql
- ../database/migrations/022_owner_context_classification.sql
- ../governance-api/app/approval_automation.py
- ../governance-api/app/appsmith_publish.py
- ../governance-api/app/automatic_governance.py
- ../governance-api/app/citizen_guidance.py
- ../governance-api/app/compliance.py
- ../governance-api/app/compliance_assessment.py
- ../governance-api/app/dynamic_compliance.py
- ../governance-api/app/main.py
- ../governance-api/app/owner_context.py
- ../governance-api/app/owner_context_routes.py
- ../governance-api/app/training.py
- ../governance-api/app/workflow.py
- ../governance-api/tests/test_citizen_guidance.py
- ../governance-automation/app/main.py
- ../governance-portal/app.js
- ../governance-portal/index.html
- ../governance-portal/owner-context.css
- ../governance-portal/owner-context.html
- ../governance-portal/owner-context.js
- ../governance/citizen-developer-security-standard.md
- ../scripts/issue-owner-context-credential.py
- ../tests/test_lo2_compliance_control_states.py
- ../tests/test_lo2_compliance_enforcement.py
- ../tests/test_lo2_compliance_transaction_lifecycle.py
- ../tests/test_lo6_gamification_awards.py
- ../tests/test_lo6_training_assignments_auth.py
- ../tests/test_lo6_training_automation_auth.py
- ../tests/test_lo6_training_delivery_ui.py
- ../tests/test_lo6_training_security.py
- ../tests/test_lo6_training_status_boundary.py
- ../tests/test_lo6_workflow_fail_closed.py
- ../tests/test_owner_context_portal.cjs
- ../tests/test_training_governance.py

Supporting architecture:

- architecture-reference-register.md
- governance-workflow.md
- security-architecture.md
- identity-access-architecture.md
- devsecops-architecture.md
- database-architecture.md
- data-flow-diagram.md
- threat-model.md

## 16. Remaining acceptance

- Final semantic review of the six enablement diagrams.
- Exact assignment, authentication and approval-gate reconciliation.
- Source traceability and final Mermaid rendering.
- Portfolio-wide architecture consistency.
- Targeted assurance of ownership-change lifecycle behavior.
- Remediation and successful regression for confirmed MVP defects.
- Existing open TM-21 assurance follow-through.

No application, database, credential, deployment or
learning-objective acceptance state is changed by
this architecture document.
