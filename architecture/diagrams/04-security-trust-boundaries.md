# LCNC Security Governance - Security Trust Boundaries

## 1. Purpose

This document reconciles the eleven shared trust boundaries
with the implemented local MVP.

Workflow architecture checkpoint:
194d504176b5d287af3bccd835ddf75fdd1584da

The identifiers are inherited from:

../architecture-reference-register.md

A trust boundary is a change in applicable authority,
control, ownership or trust assumptions.

It is not necessarily a separate Docker network.

A service may participate in multiple logical trust boundaries.

The views are selective security-sensitive interactions,
not complete packet-level network diagrams.

## 2. TB-V01 - Application, identity and data boundaries

```mermaid
flowchart LR

    DEV["Citizen developer"]
    OWNER["Application owner"]
    REVIEWER["Applicable reviewer"]
    CALLER["Scoped operation caller"]
    SOURCE["Normalized enterprise event source"]

    PROXY["CMP-13 Appsmith proxy"]
    APP["CMP-01 Appsmith"]
    PORTAL["CMP-07 Governance Portal"]
    ROUTE["CMP-12 API Caddy"]

    DISC["CMP-02 Discovery"]
    ENT["CMP-14 Enterprise Discovery"]
    API["CMP-05 / CMP-11 Governance API"]
    AUTO["CMP-16 Governance Automation"]

    ML["CMP-04 ML Analytics"]
    OPA["CMP-06 OPA"]
    VAULT["CMP-10 Vault"]
    DB[("CMP-03 PostgreSQL")]
    GW["CMP-17 Integration Gateway"]
    DLP["CMP-18 DLP Engine"]

    EXT["Approved external receiver"]

    DEV -->|"TB-01"| PROXY
    OWNER -->|"TB-01 / TB-08"| PORTAL
    CALLER -->|"TB-01"| ROUTE

    PROXY -->|"TB-02 conditional forwarding"| APP
    PROXY -->|"TB-02 preflight"| ROUTE
    APP -->|"TB-02 configured API requests"| ROUTE

    DISC -->|"TB-02 metadata collection"| APP
    DISC --> ROUTE

    PORTAL --> ROUTE
    PORTAL -->|"Executive summary"| AUTO
    ROUTE -->|"TB-03"| API

    SOURCE -->|"TB-06 source evidence"| ENT
    ENT -->|"TB-06 feature evidence"| ML
    ENT --> ROUTE
    API -->|"TB-06 advisory inference"| ML

    API -->|"TB-03 policy evaluation"| OPA

    REVIEWER -->|"TB-01 / TB-08"| AUTO
    API -->|"TB-08 routing and grants"| AUTO

    API -->|"TB-04"| VAULT
    AUTO -->|"TB-04"| VAULT
    DISC -->|"TB-04"| VAULT
    ENT -->|"TB-04"| VAULT

    API -->|"TB-05"| DB
    AUTO -->|"TB-05"| DB
    ENT -->|"TB-05"| DB
    VAULT -->|"TB-04 / TB-05"| DB

    API -->|"TB-07 transfer evaluation"| GW
    GW -->|"TB-07 inspection"| DLP
    API -->|"TB-07 controlled execution"| EXT
```

Arrow labels identify principal logical trust crossings.

Responses return through applicable caller paths.

Reviewer and owner entry paths do not imply a common
authentication mechanism or universal Portal UI coverage.

Detailed network memberships and actual host port bindings
remain defined by network-architecture.md.

## 3. TB-V02 - Supply-chain, host and isolated acceptance

