# LCNC Security Governance - Process and Workflow Architecture

## 1. Purpose and architectural baseline

This document describes the implemented operational workflows,
decision authorities, security enforcement conditions,
human accountability and evidence lifecycle of the scoped MVP.

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Master logical architecture:
d3e611fa2d3e2466d5275bee6fb78813bba96e0b

System architecture:
b884f7d4893824a2a15cb18072006f4dd826bc2d

Network architecture:
ed066bba55c1eb681b362da45fffa1dd056329cf

Data-flow and database architecture:
4dfa9b554b99f4f1ea3e3383b446c63bb2a0a779

All component and capability identities are inherited from
architecture-reference-register.md.

The workflows are derived from previously inspected implementation
and scoped acceptance evidence.

No new runtime acceptance is established by this document.

## 2. Workflow notation and execution scope

Process nodes describe operations or embedded responsibilities.

Decision diamonds describe conditional branches.

Arrows represent applicable execution or lifecycle transitions.

Dashed arrows identify conditional retries, remediation,
operator actions or separately qualified validation paths.

A workflow is not necessarily a single synchronous transaction.

Independent operations may persist evidence before a subsequent
operation fails.

The seven workflow views do not introduce additional deployed
services or change the seven-layer logical architecture.

## 3. WF-01 - Automated discovery and governance

```mermaid
flowchart TD

    START["Scheduled Appsmith discovery cycle"]
    ENUM["CMP-02 Enumerate workspaces and applications"]
    KNOWN{"Canonical application known?"}
    NEW["Create unregistered inventory record"]
    REFRESH["Refresh canonical metadata"]
    OBS["Collect and persist observation evidence"]

    ASSESS["Invoke applicable reassessment operations via CMP-12"]
    RISK["CMP-15 Deterministic risk assessment"]
    ML["CMP-04 Applicable anomaly and classification assessments"]
    SCAN["CMP-09 Security scanning"]
    COMP["CAP-02 Dynamic compliance assessment"]

    READY["Retain results and applicable pending or failed states"]
    AUTO["API automatic governance handoff"]
    LOCK["Lock application row and load latest observation"]
    FRESH{"Current Appsmith observation within 3 minutes?"}
    STALE["Mark governance stale and return pending"]
    POLICY["Reuse or refresh risk and evaluate current OPA policy"]
    VALID{"Valid mandatory policy response?"}
    ERROR["Abort evaluation and roll back transaction"]
    DECIDE["Apply decision precedence and evidence safeguards"]
    AGE{"Observation still current?"}
    BIND["Calculate decision fingerprint and source binding"]
    SAME{"Matching latest decision fingerprint?"}
    REUSE["Reuse existing decision"]
    SAVE["Persist policy and governance decision"]
    COMMIT["Update application state and commit"]
    TRAIN["Assign applicable required training"]
    ASSIGNED{"Training assignment succeeded?"}
    RETRY["Mark applicable governance state stale; routing pending"]
    ROUTE["CMP-16 Route approval or reuse existing request"]
    ROUTED{"Approval routing succeeded?"}
    ROUTEFAIL["Retain decision; routing unsuccessful or unavailable"]
    RESULT["Return decision and downstream operation status"]
    NEXT["Next scheduled discovery cycle"]

    START --> ENUM --> KNOWN
    KNOWN -->|"No"| NEW --> OBS
    KNOWN -->|"Yes"| REFRESH --> OBS

    OBS --> ASSESS
    ASSESS --> RISK --> READY
    ASSESS --> ML --> READY
    ASSESS --> SCAN --> READY
    ASSESS --> COMP --> READY

    READY --> AUTO --> LOCK --> FRESH

    FRESH -->|"No"| STALE --> NEXT
    FRESH -->|"Yes"| POLICY --> VALID

    VALID -->|"No"| ERROR --> NEXT
    VALID -->|"Yes"| DECIDE --> AGE

    AGE -->|"No"| ERROR
    AGE -->|"Yes"| BIND --> SAME

    SAME -->|"Yes"| REUSE --> COMMIT
    SAME -->|"No"| SAVE --> COMMIT

    COMMIT --> TRAIN --> ASSIGNED
    ASSIGNED -->|"No"| RETRY --> NEXT
    ASSIGNED -->|"Yes"| ROUTE --> ROUTED
    ROUTED -->|"Yes"| RESULT --> NEXT
    ROUTED -->|"No"| ROUTEFAIL --> NEXT

    NEXT -.-> START

    classDef ai fill:#ede9fe,stroke:#7c3aed,color:#3b0764
    classDef warning fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef failure fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef success fill:#dcfce7,stroke:#15803d,color:#14532d

    class ML ai
    class STALE,RETRY,ROUTEFAIL warning
    class ERROR failure
    class COMMIT,RESULT success
```

