# Technical Component Architecture

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Master logical architecture checkpoint:
d3e611fa2d3e2466d5275bee6fb78813bba96e0b

This view derives from the seven-layer reference architecture.

Component IDs match architecture-reference-register.md.

Three complementary technical diagrams cover all 20 deployed
services without forcing every operation into one pipeline.

Solid arrows indicate inspected call or data relationships.
Dashed arrows identify explicitly qualified configuration,
conceptual responsibilities or supporting evidence relationships.

Group boundaries represent technical responsibility rather
than physical Docker network membership.

## 1. Application and governance service interactions

```mermaid
flowchart LR

    USER["Citizen Developer Browser"]
    STAKE["Governance Stakeholders"]
    FEED["Normalized Enterprise Discovery Events"]

    subgraph INTERFACE["Application Platform and Interfaces"]
        C01["CMP-01 Appsmith Stock Runtime"]
        C13["CMP-13 Appsmith Caddy Proxy"]
        C07["CMP-07 Governance Portal"]
    end

    subgraph DISCOVERY["Discovery Services"]
        C02["CMP-02 Continuous Discovery"]
        C14["CMP-14 Enterprise Discovery"]
    end

    subgraph CORE["Governance API Boundary"]
        C12["CMP-12 Caddy API Endpoint"]

        subgraph REPLICAS["API Application Replicas"]
            C05["CMP-05 API A"]
            C11["CMP-11 API B"]
        end
    end

    subgraph DECISIONS["Analysis and Governance"]
        C04["CMP-04 ML Analytics"]
        C15["CMP-15 Risk Engine"]
        C09["CMP-09 Security Scanner"]
        C06["CMP-06 OPA"]
        C16["CMP-16 Governance Automation"]
    end

    subgraph TRANSFER["Transfer Protection"]
        C17["CMP-17 Integration Gateway"]
        C18["CMP-18 DLP Engine"]
    end

    PRE["CAP-03 API Publication Preflight"]
    EGRESS["CAP-04 API Controlled Egress"]
    EXTERNAL["Approved External Receiver"]

    USER --> C13
    C13 -->|"Permitted requests"| C01
    C13 -->|"Applicable publication preflight"| C12

    STAKE --> C07
    C07 -->|"Ordinary API requests"| C12
    C07 -->|"Executive summary"| C16

    C12 --> C05
    C12 --> C11

    C01 -.->|"Configured REST actions"| C12

    C02 -->|"Metadata collection"| C01
    C02 -->|"Evidence and reassessment triggers"| C12

    FEED --> C14
    C14 -->|"Anomaly inference"| C04
    C14 -->|"Assessed-event handoff"| C12

    REPLICAS -->|"Anomaly and classification inputs"| C04
    REPLICAS -->|"Application risk facts"| C15
    REPLICAS -->|"Security scan inputs"| C09
    REPLICAS -->|"Policy inputs"| C06
    REPLICAS -->|"Approval routing and privilege checks"| C16

    REPLICAS -->|"Transfer evaluation"| C17
    C17 -->|"Content inspection"| C18

    REPLICAS --- PRE
    REPLICAS --- EGRESS

    EGRESS -->|"Authorized scoped HTTPS execution"| EXTERNAL

    classDef ai fill:#ede9fe,stroke:#7c3aed,color:#3b0764
    classDef governance fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef automation fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef interface fill:#e0f2fe,stroke:#0369a1,color:#0c4a6e

    class C04 ai
    class C15,C06 governance
    class C05,C11,C09,C16,C17,C18,PRE,EGRESS automation
    class C01,C13,C07,C02,C14,C12 interface
```

An arrow from the API replica group applies to either replica.
It does not represent an additional service.

Assessment results return to their originating callers.

Publication preflight and controlled egress are API-owned
capabilities, not independent containers.

The configured Appsmith REST action path is distinguished
from universally demonstrated runtime integration.

The historical direct Appsmith-to-Automation GetApprovals
path is intentionally not drawn as a working connection.

The external receiver is outside the MVP deployment boundary.

## 2. Direct database and credential dependencies

```mermaid
flowchart LR

    C05["CMP-05 Governance API A"]
    C11["CMP-11 Governance API B"]
    C14["CMP-14 Enterprise Discovery"]
    C16["CMP-16 Governance Automation"]
    C02["CMP-02 Continuous Discovery"]

    C10["CMP-10 Vault"]
    C03[("CMP-03 PostgreSQL")]
    MAINT["CAP-11 Host Credential Maintenance"]

    C05 -->|"Direct SQL"| C03
    C11 -->|"Direct SQL"| C03
    C14 -->|"Direct SQL"| C03
    C16 -->|"Direct SQL"| C03

    C05 -->|"AppRole / DB credentials / identity lookup"| C10
    C11 -->|"AppRole / DB credentials / identity lookup"| C10
    C14 -->|"AppRole / DB credentials"| C10
    C16 -->|"AppRole / DB credentials / reviewer lookup"| C10

    C02 -->|"AppRole and Appsmith KV credential"| C10

    C10 -->|"Database credential management"| C03
    MAINT -->|"Credential lifecycle maintenance"| C10

    classDef data fill:#cffafe,stroke:#0e7490,color:#164e63
    classDef infra fill:#f1f5f9,stroke:#64748b,color:#334155

    class C03 data
    class C10,MAINT infra
```

