# Final MVP Architecture Assurance — Gap Register

- Recorded at: 2026-11-25T09:12:26.951213+00:00
- Assurance baseline: `c527834e3d2674443838f2539793cfd2435cb953`
- Branch: `audit/learning-objective-assurance`
- Workstream: Project-wide final architecture assurance
- Status: Inventory and gap identification complete; source reconciliation pending

## 1. Purpose and authority

Align the final architectural artifacts with the accepted
LCNC Security Governance MVP, source code, operational
deployment and learning-objective evidence.

Architecture documentation describes implementation.
It does not establish implementation merely by depicting it.

The existing architecture directory remains canonical.
Historical architecture and acceptance records are preserved.

The frozen historical MVP V5 baseline is not rewritten.

## 2. Examination artifact applicability

All six architecture categories are considered applicable
to the project.

| Category | Applicable | Existing coverage |
|---|---|---|
| System architecture | Yes | System, technical and executive views |
| Network architecture | Yes | Docker network architecture |
| Data flow diagrams | Yes | Existing Level 1 DFD |
| Process and workflow diagrams | Yes | Governance and decision flows |
| Security architecture | Yes | Security, trust boundaries and threat model |
| Cloud/hybrid/on-premises architecture | Yes | Existing proposed enterprise deployment view |

Applicability does not establish completeness.

The actual local deployment must be distinguished from
proposed enterprise cloud, hybrid and on-premises designs.

## 3. Existing artifact disposition

Paths are relative to the architecture directory.

| Artifact | Disposition |
|---|---|
| system-architecture.md | UPDATE |
| network-architecture.md | EXPAND |
| data-flow-diagram.md | EXPAND |
| governance-workflow.md | EXPAND |
| security-architecture.md | UPDATE |
| enterprise-deployment.md | EXPAND |
| threat-model.md | UPDATE |
| unified-security-governance-view-design.md | RECONCILE |
| diagrams/01-executive-architecture.md | UPDATE |
| diagrams/02-technical-components.md | UPDATE |
| diagrams/03-governance-decision-flow.md | UPDATE |
| diagrams/04-security-trust-boundaries.md | UPDATE |
| diagrams/05-live-demo-sequence.md | UPDATE DURING DEMO PREPARATION |
| diagrams/mvp-system-overview.svg | REGENERATE FROM VERIFIED ARCHITECTURE |

No existing artifact is scheduled for deletion.

## 4. Architecture gap register

These are documentation and assurance findings.
They are not automatically software defects.

Source and runtime reconciliation will establish whether
implementation remediation is necessary.

| ID | Finding | Priority | Status |
|---|---|---|---|
| AG-01 | Native Appsmith controlled publication not adequately represented | High | OPEN |
| AG-02 | Current release binding, evidence freshness and training approval conditions missing from decision views | High | OPEN |
| AG-03 | Historical demo sequence omits additional approval conditions | High | OPEN |
| AG-04 | DFD omits complete outbound execution path and external receiver | High | OPEN |
| AG-05 | Direct workload database connections inconsistently represented | High | OPEN |
| AG-06 | Network diagrams omit published endpoints and complete network memberships | High | OPEN |
| AG-07 | Authenticated training lifecycle and achievement conditions inadequately represented | High | OPEN |
| AG-08 | Monitoring relationships inconsistent across existing diagrams | Medium | OPEN |
| AG-09 | Older identity-assurance claims require reconciliation | High | OPEN |
| AG-10 | Threat model begins at Boundary 10; earlier boundary definitions require investigation | High | OPEN |
| AG-11 | Historical CR-001 planned-design status requires implementation reconciliation | Medium | OPEN |
| AG-12 | Enterprise deployment alternatives require explicit placement and scope distinctions | Medium | OPEN |
| AG-13 | Context and detailed security-sensitive DFD views missing from inventory | High | OPEN |
| AG-14 | Dedicated rendering and validation support not identified by inventory | Medium | OPEN |
| AG-15 | Overlapping diagrams contain inconsistent component relationships | High | OPEN |

