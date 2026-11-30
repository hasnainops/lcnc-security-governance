# Unified Security and Governance Architecture

## 1. Purpose and provenance

Project title:

Orchestrating AI-Powered Low-Code/No-Code Platform Security
with Automated Governance, Shadow IT Detection, and Citizen
Developer Risk Management for Enterprise Digital Transformation.

Reference architecture:

Seven-Layer AI-Assisted LCNC Security Governance Architecture.

Subtitle:

Automated Discovery, Policy-Driven Governance, DevSecOps
and Citizen Developer Enablement.

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Architecture checkpoint:
c959c768f466d81c63a5a9950d4ad09ea00e5d25

Previous unified design SHA-256:
7ed9160c827a2c1462126cd523db0dfbec8bec14b843dc179ccfa7deed7b5021

The original CR-001 planned design remains available in Git
history. This document replaces its outdated implementation
assumptions with the reconciled architecture.

The original CR-001 runbook remains a historical,
increment-specific deployment record.

Its historical commands are not automatically suitable
for the current image-override configuration.

STRIDE is the sole threat-modelling framework.

The executive architecture remains the authoritative master
seven-layer logical view.

The four unified views integrate the existing detailed
architecture without introducing new deployed services.

The current architecture represents a scoped MVP.

No production certification or new runtime acceptance
is established by this documentation step.

## 2. UA-01 - Unified governance service interaction

```mermaid
flowchart TD

    USER["Citizen developer or application owner"]
    REVIEWER["Applicable authorized reviewer"]
    EXEC["Executive stakeholder"]
    OPS["Authorized operator"]

    subgraph ENTRY["Application and governance interfaces"]
        PROXY["CMP-13 Appsmith proxy"]
        APP["CMP-01 Appsmith"]
        PORTAL["CMP-07 Governance Portal"]
        ROUTE["CMP-12 API routing"]
    end

    subgraph DISCOVERY["Discovery and observation"]
        DISC["CMP-02 Appsmith Discovery"]
        ED["CMP-14 Enterprise Discovery"]
    end

    API["CMP-05 and CMP-11 Governance API"]

    subgraph ANALYSIS["Assessment and policy services"]
        ML["CMP-04 Advisory ML"]
        RISK["CMP-15 Deterministic Risk Engine"]
        SCAN["CMP-09 Security Scanner"]
        OPA["CMP-06 Mandatory policy evaluation"]
    end

    subgraph GOVERNANCE["Governance and enforcement"]
        AUTO["CMP-16 Automation and JIT"]
        GW["CMP-17 Transfer evaluation"]
        DLP["CMP-18 DLP inspection"]
        SEND["CAP-04 Controlled egress execution"]
    end

    DB[("CMP-03 Governance evidence")]
    VAULT["CMP-10 Vault"]

    SOURCE["Normalized enterprise discovery source"]
    RECEIVER["Approved external HTTPS receiver"]

    PROM["CMP-08 Prometheus"]
    GRAF["CMP-19 Grafana"]
    SONAR["CMP-20 SonarQube"]

    CI["CAP-12 CI validation"]
    COLLECT["CAP-09 Host collector"]
    MAINT["CAP-11 Credential maintenance"]
    SNAP[("Host platform-status snapshot")]

    NATIVE["CAP-13 Separately validated native release guard"]

    USER --> PROXY
    USER --> PORTAL
    EXEC --> PORTAL

    PROXY -->|"Other permitted requests"| APP
    PROXY -->|"Mandatory publication preflight"| ROUTE

    ROUTE -->|"Applicable preflight response"| PROXY

    PROXY -->|"Publish only after applicable permission"| APP

    APP -->|"Configured REST integration"| ROUTE

    PORTAL --> ROUTE
    PORTAL -->|"Executive summary only"| AUTO

    ROUTE --> API

    DISC -->|"Metadata collection"| APP
    DISC -->|"Inventory and observation handoff"| ROUTE

    SOURCE --> ED
    ED --> ML
    ED --> ROUTE
    ED --> DB

    API --> ML
    API --> RISK
    API --> SCAN
    API --> OPA
    API --> AUTO

    API --> GW
    GW --> DLP
    DLP -->|"Inspection response"| GW
    GW -->|"Evaluation response"| API

    API -->|"Applicable authorized execution"| SEND
    SEND --> RECEIVER

    API --> DB
    AUTO --> DB

    API --> VAULT
    AUTO --> VAULT
    DISC --> VAULT
    ED --> VAULT

    VAULT -->|"Database credential management"| DB

    REVIEWER -->|"Applicable verified decision"| AUTO

    PROM --> API
    PROM --> GW
    PROM --> OPA
    PROM --> PROM
    GRAF --> PROM

    OPS --> GRAF
    OPS --> COLLECT
    OPS --> MAINT

    COLLECT --> SNAP
    API -->|"Read snapshot"| SNAP
    MAINT --> VAULT

    SONAR -.->|"Separate analysis evidence"| OPS
    CI -.->|"Candidate validation evidence"| OPS
    NATIVE -.->|"Separate isolated acceptance evidence"| OPS
```

### Interaction boundaries

This is a selective logical interaction view.

All twenty deployed services retain their existing identities.

CAP-04 is implemented inside Governance API, not as
an additional container.

CAP-09 and CAP-11 are host-side capabilities.

CAP-12 represents source and candidate validation.

CAP-13 remains separately accepted in the isolated native
Appsmith repository and is not installed in stock Appsmith.

The Appsmith proxy distinguishes ordinary permitted
workspace requests from governed publication requests.

Applicable publication requires successful preflight
before the proxy forwards the request.

The inspected proxy and publication preflight reject
the identified unreviewed application creation and clone
routes because these operations can automatically publish.

Unsupported and noncanonical governed publication requests
also remain subject to the applicable rejection contract.

A valid preflight permits only the corresponding request.

It does not establish that Appsmith committed the release.

The demonstration must not assume that a new application
can be created through a route that is intentionally blocked.

