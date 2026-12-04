# LCNC Security Governance - Deployment Architecture

## 1. Purpose, provenance and deployment status

This document reconciles the actual local deployment with
proposed cloud, on-premises and hybrid enterprise alternatives.

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Architecture checkpoint:
bfee5e56e338881c1a75e728f940a6af4c639e6f

Previous deployment document SHA-256:
553ce1197a655fa38802731e6276c640f1c6c0f353e623c270ee63e2b2402868

The earlier enterprise deployment document remains available
in Git history.

STRIDE is the sole threat-modelling framework.

ADR-12 retains the local deployment as AS-IS.

ADR-13 identifies enterprise deployment alternatives as TO-BE.

ADR-14 prevents unnecessary expansion of the scoped MVP.

The seven-layer logical architecture remains unchanged.

No Kubernetes cluster, enterprise cloud environment,
enterprise on-premises cluster or hybrid infrastructure
is established by this document.

| View | Classification |
|---|---|
| DA-01 | AS-IS local deployment |
| DA-02 | AS-IS configuration and state dependencies |
| DA-03 | Historical deployment evidence and proposed operational procedure |
| DA-04 | TO-BE cloud deployment |
| DA-05 | TO-BE on-premises deployment |
| DA-06 | TO-BE hybrid deployment |

## 2. DA-01 - Actual Docker Compose deployment

```mermaid
flowchart TD

    USERS["Local users and authorized operator"]

    subgraph HOST["AS-IS Single macOS host"]

        BIND["12 loopback TCP bindings"]
        COLLECT["CAP-09 Host collector"]
        MAINT["CAP-11 Credential maintenance"]

        subgraph DOCKER["Docker execution environment"]

            EDGE["appsmith_edge non-internal"]
            RESTRICTED["appsmith_restricted internal"]
            DEFAULT["default non-internal"]

            E["CMP-13 Appsmith Caddy proxy"]
            APP["CMP-01 Appsmith"]
            DISC["CMP-02 Discovery"]
            ROUTE["CMP-12 Governance API Caddy"]

            subgraph BACKEND["16 default-only services"]
                A["CMP-05 API A"]
                B["CMP-11 API B"]
                ED["CMP-14 Enterprise Discovery"]
                ML["CMP-04 ML Analytics"]
                SCAN["CMP-09 Security Scanner"]
                RISK["CMP-15 Risk Engine"]
                OPA["CMP-06 OPA"]
                AUTO["CMP-16 Governance Automation"]
                GW["CMP-17 Integration Gateway"]
                DLP["CMP-18 DLP Engine"]
                DB[("CMP-03 PostgreSQL")]
                VAULT["CMP-10 Vault"]
                PORTAL["CMP-07 Governance Portal"]
                PROM["CMP-08 Prometheus"]
                GRAF["CMP-19 Grafana"]
                SONAR["CMP-20 SonarQube"]
            end

            EDGE --- E

            RESTRICTED --- E
            RESTRICTED --- APP
            RESTRICTED --- DISC
            RESTRICTED --- ROUTE

            DEFAULT --- DISC
            DEFAULT --- ROUTE
            DEFAULT --- BACKEND

        end

        SNAP[("Platform status snapshot")]

    end

    EXTERNAL["Approved external HTTPS receiver"]

    USERS --> BIND

    BIND -->|"8080"| E
    BIND -->|"8000"| ROUTE
    BIND -->|"3000"| PORTAL
    BIND -->|"3001"| GRAF

    E -->|"Applicable permitted requests"| APP
    E -->|"Mandatory publication preflight"| ROUTE

    DISC -->|"Metadata request"| APP
    DISC -->|"Governance evidence"| ROUTE

    PORTAL --> ROUTE
    PORTAL -->|"Executive summary"| AUTO

    ROUTE -->|"Eligible backend"| A
    ROUTE -->|"Eligible backend"| B

    A --> DB
    B --> DB
    AUTO --> DB
    ED --> DB

    A -->|"CAP-04 Authorized scoped send"| EXTERNAL
    B -->|"CAP-04 Authorized scoped send"| EXTERNAL

    COLLECT -.->|"Inspect runtime"| DOCKER
    COLLECT --> SNAP

    A -->|"Read snapshot"| SNAP
    B -->|"Read snapshot"| SNAP

    MAINT --> VAULT
```

The physical network details remain authoritative in
network-architecture.md.

The diagram distinguishes deployment groupings,
undirected network membership and selected directed
application communication paths.

Undirected edges identify network membership.

Directed edges identify selected request, execution
or management relationships.

The three dual-homed services retain one component
identity each.

The grouped default-only services are each attached
to the default network.

The local host collector operates outside the
application containers.

The snapshot is a filesystem exchange rather than
a network service or API-owned Docker socket.

The proxy belongs to edge and restricted networks.

Discovery and API Caddy belong to restricted and default.

A grouped service membership is not a packet-forwarding
or universal authorization relationship.

The omitted request relationships and eight other
administrative or service bindings are retained in
the detailed network architecture.

The diagram is deliberately selective for readability.

The complete twelve-binding inventory and all
service relationships remain authoritative in
network-architecture.md and the shared register.

No additional network route is implied by a
grouped deployment boundary.

### Accepted service and network inventory

| Component | Service | Internal port | Edge | Restricted | Default |
|---|---|---|---|---|---|
| CMP-01 | appsmith | 80 | - | Yes | - |
| CMP-02 | discovery | Worker | - | Yes | Yes |
| CMP-03 | postgres | 5432 | - | - | Yes |
| CMP-04 | ml-analytics | 8002 | - | - | Yes |
| CMP-05 | governance-api-a | 8000 | - | - | Yes |
| CMP-06 | opa | 8181 | - | - | Yes |
| CMP-07 | governance-portal | 8080 | - | - | Yes |
| CMP-08 | prometheus | 9090 | - | - | Yes |
| CMP-09 | security-scanner | 8003 | - | - | Yes |
| CMP-10 | vault | 8200 | - | - | Yes |
| CMP-11 | governance-api-b | 8000 | - | - | Yes |
| CMP-12 | governance-api | 8000 | - | Yes | Yes |
| CMP-13 | appsmith-proxy | 80 | Yes | Yes | - |
| CMP-14 | enterprise-discovery | 8006 | - | - | Yes |
| CMP-15 | risk-engine | 8001 | - | - | Yes |
| CMP-16 | governance-automation | 8007 | - | - | Yes |
| CMP-17 | integration-gateway | 8005 | - | - | Yes |
| CMP-18 | dlp-engine | 8004 | - | - | Yes |
| CMP-19 | grafana | 3000 | - | - | Yes |
| CMP-20 | sonarqube | 9000 | - | - | Yes |

