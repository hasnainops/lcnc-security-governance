# Seven-Layer AI-Assisted LCNC Security Governance Architecture

Automated Discovery, Policy-Driven Governance,
DevSecOps and Citizen Developer Enablement.

## 1. Project identity

Orchestrating AI-Powered Low-Code/No-Code Platform Security
with Automated Governance, Shadow IT Detection, and Citizen
Developer Risk Management for Enterprise Digital Transformation.

The original examination topic remains unchanged.

Architecture implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Initial Step 190A draft SHA-256:
1b63614e9de66a9cb1a88b7fe585e08e54cee3e42204e8ff9b77fc1e1eb055b2

Status: reviewed master logical architecture; portfolio validation pending.

## 2. Scope and interpretation

The architecture describes the existing scoped MVP.

- AS-IS: inspected operational capabilities.
- PARTIAL: implemented capabilities with bounded acceptance.
- SEPARATELY VALIDATED: accepted in another controlled environment.
- HISTORICAL: evidence from an earlier accepted revision.
- TO-BE: proposed alternatives, not deployed capabilities.
- UNVERIFIED: claims requiring further evidence.

Layers describe functional responsibilities, not physical network
segments or mandatory sequential processing stages.

A component may support multiple layers without representing
multiple deployed services.

The seven-layer architecture does not claim a comprehensive
enterprise AIOps or MLOps platform.

## 3. Master logical architecture

