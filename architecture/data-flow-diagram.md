# LCNC Security Governance - Data-Flow Architecture

## 1. Purpose and baseline

This architecture describes information movement through the
existing AI-assisted LCNC security governance MVP.

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Master logical architecture:
d3e611fa2d3e2466d5275bee6fb78813bba96e0b

System architecture checkpoint:
b884f7d4893824a2a15cb18072006f4dd826bc2d

Network architecture checkpoint:
ed066bba55c1eb681b362da45fffa1dd056329cf

Component, capability, relationship and trust-boundary identities
are inherited from architecture-reference-register.md.

The data-flow diagrams represent data movement, not a universal
execution sequence or physical network topology.

## 2. Data-flow notation

- External entities represent actors or systems outside the MVP boundary.
- Processes represent actual service or embedded processing responsibilities.
- Cylinders represent persistent or versioned data stores.
- Directed arrows identify the information being exchanged.
- Dashed arrows identify configured or separately qualified relationships.
- Repeated component identities across diagrams represent the same component.
- Logical data domains do not represent additional deployed databases.

CMP-05 and CMP-11 are represented together when describing their
shared Governance API processing responsibilities.

CMP-12 is the Caddy routing endpoint and is not an additional
application processing service.

The detailed DFDs concentrate on application data and evidence.
The network architecture defines their actual communication paths.

## 3. DF-00 - Context-level data-flow diagram

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 100, "rankSpacing": 180}}}%%
flowchart LR

    subgraph INPUTS["Incoming data - external entities"]
        direction TB

        DEV_IN["Citizen Developer"]
        OWNER_IN["Application / Business Owner"]
        REVIEW_IN["Authorized Reviewer"]
        EXEC_IN["Executive / Risk Stakeholder"]
        OPERATOR_IN["Platform Operator"]
        SOURCE_IN["Normalized Enterprise Event Source"]
        CALLER_IN["Scoped Operation Caller"]
        RECEIVER_IN["Approved External Receiver"]
    end

    SYSTEM(["P0 - LCNC Security Governance MVP"])

    subgraph OUTPUTS["Outgoing data - same external entities"]
        direction TB

        DEV_OUT["Citizen Developer"]
        OWNER_OUT["Application / Business Owner"]
        REVIEW_OUT["Authorized Reviewer"]
        EXEC_OUT["Executive / Risk Stakeholder"]
        OPERATOR_OUT["Platform Operator"]
        SOURCE_OUT["Normalized Enterprise Event Source"]
        CALLER_OUT["Scoped Operation Caller"]
        RECEIVER_OUT["Approved External Receiver"]
    end

    DEV_IN -->|"Application creation and modification"| SYSTEM
    SYSTEM -->|"Application responses and applicable guidance"| DEV_OUT

    OWNER_IN -->|"Owner context and training attestation"| SYSTEM
    SYSTEM -->|"Assignments and completion status"| OWNER_OUT

    REVIEW_IN -->|"Review and privilege decisions"| SYSTEM
    SYSTEM -->|"Risk evidence and pending requests"| REVIEW_OUT

    EXEC_IN -->|"Governance evidence queries"| SYSTEM
    SYSTEM -->|"Executive summaries and risk visibility"| EXEC_OUT

    OPERATOR_IN -->|"Configuration and maintenance inputs"| SYSTEM
    SYSTEM -->|"Operational and validation evidence"| OPERATOR_OUT

    SOURCE_IN -->|"Normalized discovery events"| SYSTEM
    SYSTEM -->|"Ingestion and assessment status"| SOURCE_OUT

    CALLER_IN -->|"Operation requests and applicable credentials"| SYSTEM
    SYSTEM -->|"Authorization and execution status"| CALLER_OUT

    RECEIVER_IN -->|"Upstream response"| SYSTEM
    SYSTEM -->|"Authorized scoped HTTPS payload"| RECEIVER_OUT

    classDef process fill:#e0f2fe,stroke:#0369a1,color:#0c4a6e
    class SYSTEM process

    classDef entity fill:#f8fafc,stroke:#64748b,color:#1e293b

    class DEV_IN,OWNER_IN,REVIEW_IN,EXEC_IN,OPERATOR_IN,SOURCE_IN,CALLER_IN,RECEIVER_IN entity
    class DEV_OUT,OWNER_OUT,REVIEW_OUT,EXEC_OUT,OPERATOR_OUT,SOURCE_OUT,CALLER_OUT,RECEIVER_OUT entity

    style INPUTS fill:#f8fafc,stroke:#cbd5e1
    style OUTPUTS fill:#f8fafc,stroke:#cbd5e1
