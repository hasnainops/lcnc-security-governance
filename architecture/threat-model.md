# LCNC Security Governance - STRIDE Threat Model

## 1. Purpose and scope

STRIDE is the sole threat-modelling framework for the
implemented local LCNC security governance MVP.

Workflow architecture checkpoint:
194d504176b5d287af3bccd835ddf75fdd1584da

It preserves historical threat identifiers TM-01 through
TM-20 and adds TM-21 through TM-30.

The model is based on previously inspected implementation,
architecture and scoped learning-objective acceptance evidence.

It is not a new penetration test or a claim of complete
production threat coverage.

## 2. Protected assets

Principal assets include:

- Canonical application inventory and source observations.
- Application configuration and release evidence.
- Authoritative classification and advisory ML results.
- Model artifacts and feature provenance.
- Governance policies and deterministic risk assessments.
- Approval decisions and reviewer identity.
- Temporary privilege requests and grants.
- Owner context and training evidence.
- Runtime and administrative credentials.
- Sensitive transfer payloads and enforcement receipts.
- PostgreSQL governance history.
- Source code, dependencies and candidate images.
- Operational metrics and platform status.
- Host and container administration state.

## 3. Trust assumptions

The operational environment is a single-host macOS
Docker Compose deployment.

The host administrator and Docker administrator remain
privileged trust assumptions.

Source observations are bounded by configured collection
coverage and source-platform truthfulness.

Loopback binding does not prove caller identity.

Network isolation does not establish authorization.

ML results are advisory.

An application-level permission is not equivalent
to native release commitment or external delivery.

The separate native Appsmith environment remains an
isolated scoped acceptance boundary.

## 4. STRIDE methodology

| Category | Security property threatened |
|---|---|
| S - Spoofing | Authentication and identity |
| T - Tampering | Integrity |
| R - Repudiation | Accountability and evidence |
| I - Information disclosure | Confidentiality |
| D - Denial of service | Availability |
| E - Elevation of privilege | Authorization |

A threat can belong to multiple STRIDE categories.

A threat can cross multiple trust boundaries.

The category counts therefore represent assignments,
not mutually exclusive threat totals.

STRIDE supports qualitative identification of threats.

It is not used here as a numerical risk score.

The existing application Risk Engine is separate from
this architecture-level threat register.

## 5. Threat identification register