```mermaid
flowchart TB

    subgraph L7["L7 - Business, Stakeholders and Accountability"]
        CD["Citizen Developers"]
        WS["Appsmith Development Workspace"]
        OWN["Business and Application Owners"]
        SEC["Security / GRC Reviewers"]
        OPS["Platform Administrators / DevSecOps"]
        EX["Executives / Risk Owners"]
        PORTAL["Governance Portal"]
        CD -->|"Build business applications"| WS
        CD -->|"Guidance and training"| PORTAL
        OWN --> PORTAL
        SEC --> PORTAL
        EX --> PORTAL
    end

    subgraph L6["L6 - Governance, Risk and Security Policy"]
        OPA["OPA / Rego Policy Decisions"]
        RISK["Deterministic Risk Assessment"]
        COMP["Dynamic Compliance"]
        AUTH["RBAC / JIT / Transfer Requirements"]
        CRITERIA["Security Rules and Review Criteria"]
        TRAINPOL["Mandatory Training Requirements"]
    end

    subgraph L5["L5 - Automation, Orchestration and Enforcement"]
        API["Governance API A / B"]
        AUTO["Governance Automation"]
        SCAN["Deterministic Security Scanner"]
        GW["Integration Gateway"]
        DLP["DLP Engine"]
        EGRESS["API-owned Controlled Egress Execution"]
        PRE["Publication Preflight"]
        TRAIN["Training and Guidance Workflows"]
        CI["DevSecOps Security Validation"]
        SONAR["SonarQube Analysis Tooling"]
        MAINT["Credential Maintenance"]
    end

    subgraph L4["L4 - AI / ML Intelligence"]
        ML["ML Analytics Service"]
        ANOM["Isolation Forest Anomaly Models"]
        CLASS["TF-IDF + Logistic Regression"]
        ML --- ANOM
        ML --- CLASS
    end

    subgraph L3["L3 - Data Platform and Evidence Management"]
        DB[("PostgreSQL Governance Evidence")]
        MODEL["Versioned Model Artifacts"]
        FEAT["Application Feature Preparation"]
    end

    subgraph L2["L2 - Observability and Discovery"]
        DISC["Continuous Appsmith Discovery"]
        ENT["Enterprise Discovery Events"]
        PROM["Prometheus Scraping + TSDB"]
        GRAF["Grafana"]
        STATUS["Platform and Functional Status"]
        GRAF -->|"Metrics queries"| PROM
    end

    subgraph L1["L1 - Infrastructure and Runtime"]
        HOST["Local macOS / Docker Host"]
        APP["Stock Appsmith v2.2 Runtime"]
        EDGE["Appsmith Caddy Proxy"]
        LB["Governance API Caddy Endpoint"]
        VAULT["Vault Runtime"]
        NET["Three Docker Networks"]
        VOL["Persistent Storage"]
    end

    WS -.->|"Workspace requests"| EDGE
    EDGE -->|"Permitted requests"| APP
    EDGE -->|"Scoped publication preflight request"| LB

    PRE ---|"API-owned capability"| API

    PORTAL -->|"Governance API requests"| LB
    PORTAL -->|"Executive summary requests"| AUTO
    LB --> API

    OPS -.->|"Operational responsibility"| HOST

    DISC -->|"Metadata collection"| APP
    DISC -->|"Application observations"| LB

    ENT -->|"ML feature requests"| ML
    ENT -->|"Assessed-event handoff"| LB
    ENT -->|"Enterprise discovery records"| DB

    API -->|"Persist / retrieve governance evidence"| DB
    AUTO -->|"Approval and privilege records"| DB

    API --- FEAT
    FEAT -->|"Prepared ML inputs"| ML
    MODEL -->|"Model loading"| ML
    ML -->|"Advisory results"| API

    API -->|"Risk facts"| RISK
    RISK -->|"Score and factors"| API

    API -->|"Policy inputs"| OPA
    OPA -->|"Decisions and reasons"| API

    API --- COMP
    API -->|"Scan metadata"| SCAN
    SCAN -->|"Findings"| API

    CRITERIA -.->|"Implemented assessment criteria"| SCAN
    AUTH -.->|"Authorization constraints"| API
    TRAINPOL -.->|"Training requirements"| TRAIN

    API -->|"Approval routing and privilege checks"| AUTO
    API --- TRAIN

    API -->|"Transfer evaluation"| GW
    GW -->|"Content inspection"| DLP
    DLP -->|"Inspection findings"| GW
    GW -->|"Transfer decision evidence"| API
    API -->|"Execute only after mandatory checks"| EGRESS

    RECEIVER["Approved External Receiver"]
    EGRESS -->|"Scoped outbound HTTPS request"| RECEIVER

    API -->|"Workload credentials and scoped identity lookup"| VAULT
    AUTO -->|"Workload credentials"| VAULT
    ENT -->|"Workload credentials"| VAULT
    DISC -->|"Integration credentials"| VAULT
    MAINT -->|"Credential lifecycle"| VAULT

    PROM -->|"Metrics scraping"| API
    PROM -->|"Metrics scraping"| GW
    PROM -->|"Metrics scraping"| OPA
    PROM -->|"Self metrics"| PROM

    STATUS -.->|"Status visibility"| PORTAL

    CI -.->|"Candidate validation evidence for operator acceptance"| HOST

    HOST --- NET
    HOST --- VOL
    HOST --- APP
    HOST --- VAULT

    classDef business fill:#dbeafe,stroke:#0369a1,color:#0c4a6e
    classDef governance fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef automation fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef intelligence fill:#ede9fe,stroke:#7c3aed,color:#3b0764
    classDef data fill:#cffafe,stroke:#0e7490,color:#164e63
    classDef observability fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    classDef infrastructure fill:#f1f5f9,stroke:#64748b,color:#334155

    class CD,WS,OWN,SEC,OPS,EX,PORTAL business
    class OPA,RISK,COMP,AUTH,CRITERIA,TRAINPOL governance
    class API,AUTO,SCAN,GW,DLP,EGRESS,PRE,TRAIN,CI,MAINT,SONAR automation
    class ML,ANOM,CLASS intelligence
    class DB,MODEL,FEAT data
    class DISC,ENT,PROM,GRAF,STATUS observability
    class HOST,APP,EDGE,LB,VAULT,NET,VOL infrastructure
```

Solid directed relationships represent logical interaction.
Undirected relationships represent composition or association.
Dotted relationships represent conceptual responsibilities,
constraints or supporting relationships.

These are not all direct network connections.

Every deployed Compose service executes within L1 infrastructure.
The logical layer of a component identifies its primary function.

The external receiver is outside the local deployment boundary.

Governance Portal access by stakeholders represents visibility
and applicable user-facing functions. It does not imply that
every administrative or human-review operation is implemented
as a Portal user-interface action.

