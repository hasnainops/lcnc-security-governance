# Architecture Component and Relationship Register

## 1. Purpose and baseline

This register provides shared component identities, architectural
relationships and acceptance criteria for the final MVP portfolio.

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

The inventory reflects the accepted Step 189 architecture inspection
and deployment image reconciliation.

Logical responsibilities are not physical network placement.

The register is an architecture development baseline, not a claim
that every remaining interface or security finding has been accepted.

## 2. Master logical layers

| ID | Layer |
|---|---|
| L1 | Infrastructure and Runtime |
| L2 | Observability and Discovery |
| L3 | Data Platform and Evidence Management |
| L4 | AI / ML Intelligence |
| L5 | Automation, Orchestration and Enforcement |
| L6 | Governance, Risk and Security Policy |
| L7 | Business, Stakeholders and Accountability |

## 3. Deployed component inventory

| Component ID | Compose service | Primary logical layer | Responsibility |
|---|---|---|---|
| CMP-01 | appsmith | L7 / L1 | Citizen development workspace and runtime |
| CMP-02 | discovery | L2 | Appsmith enumeration and evidence acquisition |
| CMP-03 | postgres | L3 | Structured governance evidence persistence |
| CMP-04 | ml-analytics | L4 | Application anomaly detection and classification |
| CMP-05 | governance-api-a | L5 | Governance API replica A |
| CMP-06 | opa | L6 | Deterministic policy decisions |
| CMP-07 | governance-portal | L7 | Governance and enablement interface |
| CMP-08 | prometheus | L2 | Metrics collection and internal TSDB |
| CMP-09 | security-scanner | L5 | Deterministic application security assessment |
| CMP-10 | vault | L1 / cross-cutting | Credential service and identity foundation |
| CMP-11 | governance-api-b | L5 | Governance API replica B |
| CMP-12 | governance-api | L1 | Caddy endpoint and API load balancing |
| CMP-13 | appsmith-proxy | L1 / L5 | Appsmith entry point and scoped publish enforcement |
| CMP-14 | enterprise-discovery | L2 | Enterprise discovery event processing |
| CMP-15 | risk-engine | L6 | Deterministic weighted risk assessment |
| CMP-16 | governance-automation | L5 | Approval routing, escalation and JIT lifecycle |
| CMP-17 | integration-gateway | L5 | Transfer policy and DLP coordination |
| CMP-18 | dlp-engine | L5 | Deterministic sensitive-data inspection |
| CMP-19 | grafana | L2 | Operational metrics visualization |
| CMP-20 | sonarqube | L5 | Software quality and security analysis tooling |

All deployed services execute within L1 infrastructure regardless
of their primary logical responsibility.

Governance API means CMP-05 and CMP-11 when referring to the
application service. CMP-12 is the Caddy routing service.

SonarQube runtime presence does not independently establish a
current mandatory CI quality gate.

## 4. Embedded and supporting capabilities

These are not additional deployed Compose services.

| Capability ID | Capability | Implementation ownership |
|---|---|---|
| CAP-01 | Application inventory | Governance API and PostgreSQL |
| CAP-02 | Dynamic compliance | Governance API |
| CAP-03 | Publication preflight | Governance API and Appsmith proxy |
| CAP-04 | Controlled egress executor | Governance API |
| CAP-05 | Access evaluation | Governance API and OPA |
| CAP-06 | Owner context and training | Governance API and Governance Portal |
| CAP-07 | JIT privilege management | Governance Automation |
| CAP-08 | Model artifacts and feature preparation | ML Analytics and Governance API |
| CAP-09 | Platform status collection | Host collector and Governance API |
| CAP-10 | Functional status evaluation | Governance API |
| CAP-11 | Credential maintenance | Host maintenance process and Vault |
| CAP-12 | CI security validation | GitHub Actions workflows |
| CAP-13 | Native release-digest guard | Separately validated patched Appsmith |

CAP-13 must never be drawn inside the deployed stock Appsmith
runtime as an accepted operational capability.

## 5. Principal logical relationships

These relationships describe inspected application interactions
or scoped responsibilities. Detailed endpoints, payload contracts,
authentication and failure behavior are refined in Steps 190B-J.

API replicas means CMP-05 and CMP-11.