| Threat ID | STRIDE | Trust boundaries | Protected asset | Threat scenario | Potential impact |
|---|---|---|---|---|---|
| TM-01 | S, E | TB-01, TB-03 | Portal and API | Unauthorized governance access | Unauthorized governance reads or state-changing operations |
| TM-02 | S, I | TB-04, TB-10 | Runtime credentials | Discovery or workload credential compromise | Credential misuse and unauthorized access to managed systems |
| TM-03 | S, T | TB-02, TB-06 | Application observations | Forged or incorrect source metadata | Incorrect inventory, risk or governance decisions |
| TM-04 | T, E | TB-03, TB-08 | Governance decisions | Governance workflow bypass | Inappropriate clearance of an unsafe application |
| TM-05 | T, E | TB-03, TB-09 | OPA policies | Unauthorized policy modification | Mandatory security restrictions may be weakened |
| TM-06 | T | TB-03, TB-09 | Risk assessment | Manipulated risk factors or scoring implementation | Misleading risk prioritization or review routing |
| TM-07 | T | TB-06, TB-09 | ML artifacts and results | Model manipulation or misleading inference | False anomaly or classification results |
| TM-08 | T, E | TB-02, TB-06, TB-08, TB-11 | Release approval evidence | Stale approval after material application change | Outdated evidence may support inappropriate publication eligibility |
| TM-09 | I | TB-07 | Sensitive transfer content | Data exfiltration through integration | Unauthorized disclosure of sensitive information |
| TM-10 | T, E | TB-02, TB-06 | Enterprise inventory | Suppressed or manipulated discovery evidence permits governance evasion | Unmanaged applications may escape governance coverage |
| TM-11 | I | TB-02, TB-06, TB-09 | Secrets and configuration | Embedded secret in citizen application or source | Disclosure of reusable secrets or sensitive configuration |
| TM-12 | D, I | TB-07 | Transfer inspection | DLP unavailable or invalid | Loss of legitimate transfer availability or unsafe inspection bypass |
| TM-13 | D, E | TB-03 | Mandatory policy decision | OPA unavailable or invalid | Loss of required policy evaluation or unauthorized clearance |
| TM-14 | T, I, E | TB-09 | Code, containers and dependencies | Vulnerable software supply chain | Exploitation of vulnerable software or malicious dependencies |
| TM-15 | T, R | TB-05, TB-10 | Audit history | Modification or deletion of governance evidence | Loss of reliable audit and investigation evidence |
| TM-16 | I | TB-01, TB-10 | Operational metrics and status | Monitoring information disclosure | Exposure of internal operational and security information |
| TM-17 | E | TB-03, TB-08 | Temporary privilege | Excessive or improperly scoped grant | Privileged actions beyond the intended scope or validity |
| TM-18 | S, T, R, E | TB-04, TB-08 | Approval lifecycle | Manipulation of approval or escalation | Improper approval, escalation or reviewer attribution |
| TM-19 | S, I, E | TB-04, TB-05 | Vault and database identity | Misuse of Vault or dynamic credential | Unauthorized secret retrieval or database operations |
| TM-20 | S, T, E | TB-08 | Training readiness | Required-training bypass | Approval progression without required training |
| TM-21 | T, R | TB-05, TB-07 | Transfer enforcement receipt | Final destination rejection receipt conflicts with stored ALLOW evaluation | Incomplete enforcement evidence and incorrect error handling |
| TM-22 | T, E | TB-02, TB-11 | Published release | Draft changes after observed publication authorization | Mismatch between approved evidence and actual released content |
| TM-23 | S, E | TB-01, TB-08 | Owner credential and declaration | Stolen or misused owner token | Unauthorized declarations or training completion |
| TM-24 | I, T | TB-03, TB-04, TB-05 | Internal transport | Interception or modification of local service communication | Interception or modification of internal information |
| TM-25 | T, I, E | TB-09, TB-10 | Host and Docker state | Privileged host or Docker compromise | Compromise of runtime configuration, credentials or evidence |
| TM-26 | T, D | TB-10 | Platform status evidence | False healthy status or stale operational snapshot | Incorrect operational decisions based on misleading status |
| TM-27 | D | TB-03, TB-04, TB-05, TB-10 | Runtime availability | Single-host or shared stateful dependency failure | Loss of governance availability or recoverability |
| TM-28 | T, E | TB-09 | Runtime image provenance | Validated source differs from deployed image | Operational runtime may differ from validated artifacts |
| TM-29 | S, T | TB-01, TB-06 | Enterprise discovery events | Forged or misleading normalized enterprise event | Incorrect enterprise inventory or advisory assessment |
| TM-30 | E, T | TB-08 | Privilege lifecycle integrity | Concurrent or conflicting privilege transitions | Conflicting grants, decisions or privilege lifecycle evidence |

## 6. Mitigation, evidence and residual-risk register