## 5. Additional architectural views

These are views, not necessarily separate files.

| ID | View | Applicable learning objectives |
|---|---|---|
| DF-00 | Context-level DFD | LO1-LO6 |
| DF-02 | Discovery, anomaly detection and classification DFD | LO1, LO3 |
| DF-03 | Sensitive-data processing and controlled-egress DFD | LO2, LO4 |
| WF-02 | Native Appsmith controlled publication sequence | LO2 |
| WF-03 | Approval, escalation and reassessment lifecycle | LO3 |
| WF-04 | RBAC and JIT privilege lifecycle | LO4 |
| WF-05 | DevSecOps security pipeline | LO5 |
| WF-06 | Authenticated training and gamification lifecycle | LO6 |
| SE-02 | Identity, credentials and Vault trust relationships | LO4, LO5, LO6 |
| DA-01 | Actual Docker-based deployment architecture | LO1-LO6 |
| OP-01 | Observability, failure and recovery relationships | Supporting assurance |

Existing diagrams may satisfy these views after expansion.
Avoid unnecessary duplicated architectural sources.

## 6. Architecture status classification

- AS-IS: implemented and supported by evidence.
- PARTIAL: implemented within a documented coverage boundary.
- TO-BE: proposed enterprise design.
- HISTORICAL: retained prior design or demonstration record.
- UNVERIFIED: source or runtime correspondence still pending.

Proposed enterprise identity, high availability, disaster
recovery, SIEM and other production enhancements must not
be presented as deployed MVP features.

## 7. Required architectural distinctions

- AI evidence versus mandatory policy.
- Deterministic risk scoring versus ML inference.
- Governance decision versus actual publication.
- Training readiness versus final deployment approval.
- Vault credential issuance versus direct database access.
- DLP inspection versus authorization and outbound execution.
- Network membership versus application-level trust.
- API replica redundancy versus full-stack high availability.
- Persisted audit evidence versus immutable audit storage.
- Actual local deployment versus proposed enterprise deployment.
- Compose startup dependency versus verified service call.

## 8. Architecture acceptance criteria

Each canonical view must establish:

1. Applicable examination requirement and diagram purpose.
2. Implementation source commit and relevant source references.
3. Correct components, modules and external actors.
4. Correct direction and meaning of relationships.
5. Applicable data types, persistence and trust boundaries.
6. Mandatory enforcement and advisory decision boundaries.
7. Relevant failure behavior and residual limitations.
8. Correspondence with operational and acceptance evidence.
9. Editable diagram source.
10. Successful rendering and visual readability.
11. Consistent terminology across related diagrams.
12. Clear AS-IS, PARTIAL or TO-BE classification.

No gap may be marked closed solely because a diagram
has been drawn or a source file exists.

## 9. Observed deployment baseline

Step 188A reported:

- 20 configured Compose services.
- 20 healthy operational containers at inspection.
- Three Compose networks.
- appsmith_edge: one service membership.
- appsmith_restricted: four service memberships.
- default: 18 service memberships.
- Twelve published host ports bound to 127.0.0.1.
- Two Governance API replicas behind Caddy.

These observations describe an inspection checkpoint.
They are not a guarantee of continuous operational health.

Actual runtime network attachment, communication paths,
healthcheck inheritance and service exposure require
source and runtime reconciliation.

## 10. Workstream sequence

1. Architecture inventory.
2. Architecture gap register.
3. Architecture-to-source and runtime reconciliation.
4. Correct and create necessary architectural views.
5. Render and validate the architectural artifacts.
6. Map diagrams to examination requirements and evidence.
7. Conduct the wider learning-objective assurance audit.
8. Remediate genuine examination gaps where necessary.
9. Reconcile and freeze final architecture and evidence.
10. Review Git publication and release preparation.
11. Derive presentation and demonstration materials.
12. Prepare architectural defense and examination rehearsal.

## 11. Current decision