This table is extracted from the previously reconciled
network architecture, not a new live Docker inspection.

There are twenty services and twenty-three memberships.

There are three dual-homed services.

Only appsmith_restricted is configured as internal.

Twelve services have loopback host-port bindings.

Eight services have no published host port.

The single host and shared backend remain failure domains.

### Publication and egress boundary

The Appsmith Caddy proxy invokes the applicable
publication preflight before forwarding governed publish
requests to the stock Appsmith instance.

The request-to-Appsmith arrow is not an unconditional
publication authorization path.

Applicable denied or unsuccessful preflight responses
prevent the governed publish request from being forwarded.

Ordinary permitted proxy requests and mandatory
publication preflight are distinct request paths.

WF-02 retains the detailed publication decision contract.

A preflight allowance is conditional permission and
does not prove that Appsmith committed a release.

CAP-13 refers to the separately accepted native
Appsmith release-guard implementation.

The isolated native implementation is not represented
as installed in stock operational Appsmith.

CAP-04 controlled outbound execution belongs to
Governance API after applicable authorization,
policy, Gateway evaluation and DLP requirements.

The Integration Gateway does not itself transmit the
protected payload to the external receiver.

## 3. DA-02 - Runtime configuration, storage and credentials

```mermaid
flowchart TD

    REPO["Tracked source and deployment definitions"]

    BASE["Base docker-compose.yml"]
    OVERRIDE["Accepted local image override"]
    CONFIG["Effective Compose deployment configuration"]

    INPUT["Protected local runtime configuration"]
    ROLE["Applicable AppRole identifiers"]
    FILES["Protected SecretID files"]

    IMAGES["Locally selected container images"]
    RUNTIME["Operational service instances"]

    VAULT["CMP-10 Development Vault"]
    DB[("CMP-03 Governance PostgreSQL")]
    APPSTATE[("Appsmith internal persistence")]
    VOLUMES[("Declared Docker named volumes")]
    OBS[("Applicable monitoring and analysis state")]

    POLICY["Read-only policy and configuration inputs"]
    SNAP[("Host-generated platform-status snapshot")]

    REPO --> BASE
    REPO --> OVERRIDE
    BASE --> CONFIG
    OVERRIDE --> CONFIG

    INPUT --> CONFIG
    CONFIG --> RUNTIME
    IMAGES --> RUNTIME

    ROLE -->|"Applicable workloads"| RUNTIME
    FILES -->|"Applicable scoped secret mounts"| RUNTIME

    RUNTIME -->|"Applicable credential requests"| VAULT
    VAULT -->|"Database credential management"| DB
    VAULT -->|"Applicable scoped credentials"| RUNTIME

    RUNTIME -->|"Applicable governance state operations"| DB

    VOLUMES --- DB
    VOLUMES --- APPSTATE
    VOLUMES --- OBS

    POLICY -->|"Applicable service mounts"| RUNTIME
    SNAP -->|"Read-only API consumption"| RUNTIME

```

This is a logical configuration and persistence view.

It does not imply that every service consumes every
configuration, secret or persistence resource.

The actual workload-specific credential contracts
remain authoritative in identity-access-architecture.md.

### Deployment configuration

The base Compose definition provides the operational
service and network configuration.

The accepted docker-compose.override.yml reconciles
applicable local image references.

The override is not a complete independent deployment.

compose.lo1-test.yml belongs to a separate scoped
test environment.

tests/Dockerfile.lo1 is not an additional operational
service build context.

### Explicit local image overrides

The following service identities are extracted directly
from the accepted override source:

- `appsmith`
- `discovery`
- `governance-api-a`
- `governance-api-b`
- `governance-portal`
- `grafana`
- `opa`
- `postgres`
- `prometheus`
- `sonarqube`

Ten services have explicit image entries in this override.

This does not establish that every operational image is
immutable, signed or independently reproducible.

A Compose-generated local image name is not an
independent source-to-image attestation.

The accepted local override must be interpreted
together with the corresponding local runtime
image inventory.

An image tag is not equivalent to a verified
registry digest or signed provenance statement.

A local image ID is not automatically a portable
registry manifest digest.

The base and override selection, local image
availability and applicable build or pull behavior
must be reconciled before a fresh deployment.

Fresh-clone reproducibility remains unverified.

ARC-I31 records the accepted scoped local reconciliation.

ARC-I32 retains the portable provenance and image
maintenance assurance requirements.

### Named storage declarations

The following names are extracted from the top-level
volumes section of the committed base Compose definition:

- `sonarqube_data`
- `sonarqube_logs`
- `sonarqube_extensions`
- `postgres_data`
- `appsmith_data`
- `prometheus_data`
- `grafana_data`

This is an inventory of declared names.

The intended logical state-domain mapping is:

| Named volume | Intended state domain |
|---|---|
| postgres_data | Governance PostgreSQL |
| appsmith_data | Appsmith internal persistence |
| prometheus_data | Prometheus time-series state |
| grafana_data | Grafana application state |
| sonarqube_data | SonarQube analysis state |
| sonarqube_logs | SonarQube logs |
| sonarqube_extensions | SonarQube extensions |

This mapping describes the applicable storage
responsibilities.

It does not independently verify effective runtime
mount attachments, storage contents or recoverability.

Exact effective mount configuration and storage
provenance remain subject to final source and
deployment consistency verification.

Governance PostgreSQL and Appsmith internal persistence
are separate state domains.

Monitoring and static analysis also have applicable
state and configuration dependencies.

The governance database backup does not automatically
include these other persistence domains.

### Runtime configuration and secret handling

Protected runtime inputs must not be committed to Git.

The applicable workload credential files remain scoped
to their respective AppRoles.

The RoleID and SecretID delivery mechanisms must
remain distinct.

The applicable RoleID is supplied through workload
configuration.

The corresponding SecretID is supplied through the
protected read-only credential file contract.

The four AppRole identities serve five workload
instances because the two API replicas share the
applicable Governance API AppRole.

The credential delivery contract is not a universal
secret mount shared by all twenty services.

Dynamic governance database credentials and the
Appsmith integration credential remain different
credential responsibilities.

The two Governance API replicas share their applicable
AppRole configuration but maintain process-local
credential and connection state.

The four direct governance database client instances
are API A, API B, Enterprise Discovery and Automation.

Appsmith Discovery retrieves its scoped integration
credential through Vault rather than acquiring a
governance database credential.

The local Vault deployment is a development deployment.

Production Vault persistence, high availability and
recovery are not established.

Internal HTTP and the current database transport
configuration do not establish universal TLS or mTLS.

The local operator and Docker administration boundary
remain trusted.

## 4. DA-03 - Controlled deployment, upgrades and rollback

