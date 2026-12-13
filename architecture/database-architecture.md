# LCNC Security Governance - Database Architecture

## 1. Purpose and implementation baseline

This document describes the relational database architecture
of the existing scoped LCNC security governance MVP.

Component: CMP-03 PostgreSQL.

Primary logical layer:
L3 - Data Platform and Evidence Management.

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Master logical architecture:
d3e611fa2d3e2466d5275bee6fb78813bba96e0b

System architecture:
b884f7d4893824a2a15cb18072006f4dd826bc2d

Network architecture:
ed066bba55c1eb681b362da45fffa1dd056329cf

The database architecture is reconciled from the previously
inspected effective PostgreSQL schema in Step 189I.4.

The inspected PostgreSQL version was 18.4.

The existing SQL initialization and migration inventory
contains 28 tracked SQL files.

No new runtime schema inspection or schema modification
is performed by this documentation step.

## 2. Relational architecture scope

| Property | Inspected baseline |
|---|---|
| Public governance tables | 23 |
| Primary-key constraints | 23 |
| Foreign-key constraints | 29 |
| Unique constraints | 9 |
| Explicit check constraints | 13 |
| Selected foreign-key, unique and check constraints | 51 |
| Catalog constraint entries including NOT NULL | 275 |
| User-defined application trigger | 1 |

The 51 selected constraint entries are a subset of the
broader 275-entry catalog inspection.

The database is a structured governance evidence store.

It is not an enterprise data lake, immutable audit ledger,
model registry service or time-series metrics database.

Appsmith internal persistence, Prometheus TSDB, Vault
credential state and versioned model artifacts have
separate responsibilities.

## 3. Complete table inventory

| Domain | Tables | Count |
|---|---|---|
| Canonical inventory | `applications` | 1 |
| Discovery evidence | `discovery_observations`, `enterprise_discoveries` | 2 |
| ML intelligence | `ml_assessments`, `classification_assessments` | 2 |
| Risk and governance | `risk_assessments`, `policy_decisions`, `governance_decisions` | 3 |
| Security assessment | `security_scans`, `security_findings` | 2 |
| Transfer evidence | `integration_transfer_events` | 1 |
| Access evidence | `access_decisions` | 1 |
| Human approval | `approval_requests`, `approval_events` | 2 |
| Temporary privileges | `privilege_requests`, `privilege_grants`, `privilege_events` | 3 |
| Dynamic compliance | `dynamic_compliance_assessments` | 1 |
| Training | `training_assignments`, `training_completions`, `training_events` | 3 |
| Owner identity and context | `application_owner_credentials`, `application_owner_contexts` | 2 |

These domains are logical groupings within the same
PostgreSQL public schema.

No additional database is implied.

## 4. ERD interpretation

Three complementary ERDs collectively represent the
23 inspected tables and all 29 physical foreign keys.

Cardinality follows the inspected foreign-key nullability
and applicable uniqueness constraints.

A required reference means that each referencing row
must identify a valid referenced row.

An optional reference may be NULL.

Parent entities are not required to have referencing rows.

A unique referencing key limits the corresponding parent
to at most one referencing child.

Dashed relationship lines in these Mermaid ER diagrams
represent non-identifying foreign-key relationships.
They do not indicate proposed or unverified foreign keys.

The diagrams concentrate on entity relationships rather
than displaying every database column.

The foreign-key register provides exact referencing
and referenced columns.

The primary-key inventory and SQL migrations provide
additional schema detail.

Logical associations without physical foreign keys are
documented separately and not drawn as enforced relations.

## 5. DB-01A - Core application and governance evidence

```mermaid
erDiagram

    applications ||..o{ access_decisions : "FK-01 application_id CASCADE"
    applications ||..o{ classification_assessments : "FK-02 application_id CASCADE"
    applications ||..o{ discovery_observations : "FK-03 application_id CASCADE"
    applications ||..o{ dynamic_compliance_assessments : "FK-04 application_id CASCADE"
    applications ||..o{ governance_decisions : "FK-05 application_id CASCADE"
    applications ||..o{ integration_transfer_events : "FK-06 application_id CASCADE"
    applications ||..o{ ml_assessments : "FK-07 application_id CASCADE"
    applications ||..o{ policy_decisions : "FK-08 application_id CASCADE"
    applications ||..o{ risk_assessments : "FK-09 application_id CASCADE"
    applications ||..o{ security_findings : "FK-10 application_id CASCADE"
    applications ||..o{ security_scans : "FK-11 application_id CASCADE"
    policy_decisions |o..o{ governance_decisions : "FK-12 policy_decision_id SET NULL"
    risk_assessments |o..o{ governance_decisions : "FK-13 risk_assessment_id SET NULL"
    security_scans ||..o{ security_findings : "FK-14 scan_id CASCADE"

    enterprise_discoveries
```