### Discovery and assessment responsibilities

Continuous Appsmith Discovery performs deterministic
enumeration and canonical inventory reconciliation.

An unregistered application is not automatically an
ML-confirmed Shadow IT candidate.

The discovery worker calls applicable Governance API operations.

It does not directly invoke the ML service.

The assessment fan-out represents independent processing
responsibilities and evidence requirements.

It does not establish parallel execution or a common prerequisite
for every assessment.

Temporal anomaly assessment requires supported historical
coverage and complete applicable features.

Snapshot anomaly assessment uses supported current-state evidence.

Missing temporal history is not fabricated.

Classification assessment produces advisory classification,
confidence and applicable review requirements.

The deterministic security scanner evaluates its eleven rules.

Missing ML evidence does not automatically prevent every
other security assessment from being attempted.

Enterprise Discovery is a distinct ingestion workflow.

It may invoke ML Analytics directly and persist the assessed
enterprise event before handing it to Governance API.

Potential Shadow IT identification combines applicable
unregistered, authorization and anomaly conditions.

The Appsmith automatic governance handoff is scoped to Appsmith.
The diagram does not imply equivalent automatic publication
authorization for every enterprise event source.

### Automatic governance transaction boundary

The automatic handoff locks the application row.

This serializes applicable competing updates across API replicas.

The current Appsmith observation must be within the implemented
three-minute freshness window and must not be future-dated.

Unavailable or stale observation evidence results in pending
processing and stale application governance state.

Risk assessment may be reused or refreshed.

OPA is consulted on each automatic evaluation cycle.

A policy dependency failure raises an error and rolls back
the applicable evaluation transaction.

It does not generate a new automatic approval.

An explicit valid policy denial produces BLOCK.

The base decision precedence is documented in:

diagrams/03-governance-decision-flow.md

The automatic path additionally evaluates collection completeness,
current classification and anomaly assessment, authoritative
classification and successful security scanning.

When policy permits but applicable evidence is incomplete,
the automatic path selects SECURITY_REVIEW.

The observation age is checked again before decision persistence.

The decision fingerprint includes applicable decision inputs,
policy and governance outcome.

Where verified native release evidence exists, the decision
binding also includes applicable release-manifest identity
and digest.

Legacy discovery evidence may support inventory governance
without establishing native publication eligibility.

A matching latest decision fingerprint permits reuse.

Otherwise, the applicable new policy and governance decision
records are persisted.

### Post-commit responsibilities

Governance decision persistence occurs before downstream
training assignment and approval routing.

If required-training assignment returns assignment_error,
the automatic path marks the applicable governance state stale
and leaves approval routing pending.

Subsequent evaluation can reuse applicable decision evidence
and retry the downstream operations.

Approval routing can fail independently of decision persistence.

A later scheduled evaluation may reuse the matching governance
decision and retry the downstream routing operation.

A routing failure does not necessarily roll back the previously
committed governance decision.

The retry relationship describes the implemented scheduled
processing path, not a guaranteed delivery or recovery SLA.

A persisted governance decision alone does not establish that
training assignment or approval routing succeeded.

Manual governance entry points do not automatically inherit
every transaction and evidence safeguard of this automatic path.

## 4. WF-02 - Controlled application publication

```mermaid
flowchart TD

    USER["Appsmith operation request"]
    PROXY["CMP-13 Appsmith Caddy proxy"]
    PRE["CAP-03 API preflight via CMP-12"]
    TARGET{"Applicable request-path classification?"}

    INVALID["Reject prohibited or ambiguous request"]
    ORDINARY["Ordinary request preflight response"]
    LOAD["Lock unique Appsmith application and load current evidence"]
    FOUND{"Unique discovered application?"}
    POLICY["Evaluate current governance policy"]
    AUTH{"Policy and dependency response valid?"}
    MATCH["Evaluate automatic or eligible reviewed release binding"]
    CHECK["Evaluate release evidence, observation, training and publish policy"]
    ALLOW{"All mandatory requirements satisfied?"}
    DENY["Return denial and retain applicable evaluation evidence"]
    UNAVAILABLE["Return preflight unavailable"]
    RECEIPT["Persist applicable allow evaluation"]
    DIGEST{"Required approved release digest available?"}
    PASS["Return protected preflight permission"]
    FORWARD["Proxy conditionally forwards permitted request"]
    NATIVE["CMP-01 Stock Appsmith native authorization and handling"]
    END["Native response; commit not established by preflight"]

    USER --> PROXY --> PRE --> TARGET

    TARGET -->|"Prohibited or ambiguous"| INVALID
    TARGET -->|"Ordinary permitted path"| ORDINARY --> FORWARD
    TARGET -->|"Protected publication"| LOAD --> FOUND

    FOUND -->|"No"| DENY
    FOUND -->|"Yes"| POLICY --> AUTH

    AUTH -->|"Unavailable or invalid"| UNAVAILABLE
    AUTH -->|"Valid"| MATCH

    MATCH -->|"Binding result"| CHECK --> ALLOW

    ALLOW -->|"No"| DENY
    ALLOW -->|"Yes"| RECEIPT --> DIGEST

    DIGEST -->|"No"| UNAVAILABLE
    DIGEST -->|"Yes"| PASS --> FORWARD

    FORWARD --> NATIVE --> END

    classDef success fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef failure fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef warning fill:#fef3c7,stroke:#b45309,color:#78350f

    class DENY,INVALID failure
    class UNAVAILABLE warning
    class PASS success
```