```mermaid
flowchart TD

    CHANGE["Applicable source, configuration or image change"]
    VALIDATE["Candidate validation and security assessment"]
    VALID{"Applicable mandatory checks passed?"}
    REMEDIATE["Investigate and correct candidate"]

    AUTH{"Operational change explicitly authorized?"}
    HOLD["Retain candidate without deployment"]

    INVENTORY["Record current image, configuration and state"]
    PRESERVE["Preserve applicable backup and rollback artifacts"]
    READY{"Recovery prerequisites satisfied?"}

    DEPLOY["Apply narrow authorized deployment"]
    DEPLOYOK{"Deployment execution successful?"}
    VERIFY["Verify image identity, health and applicable functions"]
    SECURITY["Verify security gates and persisted evidence"]

    ACCEPT{"Mandatory operational acceptance passed?"}
    SUCCESS["Retain scoped successful acceptance"]
    FAILURE["Retain unsuccessful deployment evidence"]

    REVIEW["Assess recovery and rollback options"]
    RBAUTH{"Rollback or recovery authorized and safe?"}
    STOP["Preserve state and escalate for investigation"]

    ROLLBACK["Execute applicable controlled recovery"]
    RECHECK{"Recovery verification successful?"}
    RECOVERED["Prior capability recovered"]

    CHANGE --> VALIDATE --> VALID

    VALID -->|"No"| REMEDIATE
    REMEDIATE -.-> CHANGE
    VALID -->|"Yes"| AUTH

    AUTH -->|"No"| HOLD
    AUTH -->|"Yes"| INVENTORY --> PRESERVE --> READY

    READY -->|"No"| HOLD
    READY -->|"Yes"| DEPLOY --> DEPLOYOK

    DEPLOYOK -->|"No"| FAILURE
    DEPLOYOK -->|"Yes"| VERIFY --> SECURITY --> ACCEPT

    ACCEPT -->|"Yes"| SUCCESS
    ACCEPT -->|"No"| FAILURE --> REVIEW --> RBAUTH

    RBAUTH -->|"No"| STOP
    RBAUTH -->|"Yes"| ROLLBACK --> RECHECK

    RECHECK -->|"No"| STOP
    RECHECK -->|"Yes"| RECOVERED

    RECOVERED -.->|"Failed candidate still requires correction"| REMEDIATE

```

This is a proposed controlled operational change
procedure informed by historical rollout evidence.

It is not an implemented universal automated
deployment or rollback controller.

CAP-12 validates applicable source and candidate images.

Successful CI does not automatically deploy the
operational Compose environment.

The Objective 15 isolated scanner workflow remains
distinct from a local operational rollout.

### Historical deployment evidence

The accepted LO6 operational rollout updated
Governance API A/B and Governance Portal.

The retained evidence identifies the applicable
implementation, image state, rollout and rollback
artifacts.

The recorded operational acceptance contains
eighty checks for that scoped rollout.

The PostgreSQL backup associated with the rollout
was previously inspected.

Restoration is still unverified.

The discovery runtime remediation under ARC-F21
is separate from the LO6 rollout.

The scoped image-reference reconciliation under
ARC-I31 is separate from a new vulnerability scan.

### Safe deployment interpretation

Starting an existing container is different from
creating or recreating a container.

A general Compose startup can have additional
build, pull or recreation effects.

An existing-container restart does not automatically
install a corrected source tree or configuration.

A new image reference does not automatically establish
that a security vulnerability has been corrected.

The operator must establish the intended candidate
image identity, configuration and state transition.

Database migrations require their own compatibility,
integrity and recovery assessment.

Application rollback does not necessarily reverse
a database migration.

The current implementation does not establish
universal transactional deployment rollback.

An unsuccessful deployment may leave partially
changed containers, configuration or database state.

The operator must inspect the resulting state
before choosing the recovery operation.

Successful rollback to a prior accepted capability
does not establish acceptance of the failed candidate.

The candidate must be corrected and separately
validated before another authorized deployment.

Recovery and candidate acceptance are separate
evidence outcomes.

An applicable isolated backup restoration must
establish the required recoverability before
a state-changing operation relies on it.

### Outstanding image maintenance

| Component | Historical version | Historical upgrade candidate |
|---|---|---|
| CMP-01 Appsmith | 2.2 | 2.4 |
| CMP-19 Grafana | 13.1.3 | 13.3.0 |
| CMP-06 OPA | 1.19.0 | 1.21.4 |
| CMP-03 PostgreSQL | 18.4 | 18.6 |
| CMP-08 Prometheus | 3.13.2 | 3.15.1 |
| CMP-20 SonarQube | 26.7 | 26.9 |

These are historical candidates rather than freshly
verified latest releases.

Each proposed change requires applicable vulnerability,
compatibility, provenance and regression assessment.

## 5. DA-04 - Proposed enterprise cloud deployment

```mermaid
flowchart TD

    USER["Enterprise users"]
    IDP["Proposed enterprise identity and MFA"]
    EDGE["Proposed authenticated HTTPS ingress and WAF"]

    subgraph CLOUD["TO-BE Cloud private network"]

        subgraph APPZONE["Restricted application workload zone"]
            PROXY["CMP-13 Governed application proxy"]
            KIND{"Applicable governed publication request?"}
            GATE{"Valid applicable preflight permission?"}
            DENY["Reject or retain unavailable result"]
            APP["CMP-01 Appsmith workloads"]
            DISC["CMP-02 Appsmith Discovery"]
        end

        subgraph GOVZONE["Private governance workload zone"]
            PORTAL["CMP-07 Governance Portal"]
            ROUTE["CMP-12 Service routing"]
            API["CMP-05 and CMP-11 API workloads"]
            ED["CMP-14 Enterprise Discovery"]
            ML["CMP-04 ML Analytics"]
            SCAN["CMP-09 Security Scanner"]
            RISK["CMP-15 Risk Engine"]
            AUTO["CMP-16 Governance Automation"]
            OPA["CMP-06 Policy service"]
            GW["CMP-17 Integration Gateway"]
            DLP["CMP-18 DLP Engine"]
        end

        subgraph DATAZONE["Protected data and identity zone"]
            DB[("CMP-03 PostgreSQL")]
            APPSTATE[("Appsmith persistence")]
            VAULT["CMP-10 Hardened Vault"]
            BACKUP[("Proposed encrypted backups")]
            AUDIT[("Proposed independent audit retention")]
        end

        subgraph OPS["Private operations zone"]
            PROM["CMP-08 Prometheus"]
            GRAF["CMP-19 Grafana"]
            SIEM["Proposed security monitoring"]
        end

        EGRESS["Proposed controlled egress boundary"]
        ORCH["Proposed Kubernetes orchestration"]

    end

    SOURCE["Authorized enterprise metadata sources"]
    RECEIVER["Approved external receiver"]

    CI["CAP-12 Candidate validation"]
    SONAR["CMP-20 Separate static analysis tooling"]
    REG["Proposed trusted image registry"]
    DEPLOY["Authorized deployment controller"]

    USER --> IDP
    USER -->|"Authenticated request"| EDGE
    IDP -.->|"Identity integration"| EDGE

    EDGE --> PROXY --> KIND

    KIND -->|"Other permitted request"| APP
    KIND -->|"Publication"| ROUTE

    EDGE --> PORTAL --> ROUTE
    ROUTE --> API
    API -->|"Applicable preflight response via routing"| GATE

    GATE -->|"No or unavailable"| DENY
    GATE -->|"Yes"| APP

    DISC --> APP
    DISC --> ROUTE

    SOURCE --> ED
    ED --> ML
    ED --> ROUTE

    API --> ML
    API --> SCAN
    API --> RISK
    API --> OPA
    API --> AUTO
    API --> GW --> DLP

    API --> DB
    AUTO --> DB
    ED --> DB

    APP --> APPSTATE

    API --> VAULT
    AUTO --> VAULT
    DISC --> VAULT
    ED --> VAULT
    VAULT -->|"Database credential management"| DB

    API -->|"Authorized scoped execution"| EGRESS --> RECEIVER

    DB -.-> BACKUP
    APPSTATE -.-> BACKUP

    API -.-> AUDIT
    AUTO -.-> AUDIT

    PROM --> API
    PROM --> GW
    PROM --> OPA
    PROM --> PROM
    GRAF --> PROM

    AUDIT -.-> SIEM
    PROM -.-> SIEM

    SONAR -.->|"Applicable analysis evidence"| CI
    CI --> REG --> DEPLOY --> ORCH

    ORCH -.-> APPZONE
    ORCH -.-> GOVZONE
    ORCH -.-> OPS
```