| Threat ID | Implemented controls | Evidence basis | Residual risk or limitation | Coverage |
|---|---|---|---|---|
| TM-01 | Loopback publication; applicable Vault identity and OPA access checks | Step 189A/F | Not all interfaces or endpoints require authenticated identity | PARTIAL |
| TM-02 | Scoped AppRoles; protected files; secret scanning; managed integration credential | LO5 credential evidence; Step 189F | Development Vault; static platform credential; privileged host access | SCOPED |
| TM-03 | Authenticated Appsmith collection; source evidence; incomplete values remain qualified | Step 189C; LO1 | Compromised source may provide plausible false metadata | PARTIAL |
| TM-04 | Mandatory OPA policy; deterministic outcome; approval routing and applicable review gates | Step 189D; LO3 | Manual entry points do not inherit every automatic safeguard | SCOPED |
| TM-05 | Version-controlled policies; read-only runtime policy mount; applicable tests | Step 189D/G | Repository and host administrators remain privileged | SCOPED |
| TM-06 | Deterministic scoring; versioned assessment evidence; tests | Step 189D | Compromised inputs or source can alter risk interpretation | PARTIAL |
| TM-07 | Versioned artifacts; feature contracts; advisory authority; scoped synthetic validation | Step 189C; LO1 | Privileged artifact manipulation remains possible; ordinary prediction errors are a separate model-quality limitation | PARTIAL |
| TM-08 | Invalidation; current observations; decision fingerprint; scoped release binding | Step 189D; LO2 | Discovery visibility and stock publication TOCTOU limitations | SCOPED |
| TM-09 | Export authorization; JIT; OPA; DLP; Gateway verdict; API-owned controlled execution | Step 189E; LO4 | Other outbound paths are not universally mediated | SCOPED |
| TM-10 | Configured Appsmith enumeration and normalized enterprise ingestion | Step 189C; ARC-F21 | Unconnected sources and applications remain outside coverage | PARTIAL |
| TM-11 | Deterministic scanner rules; repository secret scanning | Step 189I/G; LO2/LO5 | Metadata scanning does not detect all secrets or runtime exposure | PARTIAL |
| TM-12 | Required inspection fails closed; no controlled send | Step 189E | Legitimate transfers may fail; error is not necessarily a persisted transfer receipt | SCOPED |
| TM-13 | Applicable evaluation fails without new clearance; protected operation denies or errors | Step 189D/F | Shared policy service dependency and bounded recovery evidence | SCOPED |
| TM-14 | Applicable Trivy, regression, ZAP and dependency validation; separate SonarQube analysis | Step 189G; LO5 | Current image provenance and outstanding upgrades require maintenance | PARTIAL |
| TM-15 | Scoped DB roles; historical tables; constraints and lifecycle records | Step 189I | No immutable ledger; cascade deletion and privileged access remain | PARTIAL |
| TM-16 | Loopback interfaces and scoped deployment exposure | Step 189A/I | No universal monitoring identity or production segmentation | PARTIAL |
| TM-17 | Action/application/subject/TTL checks; reviewer authority; OPA; expiry and revoke | Step 189F; LO4 | Enterprise PAM and complete separation-of-duty assurance absent | SCOPED |
| TM-18 | Current request validation; applicable verified reviewer; locking; escalation and event persistence | Step 189D/F; LO3 | Business identity and non-repudiation remain limited; locking and reviewer checks are operation-specific | SCOPED |
| TM-19 | Workload-specific policy; short-lived credentials; scoped DB grants; revocation evidence | Step 189F; LO5 | Development Vault and local credential/transport limitations | SCOPED |
| TM-20 | Scoped owner authentication; assignments; completion transaction; approval gate | Step 189H; LO6 | Self-attestation is not verified mastery; completed assignments may retain a former owner and require current-owner readiness validation | SCOPED |
| TM-21 | Final destination rejection prevents send; receipt update is attempted | Step 190E.3 source reconciliation | Potential receipt constraint failure and incomplete audit evidence | OPEN |
| TM-22 | Scoped release binding and preflight; separate native digest guard acceptance | Step 189D; LO2 | Operational stock runtime does not establish atomic native release commitment | PARTIAL |
| TM-23 | Application-scoped digest verification; current owner, expiry and revocation checks | Step 189H; LO6 | Bearer possession, browser handling and operator issuance remain trusted; ownership changes during protected reads require validation | SCOPED |
| TM-24 | Private networks and loopback exposure reduce access paths | Step 189A/F | Internal HTTP and PostgreSQL sslmode=disable; no universal mTLS | PARTIAL |
| TM-25 | Host-local administration; protected runtime files; no Docker socket required by API status function | Step 189A/I | Trusted host administrator can modify runtime, files and evidence | PARTIAL |
| TM-26 | Snapshot schema and freshness checks; separate functional probes | Step 189I | Health is not complete functionality; snapshot producer and host remain trusted | SCOPED |
| TM-27 | Two local API replicas; health-aware Caddy routing; restart configuration | Step 189A/I | No multi-host HA; full restore and disaster recovery not established | PARTIAL |
| TM-28 | Accepted local image reconciliation; pinned applicable local references | ARC-I31/I32 evidence | Local reference mismatch mitigated; portable provenance and six outstanding upgrades remain open | PARTIAL |
| TM-29 | Ingestion validation; persisted source evidence; advisory assessment | Step 189C | Schema validation is not authenticated proof of every source claim | PARTIAL |
| TM-30 | Unique grant per request; scoped validity and policy checks | Step 189F/I | Concurrent decisions and reviewer self-approval require targeted validation; complete separation of duties is not established | PARTIAL |