Architecture inventory and initial gap identification
are complete.

Architecture assurance is not yet complete.

All fifteen identified gaps remain open pending reconciliation.
No implementation deficiency has been declared solely from
the architectural documentation findings.

No application source, operational service, database or
existing architecture artifact is changed by this register.

## ARC-F21 remediation closure

- Status: CLOSED within the verified deployment scope.
- Finding: Appsmith Discovery runtime source mismatch.
- Resolution: Source-only image correction and controlled deployment.
- Acceptance: Two completed cycles, 18 stored observation markers,
  zero detected errors and 19 other containers preserved.
- Evidence: [ARC-F21 remediation acceptance](../compliance/evidence/ARC-F21-discovery-runtime-remediation.md).
- Remaining boundaries: Native Appsmith deployment scope,
  image provenance and portable deployment packaging.
- Existing AG-series architecture gaps remain unchanged.

## ARC-I31/I32 image reconciliation

- ARC-I31: MITIGATED within the combined local deployment configuration.
- ARC-I32: OPEN for PostgreSQL 18.4 to 18.6 upgrade acceptance.
- Six running dependency images pinned by repository digest.
- All 20 running containers preserved.
- Dependency upgrades remain OPEN for all six affected services.
- Step 193 must record compatibility, security, recovery and upgrade dispositions.
- ARC-I33 portable deployment packaging remains OPEN.
- ARC-I34 actual disaster recovery and restoration remain unverified.
- Evidence: [Image reconciliation acceptance](../compliance/evidence/ARC-I31-I32-image-reconciliation.md).
- Existing ARC-F21 closure and AG-series dispositions remain unchanged.

## ARC-I33 default deployment configuration reconciliation

- Default override: docker-compose.override.yml.
- Ten accepted operational image overrides consolidated.
- Explicit pull_policy never for the ten pinned services.
- Standard Compose configuration verified.
- All 20 local image references matched running images.
- All 20 running container identities preserved.
- Original rollout overrides and receipts retained.
- No images pulled, rebuilt or deployed.
- Six dependency upgrades remain outstanding.
- Portable image packaging remains outstanding.
- Explicit Compose file selections require reconciliation.
- Existing ARC-F21 and ARC-I31/I32 dispositions preserved.

## Step 191H - Architecture gap dispositions

Reviewed checkpoint: `5b0dd9d8c15a7454467183e0a6f786a27f5c5b83`.

The original OPEN rows preserve the historical inventory.
The following table records their subsequent dispositions.

ADDRESSED refers to the architecture documentation gap,
not closure of an underlying implementation defect.

| Gap | Disposition | Evidence basis | Result |
|---|---|---|---|
| AG-01 | ADDRESSED | 190E, 190L, 191G | Scoped publication preflight and separate native release acceptance are represented. |
| AG-02 | ADDRESSED | 190E, 190I, 190L | Freshness, release binding, policy and required training conditions are documented. |
| AG-03 | ADDRESSED | 190L.3 | Demonstration sequence includes approval conditions and separate acceptance fixtures. |
| AG-04 | ADDRESSED | 191C.5, 191E.4 | Controlled execution, destination validation, external receiver and receipt boundaries are represented. |
| AG-05 | ADDRESSED | 191D.2, 191E.1, 191E.2 | Four direct database clients and separate Vault credential-management responsibilities are documented. |
| AG-06 | ADDRESSED | 191E.1 | Twenty services, three networks, twenty-three memberships and twelve host bindings reconciled. |
| AG-07 | ADDRESSED | 190I, 191F.2, 191G.2 | Authenticated completion, assignments, scores, achievements and approval readiness are represented. |
| AG-08 | ADDRESSED | 190J, 191C.3, 191D.2 | Metrics, status collection and functional probes have distinct documented responsibilities. |
| AG-09 | ADDRESSED | 190G, 191F.2 | Workload identity, owner credentials, reviewer authority and JIT limitations are distinguished. |
| AG-10 | ADDRESSED | 190F, 191F.1 | Current STRIDE model contains eleven defined trust boundaries and thirty mapped threats. |
| AG-11 | ADDRESSED | 190L.3, 191G.2 | Implemented unified capabilities are distinguished from historical CR-001 planned functionality. |
| AG-12 | ADDRESSED | 190K.3, 191E.1 | Actual local deployment is separated from proposed cloud, on-premises and hybrid alternatives. |
| AG-13 | ADDRESSED | 191E.3, 191E.4 | Five DFDs cover context, discovery, governance, controlled egress and enablement. |
| AG-14 | ADDRESSED | 191B, 191C | Isolated Mermaid rendering tooling established; 64 Mermaid sources rendered and reviewed. |
| AG-15 | FINAL REVIEW PENDING | 191D, 191E, 191F; final AC-01 review pending | All 43 registered relationships mapped. Final cross-view semantic consistency remains subject to architecture acceptance. |