SonarQube runtime presence does not establish a mandatory CI gate.
CI validation evidence does not imply automatic deployment
to the operational host.

The component and relationship register defines the shared
architecture vocabulary and evidence anchors.

## 4. Layer responsibility and technology justification

| Layer | Responsibility | Technology justification |
|---|---|---|
| L7 Business | Citizen development, accountability, oversight and enablement | Appsmith and Governance Portal separate application development from governance visibility |
| L6 Governance | Risk, policy decisions, compliance and authorization criteria | Deterministic evaluation supports reproducibility and explicit security restrictions |
| L5 Automation | Workflow orchestration, scanning, review routing and scoped enforcement | API-driven services coordinate repeatable operations without requiring AI everywhere |
| L4 AI/ML | Anomaly detection and sensitivity classification | Trained models provide probabilistic intelligence from application evidence |
| L3 Data | Application inventory, historical evidence, model artifacts and feature preparation | PostgreSQL supports structured governance relationships and evidence persistence |
| L2 Observability | Application discovery, metrics, health and functional visibility | Existing discovery adapters and monitoring tools provide bounded visibility |
| L1 Infrastructure | Execution, connectivity, persistence and credential service runtime | Local Docker Compose supports a reproducible single-host MVP |

## 5. Component placement decisions

Appsmith is represented in L7 as the citizen development workspace
and L1 as the runtime hosting that workspace.

The Governance Portal is a distinct stakeholder interface.
It does not connect directly to PostgreSQL.

Prometheus scraping and internal time-series storage remain in L2.
No Prometheus-to-ML inference pipeline is claimed.

PostgreSQL and model artifacts belong logically to L3.
This does not imply model binaries are stored in PostgreSQL.

The Application Security Scanner executes in L5.
Its eleven deterministic rules are implemented in the scanner.
L6 represents security criteria and the use of findings in
governance decisions, not an external rule-distribution service.

Human stakeholders belong to L7.
Reviewer authorization requirements belong to L6.
Approval routing and decision processing belong to L5.
Historical approval evidence belongs to L3.

OPA evaluates policy decisions.
The proxy or application execution boundary applies applicable
decisions to specific operations.

Vault, observability, governance, security and DevSecOps
are cross-cutting responsibilities.

## 6. Selective AI adoption

The architecture introduces AI only where pattern recognition,
classification or uncertainty management provides a justified
analytical capability.

Actual ML capabilities:

- Isolation Forest anomaly detection.
- Snapshot-based anomaly detection.
- TF-IDF and Logistic Regression classification.
- Anomaly scores, classification confidence and review signals.

Deterministic capabilities:

- Weighted numerical risk scoring.
- Eleven application security scanning rules.
- OPA / Rego policy evaluation.
- Seven dynamic compliance controls.
- DLP pattern and field-based inspection.
- RBAC and JIT authorization.
- Approval routing and escalation.
- Credential lifecycle management.
- Training recommendations and achievement calculations.

AI contributes advisory evidence but cannot override mandatory
policy denial.

The use of non-AI mechanisms avoids introducing unnecessary
model complexity into explicit security requirements.

No universal asset-count threshold for AI adoption is assumed.
No measured cost advantage over alternative architectures is claimed.

Synthetic model evaluations demonstrate bounded analytical
performance, not production-scale model effectiveness.

## 7. Governance operating model