All enterprise infrastructure in DA-04 is proposed.

The diagram is vendor-neutral.

Kubernetes is one proposed orchestration option rather
than an existing MVP dependency.

The orchestration relationships represent proposed
workload management, not application request traffic.

Managed PostgreSQL and external identity infrastructure
need not be hosted inside the workload cluster.

Enterprise Discovery retains its distinct source,
ML inference, database persistence and credential
dependencies.

Appsmith persistence remains distinct from the
governance PostgreSQL state.

The proposed backup responsibility must cover
each applicable persistence domain.

The publication gate represents enforcement at the
governed proxy using the correlated API response.

It applies to the applicable publication request,
not every request handled by the shared API endpoint.

The proposed enterprise identity layer does not
automatically establish compatibility with the
current owner and reviewer credential contracts.

SonarQube remains separate analysis tooling.

The optional analysis-evidence relationship does
not establish an existing mandatory SonarQube
GitHub Actions gate.

### Proposed cloud design responsibilities

| Area | Proposed responsibility |
|---|---|
| Identity | Enterprise identity federation, MFA and scoped workload identities |
| Ingress | Protected HTTPS entry, request validation and routing |
| Orchestration | Workload scheduling, health, scaling and controlled rollout |
| Workload isolation | Namespaces, network policies and service identity |
| Database | Private managed or independently clustered PostgreSQL |
| Secrets | Production-hardened Vault or equivalent compatible integration |
| Persistence | Protected persistent storage and encrypted backups |
| Egress | Explicit network restrictions and approved destination enforcement |
| Monitoring | Centralized metrics, logs and applicable security events |
| Software assurance | Validated artifacts, registry controls and authorized deployment |

Cloud services must preserve the actual operation-specific
authorization and governance enforcement contracts.

A WAF, identity provider or Kubernetes NetworkPolicy
does not replace application-level authorization.

Scaling API replicas does not independently establish
safe scaling of background workers or assignment processing.

Managed database adoption requires compatibility with
the current schema, grants, functions and Vault database
credential-management contracts.

Production adoption requires a separate security,
data residency, resilience and cost assessment.

## 6. DA-05 - Proposed enterprise on-premises deployment

```mermaid
flowchart TD

    USERS["Enterprise users"]
    ADMIN["Authorized infrastructure administrators"]

    subgraph SITE["TO-BE Enterprise-controlled data centre"]

        IDP["Proposed enterprise directory and identity"]
        INGRESS["Proposed authenticated HTTPS ingress"]

        subgraph LCNC["Segmented LCNC zone"]
            PROXY["CMP-13 Governed LCNC proxy"]
            KIND{"Applicable publication request?"}
            GATE{"Valid applicable preflight permission?"}
            DENY["Reject or retain unavailable result"]
            APP["CMP-01 Appsmith"]
            DISC["CMP-02 Appsmith Discovery"]
        end

        subgraph COMPUTE["Governance compute cluster"]
            PORTAL["CMP-07 Portal"]
            ROUTE["CMP-12 Service routing"]
            API["CMP-05 and CMP-11 API workloads"]
            ED["CMP-14 Enterprise Discovery"]
            ML["CMP-04 ML Analytics"]
            RISK["CMP-15 Risk Engine"]
            SCAN["CMP-09 Security Scanner"]
            OPA["CMP-06 Policy service"]
            AUTO["CMP-16 Automation"]
            GW["CMP-17 Gateway"]
            DLP["CMP-18 DLP"]
        end

        subgraph DATA["Protected internal data zone"]
            DB[("CMP-03 Governance PostgreSQL")]
            APPSTATE[("Appsmith persistence")]
            VAULT["CMP-10 Hardened Vault"]
            BACKUP[("Protected backup repository")]
        end

        subgraph MGMT["Restricted management zone"]
            MGMTNET["Authenticated administration boundary"]
            CHANGE["Authorized change and recovery operations"]
            REG["Internal artifact registry"]
            CI["CAP-12 Candidate validation"]
            SONAR["CMP-20 Separate analysis tooling"]
            OBS["CMP-08 Prometheus"]
            GRAF["CMP-19 Grafana"]
            SIEM["Proposed security monitoring"]
        end

        EGRESS["Proposed enterprise egress controls"]

    end

    SOURCE["Authorized enterprise metadata sources"]
    DEST["Approved external destination"]

    USERS --> IDP
    USERS --> INGRESS
    IDP -.->|"Identity integration"| INGRESS

    INGRESS --> PROXY --> KIND

    KIND -->|"Other permitted request"| APP
    KIND -->|"Publication"| ROUTE

    INGRESS --> PORTAL --> ROUTE --> API
    API -->|"Applicable preflight response via routing"| GATE

    GATE -->|"No or unavailable"| DENY
    GATE -->|"Yes"| APP

    DISC --> APP
    DISC --> ROUTE

    SOURCE --> ED
    ED --> ML
    ED --> ROUTE

    API --> ML
    API --> RISK
    API --> SCAN
    API --> OPA
    API --> AUTO
    API --> GW --> DLP

    API --> DB
    AUTO --> DB
    ED --> DB
    APP --> APPSTATE

    API --> VAULT
    AUTO --> VAULT
    ED --> VAULT
    DISC --> VAULT

    VAULT -->|"Database credential management"| DB

    API -->|"Authorized controlled execution"| EGRESS --> DEST

    DB -.-> BACKUP
    APPSTATE -.-> BACKUP

    ADMIN --> MGMTNET --> CHANGE

    SONAR -.->|"Applicable analysis evidence"| CI
    CI --> REG
    REG -->|"Accepted artifact"| CHANGE

    CHANGE -.->|"Authorized infrastructure operations"| COMPUTE
    CHANGE -.-> LCNC
    CHANGE -.-> DATA

    OBS --> API
    OBS --> GW
    OBS --> OPA
    OBS --> OBS

    GRAF --> OBS
    OBS -.-> SIEM
```