The applications table is the canonical application
inventory entity.

Application observations, ML assessments, classification
assessments, risk assessments, policy decisions, governance
decisions, scans, findings, transfer events, access decisions
and dynamic compliance assessments retain application
relationships.

Governance decisions may reference a risk assessment
and a policy decision.

These two assessment references are nullable.

Deletion of a referenced risk or policy assessment uses
ON DELETE SET NULL for the corresponding reference.

Security findings reference both an application and
a security scan.

The application and scan foreign keys are independently
enforced. They do not by themselves establish a composite
constraint proving that both references identify the same
application.

Enterprise discoveries is an independent physical entity.

Its source and external_id combination is unique.

The canonical enterprise handoff is an application-level
integration and is not represented as a declared foreign
key to applications.

## 6. DB-01B - Approval and JIT privilege lifecycle

```mermaid
erDiagram

    applications ||..o{ approval_requests : "FK-15 application_id CASCADE"
    governance_decisions ||..o| approval_requests : "FK-16 governance_decision_id CASCADE"
    approval_requests ||..o{ approval_events : "FK-17 approval_request_id CASCADE"
    applications ||..o{ privilege_requests : "FK-18 application_id CASCADE"
    applications ||..o{ privilege_grants : "FK-19 application_id CASCADE"
    privilege_requests ||..o| privilege_grants : "FK-20 privilege_request_id CASCADE"
    privilege_requests |o..o{ privilege_events : "FK-21 privilege_request_id CASCADE"
    privilege_grants |o..o{ privilege_events : "FK-22 privilege_grant_id CASCADE"
```

Approval requests reference applications and governance
decisions.

The governance_decision_id uniqueness constraint limits
each governance decision to at most one approval request.

Approval events reference their approval request.

Privilege requests reference the associated application.

Privilege grants reference their application and
privilege request.

The privilege_request_id uniqueness constraint permits
at most one grant for each privilege request.

Privilege events may reference a privilege request,
a privilege grant or applicable combinations.

The nullable event references must not be represented as
mandatory references to both entities.

The inspected constraints do not independently require at
least one of these two foreign-key references to be populated.

A meaningful lifecycle event therefore depends on applicable
application-level event creation and consistency rules.

Foreign-key validity alone is not proof of a valid
privilege lifecycle transition.

Subject identity, granted action, validity, expiration,
revocation and reviewer authorization remain additional
application and policy enforcement responsibilities.

Independent foreign keys do not prove that every
application, request, grant and subject combination
is semantically consistent.

## 7. DB-01C - Owner identity and training lifecycle

```mermaid
erDiagram

    applications ||..o{ application_owner_credentials : "FK-23 application_id CASCADE"
    applications ||..o{ application_owner_contexts : "FK-24 application_id CASCADE"
    application_owner_credentials ||..o{ application_owner_contexts : "FK-25 credential_id NO ACTION"
    application_owner_contexts |o..o| applications : "FK-26 id, owner_context_id NO ACTION"
    applications ||..o{ training_assignments : "FK-27 application_id CASCADE"
    applications ||..o{ training_completions : "FK-28 application_id CASCADE"
    training_assignments ||..o{ training_events : "FK-29 training_assignment_id CASCADE"
```

Application owner credentials reference the associated
application.

Owner contexts reference their application and the
credential used for the declaration.

The current applications.owner_context_id selection is
enforced through the composite relationship:

FOREIGN KEY (id, owner_context_id)

REFERENCES application_owner_contexts(application_id, id)

The owner_context_id field is nullable.

When populated, the selected context must belong to
the corresponding application.

The credential_id relationship is a separate foreign key.

Its existence is not a substitute for the application-level
credential scope and current-owner verification checks.

Owner credential records retain the SHA-256 token digest.

The reusable plaintext token is not the stored credential value.

Training assignments reference an application and are
unique per application_id and module_id.

Training completions reference an application and are
unique per application_id, subject_id and module_id.