Historical creation and discovery acceptance must retain
its original fixture and deployment boundary.

Any new creation fixture must use a separately authorized
and validated test environment or supported creation path.

No operational security control may be bypassed merely
to obtain a convenient demonstration fixture.

Direct database access does not pass through Vault as a SQL
proxy. Vault manages applicable credentials and identities.

The Portal does not connect directly to PostgreSQL.

The Portal is not a universal authorization boundary or the
exclusive entry point for every protected operation.

The detailed network architecture remains authoritative for
physical membership, published ports and network relationships.

## 3. UA-02 - End-to-end governance lifecycle

```mermaid
flowchart TD

    SOURCE["New or changed supported source application"]
    DISC["Scheduled discovery"]
    OBS["Persist applicable source observation"]
    ASSESS["Applicable current assessment evidence"]

    ML["Advisory anomaly and classification evidence"]
    RISK["Deterministic risk"]
    SCAN["Security scan evidence"]
    CLASS["Authoritative classification and owner context"]

    READY{"Mandatory evaluation prerequisites satisfied?"}
    FAIL["Retain applicable failed or stale evaluation state"]

    POLICY["OPA application policy"]
    VALID{"Valid mandatory policy response?"}
    ALLOW{"Policy allows?"}

    BLOCK["BLOCK outcome"]
    DECIDE["Determine applicable deterministic outcome"]

    SUPPORT{"Supporting evidence safeguards satisfied?"}
    REVIEW["SECURITY_REVIEW with incomplete-evidence reasons"]

    CURRENT{"Observation still within freshness contract?"}
    PERSIST["Commit new or reused decision and application state"]

    TRAIN["Post-commit required-training reconciliation"]
    TRAINOK{"Assignment reconciliation successful?"}
    TRAINFAIL["Applicable stale state and pending routing"]

    ROUTE["Route applicable governance outcome"]
    ROUTEOK{"Applicable routing successful?"}
    ROUTEFAIL["Retain routing failure for reconciliation"]

    STATE{"Current outcome and applicable route"}
    HOLD["Blocked, rejected or unresolved state"]

    HUMAN["Applicable human approval or confirmation"]
    DECISION{"Valid applicable affirmative decision?"}

    GATE{"Current applicable approval requirements satisfied?"}

    ELIGIBLE["Proceed only to remaining operation-specific checks"]

    CHANGE["Authorized remediation or source change"]
    STALE["Invalidate affected current assessments"]

    SOURCE --> DISC --> OBS --> ASSESS

    ASSESS --> ML
    ASSESS --> RISK
    ASSESS --> SCAN
    ASSESS --> CLASS

    ML --> READY
    RISK --> READY
    SCAN --> READY
    CLASS --> READY

    READY -->|"No"| FAIL
    READY -->|"Yes"| POLICY --> VALID

    VALID -->|"No"| FAIL
    VALID -->|"Yes"| ALLOW

    ALLOW -->|"No"| BLOCK --> CURRENT
    ALLOW -->|"Yes"| DECIDE --> SUPPORT

    SUPPORT -->|"No"| REVIEW --> CURRENT
    SUPPORT -->|"Yes"| CURRENT

    CURRENT -->|"No"| FAIL
    CURRENT -->|"Yes"| PERSIST

    PERSIST --> TRAIN --> TRAINOK

    TRAINOK -->|"No"| TRAINFAIL
    TRAINOK -->|"Yes"| ROUTE --> ROUTEOK

    ROUTEOK -->|"No"| ROUTEFAIL
    ROUTEOK -->|"Yes"| STATE

    STATE -->|"BLOCK or otherwise prohibited"| HOLD
    STATE -->|"Approval or confirmation required"| HUMAN
    STATE -->|"Otherwise eligible"| GATE

    HUMAN --> DECISION

    DECISION -->|"No or pending"| HOLD
    DECISION -->|"Yes"| GATE

    GATE -->|"No"| HOLD
    GATE -->|"Yes"| ELIGIBLE

    HOLD -.->|"Applicable remediation"| CHANGE
    CHANGE --> STALE --> DISC

    TRAINFAIL -.->|"Subsequent eligible processing"| DISC
    ROUTEFAIL -.->|"Subsequent eligible processing"| DISC
```

### Lifecycle interpretation

The diagram is a logical composition, not an assertion that
the discovery worker invokes all assessments concurrently.

WF-01 remains authoritative for the actual automatic discovery
sequence, transaction scope and evidence reuse.

The manual and automatic governance entry points do not
necessarily share identical safeguards.

Required policy failure cannot be treated as a successful
authorization.

Missing supporting evidence can require additional review.

The automatic governance implementation first determines
the applicable deterministic outcome.

If the mandatory application policy allows but the current
supporting evidence is incomplete, the automatic safeguards
produce SECURITY_REVIEW with applicable review reasons.

The supporting-evidence safeguard does not override BLOCK.

Mandatory application-policy denial takes precedence over
otherwise favorable risk evidence.

The source observation must remain within its applicable
three-minute freshness contract during evaluation.

The current decision can be reused when its input
fingerprint matches the previous decision.

Decision reuse does not eliminate the applicable downstream
training reconciliation and routing responsibilities.

The automatic path uses the applicable freshness and
decision-fingerprint contracts.

An AUTO_APPROVE outcome may still require human confirmation.

Post-commit training assignment and routing can fail
independently of the persisted governance decision.

If training reconciliation reports assignment_error,
the automatic path attempts to mark the corresponding
current governance state stale and returns pending routing.

The historical governance decision remains committed.

A subsequent eligible evaluation can reuse the decision
and retry downstream processing.

Successful assignment reconciliation is not proof that
the assigned training has been completed.

Successful routing is not successful human approval.

Rejected, pending or otherwise invalid human decisions
cannot establish affirmative authorization.

The diagram does not establish universal retry safety,
guaranteed retry deadlines or successful persistence of
every downstream failure record.

Successful training or low-risk evidence cannot override a
mandatory BLOCK.

An applicable human approval does not itself establish
current publication or controlled-transfer authorization.