All enterprise infrastructure in DA-05 is proposed.

The organization would operate its own compute, storage,
networking and recovery infrastructure.

The management zone separates administrative access
from ordinary governance requests.

Proposed infrastructure operations require appropriate
authorization and applicable change-management controls.

Registry availability alone does not authorize
operational deployment.

The proposed publication gate retains the mandatory
governance decision boundary.

The proposed backup repository does not establish
successful backup or restoration acceptance.

Enterprise operation would require independently
verified infrastructure administration, availability
and recovery procedures.

Data residency can be controlled through local placement,
retention and outbound-transfer policies.

Physical placement alone does not establish legal
compliance, confidentiality or secure administration.

### Proposed on-premises requirements

- Protected management network and administrator identity.
- Segmented LCNC, governance and persistence workloads.
- Resilient stateful services and protected backup storage.
- Controlled software update and artifact distribution.
- Secure outbound integration and approved destinations.
- Capacity planning and equipment lifecycle management.
- Recovery drills and verified operational procedures.

The organization assumes greater responsibility for
patching, hardware availability, storage, monitoring
and incident recovery.

The existing local laptop deployment is not evidence
of a production-ready enterprise data centre deployment.

## 7. DA-06 - Proposed enterprise hybrid deployment

```mermaid
flowchart LR

    USERS["Enterprise users"]
    IDP["Proposed federated enterprise identity"]

    subgraph LOCAL["TO-BE Private enterprise environment"]

        PROXY["Governed LCNC proxy"]
        KIND{"Applicable publication request?"}
        GATE{"Valid correlated current permission?"}
        DENY["Reject publication or report unavailable"]
        APP["Private LCNC applications"]

        DISC["Authorized discovery connectors"]
        MIN["Proposed metadata minimization"]
        LOCALDATA[("Restricted source data and persistence")]

        METACON["Approved metadata connector"]
        PRECON["Approved preflight connector"]
        FILTER["Validate allowed preflight request fields"]

    end

    LINK["Proposed encrypted authenticated private link"]

    subgraph CLOUD["TO-BE Selected cloud governance environment"]

        EDGE["Protected governance entry"]
        PORTAL["Governance Portal"]
        ROUTE["Governance API routing"]
        API["Governance API replicas"]

        PREFLIGHT["Applicable release eligibility evaluation"]
        RESPONSE["Correlated preflight response"]

        ED["Applicable enterprise discovery processing"]
        ML["Advisory ML"]
        RISK["Deterministic risk"]
        SCAN["Applicable security scanner"]
        OPA["Mandatory policy evaluation"]
        AUTO["Governance Automation"]
        GW["Integration Gateway"]
        DLP["DLP Engine"]

        DB[("Approved governance evidence")]
        VAULT["Scoped credential management"]

        EGRESS["Proposed cloud egress boundary"]
        OBS["Operational monitoring"]

    end

    RECEIVER["Approved external receiver"]

    USERS --> IDP
    IDP -.-> PROXY
    IDP -.-> EDGE

    USERS -->|"Authenticated LCNC request"| PROXY --> KIND

    KIND -->|"Other permitted request"| APP

    KIND -->|"Publication request"| FILTER

    FILTER -->|"Approved scoped request"| PRECON

    PRECON -->|"Preflight request"| LINK
    LINK -->|"Preflight request"| EDGE

    EDGE --> ROUTE --> API
    API --> PREFLIGHT

    PREFLIGHT --> OPA
    PREFLIGHT -->|"Applicable result"| RESPONSE

    RESPONSE -->|"Bound to request via protected entry"| EDGE
    EDGE -->|"Preflight response"| LINK
    LINK -->|"Correlated response"| PRECON

    PRECON -->|"Verified response or unavailable"| GATE

    GATE -->|"No, invalid, stale or unavailable"| DENY
    GATE -->|"Yes"| APP

    DISC -->|"Metadata request"| APP
    APP -->|"Applicable observations"| DISC

    APP --> LOCALDATA

    DISC --> MIN
    MIN -->|"Approved minimized metadata only"| METACON

    METACON -->|"Metadata delivery"| LINK
    LINK -->|"Metadata delivery"| EDGE

    EDGE -->|"Applicable discovery ingestion"| ED
    ED --> ML
    ED --> API

    USERS -->|"Authenticated governance request"| EDGE
    EDGE --> PORTAL --> ROUTE

    API --> ML
    API --> RISK
    API --> SCAN
    API --> OPA
    API --> AUTO
    API --> GW --> DLP

    API --> DB
    AUTO --> DB

    API --> VAULT
    AUTO --> VAULT
    ED --> VAULT

    VAULT -->|"Applicable database credentials"| DB

    API -->|"Approved controlled send"| EGRESS --> RECEIVER

    OBS --> API
    OBS --> GW
    OBS --> OPA
```

DA-06 is a proposed split-deployment model.

It does not establish that the current implementation
already supports distributed enterprise connectors.

The private environment retains restricted source data.

Only specifically authorized metadata and evidence may
cross into the selected cloud governance environment.

Data minimization and cross-environment filtering require
their own implemented and validated controls.

The proposed private connector architecture preserves
distinct logical metadata-ingestion and mandatory
publication-preflight contracts.

The two connector nodes represent proposed logical
responsibilities rather than already deployed services.

The metadata connector carries authorized minimized
discovery evidence.

The preflight connector carries the applicable
scoped publication eligibility request and its
correlated response.

Preflight request fields also require explicit
classification and disclosure authorization.

Restricted source payloads are not automatically
included in the preflight exchange.

The local proxy must retain enforcement authority
over the applicable local publication request.