Training events reference a training assignment.

There is no declared direct foreign key from
training_completions to training_assignments.

Completion-to-assignment consistency is established by
the applicable authenticated application workflow.

Training completion is authenticated self-attestation,
not proof of independently verified learning mastery.

## 8. Physical foreign-key register

| ID | Referencing table | FK columns | Referenced table | Referenced columns | Nullable reference | Delete action |
|---|---|---|---|---|---|---|
| FK-01 | `access_decisions` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-02 | `classification_assessments` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-03 | `discovery_observations` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-04 | `dynamic_compliance_assessments` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-05 | `governance_decisions` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-06 | `integration_transfer_events` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-07 | `ml_assessments` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-08 | `policy_decisions` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-09 | `risk_assessments` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-10 | `security_findings` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-11 | `security_scans` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-12 | `governance_decisions` | `policy_decision_id` | `policy_decisions` | `id` | Yes | SET NULL |
| FK-13 | `governance_decisions` | `risk_assessment_id` | `risk_assessments` | `id` | Yes | SET NULL |
| FK-14 | `security_findings` | `scan_id` | `security_scans` | `id` | No | CASCADE |
| FK-15 | `approval_requests` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-16 | `approval_requests` | `governance_decision_id` | `governance_decisions` | `id` | No | CASCADE |
| FK-17 | `approval_events` | `approval_request_id` | `approval_requests` | `id` | No | CASCADE |
| FK-18 | `privilege_requests` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-19 | `privilege_grants` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-20 | `privilege_grants` | `privilege_request_id` | `privilege_requests` | `id` | No | CASCADE |
| FK-21 | `privilege_events` | `privilege_request_id` | `privilege_requests` | `id` | Yes | CASCADE |
| FK-22 | `privilege_events` | `privilege_grant_id` | `privilege_grants` | `id` | Yes | CASCADE |
| FK-23 | `application_owner_credentials` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-24 | `application_owner_contexts` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-25 | `application_owner_contexts` | `credential_id` | `application_owner_credentials` | `id` | No | NO ACTION |
| FK-26 | `applications` | `id, owner_context_id` | `application_owner_contexts` | `application_id, id` | Yes | NO ACTION |
| FK-27 | `training_assignments` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-28 | `training_completions` | `application_id` | `applications` | `id` | No | CASCADE |
| FK-29 | `training_events` | `training_assignment_id` | `training_assignments` | `id` | No | CASCADE |

The nullable flag describes the referencing relationship.

In the composite owner-context foreign key, applications.id
remains mandatory while owner_context_id is optional.

### PostgreSQL constraint names

| ID | PostgreSQL constraint name |
|---|---|
| FK-01 | `access_decisions_application_id_fkey` |
| FK-02 | `classification_assessments_application_id_fkey` |
| FK-03 | `discovery_observations_application_id_fkey` |
| FK-04 | `dynamic_compliance_assessments_application_id_fkey` |
| FK-05 | `governance_decisions_application_id_fkey` |
| FK-06 | `integration_transfer_events_application_id_fkey` |
| FK-07 | `ml_assessments_application_id_fkey` |
| FK-08 | `policy_decisions_application_id_fkey` |
| FK-09 | `risk_assessments_application_id_fkey` |
| FK-10 | `security_findings_application_id_fkey` |
| FK-11 | `security_scans_application_id_fkey` |
| FK-12 | `governance_decisions_policy_decision_id_fkey` |
| FK-13 | `governance_decisions_risk_assessment_id_fkey` |
| FK-14 | `security_findings_scan_id_fkey` |
| FK-15 | `approval_requests_application_id_fkey` |
| FK-16 | `approval_requests_governance_decision_id_fkey` |
| FK-17 | `approval_events_approval_request_id_fkey` |
| FK-18 | `privilege_requests_application_id_fkey` |
| FK-19 | `privilege_grants_application_id_fkey` |
| FK-20 | `privilege_grants_privilege_request_id_fkey` |
| FK-21 | `privilege_events_privilege_request_id_fkey` |
| FK-22 | `privilege_events_privilege_grant_id_fkey` |
| FK-23 | `application_owner_credentials_application_id_fkey` |
| FK-24 | `application_owner_contexts_application_id_fkey` |
| FK-25 | `application_owner_contexts_credential_id_fkey` |
| FK-26 | `fk_application_owner_context` |
| FK-27 | `training_assignments_application_id_fkey` |
| FK-28 | `training_completions_application_id_fkey` |
| FK-29 | `training_events_training_assignment_id_fkey` |