Vault manages credentials rather than forwarding application SQL.

The four workloads use their applicable dynamic database
credentials for direct database connections.

The diagram does not imply that every user request performs
a new Vault login or credential issuance.

Discovery is not a direct governance database client.

## 3. Monitoring and software assurance

```mermaid
flowchart LR

    subgraph MONITORING["Operational Monitoring"]
        C08["CMP-08 Prometheus"]
        C19["CMP-19 Grafana"]
        STATUS["CAP-09 Host Status Collector"]
        SNAP["Read-only Platform Snapshot"]
        DOCKER["Docker Runtime"]
    end

    C05["CMP-05 API A"]
    C11["CMP-11 API B"]
    C06["CMP-06 OPA"]
    C17["CMP-17 Integration Gateway"]
    C07["CMP-07 Governance Portal"]
    C12["CMP-12 Caddy API Endpoint"]

    C19 -->|"Metrics queries"| C08
    C08 -->|"Metrics scrape"| C05
    C08 -->|"Metrics scrape"| C11
    C08 -->|"Metrics scrape"| C06
    C08 -->|"Metrics scrape"| C17
    C08 -->|"Self metrics"| C08

    STATUS -->|"Inspect container state"| DOCKER
    STATUS -->|"Write snapshot"| SNAP

    C05 -->|"Read snapshot"| SNAP
    C11 -->|"Read snapshot"| SNAP

    FUNC["CAP-10 API Functional Probes"]
    C05 --- FUNC
    C11 --- FUNC

    C07 -->|"Status API requests"| C12
    C12 -->|"Route requests"| C05
    C12 -->|"Route requests"| C11

    FUNC -->|"Inventory probe"| C05
    FUNC -->|"Inventory probe"| C11
    FUNC -->|"Inventory probe"| C12
    FUNC -->|"Inventory probe"| C07
    FUNC -->|"Functional policy probe"| C06

    subgraph ASSURANCE["Software Assurance"]
        REPO["Git Repository"]
        CI["CAP-12 GitHub Actions Validation"]
        C20["CMP-20 SonarQube"]
        EVID["Validation and Acceptance Evidence"]
        OPERATOR["Platform Operator"]

        REPO -->|"Workflow triggers"| CI
        CI -->|"Validation results"| EVID
        C20 -.->|"Scoped analysis evidence"| EVID
        EVID -->|"Review"| OPERATOR
    end

    OPERATOR -.->|"Explicit operational acceptance"| DOCKER

    classDef obs fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    classDef support fill:#f1f5f9,stroke:#64748b,color:#334155

    class C08,C19,STATUS,FUNC obs
    class SNAP,DOCKER,REPO,CI,C20,EVID,OPERATOR support
```

Prometheus has five inspected scrape targets.

The two API replicas are scraped directly.

No Prometheus-to-ML inference connection exists.

Portal status requests use the stable Caddy API endpoint.

Functional status evaluation is an embedded API capability.
Either API replica can execute the configured probes.

The inventory probes validate responses from the two API
replicas, stable API endpoint and Governance Portal.

The separate OPA functional probe evaluates bounded policy
scenarios rather than relying solely on container health.

These functional probes are distinct from Prometheus
metrics scraping and do not establish comprehensive
functional coverage of all deployed services.

SonarQube is deployed analysis tooling.
A mandatory current CI Quality Gate is not asserted.

The operator acceptance relationship does not imply that
every CI result is automatically deployed to Docker.

## 4. Separately validated native publication capability

CAP-13 is the isolated native Appsmith release-digest guard.

It is not a component of the operational stock Appsmith image.

Its accepted publication and rollback scope remains documented
in the separate acceptance-boundary view in
01-executive-architecture.md.

## 5. Scope and further architectural views

This technical view is not the physical network diagram.

The next architectural views will establish:

- Exact network connectivity and port bindings.
- Data-flow contracts and database relationships.
- Governance, publication and transfer workflows.
- Trust boundaries and authorization controls.
- DevSecOps, identity and credential lifecycles.
- Operational failure and recovery behavior.

The existing seven-layer master architecture remains unchanged.

Rendering and cross-diagram consistency acceptance remain pending.