The protected link must not become an unrestricted
general-purpose tunnel into the enterprise environment.

The preflight response must be bound to the
appropriate application, request, current release
evidence and applicable authorization contract.

The architecture requires rejection or an unavailable
result if that response cannot be safely obtained
and validated.

The applicable OPA policy evaluation remains one
part of the complete release eligibility decision.

It cannot replace the other mandatory publication
requirements.

A failed or unavailable mandatory preflight cannot
be converted into publication permission.

A cloud-side approval is not a local release commit.

Successful remote preflight provides conditional
permission for the corresponding local operation.

Native release enforcement would require compatible
source-platform integration and validated binding
between the approved and persisted release.

The isolated CAP-13 acceptance does not establish
that such enforcement has been deployed across
this proposed hybrid environment.

Loss of connectivity cannot be treated as
cached unconditional permission to publish.

Any local continuation during an outage must remain
within the explicitly approved operation contract.

### Proposed hybrid trust and failure boundaries

| Boundary | Required design treatment |
|---|---|
| Enterprise to cloud | Explicit authenticated and encrypted communication |
| Source data | Classification, minimization and approved disclosure |
| Identity federation | Verified principal and operation-specific authority |
| Remote policy decisions | Freshness, valid response and fail-closed mandatory enforcement |
| Cross-environment delivery | Bounded retries and correlation evidence |
| Link outage | Qualified unavailable state; no fabricated clearance |
| Cloud state | Approved storage, retention and access controls |
| Local state | Continued private data ownership and controlled recovery |

Latency, intermittent connectivity, identity federation
and cross-environment consistency introduce additional
engineering and operational requirements.

Restricted source payloads must not automatically be
copied into cloud analytics or monitoring services.

A hybrid deployment does not independently establish
that all enterprise data transfers are legally permitted.

## 8. Seven-layer deployment continuity

| Layer | Local implementation | Proposed enterprise placement |
|---|---|---|
| L7 Business Stakeholders and Accountability | Local Portal, owners and reviewers | Enterprise user access and accountable stakeholders |
| L6 Governance, Risk and Security Policy | OPA, Risk Engine and applicable policy definitions | Private policy and risk service boundary |
| L5 Automation, Orchestration and Enforcement | API, Automation, Scanner, Gateway, DLP and applicable security tooling | Controlled governance workloads and enforcement services |
| L4 AI/ML Intelligence | ML Analytics | Protected inference workloads |
| L3 Data Platform and Evidence Management | PostgreSQL and applicable evidence | Protected managed or clustered data infrastructure |
| L2 Observability and Discovery | Discovery, Enterprise Discovery, Prometheus and Grafana | Distributed connectors and centralized visibility |
| L1 Infrastructure and Runtime | Local Docker, network routing and Vault | Proposed orchestrated infrastructure and protected identity services |

The established shared architecture register remains
authoritative for detailed component placement.

Enterprise infrastructure does not change advisory ML
into mandatory authorization authority.

OPA evaluates applicable policy.

The appropriate operation handler performs enforcement.

Human approval remains subject to mandatory gates.

## 9. Deployment trade-offs and scalability

| Dimension | Local MVP | Cloud TO-BE | On-premises TO-BE | Hybrid TO-BE |
|---|---|---|---|---|
| Infrastructure | Single-host Compose | Proposed orchestrated compute | Organization-managed cluster | Combined infrastructure |
| Scaling | Primarily host capacity | Proposed horizontal and vertical | Capacity-dependent | Independent scaling with link constraints |
| Failure domains | Shared local host | Proposed multi-zone | Proposed separate hosts | Local, cloud and connection dependencies |
| Data residency | Local environment | Region and service dependent | Organization-controlled placement | Explicit classification-based placement |
| Cost profile | Existing hardware and maintenance | Recurring service and resource consumption | Hardware and operational staffing | Combined operating costs |
| Administration | Trusted local operator | Shared provider and customer responsibilities | Internal operational responsibility | Coordinated administration |
| Recovery | Scoped operator procedures | Proposed tested backup and failover | Proposed enterprise recovery plan | Coordinated state recovery |
| Complexity | Lower | Higher | Higher | Highest integration complexity |

These comparisons are architectural considerations,
not measured performance or cost estimates.

### Scaling constraints

API replicas share persistent governance state.

Additional replicas can increase concurrent requests,
database demand and policy-service traffic.

The current in-process Gateway rate limits do not
establish globally coordinated distributed quotas.

Automation workers require explicit lifecycle and
concurrency assurance before arbitrary replication.

Discovery scheduling requires coordination to prevent
duplicate or conflicting observations.

ML inference scaling requires applicable model
artifact and feature-contract consistency.

Database capacity, connection pools, Vault issuance,
OPA evaluation and egress dependencies must be
assessed together.

No production load test, throughput benchmark,
autoscaling threshold or enterprise capacity guarantee
is established by this document.

## 10. Enterprise migration prerequisites

The following activities are proposed prerequisites
rather than completed implementation work:

1. Verify portable image packaging and source provenance.
2. Establish protected registry and artifact acceptance.
3. Reconcile workload identity and secrets contracts.
4. Define and validate workload network boundaries.
5. Preserve authorization and publication enforcement.
6. Reconcile database schemas, migrations and grants.
7. Establish persistent storage and restoration tests.
8. Reconcile background worker concurrency.
9. Implement applicable monitoring and incident visibility.
10. Test failure handling and controlled recovery.
11. Assess applicable data residency and retention.
12. Complete security, performance and operational acceptance.

A provider or orchestration technology selection does
not replace these acceptance requirements.

## 11. Outstanding MVP remediation

| Concern | Required treatment |
|---|---|
| TM-21 controlled-egress receipt integrity | Targeted reproduction and correction if confirmed |
| Training ownership-change lifecycle | Current-owner assignment and approval-gate assurance |
| Monitoring coverage | Correct confirmed dashboard discrepancies |
| Worker failure visibility | Appropriate failure reporting and recovery validation |
| Dependency integrity | Assess three non-hash-enforced Python builds |
| Runtime vulnerability status | Applicable final candidate and operational assessment |
| Six historical image upgrades | Compatibility and security assessment |
| ARC-I32 | Portable image provenance and packaging verification |
| Backup restoration | Protected isolated restoration acceptance |
| Local API resilience | Scoped failover and recovery verification |

These concerns remain open until their applicable
acceptance criteria are satisfied.

Deployment packaging assurance must distinguish:

- Exact source and candidate image provenance.
- Effective base and override configuration.
- Required protected runtime inputs.
- Supported target architecture and image availability.
- Schema and migration compatibility.
- Preservation of the intended network boundaries.
- Successful isolated startup and applicable validation.

The existing locally accepted image configuration
must not be changed merely to simplify documentation.