```mermaid
flowchart TD

    EVID["Current application evidence"]
    ML["ML assessments where evidence is sufficient"]
    DET["Deterministic security assessments"]
    EVAL["Governance evaluation"]
    POLICY{"Mandatory policy evaluation result?"}
    UNAVAILABLE["Mandatory evaluation unavailable or invalid"]
    HOLD["No new automatic clearance"]

    AUTO["AUTO_APPROVE"]
    BUSINESS["BUSINESS_REVIEW"]
    SECURITY["SECURITY_REVIEW"]
    BLOCK["BLOCK"]

    CONF["Human confirmation workflow"]
    BR["Business owner review"]
    SR["Authorized Security/GRC review"]
    REM["Security remediation review"]

    PROPOSED{"Proposed human decision"}
    TRAIN["Applicable approval training gate"]
    READY{"Training requirements satisfied?"}
    WAIT["Approval not permitted"]
    DEC["Record permitted approval"]
    NEG["Record rejection or request for changes"]

    CURRENT["Current governance and release evidence"]
    REQUEST["Independent publication request"]
    PREFLIGHT["Publication preflight"]
    ELIGIBLE{"All implemented requirements satisfied?"}
    FORWARD["Permit scoped request to proceed"]
    DENY["Deny publication request"]
    FIX["Remediate and reassess"]

    EVID --> ML
    EVID --> DET
    ML --> EVAL
    DET --> EVAL
    EVAL --> POLICY

    POLICY -->|"Explicit denial"| BLOCK
    POLICY -->|"Unavailable or invalid"| UNAVAILABLE
    UNAVAILABLE --> HOLD
    POLICY -->|"Yes - automatic clearance"| AUTO
    POLICY -->|"Yes - business review required"| BUSINESS
    POLICY -->|"Yes - security review required"| SECURITY

    AUTO --> CURRENT
    AUTO -->|"Parallel confirmation routing"| CONF
    BUSINESS --> BR
    SECURITY --> SR
    BLOCK --> REM

    CONF --> PROPOSED
    BR --> PROPOSED
    SR --> PROPOSED

    PROPOSED -->|"Approve"| TRAIN
    PROPOSED -->|"Reject or request changes"| NEG

    TRAIN --> READY
    READY -->|"Yes"| DEC
    READY -->|"No"| WAIT

    DEC -->|"Persist applicable review evidence"| CURRENT
    NEG --> FIX
    WAIT --> FIX
    REM --> FIX

    REQUEST --> PREFLIGHT
    CURRENT -->|"Evaluate current evidence"| PREFLIGHT
    PREFLIGHT --> ELIGIBLE

    ELIGIBLE -->|"Yes"| FORWARD
    ELIGIBLE -->|"No"| DENY
    DENY --> FIX
    FIX --> EVID

    classDef ai fill:#ede9fe,stroke:#7c3aed,color:#3b0764
    classDef denied fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef permitted fill:#dcfce7,stroke:#15803d,color:#14532d

    class ML ai
    class BLOCK,DENY,WAIT,HOLD denied
    class AUTO,FORWARD permitted
```

This is a logical operating model, not an exact call sequence.

AUTO_APPROVE is routed to a human-confirmation workflow
when approval routing succeeds.

Its confirmation is not universally required by the automatic
publication eligibility path.

Human confirmation, governance clearance and publication
authorization are distinct responsibilities.

An unavailable mandatory policy evaluation must not produce
a new automatic approval.

Missing ML evidence is not equivalent to a successful assessment.
Applicable incomplete-evidence safeguards remain in force.

Approval routing and evidence persistence have separate lifecycle
boundaries; successful governance evaluation does not prove
that every downstream workflow action succeeded.

A business-review approval does not by itself establish
publication eligibility.

Only implemented automatic or eligible verified security-review
conditions may satisfy the corresponding publication-policy route.

Training, evidence freshness, release binding, security findings,
current governance decisions and policy requirements remain
independent constraints where applicable.

A mandatory policy BLOCK cannot be overridden by a human approval.

Publication preflight permission is not proof of a successful
native Appsmith publication.

Detailed route conditions belong to the publication workflow
architecture and its implementation evidence.

## 8. Publication acceptance boundaries