```

The incoming and outgoing groups repeat the same eight
external entities for visual clarity.

They do not represent sixteen distinct external entities.
There is one logical P0 system.

Application creation and modification describes the
external interaction category, not unconditional permission
to perform either operation.

Identified auto-publishing creation and clone routes remain
blocked by the current publication guard.

The context boundary includes the local Appsmith runtime,
Governance Portal, governance services, PostgreSQL, Vault
and operational monitoring services.

External entities identify responsibilities, not necessarily
distinct individuals or newly implemented authorization roles.

Reviewer interactions use the applicable implemented service
interfaces. The diagram does not imply that every decision
operation is available through the Governance Portal UI.

The enterprise source represents the implemented ingestion
contract, not comprehensive production connector deployment.

The external receiver represents the scoped controlled-egress
destination, not every possible LCNC integration.

The context diagram groups external interactions by role.
The detailed views explain their internal processing and
supporting operational paths.

## 4. DF-01 - Core governance and publication evidence

```mermaid
flowchart LR

    SOURCE["Discovery Evidence"]
    DEV["Citizen Developer"]
    EXEC["Executive / Risk Stakeholder"]
    APP["CMP-01 Appsmith"]
    PORTAL["CMP-07 Governance Portal"]
    PROXY["CMP-13 Appsmith Proxy"]
    ROUTE["CMP-12 API Caddy"]

    API(["CMP-05 / CMP-11 Governance API"])

    RISK(["CMP-15 Risk Engine"])
    SCAN(["CMP-09 Security Scanner"])
    OPA(["CMP-06 Policy Evaluation"])
    AUTO(["CMP-16 Governance Automation"])

    DB[("CMP-03 PostgreSQL")]
    PRE(["CAP-03 Publication Preflight"])
    COMPLY(["CAP-02 Dynamic Compliance"])

    DEV -->|"Application and publication requests"| PROXY
    PROXY -->|"Permitted application requests"| APP
    APP -->|"Application responses"| PROXY
    PROXY -->|"Application response or denial"| DEV

    EXEC -->|"Governance summary queries"| PORTAL
    PORTAL -->|"Executive summary request"| AUTO
    AUTO -->|"Executive governance summary"| PORTAL
    PORTAL -->|"Executive reporting evidence"| EXEC

    SOURCE -->|"Application identity and observations"| ROUTE
    PORTAL -->|"Inventory and evidence queries"| ROUTE
    ROUTE -->|"Routed request data"| API
    API -->|"Response data"| ROUTE
    ROUTE -->|"Governance evidence"| PORTAL

    API -->|"Application and observation records"| DB
    DB -->|"Current inventory and assessment evidence"| API

    API -->|"Normalized risk facts"| RISK
    RISK -->|"Score, level and contributing factors"| API

    API -->|"Application and workflow metadata"| SCAN
    SCAN -->|"Rule findings, severity and scan status"| API

    API -->|"Applicable governance facts"| OPA
    OPA -->|"Policy verdict and reasons"| API

    API -->|"Risk, scan, policy and governance evidence"| DB

    API -->|"Application approval-routing context"| AUTO
    DB -->|"Current governance and training evidence"| AUTO
    AUTO -->|"Approval requests and workflow events"| DB
    AUTO -->|"Routing outcome"| API

    DB -->|"Applicable control evidence"| COMPLY
    COMPLY -->|"Control status and assessment evidence"| DB
    COMPLY -->|"Compliance result"| API

    PROXY -->|"Method, URI and branch context"| ROUTE
    API -->|"Applicable publication request context"| PRE
    DB -->|"Current release, decision and training evidence"| PRE
    PRE -->|"Publication policy input"| OPA
    OPA -->|"Publication decision"| PRE
    PRE -->|"Scoped access enforcement evidence"| DB
    PRE -->|"Preflight result"| API
    API -->|"Preflight result"| ROUTE
    ROUTE -->|"Preflight response"| PROXY

    classDef policy fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef process fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef store fill:#cffafe,stroke:#0e7490,color:#164e63

    class RISK,OPA,COMPLY policy
    class API,SCAN,AUTO,PRE process
    class DB store