### Operational proxy enforcement

The Appsmith proxy invokes the Governance API preflight adapter.

The adapter distinguishes ordinary request paths, protected
publication and prohibited or ambiguous request paths.

The canonical protected publication request is the scoped
Appsmith manual publish operation.

The Governance API checks observed configuration and current
governance evidence.

The protected path requires a unique discovered application.

Applicable source evidence, current observation freshness,
decision fingerprint and release digest must match.

The current observation must satisfy the implemented
three-minute freshness window.

Freshness is checked again after applicable policy calls.

The release-binding validation requires the implemented
low-risk condition and matching current governance state.

A low risk score alone does not establish publication
eligibility.

Legacy inventory-governance evidence without the required
native release-manifest binding is insufficient.

Current governance policy must permit the operation.

The applicable publication policy is evaluated independently.

Mandatory evidence and training requirements remain enforced
by application logic in addition to policy evaluation.

Failure to satisfy a mandatory requirement denies publication.

Unavailable dependencies or invalid policy responses do not
constitute successful publication authorization.

Applicable evaluation receipts are retained in access_decisions.

Not every early rejection produces a database receipt.

The recorded preflight decision is distinct from independently
verified proxy denial evidence.

### Eligible reviewed publication

Automatic clearance and reviewed-release eligibility are
different authorization paths.

The eligible reviewed path is limited to the implemented
classification-review resolution.

It requires the applicable assessed non-anomalous state,
assessed classification, approved Security/GRC review,
matching application and decision identity, reviewer evidence,
release binding and mandatory policy conditions.

An approved business review alone is not sufficient.

Human review cannot override mandatory governance policy denial.

The original governance decision remains SECURITY_REVIEW
in the historical evidence.

Required training remains an independent publication gate.

### Separately validated native release guard

CAP-13 belongs to the isolated patched Appsmith environment.

Accepted isolated native source checkpoint:
c43614b584bb708c0873110d6383c2df3ab2af56

The isolated native implementation obtains the approved digest
and checks the applicable actual release operation.

The native acceptance includes scoped release comparison and
rejection or rollback behavior.

This is separate from the operational stock Appsmith deployment.

The operational preflight does not establish atomic commitment
of the live Appsmith draft.

Stock Appsmith release-manifest capability and universal native
publication enforcement must not be inferred from the proxy.

See the isolated acceptance-boundary view in:

diagrams/01-executive-architecture.md

## 5. WF-03 - Human approval and escalation

```mermaid
flowchart TD

    START["Persisted governance outcome"]
    ROUTE{"Governance outcome"}
    A["AUTO_APPROVE: human confirmation, 24h"]
    B["BUSINESS_REVIEW: business review, 24h"]
    S["SECURITY_REVIEW: security review, 8h"]
    X["BLOCK: remediation review, 4h"]

    REQUEST["Create or reuse approval request"]
    WAIT["Pending approval lifecycle"]
    SLA{"Pending, overdue and escalation level zero?"}
    ESC["Lock application, recheck eligibility and escalate"]
    ESCALATED["Escalated request; updated role and event"]
    INPUT["Applicable human decision"]
    VALID{"Current request and applicable authority valid?"}
    INVALID["Reject invalid decision"]
    TYPE{"Human decision"}

    BLOCK{"Mandatory BLOCK outcome?"}
    DENIED["Reject attempted block override"]
    TRAIN{"Applicable required training complete?"}
    PENDING["Approval remains unavailable"]
    APPROVED["Persist approved request and decision event"]
    REJECT["Persist rejection"]
    CHANGE["Persist request for changes"]
    REMEDIATE["Remediation and subsequent reassessment"]

    START --> ROUTE
    ROUTE --> A --> REQUEST
    ROUTE --> B --> REQUEST
    ROUTE --> S --> REQUEST
    ROUTE --> X --> REQUEST

    REQUEST --> WAIT

    WAIT --> SLA
    SLA -->|"Yes"| ESC --> ESCALATED
    SLA -->|"No"| WAIT

    WAIT --> INPUT
    ESCALATED --> INPUT
    INPUT --> VALID

    VALID -->|"No"| INVALID
    VALID -->|"Yes"| TYPE

    TYPE -->|"Approve"| BLOCK
    TYPE -->|"Reject"| REJECT --> REMEDIATE
    TYPE -->|"Request changes"| CHANGE --> REMEDIATE

    BLOCK -->|"Yes"| DENIED
    BLOCK -->|"No"| TRAIN

    TRAIN -->|"No"| PENDING
    TRAIN -->|"Yes"| APPROVED

    REMEDIATE -.-> START

    classDef success fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef failure fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef review fill:#fef3c7,stroke:#b45309,color:#78350f

    class APPROVED success
    class X,DENIED,INVALID,REJECT failure
    class A,B,S,ESC,ESCALATED,PENDING,CHANGE review
```

