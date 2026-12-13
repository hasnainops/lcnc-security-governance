# LCNC Security Governance - System Architecture

## 1. Purpose and architectural baseline

The system implements an external AI-assisted security governance
control plane for low-code/no-code applications.

The reference LCNC platform is Appsmith.

The system supports automated discovery, application inventory,
ML-assisted security intelligence, deterministic risk and policy
evaluation, accountable governance workflows, controlled operations,
DevSecOps and citizen developer enablement.

Master logical architecture:

- diagrams/01-executive-architecture.md
- architecture-reference-register.md

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Master logical architecture checkpoint:
d3e611fa2d3e2466d5275bee6fb78813bba96e0b

The technical architecture uses the same seven-layer model and
stable component identities.

This document describes the scoped operational MVP and its
separately validated capabilities. It does not claim enterprise
production deployment.

## 2. Architectural interpretation

The seven layers describe functional responsibility.

The technical component architecture describes actual software
services, embedded capabilities and communication dependencies.

All deployed services execute within the local infrastructure
regardless of their primary logical layer.

The system does not require every request to traverse all seven
layers or every security service.

See diagrams/02-technical-components.md for the editable
technical interaction views.

The historical mvp-system-overview.svg is retained but is not
the authoritative final presentation figure pending reconciliation.

## 3. Deployed component inventory

| ID | Compose service | Layer | Internal port | Host port | Docker network |
|---|---|---|---|---|---|
| CMP-01 | `appsmith` | L7 / L1 | 80 | - | appsmith_restricted |
| CMP-02 | `discovery` | L2 | Worker | - | default + appsmith_restricted |
| CMP-03 | `postgres` | L3 | 5432 | - | default |
| CMP-04 | `ml-analytics` | L4 | 8002 | 8002 | default |
| CMP-05 | `governance-api-a` | L5 | 8000 | - | default |
| CMP-06 | `opa` | L6 | 8181 | 8181 | default |
| CMP-07 | `governance-portal` | L7 | 8080 | 3000 | default |
| CMP-08 | `prometheus` | L2 | 9090 | 9090 | default |
| CMP-09 | `security-scanner` | L5 | 8003 | - | default |
| CMP-10 | `vault` | L1 / cross-cutting | 8200 | 8200 | default |
| CMP-11 | `governance-api-b` | L5 | 8000 | - | default |
| CMP-12 | `governance-api` | L1 | 8000 | 8000 | default + appsmith_restricted |
| CMP-13 | `appsmith-proxy` | L1 / L5 | 80 | 8080 | appsmith_edge + appsmith_restricted |
| CMP-14 | `enterprise-discovery` | L2 | 8006 | 8006 | default |
| CMP-15 | `risk-engine` | L6 | 8001 | - | default |
| CMP-16 | `governance-automation` | L5 | 8007 | 8007 | default |
| CMP-17 | `integration-gateway` | L5 | 8005 | - | default |
| CMP-18 | `dlp-engine` | L5 | 8004 | 8004 | default |
| CMP-19 | `grafana` | L2 | 3000 | 3001 | default |
| CMP-20 | `sonarqube` | L5 | 9000 | 9000 | default |

Host port values refer to loopback bindings on 127.0.0.1.

A dash means no published host port.

The inventory represents the inspected deployment baseline,
not a new runtime inspection performed during documentation work.

## 4. Application platform and stakeholder interfaces

### CMP-01 - Appsmith

Appsmith provides the citizen development workspace and application
runtime. Its deployed operational image is stock Appsmith v2.2.

Appsmith is attached only to the internal appsmith_restricted
network and has no direct published host port.

The platform supplies application metadata, workflow evidence
and integration information to the discovery worker.

Appsmith REST actions are configured to use the stable Governance
API endpoint. This is an application integration path, not
universal automatic governance of every Appsmith operation.

The historical GetApprovals action targeting Governance Automation
directly must not be represented as a verified working connection
across the current restricted network boundary.

### CMP-13 - Appsmith Proxy

Caddy provides the host-facing Appsmith entry point.

The proxy joins appsmith_edge and appsmith_restricted.

Applicable publication requests undergo Governance API preflight
before forwarding to Appsmith.