The historical six image upgrade candidates require
fresh verification during the maintenance assessment.

Each confirmed mandatory defect requires correction,
applicable regression testing and retained evidence.

Any unsuccessful mandatory acceptance remains open.

Recovery of the previous deployment does not close
an unsuccessful candidate acceptance.

Step 192 consolidates and assesses outstanding concerns.

Step 193 performs applicable implementation remediation
and retains regression evidence.

Step 194 requires successful mandatory MVP acceptance
before the final freeze.

Production-only alternatives are not silently added to
the MVP remediation scope.

## 12. STRIDE and trust-boundary traceability

| Threat | Deployment architecture treatment |
|---|---|
| TM-02 | Scoped workload credentials and trusted administration |
| TM-05 | Controlled policy distribution and validation |
| TM-11 | Protected runtime configuration and secret scanning |
| TM-14 | Applicable supply-chain and vulnerability gates |
| TM-15 | Protected governance persistence and backup evidence |
| TM-16 | Scoped monitoring exposure |
| TM-19 | Workload-specific Vault and database identities |
| TM-21 | Source corrected; verify migration 029 and receipts in final runtime |
| TM-24 | Existing internal transport limitations and proposed hardening |
| TM-25 | Trusted infrastructure and privileged operator boundary |
| TM-26 | Qualified operational observations |
| TM-27 | Shared local failure domains and proposed resilience |
| TM-28 | Runtime image identity and portable provenance |

| Trust boundary | Deployment significance |
|---|---|
| TB-01 | User and operator access |
| TB-02 | Governed Appsmith and restricted workloads |
| TB-03 | API routing and backend processing |
| TB-04 | Workload identity and Vault |
| TB-05 | Governance persistence |
| TB-06 | Application and assessment evidence |
| TB-07 | Approved external transfer |
| TB-08 | Owner, reviewer and privilege authority |
| TB-09 | Software candidate and operational deployment |
| TB-10 | Trusted infrastructure administration |
| TB-11 | Isolated native Appsmith acceptance |

Enterprise alternatives introduce additional proposed
physical trust crossings.

They require their own deployment-specific STRIDE
assessment before enterprise implementation.

The existing authoritative threat classifications
are not modified by these proposed designs.

## 13. Learning-objective traceability

| Objective | Deployment responsibility |
|---|---|
| LO1 | Discovery connectivity and assessment placement |
| LO2 | Governed application entry, policy and configuration enforcement |
| LO3 | Risk assessment, approval and governance orchestration |
| LO4 | Scoped access, data protection and controlled outbound execution |
| LO5 | Secure artifacts, credentials and controlled deployment |
| LO6 | Owner authentication, Portal delivery and training-aware governance |

The mappings support the examination's architectural
and operational explanation requirements.

They do not establish new enterprise implementation
or acceptance evidence.

## 14. Design justification

The local Compose deployment remains appropriate for
the scoped demonstrable MVP.

It minimizes infrastructure complexity while retaining
distinct application, policy, assessment, enforcement
and persistence responsibilities.

The enterprise cloud alternative offers potential
elasticity and managed infrastructure at the cost of
additional identity, networking and service dependencies.

The on-premises alternative offers direct infrastructure
control with greater operational responsibility.

The hybrid alternative supports selective workload
placement but introduces distributed trust, connectivity
and data-consistency challenges.

Enterprise adoption must preserve the existing
security decision and enforcement semantics.

No proposed infrastructure automatically resolves
a confirmed application-level implementation defect.

## 15. Exact implementation provenance