### Routing and deadlines

| Governance outcome | Route type | Initial deadline |
|---|---|---|
| AUTO_APPROVE | human_confirmation | 24 hours |
| BUSINESS_REVIEW | business_review | 24 hours |
| SECURITY_REVIEW | security_review | 8 hours |
| BLOCK | security_remediation_review | 4 hours |

CMP-16 Governance Automation owns the approval lifecycle.

A governance decision can have at most one approval request.

The approval request has a separate lifecycle from the
governance decision itself.

AUTO_APPROVE has automatic decision status completed.

Its subsequent human confirmation is an independent workflow
created when routing succeeds.

Completed human confirmation is not universally required by
the implemented automatic publication eligibility path.

Escalation applies to eligible overdue pending requests.

The implemented eligibility condition includes pending status,
an expired due_at timestamp and escalation_level equal to zero.

The escalation operation obtains the applicable application
review lock and rechecks request eligibility.

Successful escalation sets status to escalated and
escalation_level to one, and records an escalation event.

The applicable role transitions are:

| Initial route | Escalated required role |
|---|---|
| Human confirmation | Business Unit Approver |
| Business review | Business Unit Approver |
| Security review | Senior Security/GRC Reviewer |
| Security remediation review | Senior Security/GRC Reviewer |

Escalated requests remain subject to applicable human decision
and authority requirements.

Escalation does not remove mandatory policy restrictions
or required training gates.

The implemented escalation mechanism is not a claim of
unlimited escalation levels or enterprise notification delivery.

Applicable security review authority is verified through Vault.

Ordinary and senior security reviewer authority remain
distinct where applicable.

Business-owner workflow identity must not be represented
as equivalent to enterprise federated authentication.

Approval, rejection and requests for changes are distinct.

Mandatory BLOCK cannot be overridden by human approval.

Applicable required training must be satisfied before approval.

A persisted approved request does not independently establish
publication authorization or release commitment.

## 6. WF-04 - RBAC and JIT privilege lifecycle

```mermaid
flowchart TD

    REQUEST["Scoped privilege request"]
    VALIDATE["CMP-16 Validate request and applicable scope"]
    VALID{"Valid request?"}
    REJECT["Reject invalid request"]
    PENDING["Persist pending request and event"]
    REVIEW["Applicable privilege reviewer decision"]
    DECISION{"Approved under applicable requirements?"}
    NO["Persist applicable non-approval result"]
    GRANT["Persist scoped time-limited grant"]

    ACTION["Requested governance API action"]
    IDENTITY["Validate applicable bearer identity"]
    IDOK{"Valid identity?"}
    CONTEXT["Load application and applicable active-grant context"]
    OPA["CMP-06 Evaluate RBAC and JIT policy"]
    PERMIT{"Valid policy allows action?"}
    DENIED["Reject or fail closed"]
    RESULT["Return authorization decision"]
    OPERATION["Applicable enforcement boundary"]
    EXEC["Proceed only under operation-specific requirements"]

    EXPIRE["Grant expiration"]
    REVOKE["Authorized revocation"]
    INACTIVE["Update grant state and lifecycle evidence"]

    REQUEST --> VALIDATE --> VALID
    VALID -->|"No"| REJECT
    VALID -->|"Yes"| PENDING --> REVIEW --> DECISION
    DECISION -->|"No"| NO
    DECISION -->|"Yes"| GRANT

    ACTION --> IDENTITY --> IDOK
    IDOK -->|"No"| DENIED
    IDOK -->|"Yes"| CONTEXT --> OPA --> PERMIT

    GRANT -.->|"Applicable active grant"| CONTEXT

    PERMIT -->|"No or unavailable"| DENIED
    PERMIT -->|"Yes"| RESULT --> OPERATION --> EXEC

    GRANT --> EXPIRE --> INACTIVE
    GRANT --> REVOKE --> INACTIVE

    classDef success fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef failure fill:#fee2e2,stroke:#dc2626,color:#7f1d1d

    class GRANT,RESULT success
    class REJECT,DENIED failure
```