```

Publication preflight and dynamic compliance are embedded
Governance API capabilities, not additional network services.

The application request path is conditional on the applicable
proxy checks. Ordinary application requests do not require
the same governance evaluation as protected publication requests.

The permitted-request arrow does not establish that the
stock Appsmith runtime committed a release.

Executive summary requests follow the dedicated Portal-to-
Governance Automation route, rather than ordinary API routing.

The diagram represents information exchanges, not an exact
request sequence or a universal successful execution path.

The API persists applicable governance evidence.

The automatic governance path can reuse current evidence
and separately retry downstream workflow operations.

Training-assignment failure in that path marks current
governance state stale and leaves approval routing pending.

Mandatory policy denial takes precedence over AI signals
and numerical risk scores.

An assessed anomaly or classification advisory can require
review independently of the numerical risk score.

The publication path evaluates applicable release binding,
current observations, governance decisions, review evidence,
training readiness and mandatory policy requirements.

Preflight permission does not establish native release commitment.

The stock operational Appsmith runtime must remain distinct
from the separately validated native release-digest guard.

## 5. DF-02 - Discovery and AI/ML intelligence

```mermaid
flowchart LR

    APP["CMP-01 Appsmith"]
    DISC(["CMP-02 Continuous Discovery"])
    SOURCE["Normalized Enterprise Event Source"]
    ENT(["CMP-14 Enterprise Discovery"])

    ROUTE["CMP-12 API Caddy"]
    API(["CMP-05 / CMP-11 Governance API"])

    FEAT(["CAP-08 Applicable Feature Preparation"])
    ML(["CMP-04 ML Analytics"])

    MODEL[("Versioned Model Artifacts")]
    DB[("CMP-03 PostgreSQL")]
    VAULT(["CMP-10 Vault Credential Service"])
    OWNER["Authenticated Owner Context"]

    DISC -->|"Workload authentication and credential request"| VAULT
    VAULT -->|"Scoped Appsmith integration credential"| DISC
    DISC -->|"Authenticated metadata queries"| APP
    APP -->|"Application and workflow metadata"| DISC

    DISC -->|"Inventory and observation evidence"| ROUTE
    ROUTE -->|"Discovery evidence and assessment requests"| API

    DB -->|"Canonical inventory and historical observations"| API
    API -->|"Current inventory and observation evidence"| DB

    OWNER -->|"Purpose and declared field evidence"| ROUTE
    API -->|"Owner-context evidence"| DB

    API -->|"Relevant application and observation evidence"| FEAT

    FEAT -->|"Temporal or snapshot anomaly inputs"| ML
    FEAT -->|"Text and metadata classification inputs"| ML

    MODEL -->|"Trained model artifacts"| ML

    ML -->|"Anomaly assessment and score"| API
    ML -->|"Classification suggestion and confidence"| API

    API -->|"ML assessment and advisory evidence"| DB

    SOURCE -->|"Normalized event and anomaly features"| ENT
    ENT -->|"Sufficient anomaly feature payload"| ML
    ML -->|"Enterprise anomaly assessment"| ENT

    ENT -->|"Source event and assessment record"| DB
    ENT -->|"Existing assessed result and source identity"| ROUTE
    API -->|"Applicable assessment and handoff response"| ROUTE
    ROUTE -->|"Governance handoff status"| ENT
    ENT -->|"Ingestion and assessment status"| SOURCE

    API -->|"Canonical enterprise handoff evidence"| DB

    classDef ai fill:#ede9fe,stroke:#7c3aed,color:#3b0764
    classDef process fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    classDef store fill:#cffafe,stroke:#0e7490,color:#164e63

    class ML ai
    class DISC,ENT,API,FEAT,VAULT process
    class MODEL,DB store
