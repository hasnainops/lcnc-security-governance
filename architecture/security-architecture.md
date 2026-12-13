# LCNC Security Governance - Security Architecture

## 1. Purpose and baseline

This document describes the actual security-control placement,
decision authority, enforcement boundaries and residual risks
of the scoped LCNC security governance MVP.

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Master architecture:
d3e611fa2d3e2466d5275bee6fb78813bba96e0b

Data architecture checkpoint:
4dfa9b554b99f4f1ea3e3383b446c63bb2a0a779

Workflow architecture checkpoint:
194d504176b5d287af3bccd835ddf75fdd1584da

Component, capability, relationship and trust-boundary identities
are inherited from architecture-reference-register.md.

The local MVP is the implemented architecture.

Enterprise security extensions are not represented as already
implemented controls.

## 2. STRIDE security methodology

STRIDE is the sole threat-modelling framework used
for the scoped LCNC security governance MVP.

It identifies spoofing, tampering, repudiation,
information disclosure, denial of service and
elevation of privilege.

STRIDE is applied to actual protected assets,
information exchanges, processing responsibilities
and trust boundaries.

Each threat is mapped to its potential impact,
implemented controls, available evidence and
remaining security limitations.

Outstanding concerns require targeted confirmation,
remediation where necessary or an explicit documented
risk-treatment decision.

STRIDE is a threat-identification methodology.

It is not an access-control mechanism or a numerical
risk-scoring algorithm.

The existing deterministic application Risk Engine
remains separate from the architecture threat model.

## 3. SE-01 - Security control placement

```mermaid
flowchart TB

    USER["Citizen developer"]
    OWNER["Application owner"]
    REVIEWER["Applicable authorized reviewer"]
    SRC["Normalized enterprise event source"]

    PROXY["CMP-13 Appsmith publication proxy"]
    APP["CMP-01 Appsmith"]
    PORTAL["CMP-07 Governance Portal"]
    ROUTE["CMP-12 API routing"]

    DISC["CMP-02 Continuous Discovery"]
    ENT["CMP-14 Enterprise Discovery"]

    subgraph CONTROL["Governance processing"]
        API["CMP-05 / CMP-11 Governance API"]
        PRE["CAP-03 Publication preflight"]
        ACCESS["CAP-05 Access evaluation"]
        EGRESS["CAP-04 Controlled egress"]
        TRAIN["CAP-06 Owner context and training"]
        COMP["CAP-02 Dynamic compliance"]
        AUTO["CMP-16 Governance Automation"]
        JIT["CAP-07 JIT lifecycle"]

        API --- PRE
        API --- ACCESS
        API --- EGRESS
        API --- TRAIN
        API --- COMP
        AUTO --- JIT
    end

    ML["CMP-04 Advisory ML"]
    RISK["CMP-15 Deterministic risk"]
    SCAN["CMP-09 Security Scanner"]
    OPA["CMP-06 Mandatory policies"]

    GW["CMP-17 Transfer evaluation"]
    DLP["CMP-18 Sensitive-content inspection"]
    EXT["Approved external receiver"]

    VAULT["CMP-10 Scoped credentials and identity"]
    DB[("CMP-03 Governance evidence")]

    PROM["CMP-08 Prometheus"]
    GRAF["CMP-19 Grafana"]

    CI["CAP-12 Software validation"]
    SONAR["CMP-20 SonarQube"]
    ACCEPT["Explicit operational acceptance"]

    USER --> PROXY
    USER --> PORTAL
    OWNER --> PORTAL
    REVIEWER -->|"Applicable review interface"| AUTO
    PROXY -->|"Applicable preflight"| ROUTE
    PROXY -->|"Conditional forwarding"| APP
    APP -->|"Configured governed API requests"| ROUTE

    DISC -->|"Metadata collection"| APP
    DISC --> ROUTE

    SRC --> ENT
    ENT --> ML
    ENT --> ROUTE

    PORTAL --> ROUTE
    PORTAL -->|"Executive summary"| AUTO
    ROUTE --> API

    API --> ML
    API --> RISK
    API --> SCAN
    API --> OPA
    API --> AUTO
    API --> GW

    GW --> DLP
    EGRESS -->|"Permitted scoped HTTPS"| EXT

    API --> VAULT
    AUTO --> VAULT
    ENT --> VAULT
    DISC --> VAULT

    API --> DB
    AUTO --> DB
    ENT --> DB
    VAULT -->|"Credential management"| DB

    PROM -->|"Replica metrics"| API
    PROM --> OPA
    PROM --> GW
    PROM --> PROM
    GRAF --> PROM

    CI -.->|"Candidate evidence"| ACCEPT
    SONAR -.->|"Separate analysis evidence"| ACCEPT
    ACCEPT -.->|"Separate operator action"| CONTROL

    classDef ai fill:#ede9fe,stroke:#7c3aed,color:#3b0764
    classDef policy fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef enforce fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef data fill:#cffafe,stroke:#0e7490,color:#164e63

    class ML ai
    class RISK,OPA policy
    class PROXY,API,PRE,ACCESS,EGRESS,AUTO,JIT,GW,DLP enforce
    class DB data
```