CAP-07 JIT lifecycle is embedded within Governance Automation.

CAP-05 access evaluation is embedded within Governance API.

The request and grant lifecycle is not an independent
authorization override for OPA.

Temporary grant duration is bounded by the implemented
5-to-480-minute request contract.

Applicable grant matching includes application, subject,
requested action, active state and validity time.

The Governance API obtains grant context from Automation
and passes the applicable facts into OPA.

There is no independent JIT-to-OPA service connection.

Registration, sensitivity, role and applicable policy
restrictions remain enforceable.

Grant presence does not independently guarantee action permission.

The access decision is distinct from actual operation execution.

Expiration can invalidate eligibility independently of whether
the background lifecycle update has completed.

The expiry worker and revocation processing produce applicable
grant lifecycle evidence.

The existing application policy is not universal middleware for
every endpoint or native Appsmith operation.

Detailed Vault authentication, reviewer identity and privilege
limitations will be reconciled in Step 190G.

## 7. WF-05 - DevSecOps validation and acceptance

```mermaid
flowchart TD

    CHANGE["Source or dependency change"]
    GIT["Version-controlled candidate"]
    TRIGGER["Applicable CI workflow trigger"]
    TEST["Applicable regression and configuration tests"]
    POLICY["Applicable OPA validation"]
    SCAN["Applicable security and vulnerability scans"]
    GATE{"Required checks passed?"}

    FAIL["Retain failure evidence; remediate candidate"]
    PASS["Retain successful validation evidence"]

    IMAGE{"Scoped image acceptance workflow selected?"}
    BUILD["Build exact candidate image"]
    IMAGE_SCAN["Scan candidate image"]
    IMAGE_GATE{"Required vulnerability gate passed?"}
    ARTIFACT["Retain exact image artifact and evidence"]
    REVIEW{"Isolated acceptance requested and authorized?"}
    HOLD["Retain candidate without isolated deployment"]
    ISOLATED["Validate isolated candidate image"]
    ACCEPT["Retain scoped acceptance result"]

    OPERATOR["Explicit operational acceptance decision"]
    DEPLOY["Separately authorized deployment operation"]

    CHANGE --> GIT --> TRIGGER
    TRIGGER --> TEST --> POLICY --> SCAN --> GATE

    GATE -->|"No"| FAIL
    GATE -->|"Yes"| PASS

    PASS --> IMAGE

    IMAGE -.->|"No; validation evidence only"| OPERATOR
    IMAGE -->|"Yes"| BUILD --> IMAGE_SCAN --> IMAGE_GATE

    IMAGE_GATE -->|"No"| FAIL
    IMAGE_GATE -->|"Yes"| ARTIFACT --> REVIEW
    REVIEW -->|"No"| HOLD
    REVIEW -->|"Yes"| ISOLATED --> ACCEPT

    ACCEPT -.-> OPERATOR
    OPERATOR -.-> DEPLOY

    FAIL -.-> CHANGE

    classDef failure fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef success fill:#dcfce7,stroke:#15803d,color:#14532d

    class FAIL failure
    class PASS,ACCEPT success
```

CAP-12 represents the existing CI and software-validation
capabilities.

The workflow is a generalized decomposition of the applicable
tracked GitHub Actions workflows.

Not every workflow runs every depicted check.

The existing implementation includes applicable pytest,
OPA validation, Trivy scanning, Compose validation,
OWASP ZAP and dependency-update automation.

The scoped Objective 15 image-validation workflow
retains candidate artifact and scan provenance.

Its reviewer-controlled isolated deployment validation
is distinct from operational MVP deployment.

Successful CI does not automatically deploy the candidate
to the local operational environment.

CMP-20 SonarQube is separately deployed analysis tooling.

Its runtime presence does not establish a current mandatory
GitHub Actions quality gate.

Historical accepted scan results remain attributable to
their corresponding source and image provenance.

Outstanding dependency upgrades, portable image packaging
and remaining supply-chain limitations remain open.

Detailed workflow triggers and security-gate contracts
will be reconciled in Step 190H.

## 8. WF-06 - Citizen developer enablement