```mermaid
flowchart TD

    SOURCE["Main governance repository"]
    NATIVE_SOURCE["Separate pinned Appsmith source repository"]
    CI["CAP-12 CI validation"]
    ARTIFACT["Candidate artifact and validation evidence"]
    OPERATOR["Explicit operator acceptance"]
    SONAR["CMP-20 Separate local analysis"]

    subgraph LOCAL["Operational local MVP"]
        HOST["macOS and Docker administrative boundary"]
        RUN["Operational Compose services"]
        COLLECT["CAP-09 Host status collector"]
        SNAP[("Read-only platform snapshot")]
        API["CMP-05 / CMP-11 Governance API"]
        OPA["CMP-06 OPA"]
        GW["CMP-17 Gateway"]
        PROM["CMP-08 Prometheus"]
        GRAF["CMP-19 Grafana"]
        VAULT["CMP-10 Vault"]
        MAINT["CAP-11 Credential maintenance"]
    end

    subgraph ISOLATED["Separate native acceptance environment"]
        PATCH["CAP-13 Patched Appsmith candidate"]
        FIXTURE["Applicable governance preflight evidence"]
        RESULT["Scoped native comparison and rollback evidence"]

        PATCH --> FIXTURE
        FIXTURE -->|"Approved digest or rejection"| PATCH
        PATCH --> RESULT
    end

    SOURCE -->|"TB-09"| CI
    CI --> ARTIFACT
    ARTIFACT -.->|"TB-09 evidence"| OPERATOR
    SONAR -.-> OPERATOR

    OPERATOR -.->|"TB-09 separate deployment action"| HOST
    HOST -->|"TB-10 administrative authority"| RUN

    COLLECT -->|"TB-10 inspect runtime"| RUN
    COLLECT --> SNAP
    API -->|"Read snapshot"| SNAP

    PROM --> API
    PROM --> OPA
    PROM --> GW
    PROM --> PROM
    GRAF --> PROM

    MAINT -->|"TB-04 / TB-10"| VAULT

    NATIVE_SOURCE -.->|"TB-11 separately pinned source"| PATCH
    RESULT -.->|"TB-11 acceptance evidence"| OPERATOR
```

The isolated native environment uses its own separately
controlled Appsmith source repository and pinned baseline.

Its acceptance evidence is distinct from the operational
governance repository and stock Appsmith image.

It does not imply that the main repository CI automatically
builds or deploys the patched Appsmith environment.

The accepted isolated native checkpoint is:

c43614b584bb708c0873110d6383c2df3ab2af56

That native implementation is not deployed in the stock
operational Appsmith image.

The host collector accesses Docker runtime state.

Governance API consumes the resulting snapshot and does
not require a directly mounted Docker socket for that function.

Prometheus collects operational metrics, not ML feature inputs.

## 4. Complete trust-boundary register

| Boundary | Protected assets | Implemented crossing controls | Residual trust or limitation |
|---|---|---|---|
| TB-01 | User requests, credentials and governance interfaces | Loopback exposure and applicable endpoint identity checks | Local callers are not universally authenticated |
| TB-02 | Appsmith configuration and publication requests | Restricted network, governed proxy and scoped preflight | Alternative operations and stock native commitment remain bounded |
| TB-03 | Governance backend processing | Stable routing, applicable API validation and mandatory policy calls | Shared network and incomplete universal service authentication |
| TB-04 | Workload credentials and verified identities | Scoped AppRoles, Vault policies, protected runtime files and identity lookup | Development Vault, local HTTP and remaining credential boundaries |
| TB-05 | Governance database and evidence | Dynamic DB identities, applicable grants, transactions and constraints | Shared database, unencrypted local transport and privileged modification |
| TB-06 | Source observations, features and ML results | Evidence validation, model provenance and advisory authority limits | Source truthfulness, feature completeness and model integrity |
| TB-07 | Sensitive transfer content and external destinations | Access policy, export JIT, DLP, Gateway verdict and scoped pinned execution | Other traffic paths, receipt limitations and incomplete universal mediation |
| TB-08 | Human review, privilege and owner evidence | Applicable reviewer authority, scoped owner identity and lifecycle checks | Business identity and enterprise separation-of-duty limitations |
| TB-09 | Source, dependencies, policies and images | Applicable automated validation and candidate-specific acceptance | Repository privilege, image provenance and patch backlog |
| TB-10 | Host, Docker runtime and operational state | Local administration, status collection and bounded monitoring | Privileged host trust, incomplete alerting and single-host dependency |
| TB-11 | Native release manifest and committed release | Separately validated native digest comparison and scoped rejection behavior | Not installed in the operational stock Appsmith environment |

## 5. Boundary interpretation

Network membership, identity verification, policy evaluation
and enforcement are separate security responsibilities.

A valid credential does not automatically authorize every
operation.

An allowed transfer evaluation does not establish that an
external request was executed.

A publication preflight permission does not establish
native release commitment.

An approval record does not independently establish
publication authorization.

A CI pass does not establish operational image deployment.

The threat model maps security scenarios to these boundaries.

See ../threat-model.md.

Final Mermaid rendering and cross-view verification remain pending.