Application remediation requires actual source correction
and renewed evidence.

No predetermined risk score is required by the demonstration.

## 4. UA-03 - Decision authority and technical enforcement

```mermaid
flowchart TD

    EVIDENCE["Applicable current application evidence"]

    ML["Advisory ML result"]
    RISK["Deterministic risk result"]
    SCAN["Security findings"]
    COMP["Dynamic compliance result"]

    POLICY["Applicable mandatory OPA evaluation"]
    GOV["Deterministic governance decision"]

    HUMAN["Applicable authorized human decision"]
    TRAIN["Required-training evidence"]
    JIT["Matching active temporary privilege"]

    OP["Requested protected operation"]
    CONTRACT["Applicable operation-specific authorization contract"]

    VALID{"All applicable mandatory requirements satisfied?"}
    DENY["Reject or retain unavailable result"]
    PERMIT["Conditional operation permission"]

    PUB["Publication preflight enforcement"]
    EGRESS["Controlled HTTPS execution"]
    ACCESS["Access evaluation result"]

    STOCK["Stock Appsmith publication request"]
    NATIVE["Separate isolated native release guard"]
    HISTORICAL["Separate retained native acceptance records"]

    EVAL["Applicable evaluation records"]
    RECEIPT["Applicable enforcement receipt"]

    DB[("Governance evidence persistence")]

    EVIDENCE --> ML
    EVIDENCE --> RISK
    EVIDENCE --> SCAN
    EVIDENCE --> COMP
    EVIDENCE --> POLICY

    ML -->|"Advisory only"| GOV
    RISK --> GOV
    SCAN -->|"Applicable review safeguards"| GOV

    POLICY --> GOV
    GOV --> CONTRACT

    OP --> CONTRACT

    COMP -->|"Where applicable"| CONTRACT
    HUMAN -->|"Where required"| CONTRACT
    TRAIN -->|"Where required"| CONTRACT
    JIT -->|"Where required"| CONTRACT

    POLICY -->|"Applicable mandatory decision"| CONTRACT

    CONTRACT --> VALID

    VALID -->|"No"| DENY
    VALID -->|"Yes"| PERMIT

    PERMIT -->|"Publication"| PUB
    PERMIT -->|"Controlled egress"| EGRESS
    PERMIT -->|"Access evaluation"| ACCESS

    PUB -->|"Applicable forwarded request"| STOCK

    NATIVE -.->|"Separate acceptance evidence only"| HISTORICAL

    POLICY --> EVAL
    GOV --> EVAL
    ACCESS --> EVAL

    DENY -.->|"Applicable rejection evidence"| RECEIPT
    EGRESS -->|"Applicable execution outcome"| RECEIPT

    RECEIPTOK{"Receipt persistence successful?"}
    RECEIPTFAIL["Retain unresolved evidence failure"]

    EVAL --> DB

    RECEIPT --> RECEIPTOK
    RECEIPTOK -->|"Yes"| DB
    RECEIPTOK -->|"No"| RECEIPTFAIL
```

### Operation-specific enforcement

The shared contract node represents separate operation
contracts, not one universal security middleware.

Publication uses its applicable current observation,
release binding, policy and reviewer requirements.

Applicable approval and training gates must also
remain satisfied.

Current evidence and release binding must be checked
for the requested publication, rather than treating
historical approval as permanent authorization.

The operation contract is an abstraction of distinct
implemented handlers, not an additional shared runtime
component.

Controlled egress uses verified identity, access policy,
matching active export privilege, application policy,
Gateway and DLP evaluation, destination validation
and actual HTTPS execution.

Generic access evaluation does not itself perform the
requested application business action.

The Integration Gateway returns a transfer evaluation.

Governance API owns actual controlled outbound execution.

A transfer evaluation ALLOW is not an execution receipt.

An upstream HTTP response does not establish receiver
business-level success.

Uncertain delivery is not proof that no data arrived.

A preflight allowance is not proof of publication commit.

The native release guard remains a separate isolated
acceptance boundary.

Its retained acceptance records are not depicted as
new writes to the operational governance database.

The evidence proves only the applicable scoped behavior
in its original acceptance environment.

Required policy or inspection failure cannot be replaced
by advisory AI permission.

TM-21 remains open concerning receipt persistence following
final destination rejection after an earlier ALLOW evaluation.

The inspected implementation attempts to persist
blocked_before_send when final destination validation
rejects a previously allowed evaluation.

The current receipt constraints may reject that update.

This is a suspected evidence-integrity defect requiring
targeted reproduction and applicable correction.

The final destination rejection prevents the unsafe send.

Successful rejection does not prove successful receipt
persistence.

An invalid Gateway response or failed evaluation
persistence is distinct from a successfully persisted
BLOCK result.

The controlled send must not proceed without the required
valid and persisted evaluation.

A transport failure may result in delivery_unconfirmed.

An observed HTTP response may result in forwarded_upstream
without proving receiver business-level success.

A failed receipt write must remain distinct from the
actual external execution outcome.

## 5. UA-04 - Governance evidence and executive visibility