The proxy is an enforcement point for the implemented request
boundary. Its configured permission path is not proof that
the native release was successfully committed.

### CMP-07 - Governance Portal

The Nginx-hosted Portal provides inventory, governance evidence,
risk visibility, security guidance, training and executive reporting.

Ordinary API requests use the stable Governance API endpoint.

The specific executive-summary route reaches Governance Automation.

The Portal does not connect directly to PostgreSQL.

Stakeholder access to the Portal does not imply that every
administrative or approval endpoint has a corresponding UI action.

## 5. Governance API boundary

### CMP-12 - Governance API Caddy endpoint

The Compose service governance-api is Caddy, not a third Python
Governance API instance.

It connects the restricted Appsmith network and default service
network.

It health-checks and load-balances requests across CMP-05 and CMP-11.

### CMP-05 and CMP-11 - Governance API replicas

Both replicas provide the same application-level API capabilities.

Responsibilities include:

- Canonical application inventory and metadata.
- Discovery and enterprise-event handoff.
- ML and security-scanner orchestration.
- Deterministic risk and policy evaluation.
- Automatic governance decision processing.
- Dynamic compliance assessment.
- Publication preflight.
- Access evaluation and privilege checks.
- Transfer evaluation and controlled egress.
- Owner context and authenticated training.
- Guidance, achievements and evidence history.
- Platform and functional status reporting.

These are embedded capabilities, not additional Compose services.

The two replicas provide local service redundancy.
They share stateful dependencies and do not establish multi-host HA.

## 6. Discovery and AI-assisted intelligence

### CMP-02 - Continuous Appsmith Discovery

The discovery worker authenticates to Appsmith using managed
integration credentials retrieved from Vault.

It enumerates workspaces and applications on its scheduled cycle,
reconciles canonical identities, registers previously unknown
applications and collects observable application evidence.

It collects workflow and integration metadata and current
application observations.

It invokes Governance API endpoints for applicable risk,
ML anomaly, classification, security scanning, dynamic compliance
and automatic governance reassessment.

The previous statement that discovery does not automatically
invoke governance is superseded.

The automatic governance trigger uses the idempotent
governance-evaluate-if-needed path.

Missing evidence can leave an assessment pending.
One service error does not establish that every other assessment
failed or that the application is safe.

The accepted discovery rollout did not establish availability
of the separate native release-manifest capability in stock Appsmith.

### CMP-14 - Enterprise Discovery

Enterprise Discovery receives normalized discovery events.

It calls ML Analytics directly when sufficient anomaly features
are available.

It persists enterprise_discoveries records in PostgreSQL and
hands the existing assessed ML result to Governance API.

The handoff does not require a second inference of the same result.

Enterprise Discovery can identify potential Shadow IT
candidates when the applicable unregistered, authorization
and anomaly conditions are satisfied.

This differs from Appsmith Discovery identifying an application
that is not present in the canonical governance inventory.

Appsmith enumeration and inventory comparison are deterministic
discovery operations. ML provides subsequent security intelligence.

Unknown inventory entries are not automatically equivalent
to assessed ML anomalies, and an anomaly alone does not
establish unauthorized activity.

The generic source ingestion contract is implemented.
Enterprise-wide source coverage and a live Microsoft Defender
Cloud Apps production connector are not established.

### CMP-04 - ML Analytics

The ML service performs application security inference using:

- Isolation Forest anomaly detection.
- Snapshot anomaly detection using available current evidence.
- TF-IDF and Logistic Regression sensitivity classification.

Historical-change features require the applicable observation
coverage; missing temporal information must not be fabricated.

Classification outputs include a suggested sensitivity,
confidence and review-required state.

The authoritative governed classification remains distinct
from the advisory model suggestion.

Models and evaluation artifacts are versioned separately from
PostgreSQL application evidence.

Synthetic evaluation supports bounded model acceptance.
Production accuracy, continuous drift management and automated
model promotion are not established.

Prometheus infrastructure metrics are not ML inputs in this MVP.

## 7. Deterministic risk, security and compliance assessment

### CMP-15 - Risk Engine

The Risk Engine calculates a deterministic weighted score,
risk level and explainable contributing factors.