Solid arrows represent principal caller or information exchanges.

Undirected edges within the governance group identify embedded
capability ownership, not independent network services.

API represents the two existing Governance API replicas.

The group does not represent another physical Docker network.

Stakeholder arrows represent applicable interaction
paths rather than universal access to every operation.

Owner credentials and reviewer identity use distinct
verification contracts.

The Appsmith-to-API relationship represents configured
application requests, not universal interception of
all application traffic.

The software validation edges represent evidence and separately
authorized acceptance decisions, not automatic deployment.

Detailed connectivity remains defined by network-architecture.md.

## 4. Security control domains

| Domain | Implemented control ownership | Security purpose |
|---|---|---|
| SEC-ARCH-01 Identity and access | Vault, Governance API, OPA, Automation | Scoped identity, access evaluation and temporary privilege |
| SEC-ARCH-02 Application security | Discovery, Scanner, Governance API, Appsmith proxy | Observed configuration, security findings and publication checks |
| SEC-ARCH-03 Data security | Governance API, Gateway, DLP, OPA | Classification, transfer policy and scoped execution |
| SEC-ARCH-04 Network security | Docker networks, Caddy, Nginx | Reduced exposure and controlled routing |
| SEC-ARCH-05 AI/ML security | ML Analytics, Governance API | Feature and model provenance, advisory decision limits |
| SEC-ARCH-06 Supply-chain security | CI, Trivy, ZAP, SonarQube, Dependabot | Candidate validation and security evidence |
| SEC-ARCH-07 Evidence security | PostgreSQL and application transactions | Structured records, constraints and scoped audit evidence |
| SEC-ARCH-08 Operational security | Prometheus, Grafana, host collector, Vault | Operational visibility, bounded dependencies and maintenance |

These are logical security responsibilities, not additional
services or architectural layers.

## 5. Decision authority and enforcement

| Security operation | Decision owner | Enforcement or persistence boundary |
|---|---|---|
| Appsmith enumeration | CMP-02 Discovery | Inventory and observation operations through API |
| Enterprise discovery | CMP-14 Enterprise Discovery | Assessed event persistence and canonical handoff |
| ML anomaly detection | CMP-04 ML Analytics | Advisory assessment, not authorization |
| ML classification | CMP-04 ML Analytics | Suggestion and confidence, not authoritative overwrite |
| Application risk | CMP-15 Risk Engine | Deterministic score and factors |
| Security scanning | CMP-09 Security Scanner | Eleven deterministic rules and applicable findings |
| Governance policy | CMP-06 OPA | API applies mandatory verdict |
| Governance decision | CMP-05 / CMP-11 | Applicable transaction and decision record |
| Publication authorization | Governance API preflight, applying applicable OPA and release eligibility checks | CAP-03 preflight and CMP-13 conditional forwarding |
| Native release comparison | CAP-13 | Separate isolated patched Appsmith acceptance |
| Access authorization | API and OPA | CAP-05 scoped evaluation and applicable operation gate |
| Temporary privilege | CMP-16 Automation | CAP-07 requests, grants, expiry and revocation |
| Human approval | Applicable reviewer | Automation authority and lifecycle checks |
| Sensitive-data inspection | CMP-18 DLP | Inspection findings supplied to Gateway |
| Transfer evaluation | CMP-17 Integration Gateway | Policy verdict returned to API |
| External execution | CMP-05 / CMP-11 | CAP-04 controlled outbound operation |
| Dynamic compliance | CAP-02 Governance API | Seven applicable control assessments |
| Owner context and training | CAP-06 Governance API | Authenticated declarations, assignments and completion |
| Training approval gate | CMP-16 Automation | Applicable approval readiness |
| Workload credentials | CMP-10 Vault | Scoped AppRole and database credential operations |
| Governance evidence | CMP-03 PostgreSQL | Constraints and application transactions |
| Software assurance | CAP-12 and associated tooling | Candidate-specific validation evidence |
| Operational status | Monitoring and host collector | Metrics, status and bounded functional probes |