```mermaid
flowchart TD

    API["CMP-05 and CMP-11 Governance API"]
    AUTO["CMP-16 Governance Automation"]
    ED["CMP-14 Enterprise Discovery"]

    DB[("CMP-03 Governance PostgreSQL")]

    HISTORY["Applicable application evidence and history"]
    SUMMARY["Executive aggregate snapshot"]

    PORTAL["CMP-07 Governance Portal"]
    ROUTE["CMP-12 API routing"]

    OWNER["Application owner"]
    AUTH{"Valid credential and applicable current ownership?"}
    PRIVATE["Applicable private owner and training evidence"]
    DENY["Reject unauthorized private operation"]

    HOST["CAP-09 Host collector"]
    SNAP[("Sanitized platform-status snapshot")]
    PLATFORM["Platform-status evaluation"]
    FUNC["CAP-10 Functional probes"]

    GW["CMP-17 Integration Gateway"]
    OPA["CMP-06 OPA"]

    PROM["CMP-08 Prometheus"]
    GRAF["CMP-19 Grafana"]

    EXEC["Executive stakeholder"]
    OPS["Authorized operator"]

    CI["CAP-12 CI evidence"]
    NATIVE["CAP-13 Isolated native acceptance evidence"]

    CATALOG["Retained acceptance records"]
    ASSESSOR["Examination evidence review"]

    API --> DB
    AUTO --> DB
    ED --> DB

    PORTAL -->|"Ordinary API request"| ROUTE --> API

    API --> HISTORY
    HISTORY -->|"Read applicable records"| DB
    HISTORY -->|"Evidence response"| API

    PORTAL -->|"Executive summary route"| AUTO
    AUTO --> SUMMARY
    SUMMARY -->|"Aggregate persisted state"| DB
    SUMMARY -->|"Aggregate response"| AUTO

    API -->|"Ordinary response via routing"| PORTAL
    AUTO -->|"Executive response"| PORTAL

    OWNER --> PORTAL

    API -->|"Applicable private operation"| AUTH
    AUTH -->|"No"| DENY
    AUTH -->|"Yes"| PRIVATE

    DENY -->|"Rejected operation response"| API

    PRIVATE --> DB
    PRIVATE --> API

    HOST --> SNAP

    API --> PLATFORM
    PLATFORM --> SNAP
    PLATFORM -->|"Qualified observation"| API

    API --> FUNC
    FUNC -->|"Independent functional results"| API

    PROM -->|"API metrics scrape"| API
    PROM --> GW
    PROM --> OPA
    PROM --> PROM

    GRAF -->|"PromQL queries"| PROM
    PROM -->|"Metrics results"| GRAF

    EXEC --> PORTAL
    OPS --> PORTAL
    OPS --> GRAF

    CI -.-> CATALOG
    NATIVE -.-> CATALOG
    CATALOG --> ASSESSOR
```

### Evidence interpretation

The evidence catalog is retained documentation, not an
additional runtime evidence aggregation service.

Governance Automation owns executive aggregation over
persisted governance records.

Nginx exposes the executive-summary route separately
from ordinary Governance API routing.

The exact executive-summary proxy permits GET and HEAD.

This route is not a general-purpose browser proxy
to Governance Automation mutation endpoints.

Approval and privilege lifecycle operations retain
their own applicable client and authorization contracts.

The public application overview and authenticated
owner-specific details are distinct access boundaries.

Executive analytics are not produced from Prometheus.

Assessed application risk distributions must remain
distinct from stale and unassessed risk.

Historical open approval requests do not necessarily
represent currently eligible review requests.

Prometheus metrics describe instrumented processing events,
durations and scrape availability.

Repeated processing events are not unique application counts.

Docker health, functional status and security acceptance
remain separate observations.

CI and isolated native acceptance retain their original
source, runtime and fixture boundaries.

No universal one-screen control or combined automated audit
timeline is established.

## 6. Seven-layer continuity

| Layer | Unified responsibility |
|---|---|
| L1 Infrastructure and Runtime | Docker, networks, routing and Vault |
| L2 Observability and Discovery | Discovery, Enterprise Discovery, Prometheus and Grafana |
| L3 Data Platform and Evidence Management | PostgreSQL and structured governance records |
| L4 AI/ML Intelligence | Advisory anomaly and classification models |
| L5 Automation, Orchestration and Enforcement | API, Automation, Scanner, Gateway, DLP and software assurance |
| L6 Governance, Risk and Security Policy | Deterministic Risk Engine, OPA and governance criteria |
| L7 Business Stakeholders and Accountability | Appsmith, Portal, owners, reviewers and executives |

The architecture-reference-register remains authoritative
for component placement and cross-layer responsibilities.

The layers do not impose mandatory adjacent-layer
communication.

No integrated AIOps or independent MLOps platform is claimed.

## 7. Portal and operational interfaces

| Interface | Actual responsibility |
|---|---|
| localhost:8080 | Governed Appsmith entry |
| localhost:3000 | Governance Portal |
| localhost:8000 | Governance API |
| localhost:8007 | Governance Automation |
| localhost:3001 | Grafana |
| localhost:9090 | Prometheus |
| localhost:9000 | SonarQube |
| localhost:8200 | Vault |

These are previously reconciled local bindings.

Not every available API operation has an implemented
or accepted Portal action.

### Routing contracts

| Request | Processing boundary |
|---|---|
| Ordinary Portal /api/ requests | Nginx to API Caddy to an eligible API replica |
| GET or HEAD /api/executive-summary | Exact Nginx route to Governance Automation |
| GET /status/platform | Read qualified host snapshot |
| GET /status/functional | Execute bounded functional probes |
| Owner context and private training | Applicable owner credential verification |
| Reviewer decisions | Applicable Automation and reviewer contract |
| JIT lifecycle | Applicable verified identity and privilege contract |
| Controlled egress | Governance API and mandatory downstream checks |

The public training summary is distinct from authenticated
subject-specific training information.

Owner credentials are not reviewer or administrator credentials.

Ordinary and senior security reviewer authorization
requirements remain distinct.

Business and confirmation actor attribution has its
own scoped identity boundary.

The old CR-001 proposal for universal Automation adapters
and a fixed metrics-summary API must not be presented as
implemented without source and runtime evidence.

### UI safety and result interpretation

Use actual application UUIDs rather than display names alone.

Browser possession of an owner credential is not proof
of MFA or independent device identity.

An unsuccessful response does not prove that an underlying
transaction did not commit.

Inspect persisted results before repeating uncertain mutations.

Never disclose reusable credentials, raw environment
configuration or sensitive application payloads.

## 8. Governance decision and evidence distinctions