```mermaid
flowchart TD

    EVIDENCE["Applicable governance and compliance evidence"]
    CONTROL["CAP-02 Evaluate seven dynamic controls"]
    STATUS{"Applicable control status"}
    PASS["Pass evidence"]
    FAIL["Failed control evidence"]
    UNKNOWN["Not-assessed evidence"]

    GUIDANCE["CAP-06 Generate deterministic guidance and score"]
    ASSIGN["Map applicable non-pass controls to training"]
    OWNER{"Accountable owner available?"}
    UNASSIGNED["Retain applicable unassigned training state"]
    ACTIVE["Create or refresh required assignment"]
    PORTAL["CMP-07 Present applicable guidance and training"]

    SUBMIT["Owner submits completion attestation"]
    AUTH{"Valid scoped owner credential and current ownership?"}
    INVALID["Reject unauthorized completion"]
    CURRENT{"Active required assignment matches?"}
    CONFLICT["Reject invalid or duplicate completion"]
    SAVE["Persist completion, assignment update and event"]
    READINESS["Recalculate applicable training readiness"]
    GATE{"All applicable required training complete?"}
    PENDING["Training approval gate remains unsatisfied"]
    READY["Training gate satisfied"]

    EVIDENCE --> CONTROL --> STATUS

    STATUS -->|"Pass"| PASS --> GUIDANCE
    STATUS -->|"Fail"| FAIL --> GUIDANCE
    STATUS -->|"Not assessed"| UNKNOWN --> GUIDANCE

    GUIDANCE --> ASSIGN --> OWNER
    OWNER -->|"No"| UNASSIGNED --> PORTAL
    OWNER -->|"Yes"| ACTIVE --> PORTAL

    PORTAL --> SUBMIT --> AUTH
    AUTH -->|"No"| INVALID
    AUTH -->|"Yes"| CURRENT

    CURRENT -->|"No"| CONFLICT
    CURRENT -->|"Yes"| SAVE --> READINESS --> GATE

    GATE -->|"No"| PENDING
    GATE -->|"Yes"| READY

    classDef success fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef warning fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef failure fill:#fee2e2,stroke:#dc2626,color:#7f1d1d

    class PASS,READY success
    class UNKNOWN,UNASSIGNED,PENDING warning
    class FAIL,INVALID,CONFLICT failure
```

Dynamic compliance distinguishes pass, fail and not assessed.

The deterministic guidance implementation maps applicable
non-pass controls to remediation guidance and training modules.

Security scores and achievements are deterministic.

Training assignment identity is based on application and module.

Training completion identity includes application,
subject and module.

The API validates the applicable owner credential digest,
expiry, revocation and current owner binding.

The authenticated completion path requires an applicable
active required assignment.

The completion transaction persists the completion record,
assignment update and training lifecycle event.

The completion is authenticated self-attestation,
not independent verification of learning mastery.

Applicable duplicate completion is rejected.

Completion can satisfy the training requirement for approval.

It does not independently satisfy policy, release evidence,
review authority or every other publication requirement.

The workflow is conditional: an application without applicable
training requirements does not necessarily receive an assignment.

Training status refresh and overdue-state handling are distinct
from a guaranteed independent training scheduler.

Detailed guidance, training and achievement behavior will be
reconciled in Step 190I.

## 9. WF-07 - Controlled data transfer