OPA evaluates applicable policies.

The application or proxy owning the protected operation
applies the mandatory policy result.

AI, deterministic risk scoring and human approval cannot
override a valid mandatory BLOCK.

An unavailable policy dependency is not equivalent to a
valid policy denial or a successful permission decision.

## 6. Identity and credential protection

Workload-specific Vault AppRoles serve Governance API,
Enterprise Discovery, Governance Automation and Appsmith Discovery.

The two Governance API replicas use the applicable shared
workload role while remaining separate service instances.

Protected runtime files deliver workload AppRole material.

Vault issues short-lived database credentials for the applicable
database clients and supplies the scoped Appsmith integration secret.

The inspected bootstrap configures a 15-minute default database
credential lease and one-hour maximum TTL.

These are configuration values, not fresh live lease measurements.

The Appsmith account credential remains platform-issued;
Vault management does not establish automatic password rotation
inside the source platform.

Applicable security reviewer identity is verified through Vault.

Ordinary and senior security-review authority remain distinct.

Owner context and training completion use application-scoped
owner credentials with stored token digests and applicable
ownership, validity and revocation checks.

These identity mechanisms do not establish enterprise SSO,
MFA or universal authenticated service-to-service communication.

The local development configuration and any remaining
administrative or static fallback paths require separate review.

See identity-access-architecture.md for the detailed identity controls.

## 7. Confidentiality and controlled information movement

Authoritative application classification is maintained separately
from advisory ML classification.

DLP inspects applicable content and field evidence.

The effective transfer sensitivity cannot be reduced merely
by supplying a less-sensitive classification.

The Gateway evaluates transfer policy but does not send the
external request.

The controlled execution operation requires applicable identity,
access authorization, active export privilege, application policy,
transfer evaluation and destination validation.

The API derives destination trust from the implemented
server-owned configuration.

The controlled executor performs final destination validation
and pinned outbound communication.

Raw sensitive transfer content is excluded from persisted
transfer audit records.

The local MVP does not provide universal network-wide
exfiltration prevention.

## 8. Integrity and accountability

PostgreSQL retains applicable inventory, observation,
assessment, policy, decision, approval, privilege,
training and enforcement evidence.

Database constraints support structural consistency.

Application transactions establish applicable state transitions.

Decision fingerprints and release evidence bind applicable
publication decisions to observed inputs.

A preflight permission does not establish actual native
release commitment.

Human approval remains distinct from deterministic
governance decision persistence.

Training completion is authenticated self-attestation.

Current-owner authentication and application-wide training
readiness are separate checks. Ownership-change readiness
remains an unresolved implementation assurance concern.

Evidence digests, database constraints and lifecycle events
do not independently guarantee non-repudiation, immutability
or cryptographic tamper resistance.

The existing cascade-delete relationships can remove
dependent historical evidence.

TM-21 in threat-model.md records the corrected source receipt
constraint and remaining deployment verification.

A failed receipt does not undo external execution.
A rejected destination does not establish successful delivery.

## 9. Network and transport security

Appsmith is attached only to appsmith_restricted.

The governed Appsmith entry uses its dual-homed Caddy proxy.

The stable API endpoint joins the restricted and default
networks and routes to the two API replicas.

Twelve published interfaces are loopback-bound.

Eight services have no published host port.

Private Docker connectivity and localhost binding do not
establish caller authentication or universal authorization.

The default network is non-internal.

The inspected local Vault and service communication uses HTTP.

The governance database configuration uses sslmode=disable.

The scoped external execution uses the implemented HTTPS
destination restrictions.