The numerical score is not generated by AI.

ML review evidence may affect governance routing independently
of the numerical score.

### CMP-09 - Application Security Scanner

The scanner evaluates eleven deterministic rules covering:

- Registration, ownership and classification.
- External integration approval.
- API-key usage and insecure HTTP integrations.
- Possible embedded secrets.
- Sensitive data and external connectivity.
- Insecure workflow HTTP actions.
- Invalid workflow actions.
- Sensitive authentication-header usage.

The scanner receives bounded application and workflow evidence.

It returns findings, severity, remediation information,
pass/fail state and scanner version.

It is not an unrestricted source-code scanner for every
possible LCNC application behavior.

### CMP-06 - Open Policy Agent

OPA evaluates Rego policies for applicable governance,
access and publication decisions.

Policy decisions are separate from the execution boundaries
that apply them.

The Risk Engine and ML Analytics cannot override mandatory
policy denial.

### CAP-02 - Dynamic compliance

Dynamic compliance is embedded within Governance API.

The seven evaluated controls concern:

- Accountable ownership.
- Authoritative classification.
- Approved external integrations.
- Acceptable security scanning.
- Recent applicable transfer enforcement evidence.
- Recent applicable access enforcement evidence.
- Current applicable governance evidence.

Control outcomes distinguish pass, fail and not assessed.

A partial control assessment is not a certification result.

## 8. Governance orchestration and human accountability

### CMP-16 - Governance Automation

Governance Automation manages approval requests, escalation,
applicable reviewer decisions and JIT privilege lifecycles.

The Governance API evaluates and persists governance outcomes
using current application evidence and applicable policy.

The four operational outcomes are:

| Outcome | Initial workflow | Initial SLA |
|---|---|---|
| AUTO_APPROVE | Business human confirmation | 24 hours |
| BUSINESS_REVIEW | Business owner review | 24 hours |
| SECURITY_REVIEW | Security/GRC review | 8 hours |
| BLOCK | Security remediation review | 4 hours |

Automatic governance clearance and human confirmation are distinct.

The automatic publication eligibility route does not universally
require completed business confirmation.

Mandatory approval training requirements apply at the applicable
approval boundary.

Rejection and requests for changes are distinct from approval.

An applicable human approval cannot override a mandatory BLOCK.

Automatic evaluation, training assignment and approval routing
have separate persistence and failure boundaries.

In the inspected automatic governance workflow, the governance
decision is persisted before downstream training assignment
and approval routing.

When required training assignment fails, the current application
governance state is marked stale and approval routing remains
pending. A subsequent scheduled evaluation can retry the
downstream operations while reusing applicable decision evidence.

A stored governance decision alone is not proof that every
subsequent workflow action completed.

This safeguard is attributed to the automatic governance path,
not assumed identical across every manual entry point.

## 9. Publication security and separate native acceptance

Operational publication control involves:

1. The Appsmith Caddy proxy.
2. The stable Governance API endpoint.
3. An API replica evaluating current publication evidence.
4. Applicable OPA policy and independent preflight requirements.
5. Conditional forwarding or denial at the proxy boundary.

Publication preflight evaluates the implemented automatic or
eligible reviewed-release conditions.

Business review approval by itself does not establish eligibility.

Current observation evidence, release binding, applicable security
assessment, training readiness and policy constraints remain
independent requirements.

The separately validated native Appsmith guard was tested in an
isolated patched Appsmith environment.

Native source checkpoint:
c43614b584bb708c0873110d6383c2df3ab2af56

That checkpoint belongs to the isolated Appsmith repository.

The native guard compares approved release evidence against
the actual scoped release operation and supports rejection
or rollback when applicable requirements fail.

It is not deployed within the operational stock Appsmith image.

Neither preflight success nor a stored approval alone establishes
successful native publication.

## 10. Access, RBAC and JIT

Governance API evaluates applicable bearer identity, application
state, requested action and temporary privilege context.

Governance Automation owns the JIT request, grant, expiry
and revocation lifecycle.

Governance API obtains applicable active-grant context and submits
the access-policy input to OPA.

There is no direct JIT-to-OPA call.