The FK identifiers are documentation identifiers.

They do not replace the actual PostgreSQL constraint names.

## 9. Primary-key inventory

| Table | Primary key |
|---|---|
| `access_decisions` | `id` |
| `application_owner_contexts` | `id` |
| `application_owner_credentials` | `id` |
| `applications` | `id` |
| `approval_events` | `id` |
| `approval_requests` | `id` |
| `classification_assessments` | `id` |
| `discovery_observations` | `id` |
| `dynamic_compliance_assessments` | `id` |
| `enterprise_discoveries` | `discovery_id` |
| `governance_decisions` | `id` |
| `integration_transfer_events` | `id` |
| `ml_assessments` | `id` |
| `policy_decisions` | `id` |
| `privilege_events` | `id` |
| `privilege_grants` | `id` |
| `privilege_requests` | `id` |
| `risk_assessments` | `id` |
| `security_findings` | `id` |
| `security_scans` | `id` |
| `training_assignments` | `id` |
| `training_completions` | `id` |
| `training_events` | `id` |

Primary keys establish row identity.

The complete column types, defaults and non-key attributes
remain defined by the SQL sources.

## 10. Uniqueness and evidence consistency

The nine inspected unique constraints are:

| Table | Unique columns | Purpose |
|---|---|---|
| applications | external_id | Canonical external application identity |
| enterprise_discoveries | source, external_id | Source-specific discovery identity |
| discovery_observations | application_id, source, observed_at | Observation identity |
| application_owner_credentials | token_sha256 | Unique credential digest |
| application_owner_contexts | application_id, id | Composite owner-context reference target |
| approval_requests | governance_decision_id | At most one request per governance decision |
| privilege_grants | privilege_request_id | At most one grant per privilege request |
| training_assignments | application_id, module_id | Assignment identity |
| training_completions | application_id, subject_id, module_id | Completion identity |

These are specific uniqueness constraints.

They do not imply that every possible duplicate business
operation is prevented by the database alone.

## 11. Explicit check constraints

The thirteen inspected explicit check constraints are:

| Table | Constraint | Responsibility |
|---|---|---|
| access_decisions | ck_access_proxy_denial_evidence | Applicable verified proxy denial evidence |
| application_owner_contexts | application_owner_contexts_payload_check | Context payload is a JSON object |
| application_owner_contexts | application_owner_contexts_payload_sha256_check | SHA-256 digest format |
| application_owner_credentials | application_owner_credentials_check | Expiration follows issuance |
| application_owner_credentials | application_owner_credentials_token_sha256_check | Credential digest format |
| applications | applications_discovery_feature_evidence_check | Optional feature evidence JSON object |
| applications | ck_applications_data_field_evidence_object | Optional field evidence JSON object |
| approval_requests | approval_requests_verified_reviewer_policy_check | Applicable verified reviewer policy values |
| discovery_observations | discovery_observations_payload_check | Observation payload JSON object |
| discovery_observations | discovery_observations_payload_sha256_check | Observation digest format |
| integration_transfer_events | ck_transfer_enforcement_receipt | Transfer receipt state consistency |
| integration_transfer_events | ck_transfer_enforcement_receipt_complete | Complete receipt-state predicate must be true |
| risk_assessments | risk_assessments_score_check | Score between 0 and 100 |

A digest-format check is not independent verification
of payload authenticity.

A permitted reviewer-policy string is not proof that
the reviewer actually held the corresponding authority.

Application-level validation and acceptance evidence
remain necessary.

The risk-score range check does not establish that the
underlying assessment inputs are accurate or complete.

## 12. Evidence lifecycle and invalidation

The inspected application trigger is:

trg_classification_source

It executes BEFORE UPDATE on applications.

Its purpose is to invalidate cached ML classification
evidence when applicable classification source information
changes.

Source changes and stale classification evidence must
remain distinguishable from a new successful inference.

The selected owner context, authoritative classification,
observed evidence and advisory classification have
different responsibilities.

The trigger is not a general-purpose event ledger,
workflow scheduler or automated ML retraining mechanism.

Other evidence invalidation, freshness and eligibility
requirements are enforced through the applicable
application and policy logic.

## 13. Delete behavior and historical evidence limitations