| Observed result | What it establishes | What it does not establish |
|---|---|---|
| ML assessment | Applicable analytical output | Mandatory authorization |
| Risk score | Deterministic assessment | Release permission |
| OPA ALLOW | Applicable policy result | All operation prerequisites |
| AUTO_APPROVE | Governance outcome | Native publication |
| Human approval | Applicable review decision | Universal current release validity |
| Training complete | Authenticated self-attestation | Independent mastery |
| Transfer ALLOW | Transfer evaluation | External delivery |
| Forwarded upstream | Observed upstream response | Receiver business success |
| Docker healthy | Applicable health check | Complete business functionality |
| Functional probe passed | Selected interface works | Entire platform acceptance |
| CI passed | Applicable candidate validation | Operational deployment |
| Backup checksum matched | Artifact identity | Successful restoration |

## 9. Official learning-objective traceability

The requirement wording below is extracted from the
existing learning-objective assurance matrix.

Historical dated acceptance records remain unchanged.

| ID | Official requirement | Architecture mapping | Historical evidence |
|---|---|---|---|
| LO1.1 | Deploy machine learning models for discovering unauthorized low-code/no-code applications. | CAP-01, CAP-08; DF-02, WF-01 | [Evidence](../compliance/evidence/CR-002-LO1-Appsmith-acceptance.md) |
| LO1.2 | Implement automated application inventory with classification and risk scoring. | CAP-01, CAP-06, CAP-08, CMP-15; WF-01 | [Evidence 1](../compliance/evidence/CR-002-LO1-Appsmith-acceptance.md); [Evidence 2](../compliance/evidence/CR-002-LO3-risk-governance-acceptance.md) |
| LO1.3 | Configure continuous monitoring for new citizen developer application deployments. | CMP-02; WF-01 | [Evidence](../compliance/evidence/CR-002-LO1-Appsmith-acceptance.md) |
| LO2.1 | Deploy policy-as-code enforcement for low-code/no-code platform configurations. | CMP-06, CAP-03, CAP-13; WF-02 | [Evidence 1](../compliance/evidence/CR-002-LO2-compliance-acceptance.md); [Evidence 2](../compliance/evidence/CR-002-LO2-native-publication-acceptance.md); [Evidence 3](../compliance/evidence/CR-002-LO2-route-and-scanning-acceptance.md) |
| LO2.2 | Implement automated security scanning for citizen-developed applications and workflows. | CMP-09; WF-01 | [Evidence 1](../compliance/evidence/CR-002-LO2-compliance-acceptance.md); [Evidence 2](../compliance/evidence/CR-002-LO2-route-and-scanning-acceptance.md) |
| LO2.3 | Configure compliance validation for data protection, access control, and integration security. | CAP-02, CAP-05, CAP-04; CE-02, WF-07 | [Evidence 1](../compliance/evidence/CR-002-LO2-compliance-acceptance.md); [Evidence 2](../compliance/evidence/CR-003-LO4.2-access-privilege-acceptance.md); [Evidence 3](../compliance/lo4-3-egress-acceptance.md) |
| LO3.1 | Deploy intelligent risk assessment for citizen developer applications based on data sensitivity. | CMP-15; WF-01 | [Evidence](../compliance/evidence/CR-002-LO3-risk-governance-acceptance.md) |
| LO3.2 | Implement automated approval workflows with escalation for high-risk applications. | CMP-16; WF-03 | [Evidence](../compliance/evidence/CR-002-LO3-risk-governance-acceptance.md) |
| LO3.3 | Configure governance dashboards and risk analytics for executive oversight. | REL-07; UA-04 | [Evidence](../compliance/evidence/CR-002-LO3-risk-governance-acceptance.md) |
| LO4.1 | Deploy automated data classification and DLP policies for low-code applications. | CMP-04, CMP-18, CAP-06; DF-03, WF-07 | [Evidence 1](../compliance/evidence/CR-004-LO4.1-classification-dlp-acceptance.md) |
| LO4.2 | Implement fine-grained access control and privilege management automation. | CAP-05, CAP-07; IAM-04, IAM-05 | [Evidence](../compliance/evidence/CR-003-LO4.2-access-privilege-acceptance.md) |
| LO4.3 | Configure data exfiltration monitoring and prevention for citizen-developed integrations. | CAP-04; WF-07 | [Evidence](../compliance/lo4-3-egress-acceptance.md) |
| LO5.1 | Deploy automated security testing integration with platform deployment pipelines. | CAP-12; DS-02, DS-03, DS-06 | [Evidence](../compliance/evidence/lo5-1-ci-gate-acceptance.md) |
| LO5.2 | Implement secrets management and secure credential handling for integrations. | CMP-10, CAP-11; IAM-02, IAM-03, IAM-06 | [Evidence](../compliance/evidence/lo5-2-secrets-management-acceptance.md) |
| LO5.3 | Configure vulnerability management and security patching automation. | CAP-12; DS-05, DS-06 | [Evidence](../compliance/evidence/lo5-3-vulnerability-management-acceptance.md) |
| LO6.1 | Deploy automated security training delivery for citizen developers. | CAP-06; CE-04, CE-06 | [Evidence](../compliance/evidence/CR-002-LO6-training-enablement-acceptance.md) |
| LO6.2 | Implement secure development guidelines and best practice enforcement. | CAP-06, CAP-02; CE-02, CE-03, WF-06 | [Evidence 1](../compliance/evidence/CR-002-LO6-training-enablement-acceptance.md) |
| LO6.3 | Configure gamification and incentive systems for secure application development. | CAP-06; CE-05 | [Evidence](../compliance/evidence/CR-002-LO6-training-enablement-acceptance.md) |

### Historical acceptance interpretation

| Area | Retained acceptance boundary |
|---|---|
| LO1 | Scoped Appsmith discovery and AI-assisted assessment acceptance |
| LO2 | Scoped acceptance; LO2.1 and LO2.3 retain overall PARTIAL limitations |
| LO3 | Scoped risk, approval, escalation and executive oversight acceptance |
| LO4 | Scoped classification, access, JIT and controlled-egress acceptance |
| LO5 | Scoped CI, secrets and vulnerability lifecycle acceptance |
| LO6 | Scoped training, guidance and gamification acceptance |