Fourteen historical architecture gaps are addressed.
AG-15 retains final cross-view acceptance under AC-01.

### Outstanding implementation assurance

- LO1 guarded creation and discovery reconciliation
- LO2 scoped versus wider publication acceptance
- TM-20 current-owner training readiness
- TM-21 controlled-egress receipt integrity
- TM-23 ownership-change timing
- TM-30 privilege concurrency and separation of duties
- Training and approval lifecycle evidence
- Worker failure visibility and operational recovery
- Grafana monitoring coverage and workflow timing
- Dependency integrity and current vulnerability assessment
- Outstanding image upgrades and portable image provenance
- Isolated backup restoration and scoped failover

Existing detailed remediation registers remain authoritative.
This list does not replace or reduce their requirements.

Steps 192 and 193 must assess and remediate applicable
mandatory MVP defects before Step 194.

No implementation defect is closed by this disposition.

## Step 191I-J - Architecture acceptance

Reviewed checkpoint: `98ffcddb40ec6dc9734f2edac627626caf0151a1`.

Architecture portfolio accepted within the documented MVP scope.

AG-15 is addressed at the architecture documentation level.
Detailed views remain authoritative for specific relationships.

| Criterion | Accepted architecture evidence |
|---|---|
| AC-01 | Cross-view relationships reconciled; detailed views explain overview abstractions. |
| AC-02 | Logical responsibilities and physical deployment distinguished. |
| AC-03 | Component responsibilities and design choices documented. |
| AC-04 | Five DFDs and database evidence relationships reconciled. |
| AC-05 | Eleven trust boundaries and thirty STRIDE threats documented. |
| AC-06 | Service, database, credential and operational dependencies documented. |
| AC-07 | Applicable interfaces, routing, protocols and network bindings documented. |
| AC-08 | Evaluation, authorization and execution distinguished. |
| AC-09 | Operation-specific failure behavior and residual concerns documented. |
| AC-10 | Advisory ML separated from deterministic policy and enforcement. |
| AC-11 | Implementation and historical acceptance evidence mapped. |
| AC-12 | Actual, scoped, isolated and proposed capabilities distinguished. |
| AC-13 | All eighteen examination requirements mapped. |
| AC-14 | Rendered technical portfolio reviewed; larger diagrams require zoom. |
| AC-15 | Editable Mermaid sources and standalone SVG retained. |
| AC-16 | Design trade-offs and deployment alternatives documented. |

All fifteen historical architecture documentation gaps are addressed.
All sixteen architecture criteria are accepted within documented scope.

The portfolio contains 64 editable Mermaid diagrams and one standalone SVG.
Large technical views remain zoomable reference material.

Historical source hashes and acceptance records retain their original
checkpoint provenance.

Previously accepted LO work remains preserved.
Outstanding implementation findings remain open.

Step 192 is one comprehensive integrated project audit.
Reopen previously accepted requirements only for genuine regressions,
contradictions or newly identified implementation defects.

No implementation defect is closed by architecture acceptance.
Final MVP freeze remains conditional on mandatory functional acceptance.