```mermaid
flowchart TD

    REQUEST["Scoped controlled-egress request"]
    IDENTITY["Validate applicable bearer identity"]
    ACCESS["Evaluate requested export authorization and active JIT grant"]
    APPPOLICY["Evaluate mandatory application policy"]
    AUTH{"All applicable authorization requirements satisfied?"}
    EARLY["Reject operation before external execution"]

    DEST0["Derive destination trust and validate initial destination"]
    DEST0OK{"Initial destination accepted?"}
    EVAL["API prepares transfer evaluation"]
    GW["CMP-17 Integration Gateway"]
    DLP["CMP-18 DLP content inspection"]
    VALID{"Valid mandatory inspection and transfer verdict?"}
    ERROR["Fail closed; no external execution"]

    STORE["Persist applicable transfer evaluation metadata"]
    STORED{"Evaluation persistence succeeded?"}
    ALLOW{"Transfer verdict allows execution?"}
    BLOCK["Record applicable blocked_before_send receipt"]

    DEST["Revalidate destination and resolved public addresses"]
    DESTOK{"Destination safeguards satisfied?"}
    STOP["Reject destination; no send"]
    FINALRECEIPT["Attempt blocked_before_send receipt update"]
    FINALOK{"Receipt update accepted?"}
    FINALDENY["Return final destination rejection"]
    FINALFAIL["Receipt constraint or persistence failure; no send"]

    SEND["CAP-04 Execute scoped pinned HTTPS request"]
    RESPONSE{"Upstream HTTP response obtained?"}
    FORWARD["Record forwarded_upstream and HTTP status"]
    UNCERTAIN["Record delivery_unconfirmed where applicable"]

    RECEIPT{"Applicable enforcement receipt persisted?"}
    COMPLETE["Return applicable execution result"]
    PERSISTFAIL["Report receipt failure; retain delivery uncertainty if send attempted"]

    REQUEST --> IDENTITY --> ACCESS --> APPPOLICY --> AUTH
    AUTH -->|"No or unavailable"| EARLY
    AUTH -->|"Yes"| DEST0 --> DEST0OK
    DEST0OK -->|"No"| EARLY
    DEST0OK -->|"Yes"| EVAL --> GW --> DLP --> VALID

    VALID -->|"No"| ERROR
    VALID -->|"Yes"| STORE --> STORED

    STORED -->|"No"| ERROR
    STORED -->|"Yes"| ALLOW

    ALLOW -->|"No"| BLOCK --> RECEIPT
    ALLOW -->|"Yes"| DEST --> DESTOK

    DESTOK -->|"No"| STOP --> FINALRECEIPT --> FINALOK
    FINALOK -->|"Yes"| FINALDENY
    FINALOK -->|"No"| FINALFAIL

    DESTOK -->|"Yes"| SEND --> RESPONSE

    RESPONSE -->|"Yes"| FORWARD --> RECEIPT
    RESPONSE -->|"No or transport error"| UNCERTAIN --> RECEIPT

    RECEIPT -->|"Yes"| COMPLETE
    RECEIPT -->|"No"| PERSISTFAIL

    classDef success fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef failure fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef warning fill:#fef3c7,stroke:#b45309,color:#78350f

    class EARLY,ERROR,BLOCK,STOP,FINALDENY failure
    class UNCERTAIN,PERSISTFAIL,FINALFAIL warning
    class COMPLETE success
```

The diagram represents the scoped controlled execution path.

The standalone transfer-evaluation endpoint does not execute
external delivery and has a distinct authorization contract.

The controlled execution operation requires applicable bearer
identity, export authorization, an active export privilege,
application policy and transfer policy requirements.

Integration Gateway evaluates the destination and sensitivity
constraints using DLP inspection evidence.

The gateway does not execute the external request.

The DLP Engine performs deterministic inspection.

The effective sensitivity is not automatically reduced by
a less-sensitive declaration.

Unavailable or invalid mandatory inspection cannot authorize send.

Transfer evaluation persists applicable safe metadata,
not raw sensitive transfer content.

The API owns outbound execution.

The implemented destination safeguards include approved-host
validation, public-address checks, connection address pinning,
original-host TLS verification and restrictions on redirects
and proxy use.

The API derives destination trust before transfer evaluation.

The caller does not supply authoritative destination trust.

Initial destination rejection can occur before transfer-event
persistence.

Successful transfer evaluation persistence precedes the
controlled outbound execution path.

Final destination validation is repeated at the pinned
transport boundary before connecting.

An early rejection may occur without a transfer event or
complete enforcement receipt.

The receipt branches apply only when corresponding execution
evidence can legitimately be recorded.

The diagram must not be interpreted as a guarantee that every
failure is represented by the same receipt state.

### Open assurance concern: final destination rejection receipt

Source-level reconciliation of the previously inspected
controlled-egress implementation and effective database
constraints identifies a potential receipt inconsistency.

After a persisted ALLOW evaluation, a final destination
validation HTTPException can trigger an attempt to record
blocked_before_send.

The inspected transfer receipt constraints require
allowed = false for blocked_before_send.

The inspected receipt-update operation does not change the
original allowed evaluation value.

Consequently, the final rejection receipt may conflict
with the existing database constraint.

This concern affects evidence completeness and error
handling. The final destination rejection still occurs
before the prohibited connection is attempted.

No successful bypass is established by this observation.

This issue requires targeted confirmation and, if confirmed,
remediation before the final MVP freeze.

The workflow documentation deliberately retains the possible
receipt failure rather than claiming guaranteed persistence.

No application or database correction is performed by
this architecture step.

Supporting references:

- governance-api/app/integration.py
- database/migrations/021_controlled_egress_enforcement_receipts.sql
- database/migrations/023_complete_egress_receipts.sql
- database-architecture.md, Sections 11 and 14

A forwarded_upstream receipt records an upstream HTTP response.
It does not establish successful remote business processing.

A delivery_unconfirmed result does not prove that the external
receiver received no data.