```mermaid
flowchart LR

    subgraph LIVE["AS-IS - Operational stock Appsmith"]
        U1["Publication Request"]
        PX["Governed Caddy Proxy"]
        PF["Governance API Preflight"]
        APP["Stock Appsmith v2.2"]
        DECISION{"Preflight permits request?"}
        FORWARD["Same proxy forwards permitted request"]
        D1["Request Denied"]

        U1 --> PX
        PX -->|"Preflight via API Caddy endpoint"| PF
        PF --> DECISION
        DECISION -->|"Yes"| FORWARD
        DECISION -->|"No or failed mandatory check"| D1
        FORWARD --> APP
    end

    subgraph LAB["SEPARATELY VALIDATED - Isolated patched Appsmith"]
        U2["Publication Request"]
        DG["Approved Release Digest"]
        NATIVE["Native Transactional Release Guard"]
        CHECK{"Release matches approved evidence?"}
        PASS["Commit scoped release"]
        FAIL["Reject / Roll back scoped publication"]

        U2 --> NATIVE
        DG --> NATIVE
        NATIVE --> CHECK
        CHECK -->|"Yes"| PASS
        CHECK -->|"No"| FAIL
    end
```

The isolated native Appsmith guard is not deployed in the stock
operational Appsmith image.

The operational diagram describes the configured proxy-level
enforcement mechanism. Its permit branch is conditional and does
not establish that the stock runtime currently satisfies every
release-bound publication requirement.

Availability of the separately implemented native release-manifest
capability in the stock runtime is not established.

A successful preflight is not evidence that Appsmith committed
the requested release.

The isolated diagram describes the accepted native enforcement
scope, not every possible publication or cross-store operation.

Native release integrity acceptance and proxy-level enforcement
must remain distinguishable throughout the architecture portfolio.

## 9. Learning objective traceability

| Objective | Capability | Primary layers |
|---|---|---|
| LO1 | Discovery, Shadow IT intelligence and inventory | L2, L3, L4, L5 |
| LO2 | Security governance and controlled publication | L3, L5, L6 |
| LO3 | Risk assessment, review routing and reporting | L4, L5, L6, L7 |
| LO4 | Data protection, RBAC, JIT and controlled egress | L3, L5, L6 |
| LO5 | DevSecOps, vulnerability management and secrets | L1, L5, L6 |
| LO6 | Citizen developer guidance, training and achievements | L3, L5, L6, L7 |

This mapping identifies architectural contributions rather than
new learning-objective acceptance verdicts.

## 10. Operational deployment scope

The operational MVP is a local single-host Docker Compose
deployment on macOS.

The accepted runtime baseline contains 20 services and three
Docker networks.

The committed default override preserves ten accepted image
references. Step 189I.4D verified correspondence between all 20
local image references and running images without replacing
containers.

The two Governance API replicas provide local service redundancy.
They do not establish multi-host high availability.

Cloud, hybrid and enterprise on-premises deployment are not
represented as implemented capabilities.

Enterprise alternatives may be documented separately where relevant
to architectural justification. No new infrastructure is required.

## 11. Explicit assurance limitations

- Enterprise-wide discovery coverage is not established.
- Application anomaly detection is not infrastructure AIOps.
- Complete automated MLOps lifecycle management is not established.
- The scanner evaluates bounded application security rules.
- Publication, RBAC, JIT and egress enforcement have scoped boundaries.
- Training completion is authenticated self-attestation.
- PostgreSQL is not an immutable audit ledger.
- Operational monitoring coverage is incomplete.
- Complete disaster recovery remains unverified.
- Six dependency upgrades remain outstanding.
- Portable accepted-image packaging remains outstanding.
- Production SSO, multi-host HA and formal certification are not claimed.

## 12. Architectural consistency

All subsequent architectural views must use:

- Stable component identities.
- Consistent layer responsibilities.
- Actual deployment and communication relationships.
- Explicit trust and enforcement boundaries.
- Traceable implementation and acceptance evidence.
- Clearly identified residual risks and limitations.

The shared architecture-reference-register.md defines the
component inventory, principal relationships and acceptance criteria.

The current architecture is a development baseline.
Final cross-diagram consistency, rendering and release acceptance
remain pending.

## 13. References

- ../architecture-reference-register.md
- ../architecture-gap-register.md
- ../system-architecture.md
- 02-technical-components.md
- 03-governance-decision-flow.md
- 04-security-trust-boundaries.md
- ../../compliance/learning-objective-assurance-matrix.md
- ../../compliance/evidence/ARC-F21-discovery-runtime-remediation.md
- ../../compliance/evidence/ARC-I31-I32-image-reconciliation.md

This document does not close outstanding architecture findings.