### Evidence coverage interpretation

SCOPED means applicable controls have historical source
or scoped acceptance evidence within their defined boundary.

It does not mean that the entire threat scenario has been
eliminated or exhaustively penetration-tested.

PARTIAL means the available controls reduce the threat
but leave material coverage, implementation or assurance limits.

OPEN identifies a specific newly retained concern requiring
targeted confirmation and possible remediation.

These classifications are documentation-level assessments.

No threat is declared fully eliminated.

The evidence basis column identifies historical inspection
or acceptance context. It is not a claim that a separate
runtime test was executed for every threat row.

The learning-objective assurance matrix and its linked
acceptance artifacts remain authoritative for individual
test and acceptance results.

## 7. STRIDE and boundary coverage

### STRIDE category distribution

| STRIDE category | Mapped threat scenarios |
|---|---|
| Spoofing | 8 |
| Tampering | 19 |
| Repudiation | 3 |
| Information disclosure | 9 |
| Denial of service | 4 |
| Elevation of privilege | 16 |

### Trust-boundary coverage

| Boundary | Mapped threat IDs |
|---|---|
| TB-01 | TM-01, TM-16, TM-23, TM-29 |
| TB-02 | TM-03, TM-08, TM-10, TM-11, TM-22 |
| TB-03 | TM-01, TM-04, TM-05, TM-06, TM-13, TM-17, TM-24, TM-27 |
| TB-04 | TM-02, TM-18, TM-19, TM-24, TM-27 |
| TB-05 | TM-15, TM-19, TM-21, TM-24, TM-27 |
| TB-06 | TM-03, TM-07, TM-08, TM-10, TM-11, TM-29 |
| TB-07 | TM-09, TM-12, TM-21 |
| TB-08 | TM-04, TM-08, TM-17, TM-18, TM-20, TM-23, TM-30 |
| TB-09 | TM-05, TM-06, TM-07, TM-11, TM-14, TM-25, TM-28 |
| TB-10 | TM-02, TM-15, TM-16, TM-25, TM-26, TM-27 |
| TB-11 | TM-08, TM-22 |

### Evidence coverage distribution

| Evidence coverage | Threat scenarios |
|---|---|
| SCOPED | 13 |
| PARTIAL | 16 |
| OPEN | 1 |

Every STRIDE category and shared trust boundary is represented.

This coverage does not establish exhaustive identification
of all attack paths or threat combinations.

## 8. Primary abuse case: risky citizen application

A citizen-developed application processes confidential
customer data and uses an unapproved external integration.

The relevant security responsibilities are:

1. Configured discovery collects application evidence.
2. Inventory reconciliation identifies known or unregistered state.
3. Applicable ML inference provides advisory assessment.
4. Deterministic scanning identifies supported security findings.
5. The Risk Engine evaluates applicable application facts.
6. OPA evaluates mandatory governance policy.
7. Governance API determines and persists the applicable outcome.
8. Automatic training assignment and approval routing proceed
   through their applicable post-commit boundaries.