| ID | Source | Destination | Relationship / data |
|---|---|---|---|
| REL-01 | Citizen developer browser | CMP-13 | Appsmith workspace requests |
| REL-02 | CMP-13 | CMP-01 | Permitted Appsmith requests |
| REL-03 | CMP-13 | CMP-12 | Scoped publication preflight |
| REL-04 | CMP-12 | API replicas | Load-balanced Governance API requests |
| REL-05 | Browser | CMP-07 | Governance and enablement interface |
| REL-06 | CMP-07 | CMP-12 | Governance API requests |
| REL-07 | CMP-07 | CMP-16 | Executive summary requests |
| REL-08 | CMP-02 | CMP-01 | Authenticated application metadata collection |
| REL-09 | CMP-02 | CMP-12 | Inventory, observations and assessment triggers |
| REL-10 | CMP-14 | CMP-04 | Enterprise ML assessment requests |
| REL-11 | CMP-14 | CMP-12 | Assessed enterprise discovery handoff |
| REL-12 | CMP-14 | CMP-03 | Enterprise discovery persistence |
| REL-13 | API replicas | CMP-03 | Governance state and historical evidence |
| REL-14 | CMP-16 | CMP-03 | Approval and JIT state and events |
| REL-15 | API replicas | CMP-04 | ML features and classification inputs |
| REL-16 | API replicas | CMP-15 | Deterministic risk assessment |
| REL-17 | API replicas | CMP-09 | Application security scanning |
| REL-18 | API replicas | CMP-06 | Application, access and publication policy evaluation |
| REL-19 | API replicas | CMP-16 | Approval routing and privilege checks |
| REL-20 | API replicas | CMP-17 | Transfer context and content evaluation |
| REL-21 | CMP-17 | CMP-18 | Sensitive-data inspection and returned inspection evidence |
| REL-22 | API replicas via CAP-04 | Approved external receiver | Scoped outbound HTTPS execution after mandatory authorization, destination and DLP checks |
| REL-23 | API replicas | CMP-10 | Workload authentication, database credentials and applicable bearer identity lookup |
| REL-24 | CMP-16 | CMP-10 | Workload and applicable reviewer identity operations |
| REL-25 | CMP-14 | CMP-10 | Workload authentication and database credentials |
| REL-26 | CMP-02 | CMP-10 | Appsmith integration credentials |
| REL-27 | CMP-08 | API replicas | Operational metrics scraping |
| REL-28 | CMP-08 | CMP-17 | Gateway metrics scraping |
| REL-29 | CMP-08 | CMP-06 | OPA metrics scraping |
| REL-30 | CMP-19 | CMP-08 | Metrics queries |
| REL-31 | Host status collector | Docker runtime | Container inventory and state inspection |
| REL-32 | Host status collector | CAP-09 | Read-only platform-status snapshot |
| REL-33 | Host credential maintenance | CMP-10 | Credential lifecycle operations |
| REL-34 | CMP-08 | CMP-08 | Prometheus self-metrics scraping |
| REL-35 | CMP-01 | CMP-12 | Configured Appsmith REST action integration; not universal runtime acceptance |
| REL-36 | CMP-10 | CMP-03 | Database credential-management operations; not workload SQL forwarding |
| REL-37 | Normalized discovery event source | CMP-14 | Enterprise discovery ingestion; production connector coverage not established |
| REL-38 | CAP-10 via API replica | CMP-05 | Bounded functional inventory probe |
| REL-39 | CAP-10 via API replica | CMP-11 | Bounded functional inventory probe |
| REL-40 | CAP-10 via API replica | CMP-12 | Bounded inventory probe through stable API endpoint |
| REL-41 | CAP-10 via API replica | CMP-07 | Bounded inventory probe through Portal API proxy |
| REL-42 | CAP-10 via API replica | CMP-06 | Functional policy evaluation probe |
| REL-43 | API replicas | Platform-status snapshot | Read-only host-generated status evidence |

Assessment responses return to the originating caller.
The table does not imply one-way-only protocols.

The register is not an exhaustive endpoint inventory.

REL-35 describes a configured application integration path.
It does not establish that every exported Appsmith action is
operational under the current network and authorization boundaries.

REL-36 describes Vault database credential management.
REL-12, REL-13 and REL-14 remain direct workload database
relationships and must not be routed through Vault in diagrams.

Technical component views may distribute the 20 deployed services
across complementary diagrams for readability, provided their
identities and responsibilities remain consistent.

REL-37 identifies the normalized enterprise ingestion contract,
not a claim of deployed production security-feed connectors.