Production-wide coverage, universal enforcement,
guaranteed processing latency and independently verified
training mastery are not established.

TM-21 and the ownership-change training concern remain open.

These historical summaries are not new FULL verdicts.

The earlier introductory matrix and later acceptance records
must be reconciled together in Step 192.

## 10. Architecture portfolio navigation

| Architecture source | Mermaid blocks |
|---|---:|
| [architecture-gap-register.md](architecture-gap-register.md) | 0 |
| [architecture-reference-register.md](architecture-reference-register.md) | 0 |
| [citizen-developer-enablement-architecture.md](citizen-developer-enablement-architecture.md) | 6 |
| [data-flow-diagram.md](data-flow-diagram.md) | 5 |
| [database-architecture.md](database-architecture.md) | 3 |
| [devsecops-architecture.md](devsecops-architecture.md) | 6 |
| [diagrams/01-executive-architecture.md](diagrams/01-executive-architecture.md) | 3 |
| [diagrams/02-technical-components.md](diagrams/02-technical-components.md) | 3 |
| [diagrams/03-governance-decision-flow.md](diagrams/03-governance-decision-flow.md) | 1 |
| [diagrams/04-security-trust-boundaries.md](diagrams/04-security-trust-boundaries.md) | 2 |
| [diagrams/05-live-demo-sequence.md](diagrams/05-live-demo-sequence.md) | 1 |
| [enterprise-deployment.md](enterprise-deployment.md) | 6 |
| [governance-workflow.md](governance-workflow.md) | 7 |
| [identity-access-architecture.md](identity-access-architecture.md) | 7 |
| [network-architecture.md](network-architecture.md) | 2 |
| [observability-operational-recovery-architecture.md](observability-operational-recovery-architecture.md) | 7 |
| [security-architecture.md](security-architecture.md) | 1 |
| [system-architecture.md](system-architecture.md) | 0 |
| [threat-model.md](threat-model.md) | 0 |
| [unified-security-governance-view-design.md](unified-security-governance-view-design.md) | 4 |
| **Total** | **64** |

The existing standalone SVG remains subject to separate
semantic and visual verification.

The detailed domain documents remain authoritative.

## 11. Examination demonstration boundary

The integrated demonstration design is recorded in:

diagrams/05-live-demo-sequence.md

The examination may combine live operations, historical
evidence and separately controlled acceptance fixtures.

These evidence categories must remain explicit.

Historical results must not be presented as current
live-session observations.

A successful expected security denial is a passed negative
test, not an implementation failure.

## 12. Outstanding assurance and remediation

| Concern | Required treatment |
|---|---|
| TM-21 | Reproduce and correct receipt inconsistency if confirmed |
| TM-20 / TM-23 | Verify current-owner training and approval lifecycle |
| Training events | Reconcile reactivation and overdue event integrity |
| TM-30 | Assess conflicting privilege and approval transitions |
| Worker failure visibility | Correct inappropriate exception suppression |
| Grafana coverage | Correct Integration Gateway omission |
| Workflow timing | Verify empty-population metric behavior |
| Dependency integrity | Assess three non-hash-enforced Python builds |
| Runtime vulnerabilities | Perform applicable final security validation |
| Image maintenance | Assess six historical upgrade candidates |
| TM-28 / ARC-I32 | Verify portable image packaging and provenance |
| Backup restoration | Demonstrate protected isolated restoration |
| TM-27 | Verify outstanding failover and recovery requirements |
| TM-26 | Verify collector failure, staleness and recovery |
| Architecture consistency | Render and reconcile every applicable view |

Production-only extensions remain distinct from mandatory
MVP acceptance requirements.

No universal SSO, MFA, mTLS, SIEM, distributed high
availability or autonomous remediation is asserted.

Step 191 verifies architecture consistency and rendering.

Step 192 consolidates and assesses outstanding findings.

Step 193 performs applicable implementation remediation,
regression testing and operational verification.

Step 194 is conditional on successful mandatory MVP acceptance.

No outstanding implementation defect is closed by this document.

The architecture preparation phase establishes a documented
baseline for the subsequent assurance and remediation work.

The sixty-four Mermaid sources must still be parsed,
rendered and visually assessed.

All sixteen registered architecture acceptance criteria
must be assessed against actual portfolio evidence.

All fifteen historical architecture-gap identities must
be reconciled rather than silently discarded.

Any source-level contradiction or unsupported diagram
relationship must be corrected before portfolio acceptance.

The existing standalone SVG requires separate reconciliation.

The gap register and historical acceptance documents
remain unchanged by this checkpoint.

A failed mandatory implementation or operational acceptance
requirement remains open until corrected and successfully
revalidated.

## 13. Exact implementation and evidence provenance