9. Required human review follows the configured authority and SLA.
10. The applicable training gate prevents premature approval.

The sequence is an explanatory abuse-case decomposition.

Exact execution, retry and transaction boundaries are
defined by governance-workflow.md.

An unregistered application is not automatically confirmed
malicious or unauthorized.

Incomplete ML evidence must not be interpreted as a successful
safe assessment.

Mandatory governance BLOCK cannot be overridden by a
human approval decision.

## 9. Secondary abuse case: sensitive external transfer

The scoped controlled-egress operation evaluates applicable:

- Bearer identity.
- Export authorization.
- Active export privilege.
- Mandatory application policy.
- Server-derived destination trust.
- DLP inspection.
- Gateway transfer verdict.
- Final destination validation.
- External execution and enforcement receipt.

A valid gateway BLOCK prevents scoped outbound execution.

Unavailable or invalid mandatory inspection does not
authorize bypass.

Other traffic paths are not universally mediated by
the implemented controlled-egress capability.

A persisted transfer ALLOW does not prove external execution.

The receipt outcome is a separate evidence property.

## 10. TM-21 - Open controlled-egress receipt concern

### Source-level finding

The inspected controlled-egress implementation persists
the transfer evaluation before attempting outbound execution.

If the final destination validation raises the applicable
HTTPException after an ALLOW evaluation, the implementation
attempts to record blocked_before_send.

The inspected database receipt constraints require
allowed = false for blocked_before_send.

The enforcement receipt update does not change the original
allowed evaluation value.

This creates a potential inconsistency between the preserved
evaluation verdict and the later enforcement outcome.

### Security impact

The affected properties are integrity and accountability
of enforcement evidence.

The prohibited destination rejection occurs before the
applicable connection is attempted.

A successful exfiltration bypass is not established.

The possible failure is that the receipt update is rejected,
leaving incomplete evidence or an unexpected error response.

### Required confirmation

A targeted isolated regression must distinguish:

- A valid Gateway BLOCK and its enforcement receipt.
- An ALLOW followed by final destination rejection.
- An actual upstream HTTP response.
- A transport failure with delivery uncertainty.
- A receipt persistence failure.

The test must preserve the original transfer evaluation.

It must not weaken destination restrictions or infer that
a failed receipt establishes successful delivery.

### Required remediation if confirmed

Reconcile the evaluation and enforcement outcome contracts.

The fix must preserve the distinction between initial
transfer permission and subsequent execution prevention.

Source and database regression coverage must verify
the corrected receipt semantics.

The architecture does not prescribe an unreviewed schema
or application implementation change.

### Disposition

Status: OPEN.

Evidence: source-level reconciliation only.

Carry TM-21 into Step 192 project-wide assurance.

Complete targeted confirmation and applicable remediation
before Step 194 final MVP freeze.

Do not close this item through architecture documentation alone.

### Source traceability

- ../governance-api/app/integration.py
- ../database/migrations/021_controlled_egress_enforcement_receipts.sql
- ../database/migrations/023_complete_egress_receipts.sql
- governance-workflow.md, WF-07
- database-architecture.md, receipt constraints

## 11. AI-specific threat considerations

The principal ML security concerns are source poisoning,
feature manipulation, misleading inference, model artifact
tampering and inappropriate use of advisory results.

The current model contract excludes direct authoritative
governance outcomes from the applicable anomaly feature inputs.

This reduces direct decision leakage but does not prove
the absence of all statistical leakage or dataset bias.

Synthetic validation results establish scoped implementation
behavior, not production accuracy.

Missing historical coverage is not fabricated.

A classification suggestion is not automatically substituted
for authoritative classification.

Deterministic policy and human accountability remain separate
from advisory ML inference.

Representative production datasets, drift management and
retraining governance remain unestablished capabilities.

## 12. Fail-closed and operational considerations