| Tracked source | SHA-256 |
|---|---|
| `.github/dependabot.yml` | `bea110f0a876b12fd6b7ae12f7b6beb4460e8f6380e9378c7558d7de1fcfca65` |
| `.github/workflows/devsecops-security.yml` | `ccbf1ad4c45cb2348b04b154198c95dd92df7c6d5325c8a5e5d876a670170ff9` |
| `.github/workflows/objective15-remediation.yml` | `f5a85d52d9e411af4a34223bdd942bcbc8fd18c79e07ebc8c5ac5db55fb06a52` |
| `.github/workflows/security-validation.yml` | `0e63428e55285b3fd4f8751f8899a8ed7613e30f946ebf765a022a2852615b37` |
| `.github/workflows/zap-baseline.yml` | `95f2b1c967de267ab6ee5dc72a54dff694a6a6e9f6b8b1b1427f25c84260637f` |
| `compliance/evidence/ARC-F21-discovery-runtime-remediation.md` | `75b94a35f8d963abe57be8a67cf45bab9cc59b1cc131cef2d87d59c658e3f6d3` |
| `compliance/evidence/ARC-I31-I32-image-reconciliation.md` | `bb454af424040dfcdf0d9a76e09eb8cbe98f664b4fd255b46d9df787b7706900` |
| `compliance/evidence/CR-002-LO6-training-enablement-acceptance.md` | `193f767fbf8e9896374a1e64588f69177ce8d4ef42dd697fa1af91301b35795d` |
| `compliance/evidence/lo5-1-ci-gate-acceptance.md` | `07427dc8930123bbf98f774374d7120ac84e051a4bf7ec3cc3d743af6d3a9844` |
| `compliance/evidence/lo5-2-secrets-management-acceptance.md` | `c1f97fa8e1bf1aef15e82b0ca8a59b5de65e42af1a2c064e5d49f7897a9a55c5` |
| `compliance/evidence/lo5-3-vulnerability-management-acceptance.md` | `e8b73dd3194a45e7300adf2c2812cea35249f8dbb8b5b3c513d932b5cbf9461d` |
| `compliance/evidence/lo6-operational-acceptance-receipt.json` | `84db22b0a48a8af25e9572c44f64372ce423dbbd08c81b975a14f90ff9bf6763` |
| `compliance/learning-objective-assurance-matrix.md` | `32161072d7b85420cc98ad5206080321a7bfadf26500ada40138b2ea90cd4d69` |
| `compliance/requirement-validation-matrix.md` | `0a9e4ae6a7c3a4b07150370c36088ae3fa6b349a1946358525ce2ee73817f406` |
| `compose.lo1-test.yml` | `c09f68248cbe1c6e86d4a31787c2906e5eedecd9131ac1b6d697f789332b75df` |
| `discovery/Dockerfile` | `37939c9c15a82c859ea9c1291e4db4a06e003940d1ebc5a53710d14a366411fd` |
| `dlp-engine/Dockerfile` | `36cd77264617cc59434c359b4eb61c9b77e9de49e93ecb88a3e7da74b33a6388` |
| `docker-compose.override.yml` | `cc45f2bae4f7a989c3370b5a2cc4162a71c482e90f67948cbc0edb36c7a810c0` |
| `docker-compose.yml` | `1801b355efcd162f195e098431d039abac14ec5f46f8afa31237d46ef3be95c0` |
| `docs/runbooks/credential-maintenance.md` | `b47909fd688e6b2f92a9d009f8eb89b8da012ac1e23b403d9214717921ecfdd6` |
| `docs/runbooks/platform-status-launchagent.md` | `311aece2c453e1145f83a00988e9958f76255466cea59f276dd3a05c1937f4bd` |
| `docs/runbooks/unified-security-governance-status.md` | `43597ec1a0df1ac014936035bf660a460c3732830d131fd33ab24b7df8acd2ea` |
| `enterprise-discovery/Dockerfile` | `0823da4f519f78dd1ff9d09fe76e20ca00c9d404dbd55cada16662eb6ae1b4f1` |
| `governance-api/Dockerfile` | `ff5ff386a57c50fff7170c1e6b92bcefb08aff0fd54ec531c6851b7f59b26a9b` |
| `governance-api/caddy/Caddyfile` | `67595c0141d67860cd36781f5cd9e73dc0ce4c476ddac69fe3bea7ebeb091014` |
| `governance-automation/Dockerfile` | `23bbe0caef81838bb38de3725ea6e058b3980042250877c965612693fcd0c76c` |
| `governance-portal/Dockerfile` | `d1055195d39190dd374b1bf206417c9172a5651983525506483555c1795c0ea3` |
| `governance-portal/nginx.conf` | `f88b6eece676ad3d4283eae69e7c2e527c3ecf8df851d5902ff9a0e54aafd6f5` |
| `governance/change-management/CR-002-automation-credential-recovery.md` | `84909543a67d1319135e8f5b182345adc30d98dbf8b81af15d458935593cd0ae` |
| `integration-gateway/Dockerfile` | `e67418847ef898de9d716748d890554bd2dd2631254a75a661d94dd39df02b80` |
| `ml-analytics/Dockerfile` | `7d66e37d507b0a17cc418bbd43142bccc505a99be106ea0f126f084d3f61d807` |
| `risk-engine/Dockerfile` | `df1d104e74502df8e59436f2017991b71335daeb8d042b1371e61bf32dc1ca1d` |
| `scripts/bootstrap-vault.sh` | `3eb42a9cf6aa65bec5b386060a51576a763bc4f70b5ac00c3aaf6881844c6ca5` |
| `scripts/collect-platform-status.py` | `a87a82077ce1673c6426a9ad95d6410a593ddcfc1914c7b3e06758e95b02db07` |
| `scripts/install-credential-maintenance-launchagent.py` | `30e7f8f2e5087410d7c9e5021719f9a5f73a6e6e0704dfd6739a7ea0ac3ca4cb` |
| `scripts/install-platform-status-launchagent.py` | `9600b6ecfca94f219463f89f9dda017fdeda0526949d63e7bad0265430e2f85f` |
| `scripts/maintain-vault-credentials.py` | `f0e657a0b09404f79e7e5bcf21a136deff8499f26f599752825429da5854c3c3` |
| `scripts/vault_credential_rotation.py` | `163b3dcf26a00510cb80bac58279a7eed6b5fbf7545cea7e6e5d5b3f0e8b0992` |
| `security-scanner/Dockerfile` | `a91d6118e905f83424e1367ceace73dcb0a7fbd6f3d56616e07ee6e80bbf05f9` |
| `tests/Dockerfile.lo1` | `2ce8da9c46a1905fe8006869f0d85101ce8ff6fc6afaaa8bc67049e3e670f463` |
| `tests/Dockerfile.lo1.dockerignore` | `dfdb1b8cae0d09754747e227bdf48a1276ed6c4d61922695d535690d20db18ac` |

These hashes identify the tracked source and evidence
files used by this architecture document.

They do not establish new runtime image attestation,
security testing or deployment acceptance.

## 16. Implementation and evidence references

- ../.github/dependabot.yml
- ../.github/workflows/devsecops-security.yml
- ../.github/workflows/objective15-remediation.yml
- ../.github/workflows/security-validation.yml
- ../.github/workflows/zap-baseline.yml
- ../compliance/evidence/ARC-F21-discovery-runtime-remediation.md
- ../compliance/evidence/ARC-I31-I32-image-reconciliation.md
- ../compliance/evidence/CR-002-LO6-training-enablement-acceptance.md
- ../compliance/evidence/lo5-1-ci-gate-acceptance.md
- ../compliance/evidence/lo5-2-secrets-management-acceptance.md
- ../compliance/evidence/lo5-3-vulnerability-management-acceptance.md
- ../compliance/evidence/lo6-operational-acceptance-receipt.json
- ../compliance/learning-objective-assurance-matrix.md
- ../compliance/requirement-validation-matrix.md
- ../compose.lo1-test.yml
- ../discovery/Dockerfile
- ../dlp-engine/Dockerfile
- ../docker-compose.override.yml
- ../docker-compose.yml
- ../docs/runbooks/credential-maintenance.md
- ../docs/runbooks/platform-status-launchagent.md
- ../docs/runbooks/unified-security-governance-status.md
- ../enterprise-discovery/Dockerfile
- ../governance-api/Dockerfile
- ../governance-api/caddy/Caddyfile
- ../governance-automation/Dockerfile
- ../governance-portal/Dockerfile
- ../governance-portal/nginx.conf
- ../governance/change-management/CR-002-automation-credential-recovery.md
- ../integration-gateway/Dockerfile
- ../ml-analytics/Dockerfile
- ../risk-engine/Dockerfile
- ../scripts/bootstrap-vault.sh
- ../scripts/collect-platform-status.py
- ../scripts/install-credential-maintenance-launchagent.py
- ../scripts/install-platform-status-launchagent.py
- ../scripts/maintain-vault-credentials.py
- ../scripts/vault_credential_rotation.py
- ../security-scanner/Dockerfile
- ../tests/Dockerfile.lo1
- ../tests/Dockerfile.lo1.dockerignore

Supporting architecture:

- architecture-reference-register.md
- system-architecture.md
- network-architecture.md
- database-architecture.md
- governance-workflow.md
- security-architecture.md
- threat-model.md
- identity-access-architecture.md
- devsecops-architecture.md
- citizen-developer-enablement-architecture.md
- observability-operational-recovery-architecture.md

## 17. Remaining acceptance

- Portfolio-wide semantic and cross-view consistency verification.
- Detailed source-to-deployment reconciliation.
- Mermaid rendering and visual acceptance.
- Portable packaging and image provenance verification.
- Applicable recovery and restoration acceptance.
- Remediation of confirmed mandatory MVP defects.

No deployment, application, infrastructure or
security acceptance state is changed by this document.