External execution and database receipt persistence are
separate failure boundaries.

The implemented operation does not establish universal
network-wide outbound traffic mediation.

## 10. Transaction and failure boundaries

| Workflow | Persistence boundary | Failure consideration |
|---|---|---|
| Discovery | Applicable inventory and observation writes | Incomplete collection is not complete evidence |
| Automatic governance | Application lock and applicable decision transaction | OPA failure cannot create new clearance |
| Training assignment | Post-decision operation | Assignment failure leaves routing pending |
| Approval routing | Separate Automation operation | Decision may exist before approval request |
| Publication | Preflight evaluation and receipt | Permission is not native commitment |
| JIT | Applicable request, grant and event operations | Grant validity remains independently evaluated |
| Training completion | Completion, assignment and event transaction | Duplicate or unauthorized completion rejected |
| Controlled egress | Evaluation followed by execution and receipt | External delivery and receipt are not atomic |
| CI | Candidate validation and artifact evidence | Successful validation is not operational deployment |

The table describes scoped implementation boundaries.

It does not establish distributed atomic transactions,
exactly-once external delivery or universal idempotency.

## 11. Decision authority and evidence interpretation

| Authority | Responsibility |
|---|---|
| CMP-04 ML Analytics | Advisory inference |
| CMP-15 Risk Engine | Deterministic risk score and factors |
| CMP-09 Security Scanner | Explicit scanning rules |
| CMP-06 OPA | Applicable mandatory policy decisions |
| CMP-05 and CMP-11 | Governance orchestration and embedded enforcement |
| CMP-16 Governance Automation | Approval, escalation and JIT lifecycle |
| CMP-13 Appsmith Proxy | Scoped publication request enforcement |
| CMP-17 Integration Gateway | Transfer-policy evaluation |
| CMP-18 DLP Engine | Sensitive-content inspection |
| Human reviewer | Accountable decisions within applicable authority |

A policy decision is not the same as execution evidence.

A governance decision is not the same as human approval.

A training completion is not the same as overall approval.

An ML suggestion is not the authoritative classification.

A persisted receipt is not an immutable audit guarantee.

## 12. Learning-objective traceability

| Learning objective | Principal workflow coverage |
|---|---|
| LO1 | WF-01: inventory, discovery and AI-assisted intelligence |
| LO2 | WF-01, WF-02, WF-04 and WF-07: security policy, configuration and enforcement |
| LO3 | WF-01 and WF-03: risk-based governance and human approval |
| LO4 | WF-04 and WF-07: access, JIT, DLP and controlled egress |
| LO5 | WF-05: software security validation and controlled acceptance |
| LO6 | WF-06: guidance, authenticated training and enablement |

This mapping identifies architecture coverage.

The learning-objective assurance matrix remains authoritative
for scoped acceptance and unresolved limitations.

## 13. Shared architecture traceability

| Workflow | Principal supporting architecture |
|---|---|
| WF-01 | DF-01, DF-02, DB-01A and detailed decision precedence |
| WF-02 | NET-02, DF-01, CAP-03 and CAP-13 acceptance boundary |
| WF-03 | DF-04 and DB-01B |
| WF-04 | DF-04, DB-01B, CAP-05 and CAP-07 |
| WF-05 | Technical software-assurance view and CAP-12 |
| WF-06 | DF-04, DB-01C, CAP-02 and CAP-06 |
| WF-07 | DF-03, NET-02 and CAP-04 |

Supporting documents:

- architecture-reference-register.md
- system-architecture.md
- network-architecture.md
- data-flow-diagram.md
- database-architecture.md
- diagrams/01-executive-architecture.md
- diagrams/02-technical-components.md
- diagrams/03-governance-decision-flow.md

Implementation anchors:

- ../discovery/appsmith_discovery.py
- ../enterprise-discovery/app/
- ../governance-api/app/automatic_governance.py
- ../governance-api/app/workflow.py
- ../governance-api/app/appsmith_publish.py
- ../governance-api/app/access.py
- ../governance-api/app/integration.py
- ../governance-api/app/training.py
- ../governance-api/app/owner_context.py
- ../governance-automation/app/
- ../policies/
- ../integration-gateway/
- ../dlp-engine/
- ../database/
- ../.github/workflows/
- ../compliance/learning-objective-assurance-matrix.md

## 14. Remaining acceptance

Detailed security, identity, DevSecOps, enablement and
operational architectures remain subject to subsequent steps.

The existing live-demo sequence will be reconciled separately.

Source anchors, Mermaid rendering, execution-branch accuracy
and complete portfolio consistency remain subject to final
review and verification.

No new deployment, production capability or runtime assurance
closure is asserted by this document.