REL-38 through REL-42 represent read-only functional status
assessment paths originating from an API replica.

They must not be confused with Prometheus scrape targets.

REL-43 identifies a read-only filesystem evidence dependency.
It does not establish a direct API-to-Docker socket connection.

Functional monitoring implementation anchors:

- governance-api/app/functional_status.py
- governance-api/app/opa_functional.py
- governance-api/app/platform_status.py
- scripts/collect-platform-status.py

Automatic governance failure-handling implementation anchor:

- governance-api/app/automatic_governance.py

Relationship direction identifies the initiating caller unless
the row explicitly describes evidence delivery or a conceptual
responsibility.

The relationship register does not establish universal
authentication between all internal services.

Human actors, authorization requirements and workflow execution
must remain distinct. Stakeholder visibility through the
Governance Portal does not imply that every decision endpoint
has a corresponding Portal user-interface action.

The four application-policy and gateway/API scrape targets plus
Prometheus self-scraping constitute the five inspected targets.
This is not direct metrics coverage of all 20 services.

CI validation is distinct from acceptance and deployment
of operational images.

No direct Governance Portal-to-PostgreSQL connection is represented.

No Prometheus-to-ML analytics connection is represented.

Integration Gateway evaluates transfers. Actual authorized
external execution belongs to CAP-04 within Governance API.

An allowed transfer evaluation is not proof that a transfer occurred.

## 6. Principal data domains

| Data domain | Ownership / destination | Security consideration |
|---|---|---|
| Application metadata | Discovery and canonical inventory | Completeness and freshness |
| Observed application state | PostgreSQL observations | Source attribution and integrity |
| ML inputs and outputs | ML Analytics and governance evidence | Model version and uncertainty |
| Risk factors | Risk Engine and PostgreSQL | Explainability and reproducibility |
| Security findings | Scanner and PostgreSQL | Bounded inspection and safe evidence |
| Policy decisions | OPA and PostgreSQL | Mandatory denial precedence |
| Approval records | Governance Automation and PostgreSQL | Reviewer authority and current evidence |
| Privilege records | Governance Automation and PostgreSQL | Scope, expiry and revocation |
| Transfer content | Governance API, Gateway and DLP | Sensitive processing and controlled execution |
| Transfer evidence | PostgreSQL | Distinguish evaluation and enforcement receipts |
| Training records | Governance API, Automation and PostgreSQL | Authenticated subject and self-attestation |
| Credentials | Vault and scoped workload credential paths | Least privilege and lifecycle |
| Operational metrics | Prometheus | Separate operational monitoring path |

This is a domain-level inventory. Detailed field-level flows,
retention requirements and residual risks belong to Step 190D.

## 7. Trust boundaries requiring explicit representation

| Boundary ID | Boundary | Architectural concern |
|---|---|---|
| TB-01 | User and host-facing interfaces | Input trust and applicable user identity |
| TB-02 | Appsmith edge and restricted network | Governed entry and application isolation |
| TB-03 | Governance API routing and backend services | Service communication and operation authorization |
| TB-04 | Workload and Vault identity | Credential access and trust |
| TB-05 | Workloads and PostgreSQL | Database authorization and evidence integrity |
| TB-06 | Application evidence and ML inference | Input integrity, uncertainty and model trust |
| TB-07 | Controlled external egress | Destination validation and data protection |
| TB-08 | Human review and privilege management | Authenticated authority and decision scope |
| TB-09 | Source repository, CI and runtime deployment | Supply-chain integrity and acceptance |
| TB-10 | Host management and operational monitoring | Local operator and Docker trust |
| TB-11 | Isolated native Appsmith acceptance | Separation from stock operational deployment |

These are logical trust boundaries for analysis.

Not every logical boundary corresponds to an independently
isolated network or a fully enforced authentication perimeter.

Existing threat-model identifiers must be reconciled against
these definitions during Step 190F rather than silently renumbered.

## 8. Architecture design decisions