Temporary authorization remains subject to scope, expiration,
registration and applicable data-sensitivity restrictions.

The implemented access policy is not universal middleware for
every endpoint or native Appsmith operation.

## 11. DLP, transfer evaluation and controlled egress

### CMP-18 - DLP Engine

The DLP service performs deterministic pattern and field-based
inspection, including supported email, phone, payment-card,
SSN and sensitive-field indicators.

### CMP-17 - Integration Gateway

The gateway combines authoritative classification, DLP evidence,
destination trust and transport requirements.

It evaluates transfer policy and returns the result to Governance API.

The gateway is not the external HTTP execution service.

### CAP-04 - Controlled egress execution

The controlled-egress executor is embedded within Governance API.

The implemented operation requires applicable authenticated
authorization, active export privilege, application policy,
transfer evaluation and destination controls.

Only after mandatory checks succeed may the API execute the
scoped outbound HTTPS request.

Destination restrictions include approved-host validation,
public-address checks and the implemented transport safeguards.

Evaluation-only requests do not perform external delivery.

Raw sensitive transfer content is not persisted in the governance
transfer-event record.

A transfer decision, execution receipt and successful external
business outcome are distinct evidence states.

Controlled egress acceptance does not establish universal
enterprise exfiltration prevention.

## 12. Data and credential dependencies

### CMP-03 - PostgreSQL

PostgreSQL provides structured governance persistence.

The inspected schema contains 23 application/governance tables
covering inventory, observations, assessments, decisions,
security findings, transfers, privileges, approvals, training
and owner-context evidence.

Direct governance database clients are:

- Governance API A.
- Governance API B.
- Enterprise Discovery.
- Governance Automation.

These clients connect directly to PostgreSQL.

### CMP-10 - Vault

Vault provides AppRole-based workload authentication and dynamic
database credentials for the four governance database clients.

Vault performs database credential-management operations.

It does not forward the workloads' ordinary SQL requests.

Continuous Appsmith Discovery retrieves its Appsmith integration
credential from Vault KV rather than using a governance database role.

Applicable user and reviewer authorization paths use scoped
Vault identity-validation operations.

Host credential-maintenance automation supports the implemented
credential lifecycle.

The current local transport and deployment limitations must
not be represented as production TLS/mTLS or enterprise SSO.

## 13. Citizen developer enablement

Guidance and training are embedded Governance API capabilities
presented through the Governance Portal.

The workflow maps applicable failed or not-assessed controls
to guidance and required training.

Owner-context authentication associates protected training
operations with the applicable application subject.

Training completion is authenticated self-attestation,
not independently verified learning mastery.

Training records, assignments and lifecycle events are persisted.

Achievements and security scores are deterministic.

Training completion cannot override mandatory policy restrictions.

## 14. Observability and operational support

### CMP-08 - Prometheus

The inspected monitoring configuration scrapes five targets:

- Governance API A.
- Governance API B.
- OPA.
- Integration Gateway.
- Prometheus itself.

The API Caddy endpoint is not the API metrics scrape target.

Prometheus scraping and internal time-series storage remain
within the Observability layer.

### CMP-19 - Grafana

Grafana queries Prometheus for operational visualization.

The current dashboards provide bounded governance, risk,
policy and workflow metrics.

### CAP-09 and CAP-10 - Status visibility

The host status collector inspects container inventory and state
and writes a read-only snapshot consumed by Governance API.

The Governance API does not require direct Docker-socket access
for the implemented platform status path.

Functional probes provide separate application and policy
health evidence.

The four configured inventory targets are Governance API A,
Governance API B, the stable Caddy API endpoint and Governance Portal.

The separate OPA functional probe evaluates bounded policy scenarios.

Inventory probes validate response structure and return summarized
health evidence rather than exposing the retrieved inventory records.

Container health does not establish end-to-end functional success.

Monitoring coverage is incomplete and is not equivalent to
an integrated infrastructure AIOps pipeline.

## 15. DevSecOps and software assurance

### CMP-20 - SonarQube

SonarQube is deployed software analysis tooling.

Runtime presence does not establish a current mandatory CI quality gate.

### CAP-12 - CI security validation

The software assurance architecture includes applicable:

- GitHub Actions workflows.
- pytest regression tests.
- OPA policy validation.
- Trivy vulnerability and security scanning.
- OWASP ZAP baseline workflow.
- Dependabot update automation.
- Docker Compose configuration validation.
- Controlled image acceptance evidence.

CI validation and isolated image acceptance are distinct
from operational deployment.

Historical successful scans apply to their accepted image
or source provenance, not automatically to later images.

The six outstanding dependency upgrades and portable image
packaging remain open.

## 16. Decision and enforcement authority

| Component | Primary authority |
|---|---|
| Discovery services | Acquire and reconcile observable evidence |
| ML Analytics | Produce advisory intelligence |
| Risk Engine | Calculate deterministic risk |
| Security Scanner | Evaluate explicit scanning rules |
| OPA | Return applicable policy decisions |
| DLP Engine | Inspect transfer content |
| Integration Gateway | Evaluate transfer constraints |
| Governance API | Coordinate operations and persist evidence |
| Governance Automation | Manage approvals, escalation and JIT state |
| Appsmith Proxy | Enforce scoped publication request boundary |
| API egress executor | Execute only authorized scoped transfers |
| Human stakeholders | Organizational accountability |

These responsibilities are complementary and are not interchangeable.

## 17. Mandatory dependency failure behavior

| Dependency | Failure consideration |
|---|---|
| Appsmith | Discovery cannot establish fresh observations |
| ML Analytics | Applicable ML evidence remains unavailable or pending |
| Security Scanner | Failed or unavailable assessment is not a scan pass |
| Risk Engine | No fabricated risk assessment |
| OPA | No new automatic clearance from unavailable mandatory evaluation |
| DLP / Gateway | Controlled transfer cannot proceed without mandatory evaluation |
| Vault | Credential-dependent operations may become unavailable |
| PostgreSQL | Durable governance evidence and state operations cannot be assumed successful |
| Governance Automation | Routing or privilege operations may fail independently |
| Status collector | Stale or invalid snapshots must not establish healthy state |

Exact failure behavior depends on the implemented operation.

A mandatory dependency failure is distinct from a valid policy denial.

Recovery and failover acceptance are addressed in the
operational architecture, not inferred from this table.

## 18. Trust boundaries and deployment scope

The operational architecture is a local, single-host Docker
Compose deployment on macOS.

Its three networks are:

- appsmith_edge
- appsmith_restricted
- default

The restricted network is internal.

The edge network and default network are distinct but are not
universal authenticated security perimeters.

The Appsmith proxy and stable API Caddy endpoint have distinct
network memberships and responsibilities.

Detailed boundary crossings, ports and network dependencies
belong to Step 190C.

Cloud, hybrid and enterprise on-premises environments are
not deployed MVP capabilities.

Production identity federation, transport hardening,
stateful-service HA, comprehensive disaster recovery,
tamper-evident audit storage and enterprise monitoring
remain outside the established acceptance scope.

## 19. Implementation traceability

| Concern | Source anchor |
|---|---|
| Deployment | docker-compose.yml and docker-compose.override.yml |
| Appsmith entry and publication | appsmith/publish-guard.Caddyfile |
| API routing | governance-api/caddy/Caddyfile |
| Portal routing | governance-portal/nginx.conf |
| Discovery | discovery/appsmith_discovery.py |
| Enterprise handoff | enterprise-discovery/app/main.py |
| API orchestration | governance-api/app/ |
| Review and JIT | governance-automation/app/ |
| ML | ml-analytics/ |
| Risk | risk-engine/ |
| Scanner | security-scanner/ |
| Transfer and DLP | integration-gateway/ and dlp-engine/ |
| Policy | policies/ |
| Evidence persistence | database/ |
| Monitoring | monitoring/ |
| Host maintenance | scripts/ |
| Software assurance | .github/workflows/ |
| Acceptance evidence | compliance/evidence/ |
| Shared architecture | architecture-reference-register.md |

The learning-objective-assurance matrix remains the acceptance
authority for the scoped examination requirements.

This architecture does not close outstanding assurance findings.

Detailed endpoint contracts, data movement, trust boundaries
and portfolio rendering remain subject to subsequent steps.