```

Continuous Appsmith Discovery enumerates and compares
application inventory through deterministic operations.

It does not perform direct ML inference.

The Governance API prepares or coordinates applicable
application features and calls ML Analytics.

CAP-08 represents feature-preparation and model-artifact
responsibilities, not a separately deployed feature store
or independent database client.

ML-specific transformations may execute within the ML
service itself. The diagram abstracts these internal
processing details without inventing another service.

Vault is a credential-management service with its own
state, rather than an ordinary application data store.

Temporal anomaly analysis depends on the required observed
history and feature completeness.

Snapshot anomaly analysis uses its supported current-state
features when the applicable evidence is available.

The snapshot path does not invent unavailable temporal evidence.

Classification uses TF-IDF and Logistic Regression.

Anomaly detection uses the implemented Isolation Forest models.

Model artifacts remain separate from PostgreSQL governance evidence.

The authoritative governed classification is not automatically
overwritten by an ML classification suggestion.

Enterprise Discovery has a distinct direct ML call path.

Its assessed-result handoff does not require repeating the same
inference inside the Governance API.

Missing or insufficient features may leave assessment pending.

Potential Shadow IT candidates combine applicable unregistered,
authorization and anomaly conditions.

An unregistered application is not automatically a confirmed
malicious or unauthorized application.

Prometheus metrics are not inputs to this ML pipeline.

## 6. DF-03 - Controlled egress and sensitive-data processing

```mermaid
flowchart LR

    CALLER["Scoped caller"]
    ROUTE["CMP-12 API Caddy"]

    subgraph API["CMP-05 / CMP-11 Governance API"]
        AUTH["CAP-05 Authorization"]
        EVAL["Transfer evaluation"]
        SEND["CAP-04 Controlled HTTPS execution"]
    end

    VAULT["CMP-10 Vault"]
    AUTO["CMP-16 Governance Automation"]
    OPA["CMP-06 OPA"]
    GW["CMP-17 Integration Gateway"]
    DLP["CMP-18 DLP Engine"]
    DB[("CMP-03 PostgreSQL")]
    DNS["DNS resolver"]
    EXT["Approved external receiver"]

    CALLER <-->|"Request / result"| ROUTE
    ROUTE <-->|"Request / authorization result"| AUTH

    AUTH <-->|"Identity verification"| VAULT
    AUTH <-->|"JIT export grant check"| AUTO
    AUTH <-->|"Access and application policy"| OPA
    AUTH <-->|"Application facts / decision evidence"| DB

    AUTH -->|"Authorized request"| EVAL

    EVAL <-->|"Initial destination validation"| DNS
    EVAL <-->|"Content / transfer verdict"| GW
    GW <-->|"Content / sensitivity findings"| DLP
    EVAL <-->|"Application facts / evaluation record"| DB

    EVAL -->|"Valid persisted ALLOW"| SEND

    SEND <-->|"Final destination validation"| DNS
    SEND <-->|"HTTPS request / response"| EXT
    SEND -->|"Execution receipt"| DB

    EVAL -->|"Evaluation result"| ROUTE
    SEND -->|"Execution result"| ROUTE