| ID | Decision |
|---|---|
| ADR-01 | Adopt the seven-layer logical reference architecture |
| ADR-02 | Retain the original examination topic |
| ADR-03 | Apply AI selectively to anomaly detection and classification |
| ADR-04 | Retain deterministic risk, policy, compliance and security assessment |
| ADR-05 | Separate policy definition, decision and enforcement |
| ADR-06 | Separate human stakeholders from authorization rules |
| ADR-07 | Represent Appsmith workspace and runtime separately |
| ADR-08 | Keep Prometheus scraping and TSDB within Observability |
| ADR-09 | Place scanner execution in Automation and criteria in Governance |
| ADR-10 | Separate automatic clearance from human-confirmation routing |
| ADR-11 | Separate stock Appsmith from isolated native guard acceptance |
| ADR-12 | Retain actual local deployment as the AS-IS architecture |
| ADR-13 | Treat enterprise deployment alternatives as TO-BE where applicable |
| ADR-14 | Do not expand MVP scope merely to satisfy architectural terminology |
| ADR-15 | Commit reviewed documentation incrementally before final portfolio freeze |
| ADR-16 | Distinguish conditional publication permission from actual release commitment |
| ADR-17 | Keep CI candidate validation separate from operational image acceptance |
| ADR-18 | Distinguish policy denial, dependency failure and missing evidence |

These decisions are architectural documentation choices.
They do not establish new runtime functionality.

## 9. Portfolio acceptance criteria

| ID | Criterion | Acceptance requirement |
|---|---|---|
| AC-01 | Logical consistency | No contradictory relationships across diagrams |
| AC-02 | Component placement | Logical roles and physical deployment distinguished |
| AC-03 | Justification | Explain component purpose and selection |
| AC-04 | Data movement | Identify sources, destinations and processing |
| AC-05 | Trust boundaries | Identify boundary crossings and applicable controls |
| AC-06 | Dependencies | Explain service, data and security dependencies |
| AC-07 | Communication | Document actual interfaces and protocols where applicable |
| AC-08 | Enforcement authority | Separate evaluation, authorization and execution |
| AC-09 | Failure behavior | Explain unavailable dependencies and fail-closed scopes |
| AC-10 | AI accuracy | Separate ML, deterministic algorithms and automation |
| AC-11 | Traceability | Map architecture to implementation and acceptance evidence |
| AC-12 | Scope accuracy | Distinguish AS-IS, PARTIAL, separate acceptance and TO-BE |
| AC-13 | LO coverage | Map relevant capabilities to LO1-LO6 |
| AC-14 | Visual clarity | Produce readable and consistently formatted diagrams |
| AC-15 | Editability | Retain editable architecture sources |
| AC-16 | Trade-offs | Explain limitations and applicable alternatives |

These criteria must be assessed before final architecture acceptance.

They are not marked passed merely because this register exists.

## 10. Architecture portfolio

| Step | View | Principal concern |
|---|---|---|
| 190A | Master executive architecture | Logical layers and responsibilities |
| 190B | System and technical components | Services and dependencies |
| 190C | Network architecture | Connectivity and isolation |
| 190D | Data-flow architecture | Data movement and persistence |
| 190E | Process and governance workflows | Decisions, approvals and enforcement |
| 190F | Security architecture and threat model | Trust boundaries and residual risks |
| 190G | Identity architecture | Vault, RBAC and JIT |
| 190H | DevSecOps architecture | Security testing and delivery |
| 190I | Citizen developer enablement | Guidance, training and achievements |
| 190J | Operational architecture | Observability, failure and recovery |
| 190K | Deployment architecture | Actual deployment and applicable alternatives |
| 190L | Unified architecture | Integration and demonstration |
| 191 | Portfolio validation | Rendering, traceability and consistency |

## 11. Implementation and evidence anchors

- docker-compose.yml
- docker-compose.override.yml
- appsmith/publish-guard.Caddyfile
- governance-api/caddy/Caddyfile
- governance-api/
- governance-automation/
- discovery/
- enterprise-discovery/
- ml-analytics/
- risk-engine/
- security-scanner/
- integration-gateway/
- dlp-engine/
- governance-portal/
- policies/
- database/
- monitoring/
- scripts/
- .github/workflows/
- compliance/learning-objective-assurance-matrix.md
- compliance/evidence/
- architecture/architecture-gap-register.md

Separately validated native Appsmith source checkpoint:
c43614b584bb708c0873110d6383c2df3ab2af56

The separate source checkpoint belongs to the isolated Appsmith
repository, not the main governance repository.

## 12. Remaining verification

- Detailed relationship and interface reconciliation.
- Cross-diagram component and boundary consistency.
- Mermaid parsing and professional rendering.
- Remaining architecture gap dispositions.
- Outstanding dependency upgrades and packaging.
- Final implementation and architecture freeze.

No runtime acceptance finding is closed by this register.