The architecture does not establish universal internal TLS,
mTLS or an outbound firewall.

## 10. AI/ML security and limitations

Actual ML responsibilities include applicable Isolation Forest
anomaly assessment and TF-IDF / Logistic Regression classification.

Appsmith inventory discovery remains deterministic.

Unknown applications are not automatically confirmed
unauthorized Shadow IT.

The enterprise candidate condition uses applicable
registration, authorization and anomaly evidence.

Missing temporal or current-state feature evidence remains
pending or otherwise explicitly qualified.

Governance outcomes are not used as authoritative anomaly
input labels or decision features in the inspected model contract.

Model version and artifact provenance support evidence
interpretation but do not provide complete model integrity
against privileged source or artifact modification.

Synthetic dataset validation is not evidence of production accuracy.

No production model drift-management or automatic
retraining capability is established.

ML cannot independently authorize publication, privileged
access or outbound data execution.

## 11. Security dependency and failure boundaries

| Dependency | Scoped security behavior | Remaining limitation |
|---|---|---|
| OPA | Mandatory evaluation failure cannot create new clearance | Existing persisted state and dependency recovery require care |
| DLP | Protected transfer inspection failure prevents send | Legitimate transfer availability affected |
| Integration Gateway | Invalid or unavailable mandatory evaluation prevents send | Evaluation error is not a guaranteed persisted BLOCK receipt |
| Risk Engine | Missing required risk evidence is not a successful assessment | Governance evaluation may fail |
| ML Analytics | Missing applicable evidence remains qualified | Advisory coverage and production accuracy limited |
| Security Scanner | Missing scan is not a clean scan | Scanner coverage limited to observed configuration |
| Vault | New credential issuance or identity lookup may fail | Cached credentials and static fallback boundaries require review |
| Governance Automation | Routing or reviewer operations may fail | A committed governance decision may already exist |
| Training assignment | Automatic path marks applicable state stale on assignment failure | Downstream operations depend on subsequent retry |
| PostgreSQL | Persistence or required state retrieval may fail | Shared dependency and evidence-recovery limitations |
| API Caddy | Stable routing can become unavailable | Replica redundancy does not remove Caddy dependency |
| Host | Local runtime and maintenance can become unavailable | Single-host availability limitation |

The system uses operation-specific fail-closed behavior.

It does not establish that every possible request or failure
combination is universally mediated by these controls.

## 12. Software supply-chain security

Existing validation includes applicable regression tests,
OPA policy tests, Trivy scanning, Compose validation,
OWASP ZAP and dependency update automation.

SonarQube is separately available analysis tooling.

Its deployment does not establish a mandatory current
GitHub Actions Quality Gate.

Validation evidence must be attributed to the exact
candidate source and image where applicable.

Successful CI validation is distinct from isolated acceptance
and operational deployment.

Outstanding dependency upgrades and image provenance
limitations remain subject to the existing assurance process.

## 13. Production boundary and security design trade-offs

The implemented environment prioritizes a demonstrable
local security-governance control architecture.

The following are not established production capabilities:

- Enterprise SSO and MFA.
- Universal strong API and workload authentication.
- Universal TLS or mTLS.
- Production-hardened persistent Vault and HA.
- Mandatory mediation of all enterprise outbound traffic.
- Tamper-evident and independently retained audit records.
- Enterprise SIEM, PAM and LMS integration.
- Complete source-platform and enterprise connector coverage.
- Production model validation and drift management.
- Multi-host high availability and tested disaster recovery.
- Universal software signing and independently verified provenance.

These remain production design considerations rather than
hidden additions to the scoped MVP.

The local deployment reduces implementation complexity at
the cost of shared infrastructure dependencies and narrower
security and operational assurance.

## 14. Traceability

- architecture-reference-register.md
- network-architecture.md
- data-flow-diagram.md
- database-architecture.md
- governance-workflow.md
- diagrams/04-security-trust-boundaries.md
- threat-model.md
- architecture-gap-register.md
- ../compliance/learning-objective-assurance-matrix.md

The detailed security architecture must remain consistent
with all six learning objectives and their scoped acceptance.

No outstanding runtime assurance issue is closed by this
documentation reconciliation.

Final rendering and cross-architecture verification remain pending.