```

Paired arrows represent request and response exchanges.

Authorization verifies the caller, evaluates access policy,
requires an active scoped JIT export grant and evaluates
application policy.

Initial destination validation precedes transfer evaluation.

Only a valid, persisted ALLOW evaluation can proceed to
final destination validation and controlled HTTPS execution.

The executor must reject unsafe destinations before sending.

Authorization denial, transfer BLOCK, invalid evaluation
and failure to persist the required evaluation prevent sending.

For a valid BLOCK evaluation in controlled egress, the API
records blocked_before_send without contacting the receiver.

If an ALLOW evaluation is followed by final destination
rejection, the API records rejected_after_allow while retaining
the original ALLOW evaluation. Migration 029 permits this
combination; confirm it is applied in the target database.

A receipt persistence failure after sending cannot undo
external delivery.

Receipt persistence is separate from external execution.
Receipt persistence failure remains a separate operational
concern even with the corrected outcome constraint.

WF-07 describes the detailed operation and failure sequence.

DF-03 describes information exchanges for the controlled-egress
operation, not the exact chronological order of every check.

DNS resolution represents the existing resolver dependency.
It is not an additional Compose service or a newly deployed
security control.

The external destination is validated through the implemented
controlled-execution safeguards. The resolver representation
does not establish dedicated DNS-security infrastructure.

The standalone evaluation endpoint has a narrower contract.
It does not execute a transfer and must not be represented
as having all controlled-egress authorization requirements.

Raw transfer content is processed by Governance API,
Integration Gateway and DLP Engine where applicable.

Raw sensitive transfer content is excluded from persisted
integration_transfer_events audit records.

The retained evidence includes applicable destination metadata,
classification, sensitivity findings, decisions, reasons,
timestamps and enforcement outcome.

The controlled execution path requires the implemented
identity, privilege, application-policy, transfer-policy
and destination requirements.

The executor applies the implemented destination validation,
public-address checks and pinned HTTPS connection safeguards.

An authorization failure may reject the operation before
transfer evaluation or enforcement-receipt persistence.

A gateway BLOCK does not authorize an external request.

An ALLOW evaluation alone does not prove external execution.

Applicable enforcement outcome values include:

- blocked_before_send
- forwarded_upstream
- delivery_unconfirmed

A forwarded upstream response is not proof of successful
remote business processing.

Delivery unconfirmed does not prove that no data reached
the destination.

Execution and receipt persistence have separate failure
boundaries and are not a distributed atomic transaction.

The scope is the implemented controlled-egress operation,
not network-wide prevention of all data exfiltration.

## 7. DF-04 - Approvals, JIT and citizen developer enablement

```mermaid
flowchart LR

    OWNER["Application Owner"]
    REVIEW["Applicable Authorized Reviewer"]
    REQUESTER["Privilege Requester"]
    PORTAL["CMP-07 Governance Portal"]
    ROUTE["CMP-12 API Caddy"]

    API(["CMP-05 / CMP-11 Governance API"])
    TRAIN(["CAP-06 Owner Context and Training"])
    subgraph AUTOMATION["CMP-16 Governance Automation"]
        AUTO(["Approval and Escalation Processing"])
        JIT(["CAP-07 JIT Lifecycle"])
    end

    VAULT["CMP-10 Vault"]
    DB[("CMP-03 PostgreSQL")]

    OWNER -->|"Owner context and completion attestation"| PORTAL
    PORTAL -->|"Owner credential and protected request"| ROUTE
    ROUTE -->|"Applicable owner and training request"| API
    API -->|"Owner context and training input"| TRAIN

    DB -->|"Current owner, credential digest and assignments"| TRAIN
    TRAIN -->|"Validated declarations and context evidence"| DB
    TRAIN -->|"Assignments, completions and training events"| DB

    DB -->|"Applicable control and training evidence"| TRAIN
    TRAIN -->|"Guidance and training readiness"| API
    API -->|"Result and achievement evidence"| ROUTE
    ROUTE -->|"Guidance, status and assignments"| PORTAL
    PORTAL -->|"Developer-facing feedback"| OWNER

    API -->|"Governance outcome routing context"| AUTO

    REVIEW -->|"Applicable reviewer decision and credential"| AUTO
    AUTO -->|"Reviewer identity lookup"| VAULT
    VAULT -->|"Verified applicable identity context"| AUTO

    DB -->|"Governance decision and required-training state"| AUTO
    AUTO -->|"Approval state, decision reason and events"| DB

    AUTO -->|"Applicable review status"| REVIEW

    REQUESTER -->|"Scoped privilege request"| JIT
    REVIEW -->|"Applicable privilege decision"| JIT

    JIT -->|"Applicable request or grant status"| REQUESTER
    JIT -->|"Applicable privilege decision result"| REVIEW

    API -->|"Applicable active-grant lookup"| JIT
    DB -->|"Current request, grant and application state"| JIT
    JIT -->|"Privilege requests, grants and lifecycle events"| DB
    JIT -->|"Applicable grant context"| API

    classDef process fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef store fill:#cffafe,stroke:#0e7490,color:#164e63

    class API,TRAIN,AUTO,JIT process
    class DB store