The inspected foreign keys use:

| Delete action | Count |
|---|---|
| CASCADE | 25 |
| SET NULL | 2 |
| NO ACTION | 2 |

CASCADE supports referential integrity and dependent-record
cleanup.

Deletion of a referenced record may remove dependent
historical evidence.

SET NULL permits applicable governance records to remain
after a referenced assessment is removed.

NO ACTION preserves the applicable referential constraints.

These behaviors do not establish immutable or tamper-evident
audit storage.

Application workload privileges may restrict deletion,
but privileged database or administrative access is a
separate trust boundary.

Production evidence retention, tamper resistance and
long-term regulatory archival guarantees are not
established by this schema.

## 14. Controlled-egress evidence persistence

The integration_transfer_events table stores applicable
destination and assessment metadata.

Raw transfer content is excluded from the retained
transfer audit record.

Evaluation-only records and execution receipts are
distinct evidence states.

Applicable enforcement outcomes include:

- blocked_before_send
- forwarded_upstream
- delivery_unconfirmed

The two explicit receipt consistency constraints restrict
the permitted combinations of decision, execution
outcome, enforcement timestamp and upstream status.

The complete receipt predicate addresses SQL NULL
semantics by requiring a true result.

A forwarded upstream status does not establish successful
remote business processing.

An unconfirmed delivery does not prove that data was
never received.

Execution and receipt persistence are not a distributed
atomic transaction.

## 15. Publication and access evidence

Access decision records retain scoped authorization
and publication-preflight evidence where applicable.

The proxy-denial evidence constraint restricts the
applicable verified denial record shape, including
HTTP status 403 and timestamp consistency.

A recorded policy denial and a verified proxy denial
are different evidence states.

Release binding, observation freshness, current review
authority and training readiness remain application-level
publication requirements.

The separate native Appsmith release guard is not
represented as an additional governance database table
or a deployed stock-runtime capability.

## 16. Database communication and trust boundaries

The four direct governance database clients are:

| Component | Database responsibility |
|---|---|
| CMP-05 Governance API A | Application state and governance evidence |
| CMP-11 Governance API B | Equivalent API processing |
| CMP-14 Enterprise Discovery | Enterprise discovery persistence |
| CMP-16 Governance Automation | Approval and privilege state |

Vault issues applicable dynamic PostgreSQL credentials
and performs database credential-management operations.

Ordinary workload SQL does not pass through Vault.

The Governance Portal does not connect directly
to PostgreSQL.

Continuous Appsmith Discovery is not a direct governance
database client.

These database paths correspond to REL-12, REL-13,
REL-14 and REL-36.

TB-04 covers applicable workload credential operations.

TB-05 covers the database authorization and evidence boundary.

The inspected local governance database connections use
sslmode=disable.

Production encrypted database transport, database HA
and complete disaster recovery remain outside the
established local MVP acceptance scope.

## 17. Database design justification

PostgreSQL supports the existing structured relationships,
transactions, JSONB evidence, constraints and indexed
application-oriented queries.

A single governance database provides consistent local
state for both Governance API replicas.

The design avoids introducing a separate data platform
for every logical domain.

The trade-offs include shared stateful-service dependency,
bounded retention guarantees and reliance on application
logic for semantic conditions not enforced by foreign keys.

The schema does not establish enterprise-scale throughput,
multi-host database availability or distributed consistency.

No database technology replacement or new infrastructure
is proposed by this architecture.

## 18. Source and evidence traceability

- ../database/init.sql
- ../database/migrations/
- ../governance-api/app/
- ../governance-automation/app/
- ../enterprise-discovery/app/
- ../vault/
- ../compliance/learning-objective-assurance-matrix.md
- architecture-reference-register.md
- system-architecture.md
- network-architecture.md
- data-flow-diagram.md

The effective schema evidence is taken from the previously
recorded Step 189I.4 catalog inspection.

The 28 SQL sources remain the implementation definition.

This document does not establish fresh runtime schema
acceptance after that inspection.

## 19. Remaining acceptance

- Final portfolio-level data-flow and ERD consistency verification.
- Detailed workflow and security-boundary reconciliation.
- Mermaid parsing and visual rendering.
- Full source-anchor verification.
- Cross-diagram consistency acceptance.
- Remaining audit and evidence-retention findings.

No database migration or runtime assurance finding is
closed by this architecture document.