Mandatory policy or inspection failure must remain distinct
from an explicit valid policy denial.

Missing required scanner or risk evidence must not be
represented as successful clean assessment.

Approval routing failure does not necessarily invalidate
already committed historical governance evidence.

Training assignment failure in the automatic path produces
the applicable stale and pending routing behavior.

Vault unavailability can prevent new identity verification
or credential issuance.

Existing credential validity and any static fallback paths
must be evaluated according to their actual configuration.

Health and metrics evidence cannot establish complete
business-function availability.

The shared host, Caddy, Vault and PostgreSQL remain
operational dependencies.

The detailed failure and recovery architecture is reconciled
in Step 190J.

## 13. Residual-risk treatment

The following remain distinct risk-treatment categories:

| Treatment | Meaning |
|---|---|
| Scoped mitigation | Preserve implemented controls and their exact evidence |
| Further confirmation | Establish an outstanding behavior using targeted validation |
| Remediation | Correct confirmed implementation defects |
| Production boundary | Retain limitations outside established local acceptance |
| Explicit acceptance | Requires an authorized decision and documented rationale |

This document does not grant risk acceptance on behalf
of the examiner, operator or business stakeholder.

The OPEN status of TM-21 requires explicit follow-through.

Other scoped and partial threats retain their residual risks.

Existing assurance findings are not closed or renumbered
by this threat register.

### Additional targeted assurance requirements

TM-20: Verify that a change of application owner cannot
reuse a former owner's completed assignment to satisfy
the new owner's required-training gate.

TM-23: Verify that protected owner operations remain
correct when ownership changes.

TM-30: Verify concurrent privilege decisions, conflicting
lifecycle transitions and applicable reviewer separation
of duties.

These are unresolved assurance concerns, not confirmed
successful bypasses. Investigate them in Step 192 and
remediate confirmed mandatory defects in Step 193.

Historical SCOPED coverage does not close these concerns.

## 14. Learning-objective traceability

| Objective | Principal threat coverage |
|---|---|
| LO1 | TM-03, TM-07, TM-08, TM-10, TM-29 |
| LO2 | TM-04, TM-05, TM-08, TM-11, TM-13, TM-21, TM-22 |
| LO3 | TM-04, TM-06, TM-18 |
| LO4 | TM-01, TM-09, TM-12, TM-17, TM-21, TM-30 |
| LO5 | TM-02, TM-05, TM-11, TM-14, TM-19, TM-28 |
| LO6 | TM-20, TM-23 |

Cross-cutting threats apply to multiple objectives.

The mapping establishes architectural coverage only.

It does not replace the scoped learning-objective
assurance and acceptance matrix.

## 15. Production security boundary

Production adoption would require risk-based consideration of:

- Enterprise identity, MFA and workload authentication.
- Hardened Vault, persistent storage and recovery.
- Encrypted internal service and database communication.
- Stronger network segmentation and mandatory egress controls.
- Independently retained and tamper-evident audit evidence.
- Stronger separation of duties and enterprise privilege management.
- Broader connector coverage and source authentication.
- Tested backup, restore, disaster recovery and incident response.
- Production software provenance and maintenance.
- Representative ML validation and model governance.

These are proposed production risk treatments.

They are not claimed as implemented by the current local MVP.

## 16. Architecture and evidence references

- security-architecture.md
- diagrams/04-security-trust-boundaries.md
- architecture-reference-register.md
- architecture-gap-register.md
- network-architecture.md
- data-flow-diagram.md
- database-architecture.md
- governance-workflow.md
- ../compliance/learning-objective-assurance-matrix.md
- ../compliance/evidence/ARC-F21-discovery-runtime-remediation.md
- ../compliance/evidence/ARC-I31-I32-image-reconciliation.md

Final rendering, source-anchor verification beyond the
checked anchors, threat-model consistency and project-wide
assurance remain pending.

No runtime tests, policy changes, deployment changes or
database changes are introduced by this document.