```

Training and owner-context processing are embedded API capabilities.

JIT lifecycle processing belongs to Governance Automation.

Approval processing and JIT processing are embedded
responsibilities of the same deployed service.

They do not imply two Automation containers or an independent
network connection between the embedded capabilities.

Applicable API grant lookups use Governance Automation.
Grant evidence is subsequently used by the API within its
applicable access-policy evaluation.

The direct reviewer and requester relationships are logical
service interactions using applicable interfaces.

They do not assert that all organizational actors share
the same authentication or authorization mechanism.

Owner-context authentication uses the existing application-scoped
credential binding.

Stored owner credential evidence includes a token digest,
not the reusable plaintext owner token.

Training completion checks applicable current ownership,
credential scope and active assignment state.

A successful completion persists the applicable completion,
assignment update and lifecycle event.

Completion is authenticated self-attestation rather than
independent verification of learning mastery.

Security scores, recommendations and achievements are deterministic.

Automation reads applicable persisted training requirements
when evaluating whether approval can proceed.

AUTO_APPROVE creates a separate human-confirmation workflow
when routing succeeds.

It does not universally require completed human confirmation
before the implemented automatic publication eligibility path.

Human approval does not override mandatory policy BLOCK.

JIT authorization remains scoped to the implemented subject,
application, action and validity conditions.

### Context-level information exchange reconciliation

The following table traces the DF-00 context exchanges
to the detailed views and supporting architecture sections.

| Context entity | Detailed representation |
|---|---|
| Citizen Developer | DF-01 application requests, responses and conditional publication forwarding; DF-04 applicable developer guidance |
| Application / Business Owner | DF-02 declared owner context; DF-04 authenticated training and feedback |
| Authorized Reviewer | DF-04 approval and applicable privilege decisions and returned status |
| Executive / Risk Stakeholder | DF-01 executive-summary request and response |
| Platform Operator | Section 11 operational and software validation information; detailed operational architecture follows in Step 190J |
| Normalized Enterprise Event Source | DF-02 normalized event ingestion and returned assessment status |
| Scoped Operation Caller | DF-03 authorization, transfer content and execution status; DF-04 applicable privilege requests |
| Approved External Receiver | DF-03 scoped HTTPS payload and upstream response |

The detailed views decompose selected implemented security
and governance information flows.

Supporting operational information is also described in
Section 11 and the technical architecture.

This mapping reconciles the context-level responsibilities.
It does not assert formal exhaustive DFD balancing for every
API endpoint, administrative operation or Appsmith feature.

## 8. Data-store responsibilities

| Store | Component / capability | Purpose |
|---|---|---|
| DS-01 | CMP-03 PostgreSQL | Structured governance state and historical evidence |
| DS-02 | CAP-08 Model artifacts | Versioned trained models and associated metadata |
| DS-03 | CMP-10 Vault | Managed credentials and workload identity material |
| DS-04 | CMP-08 Prometheus TSDB | Operational time-series metrics |
| DS-05 | CAP-09 Platform snapshot | Host-generated container status evidence |
| DS-06 | Git and CI evidence | Source provenance and software validation evidence |

These store identifiers describe distinct information
responsibilities, not additional deployed database services.

The four direct governance database clients remain:

- CMP-05 Governance API A.
- CMP-11 Governance API B.
- CMP-14 Enterprise Discovery.
- CMP-16 Governance Automation.

Vault performs separate database credential-management operations.

Workload SQL does not flow through Vault.

The Governance Portal does not access PostgreSQL directly.

Appsmith maintains its own internal application storage.
It is separate from the governance PostgreSQL database.

The six registered stores describe governance and supporting
evidence responsibilities, not every internal platform store.

Prometheus TSDB is not the application governance database.

Model artifacts are not claimed to be stored in PostgreSQL.

## 9. Data sensitivity and persistence

The following design-time handling categories describe the
security characteristics of information flowing through the MVP.

They are not claims that every record has been classified
by the ML model or assigned a formal enterprise retention policy.

| Data category | Principal processing | Persistence and security consideration |
|---|---|---|
| Application metadata | Discovery and API | Canonical inventory and observation evidence |
| Owner identity and purpose | API | Application-scoped ownership and declarations |
| Workflow and connector metadata | Discovery and scanner | Bounded observed evidence; no universal runtime tracing |
| ML feature inputs | API, Enterprise Discovery, ML | Evidence completeness and model provenance |
| ML results | ML and API | Advisory scores, suggestions and confidence |
| Authoritative classification | Governance API | Governed classification remains authoritative |
| Risk factors | Risk Engine and API | Deterministic assessment evidence |
| Security findings | Scanner and API | Rule, severity and remediation evidence |
| Policy inputs and results | API and OPA | Applicable facts, verdicts and reasons |
| Release evidence | Discovery and publication preflight | Freshness, source binding and applicable digest |
| Review information | Automation | Reviewer identity, decision and justification |
| Privilege information | Automation and API | Applicable scope, grant status and expiration |
| Raw transfer payload | API, Gateway and DLP | Sensitive processing; excluded from transfer audit record |
| Transfer receipts | API | Evaluation and execution evidence remain distinct |
| Training evidence | API and Automation | Assignment and authenticated self-attestation |
| Owner credentials | API | Scoped verification and stored token digest |
| Workload credentials | Vault and workloads | Protected lifecycle; not ordinary dashboard evidence |
| Operational metrics | Prometheus and Grafana | Separate time-series monitoring path |
| Platform status | Host collector and API | Read-only snapshot and freshness validation |

## 10. Evidence persistence and database domains

The inspected PostgreSQL public schema contains 23 tables.

The physical foreign keys, cardinalities, uniqueness,
nullability and integrity constraints are documented in
database-architecture.md.

DB-01A, DB-01B and DB-01C collectively represent the same
23-table governance database.

| Domain | Tables |
|---|---|
| Canonical inventory | applications |
| Discovery | discovery_observations, enterprise_discoveries |
| ML intelligence | ml_assessments, classification_assessments |
| Risk and governance | risk_assessments, policy_decisions, governance_decisions |
| Security assessment | security_scans, security_findings |
| Transfer evidence | integration_transfer_events |
| Access evidence | access_decisions |
| Human approval | approval_requests, approval_events |
| Temporary privileges | privilege_requests, privilege_grants, privilege_events |
| Dynamic compliance | dynamic_compliance_assessments |
| Training | training_assignments, training_completions, training_events |
| Owner context | application_owner_credentials, application_owner_contexts |

These are logical data domains within one governance database.

They do not establish foreign-key relationships merely by
being listed within the same domain.

Historical evidence retention does not establish an
immutable or tamper-evident audit ledger.

The detailed ERD must account for actual delete behavior,
uniqueness, nullability and applicable application-level
constraints.

## 11. Cross-cutting operational information flows

Prometheus retrieves metrics from API A, API B, OPA,
Integration Gateway and itself.

Grafana queries Prometheus.

The host collector writes platform-status evidence to the
snapshot consumed by Governance API.

The functional-status capability probes the configured
inventory interfaces and bounded OPA policy scenarios.

These operational paths remain distinct from application
security ML inference.

Git, CI and local analysis tooling produce source and
software validation evidence.

A validation result does not automatically establish that
the corresponding artifact was deployed.

## 12. Trust-boundary reconciliation

| Boundary | Applicable information movement |
|---|---|
| TB-01 | User requests, applicable credentials and returned evidence |
| TB-02 | Appsmith metadata and publication request context |
| TB-03 | Routed application requests and backend assessment data |
| TB-04 | Credential issuance and applicable identity validation |
| TB-05 | Direct SQL and retained governance evidence |
| TB-06 | ML feature inputs, artifacts and advisory results |
| TB-07 | Sensitive payload and controlled external response |
| TB-08 | Review decisions, privilege state and owner training evidence |
| TB-09 | Source provenance and CI acceptance evidence |
| TB-10 | Operational inspection, metrics and status snapshots |
| TB-11 | Separate native release-manifest and commitment evidence |

Logical trust boundaries do not imply separate physical networks.

The network architecture remains authoritative for physical
membership and configured communication paths.

The security architecture will reconcile threats, controls
and residual risks associated with these exchanges.

## 13. Shared relationship traceability

| DFD | Principal reference-register relationships |
|---|---|
| DF-00 | REL-01, REL-05, REL-22, REL-37 and applicable user-facing interactions |
| DF-01 | REL-03, REL-04, REL-06, REL-13, REL-14, REL-16, REL-17, REL-18, REL-19 |
| DF-02 | REL-08, REL-09, REL-10, REL-11, REL-12, REL-13, REL-15, REL-26, REL-37 |
| DF-03 | REL-04, REL-13, REL-18, REL-19, REL-20, REL-21, REL-22, REL-23 |
| DF-04 | REL-05, REL-06, REL-13, REL-14, REL-19, REL-24 |

This is a principal relationship mapping, not an exhaustive
one-to-one mapping of every logical data exchange to a
separate network connection.

The diagrams may expose additional embedded process-level
data movement without introducing additional services.

The detailed relationship register may be reconciled further
during portfolio validation.

## 14. Implementation anchors

- ../discovery/appsmith_discovery.py
- ../enterprise-discovery/app/main.py
- ../governance-api/app/
- ../governance-api/app/automatic_governance.py
- ../governance-api/app/appsmith_publish.py
- ../governance-api/app/integration.py
- ../governance-api/app/access.py
- ../governance-api/app/owner_context.py
- ../governance-api/app/training.py
- ../governance-automation/app/
- ../ml-analytics/
- ../risk-engine/
- ../security-scanner/
- ../integration-gateway/
- ../dlp-engine/
- ../policies/
- ../database/
- ../monitoring/
- ../compliance/learning-objective-assurance-matrix.md
- architecture-reference-register.md
- network-architecture.md
- system-architecture.md

## 15. Remaining acceptance work

- Detailed workflow architecture.
- Threat-model and trust-boundary reconciliation.
- Mermaid parsing and rendering.
- Final portfolio-level context and DFD consistency verification.
- Complete cross-diagram acceptance.

This document does not claim new runtime functionality,
production deployment or closure of outstanding assurance findings.