| Tracked source | SHA-256 |
|---|---|
| `.github/dependabot.yml` | `bea110f0a876b12fd6b7ae12f7b6beb4460e8f6380e9378c7558d7de1fcfca65` |
| `.github/workflows/devsecops-security.yml` | `ccbf1ad4c45cb2348b04b154198c95dd92df7c6d5325c8a5e5d876a670170ff9` |
| `.github/workflows/objective15-remediation.yml` | `f5a85d52d9e411af4a34223bdd942bcbc8fd18c79e07ebc8c5ac5db55fb06a52` |
| `.github/workflows/security-validation.yml` | `0e63428e55285b3fd4f8751f8899a8ed7613e30f946ebf765a022a2852615b37` |
| `.github/workflows/zap-baseline.yml` | `95f2b1c967de267ab6ee5dc72a54dff694a6a6e9f6b8b1b1427f25c84260637f` |
| `appsmith/publish-guard.Caddyfile` | `8e1ed1984ac8af0f29ce0bef37f0f624b017afed55562c105d8ce416c911aea7` |
| `architecture/architecture-gap-register.md` | `fb04fb12fbce30f96db7e8ddb6b10d5bd80a2025129965aee6a18ed2191567cf` |
| `architecture/architecture-reference-register.md` | `e2f67d26064000ff0de9d335e21b0483a96db5619aee9f7eeb1e1ba7272c9dce` |
| `architecture/citizen-developer-enablement-architecture.md` | `2cef8be13cb219800706941d0d1c3108aeed21c9b52db9aeb1b9a187aa3717f8` |
| `architecture/data-flow-diagram.md` | `4f59a380cb9747f8ecdcc9a179ba2e37eeba50a1ee8698a4410a6ea690200066` |
| `architecture/database-architecture.md` | `b431098105233d9500bc2991b4d53e2d757a714bb2017c31ebfcfad8bbe8d837` |
| `architecture/devsecops-architecture.md` | `55475c4251704b244b06ea83a19855bac97e7201e09ceec8650fdefceb17a737` |
| `architecture/diagrams/01-executive-architecture.md` | `079b623ed36e79eef2f180e7a44d2c4d0c2eea5051daced80116fa7640a3b7e7` |
| `architecture/diagrams/02-technical-components.md` | `66ce2a12c2fa979a99975aa3bd77aef558d2742c3c1effdbdf60a83f1cc88b1f` |
| `architecture/diagrams/03-governance-decision-flow.md` | `0d499afef8775534bd01fbb9ed4d1ee487bc2bf1d3eacba1c38cf09aa1be09eb` |
| `architecture/diagrams/04-security-trust-boundaries.md` | `5efdf69a42b92f52ebf59aa59ef3fa430a0c07baec9d0e0df7a6c84958a318c0` |
| `architecture/diagrams/mvp-system-overview.svg` | `d699cb387f0d0362b1f5e4b8cad13c28b374ccceca334dea814ead71c91019a7` |
| `architecture/enterprise-deployment.md` | `f2bbb05be0cecd9551b8ba06eee96c10e428d65a0e538d766e56e3b9b0b211fd` |
| `architecture/governance-workflow.md` | `0e1044360afa8f6c3b7bee1c3b5a149096452c26950e3c7bee88faaeeb07017a` |
| `architecture/identity-access-architecture.md` | `81767442c15f1554e9daa90cd6aea0a23a8f890698152247eda98a81c77d1f3e` |
| `architecture/network-architecture.md` | `3edfa34de114ee7f3f95d7814b5d264780b20d5c8795c1197861e0327073f138` |
| `architecture/observability-operational-recovery-architecture.md` | `e8636f96afbec0ec8f74389effbc2f671af31ce4544bb09bb919949db050c4f7` |
| `architecture/security-architecture.md` | `bad7a98887d3ab80d3a49a163794c02a9e53bf831e70711aeb25996fe2d24da0` |
| `architecture/system-architecture.md` | `896bd9ad0e8ef13904860b76962994c52a3624acfc43345333a777c9de663e49` |
| `architecture/threat-model.md` | `ba2f571021a4425a7dc7e9358f2a264d9ce9abe2b96cd1d690988ba279b06ed1` |
| `compliance/evidence/CR-002-LO1-Appsmith-acceptance.md` | `1072e0dc2d3a5f39ab8a3ffa4a802b100d9be4406c0d8f5878d5c0357d42340f` |
| `compliance/evidence/CR-002-LO2-compliance-acceptance.md` | `6c6dda09639461c87f98ff551e8f59c51676d085f323ff6d9b7ebd82dd340a68` |
| `compliance/evidence/CR-002-LO2-native-publication-acceptance.md` | `4cf7a08708ef7efcb9f69c62504a53660b10426e23a49a944fb17d2351480d24` |
| `compliance/evidence/CR-002-LO2-route-and-scanning-acceptance.md` | `a66c8952389f769cd3f09530f717211addd59dece2dbbf307a5c4028c2e7f474` |
| `compliance/evidence/CR-002-LO3-risk-governance-acceptance.md` | `304615937d5f06ea416c3056ace01629a1500574b1b0fd8f2064af161de026cc` |
| `compliance/evidence/CR-002-LO6-training-enablement-acceptance.md` | `193f767fbf8e9896374a1e64588f69177ce8d4ef42dd697fa1af91301b35795d` |
| `compliance/evidence/CR-003-LO4.2-access-privilege-acceptance.md` | `a5e3310eea4d480d6995ec954e126b19fc74f4a94dcb6205ee4f77ab1556880d` |
| `compliance/evidence/CR-004-LO4.1-classification-dlp-acceptance.md` | `9e214efbe8fc7cec042ccc9e8a5c2fc3994a6f4037b631097d711199f4687c58` |
| `compliance/evidence/lo5-1-ci-gate-acceptance.md` | `07427dc8930123bbf98f774374d7120ac84e051a4bf7ec3cc3d743af6d3a9844` |
| `compliance/evidence/lo5-2-secrets-management-acceptance.md` | `c1f97fa8e1bf1aef15e82b0ca8a59b5de65e42af1a2c064e5d49f7897a9a55c5` |
| `compliance/evidence/lo5-3-vulnerability-management-acceptance.md` | `e8b73dd3194a45e7300adf2c2812cea35249f8dbb8b5b3c513d932b5cbf9461d` |
| `compliance/evidence/lo6-authenticated-postgres-acceptance.md` | `8b550afb43506274700fa42234043653aa6dc6eb24657bfb7d85ab9fbe8e7738` |
| `compliance/evidence/lo6-browser-acceptance-receipt.json` | `9888d1e90659422d636b64a275f598ba8ac15e7d8968b3e73a0a6418d8addb15` |
| `compliance/evidence/lo6-browser-acceptance.md` | `ce6eb90775dbed1ee0bfe64fedb3514796fccc012b6afc897ae0deed5e729bd9` |
| `compliance/evidence/lo6-operational-acceptance-receipt.json` | `84db22b0a48a8af25e9572c44f64372ce423dbbd08c81b975a14f90ff9bf6763` |
| `compliance/learning-objective-assurance-matrix.md` | `32161072d7b85420cc98ad5206080321a7bfadf26500ada40138b2ea90cd4d69` |
| `compliance/lo4-3-egress-acceptance.md` | `9f216d0d6b642aa1b678e46274d8eb134d0cbe695648248e9f52b76039298b34` |
| `compliance/requirement-validation-matrix.md` | `0a9e4ae6a7c3a4b07150370c36088ae3fa6b349a1946358525ce2ee73817f406` |
| `docker-compose.override.yml` | `cc45f2bae4f7a989c3370b5a2cc4162a71c482e90f67948cbc0edb36c7a810c0` |
| `docker-compose.yml` | `1801b355efcd162f195e098431d039abac14ec5f46f8afa31237d46ef3be95c0` |
| `docs/runbooks/unified-security-governance-status.md` | `43597ec1a0df1ac014936035bf660a460c3732830d131fd33ab24b7df8acd2ea` |
| `governance-api/app/approval_automation.py` | `b9f71d52511fa28b5895c4f337dabd3a9962b00bd3d85f8faf19c6b3f72684de` |
| `governance-api/app/automatic_governance.py` | `47d801a712633dfd1aa4448cf50fdca64a02b09ecad03e3aeb1a7adddceedf81` |
| `governance-api/app/citizen_guidance.py` | `5ca40fa8c52f16f25306eb50e2b96631822815480d6af675de993f6a3afe3c5a` |
| `governance-api/app/dynamic_compliance.py` | `d041bd378eaf9c6a0da07d624f34a9c4bc6e858d3b2e75c97586d4d2346c1b4a` |
| `governance-api/app/functional_status.py` | `0044e17472eec62aedc93e783b79a4b865655d69f518a671f58a30019d03eadb` |
| `governance-api/app/integration.py` | `4bb25d1f870c5ed035cbd69918858fd78f003981789226df34f12630dc13f6b5` |
| `governance-api/app/main.py` | `d84757166d01a98721db847ea4486a825917b83539dcd2033df85070e3805008` |
| `governance-api/app/opa_functional.py` | `952ad8d35db47b9b1dd2c1839e124888794d5cd0b26179cf5bb3c5e9ca38fefe` |
| `governance-api/app/owner_context_routes.py` | `fbdfeea1264168a2321d3782ccf2512c56bd7fb027cc4bbdf7986b7102c6f2b0` |
| `governance-api/app/platform_status.py` | `dec559e6b0e3a9a0afa4082506910fe960ea5001bca0d43e36d7828e1150c133` |
| `governance-api/app/status_routes.py` | `2a3523b2069455aa1da90aeba72ce94f36c88b2a62508cec963d32d0451e2cdb` |
| `governance-api/app/training.py` | `95edc56aae0560f7ad5a85b99c5d651887b26ce96179ed4427ba678f6fd00700` |
| `governance-api/app/workflow.py` | `468f068fcdcced2133f08b22dafbdf9bdc112a42c04dacafe283001aaf85c350` |
| `governance-api/caddy/Caddyfile` | `67595c0141d67860cd36781f5cd9e73dc0ce4c476ddac69fe3bea7ebeb091014` |
| `governance-automation/app/jit.py` | `58accac7e2d903013c1e090f7fcb66bb0f091058e5823720a8974ac83bc0cb5a` |
| `governance-automation/app/main.py` | `dd74fb5e11846877263b966437ef91416bc662eea033e25f7af1b319cb5d96d1` |
| `governance-portal/app.js` | `8eb47653b4410dbb275a3f0d4e49c49be0dd22958e23b51e900b4e88e90198bf` |
| `governance-portal/functional-overview.js` | `15d9032fd637dbf4978cb80db761ee8705954f399b12371361042239e64d2901` |
| `governance-portal/index.html` | `435b1ea3a71056d42d7046193ea67910b2d63aeee681f5e27337336478e062aa` |
| `governance-portal/nginx.conf` | `f88b6eece676ad3d4283eae69e7c2e527c3ecf8df851d5902ff9a0e54aafd6f5` |
| `governance-portal/owner-context.html` | `85797e937e8aab8cc3255c8c380b83c518512f4932ff4cf84fcb75268ef366f7` |
| `governance-portal/owner-context.js` | `e47a64a7e16a5b68c2fdc4ea5676db746c6b09c9b6b0c7c149404282f6be46b1` |
| `governance-portal/platform-overview.js` | `818ce301049f4fbd034e17ea4706311e4cad52c52cf765aef0a68efe881a7e62` |
| `integration-gateway/app/main.py` | `1e157897b85d39341ca0b7fef1bb120b903e8df366345cf3bf243c7aa1e34e4b` |
| `monitoring/grafana/dashboards/lcnc-governance.json` | `f39b970b4f5a5f6c40247281dd21872d27aee3a35811582d54baacbb8c26b46d` |
| `monitoring/prometheus.yml` | `c472f9bcc1dfbf2f600ac0a6623fd642ec4a5ff3b3dbc6d8fb9e1b422c2f9c6e` |
| `scripts/collect-platform-status.py` | `a87a82077ce1673c6426a9ad95d6410a593ddcfc1914c7b3e06758e95b02db07` |
| `scripts/issue-owner-context-credential.py` | `ce3d4777587168a6c77e9c893114beeed9e044ba48dda83873b12c28fcd5e8c1` |
| `scripts/maintain-vault-credentials.py` | `f0e657a0b09404f79e7e5bcf21a136deff8499f26f599752825429da5854c3c3` |

These hashes are calculated from committed source bytes
at the explicitly accepted Git checkpoint.

The working-tree files were independently compared against
those committed bytes before documentation creation.

These are provenance records, not newly executed tests.

## 14. Remaining acceptance

- Portfolio-wide semantic and cross-view consistency verification.
- Detailed demonstration reconciliation against the final implementation.
- Mermaid parsing and visual rendering.
- All sixteen architecture acceptance criteria.
- Reconciliation of the existing standalone SVG.
- Project-wide evidence and requirements verification.
- Applicable implementation remediation.
- Final validated MVP freeze.

No runtime, configuration, credential, database,
deployment or acceptance state is modified.
