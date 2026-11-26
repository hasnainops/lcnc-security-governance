# LCNC Security Governance - Network Architecture

## 1. Purpose and baseline

This document describes the actual local MVP connectivity,
published interfaces, network memberships, communication paths
and network-related security boundaries.

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Master logical architecture:
d3e611fa2d3e2466d5275bee6fb78813bba96e0b

System architecture checkpoint:
b884f7d4893824a2a15cb18072006f4dd826bc2d

All component identities are inherited from the shared
architecture-reference-register.md.

The network inventory is derived from the accepted Step 189
inspection and Step 190B system architecture.

No new runtime network test is implied by this document.

## 2. Physical deployment and network design

The operational MVP runs on a single macOS host using Docker Compose.

The three Docker networks are:

| Network | Internal | Attached services | Purpose |
|---|---|---|---|
| appsmith_edge | No | 1 | Appsmith proxy host-port publication |
| appsmith_restricted | Yes | 4 | Restricted Appsmith application connectivity |
| default | No | 18 | Governance backend service communication |

Twenty unique services account for twenty-three network memberships
because three services are dual-homed.

Docker network membership is not equivalent to application
authentication, operation authorization or a complete trust boundary.

### NET-01 - Physical network membership

```mermaid
flowchart TB

    subgraph HOST["Local macOS host"]
        USER["Local browsers and operator"]
        PUB["12 loopback TCP bindings"]
        USER --> PUB

        subgraph DOCKER["Docker execution environment"]
            EDGE["appsmith_edge - non-internal"]
            REST["appsmith_restricted - internal"]
            DEFAULT["default - non-internal"]

            subgraph SHARED["Dual-homed services"]
                C02["CMP-02 discovery"]
                C12["CMP-12 governance-api"]
                C13["CMP-13 appsmith-proxy"]
            end

            subgraph RESTRICTEDONLY["Restricted-only service"]
                C01["CMP-01 appsmith"]
            end

            subgraph BACKEND["16 default-only services"]
                C03["CMP-03 postgres"]
                C04["CMP-04 ml-analytics"]
                C05["CMP-05 governance-api-a"]
                C06["CMP-06 opa"]
                C07["CMP-07 governance-portal"]
                C08["CMP-08 prometheus"]
                C09["CMP-09 security-scanner"]
                C10["CMP-10 vault"]
                C11["CMP-11 governance-api-b"]
                C14["CMP-14 enterprise-discovery"]
                C15["CMP-15 risk-engine"]
                C16["CMP-16 governance-automation"]
                C17["CMP-17 integration-gateway"]
                C18["CMP-18 dlp-engine"]
                C19["CMP-19 grafana"]
                C20["CMP-20 sonarqube"]
            end

            EDGE --- C13
            REST --- C13
            REST --- C01
            REST --- C02
            REST --- C12
            DEFAULT --- C02
            DEFAULT --- C12
            DEFAULT --- BACKEND
        end

        PUB -.->|"Bindings listed separately"| DOCKER
    end

    classDef restricted fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef edge fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    classDef backend fill:#f1f5f9,stroke:#64748b,color:#334155
    class REST,C01 restricted
    class EDGE,C13 edge
    class DEFAULT,C02,C12 backend
```

Undirected connections in NET-01 represent network membership,
not request direction, packet forwarding or routing services.

The grouped default-only services each belong to the default network.

The dotted host-binding relationship is an aggregate representation.
Exact published interface destinations are listed in Section 4.

A dual-homed service has one container identity and two network
memberships. No duplicate service is implied.

## 3. Complete network membership inventory

| Component | Service | Internal port | Edge | Restricted | Default |
|---|---|---|---|---|---|
| CMP-01 | `appsmith` | 80 | - | Yes | - |
| CMP-02 | `discovery` | Worker | - | Yes | Yes |
| CMP-03 | `postgres` | 5432 | - | - | Yes |
| CMP-04 | `ml-analytics` | 8002 | - | - | Yes |
| CMP-05 | `governance-api-a` | 8000 | - | - | Yes |
| CMP-06 | `opa` | 8181 | - | - | Yes |
| CMP-07 | `governance-portal` | 8080 | - | - | Yes |
| CMP-08 | `prometheus` | 9090 | - | - | Yes |
| CMP-09 | `security-scanner` | 8003 | - | - | Yes |
| CMP-10 | `vault` | 8200 | - | - | Yes |
| CMP-11 | `governance-api-b` | 8000 | - | - | Yes |
| CMP-12 | `governance-api` | 8000 | - | Yes | Yes |
| CMP-13 | `appsmith-proxy` | 80 | Yes | Yes | - |
| CMP-14 | `enterprise-discovery` | 8006 | - | - | Yes |
| CMP-15 | `risk-engine` | 8001 | - | - | Yes |
| CMP-16 | `governance-automation` | 8007 | - | - | Yes |
| CMP-17 | `integration-gateway` | 8005 | - | - | Yes |
| CMP-18 | `dlp-engine` | 8004 | - | - | Yes |
| CMP-19 | `grafana` | 3000 | - | - | Yes |
| CMP-20 | `sonarqube` | 9000 | - | - | Yes |

The Discovery worker does not expose a published application port.

Appsmith, the two API replicas, Risk Engine, Security Scanner,
Integration Gateway, PostgreSQL and Discovery have no published
host ports.

Absence of a published host port does not mean a service is
unreachable by other members of its Docker network.

## 4. Published host interfaces

| Component | Compose service | Host binding | Container port |
|---|---|---|---|
| CMP-07 | `governance-portal` | `127.0.0.1:3000` | 8080/TCP |
| CMP-19 | `grafana` | `127.0.0.1:3001` | 3000/TCP |
| CMP-12 | `governance-api` | `127.0.0.1:8000` | 8000/TCP |
| CMP-04 | `ml-analytics` | `127.0.0.1:8002` | 8002/TCP |
| CMP-18 | `dlp-engine` | `127.0.0.1:8004` | 8004/TCP |
| CMP-14 | `enterprise-discovery` | `127.0.0.1:8006` | 8006/TCP |
| CMP-16 | `governance-automation` | `127.0.0.1:8007` | 8007/TCP |
| CMP-13 | `appsmith-proxy` | `127.0.0.1:8080` | 80/TCP |
| CMP-06 | `opa` | `127.0.0.1:8181` | 8181/TCP |
| CMP-10 | `vault` | `127.0.0.1:8200` | 8200/TCP |
| CMP-20 | `sonarqube` | `127.0.0.1:9000` | 9000/TCP |
| CMP-08 | `prometheus` | `127.0.0.1:9090` | 9090/TCP |

These are loopback-bound interfaces, not public Internet endpoints.

Host port 8080 belongs to the Appsmith proxy, not Appsmith itself.

Host port 8000 belongs to the Caddy Governance API endpoint,
not either Python API replica directly.

Local access is not proof of caller identity.

Some interfaces are provided for administration or inspection.
Their presence does not establish authorization for every operation.

## 5. Network communication and enforcement paths

### NET-02 - Principal communication paths

```mermaid
flowchart LR

    USER["Local Browser / Operator"]

    subgraph HOST["Local Docker deployment"]

        subgraph INGRESS["Published Interfaces and Routing"]
            C13["CMP-13 Appsmith Proxy :80"]
            C12["CMP-12 API Caddy :8000"]
            C07["CMP-07 Portal Nginx :8080"]
        end

        C01["CMP-01 Appsmith :80"]
        C02["CMP-02 Discovery Worker"]
        C14["CMP-14 Enterprise Discovery :8006"]

        subgraph REPLICAS["Default network API replicas"]
            C05["CMP-05 API A :8000"]
            C11["CMP-11 API B :8000"]
        end

        C04["CMP-04 ML Analytics :8002"]
        C15["CMP-15 Risk Engine :8001"]
        C09["CMP-09 Scanner :8003"]
        C06["CMP-06 OPA :8181"]
        C16["CMP-16 Automation :8007"]

        C17["CMP-17 Gateway :8005"]
        C18["CMP-18 DLP :8004"]

        C03[("CMP-03 PostgreSQL :5432")]
        C10["CMP-10 Vault :8200"]

        C08["CMP-08 Prometheus :9090"]
        C19["CMP-19 Grafana :3000"]
    end

    EXT["Approved External Receiver"]

    USER -->|"127.0.0.1:8080"| C13
    USER -->|"127.0.0.1:8000"| C12
    USER -->|"127.0.0.1:3000"| C07
    USER -->|"127.0.0.1:3001"| C19

    C13 -->|"Restricted HTTP - preflight"| C12
    C13 -->|"Restricted HTTP - permitted requests"| C01

    C07 -->|"Default HTTP - API proxy"| C12
    C07 -->|"Default HTTP - executive summary"| C16

    C12 -->|"Default HTTP"| C05
    C12 -->|"Default HTTP"| C11

    C01 -.->|"Configured REST actions - restricted HTTP"| C12

    C02 -->|"Restricted HTTP - metadata collection"| C01
    C02 -->|"HTTP - governance evidence and assessment triggers"| C12
    C02 -->|"Default HTTP - integration credential"| C10

    C14 -->|"Default HTTP - anomaly inference"| C04
    C14 -->|"Default HTTP - assessed handoff"| C12

    REPLICAS -->|"HTTP"| C04
    REPLICAS -->|"HTTP"| C15
    REPLICAS -->|"HTTP"| C09
    REPLICAS -->|"HTTP - policy evaluation"| C06
    REPLICAS -->|"HTTP - approval and privilege operations"| C16
    REPLICAS -->|"HTTP - transfer evaluation"| C17

    C17 -->|"HTTP - content inspection"| C18

    C05 -->|"Direct PostgreSQL"| C03
    C11 -->|"Direct PostgreSQL"| C03
    C14 -->|"Direct PostgreSQL"| C03
    C16 -->|"Direct PostgreSQL"| C03

    REPLICAS -->|"HTTP - credentials and identity"| C10
    C14 -->|"HTTP - workload credentials"| C10
    C16 -->|"HTTP - credentials and reviewer identity"| C10
    C10 -->|"Database credential management"| C03

    C08 -->|"HTTP metrics"| C05
    C08 -->|"HTTP metrics"| C11
    C08 -->|"HTTP metrics"| C06
    C08 -->|"HTTP metrics"| C17
    C08 -->|"Self metrics"| C08
    C19 -->|"HTTP queries"| C08

    REPLICAS -->|"CAP-04 - authorized scoped HTTPS"| EXT

    classDef ai fill:#ede9fe,stroke:#7c3aed,color:#3b0764
    classDef governance fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef automation fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef data fill:#cffafe,stroke:#0e7490,color:#164e63

    class C04 ai
    class C06,C15 governance
    class C05,C11,C09,C16,C17,C18 automation
    class C03 data
```

NET-02 describes principal communication paths.

Its subgroups are functional routing groupings rather than a
second representation of physical network membership.

An arrow from REPLICAS applies to either API replica.

Responses return to their originating callers.

The configured Appsmith REST path is dashed because universal
runtime acceptance of the exported actions is not established.

SonarQube and the remaining administrative host bindings appear
in the complete topology and interface inventory rather than
adding unrelated business-request paths to NET-02.

Functional monitoring paths are defined separately in Section 10.

## 6. Appsmith isolation and publication boundary

Appsmith belongs only to appsmith_restricted.

That network is configured with internal isolation.

Appsmith is not directly attached to appsmith_edge or default.

Its browser-facing entry point is CMP-13, the Appsmith Caddy proxy.

The proxy also communicates with Governance API Caddy on the
shared restricted network.

The inspected Caddy configuration uses forward_auth against:

`http://governance-api:8000/internal/appsmith/publish-preflight`

The original request method, URI and branch context are supplied
to the preflight mechanism.

Authorization and Cookie headers are removed from the preflight
request.

The proxy also removes the identified client-supplied method
override and LCNC routing-context headers before forwarding
to Appsmith.

All requests traverse the configured preflight adapter;
ordinary non-publication requests do not require the same
governance database and OPA evaluation as publication requests.

An unsuccessful mandatory preflight does not establish permission
to forward the protected publication request.

Proxy enforcement is distinct from Appsmith native authorization.

The separately validated native transactional release guard
is not deployed in the stock operational Appsmith image.

The restricted network limits Appsmith direct external connectivity.

It does not prove that every possible indirect communication,
browser transfer or alternative operation is governed.

## 7. API routing and availability

CMP-12 is the stable Governance API Caddy endpoint.

It belongs to both appsmith_restricted and default.

The two Python API replicas belong to default only.

The inspected Caddy configuration uses:

| Setting | Configured value |
|---|---|
| Load-balancing policy | round_robin |
| Backend health URI | /health |
| Health interval | 2 seconds |
| Health timeout | 2 seconds |
| Passive failure duration | 10 seconds |
| Maximum failures | 1 |
| Load-balancer try duration | 5 seconds |
| Retry interval | 250 milliseconds |

These are configuration values, not measured service-level
availability guarantees.

The Caddy endpoint does not itself establish universal
authentication of Governance API callers.

Operation-specific authentication and authorization remain
application-layer responsibilities.

Shared PostgreSQL, Vault, Caddy and host dependencies remain.

Local replica redundancy is not multi-host high availability.

## 8. Portal routing and discovery communication

Governance Portal uses its Nginx reverse proxy.

Ordinary /api/ requests are routed to Governance API Caddy.

The specific executive-summary route is handled through
Governance Automation.

Portal-to-PostgreSQL direct communication is not part of
the implemented architecture.

Continuous Discovery reaches Appsmith through appsmith_restricted.

It invokes analysis and governance endpoints through the stable
Governance API endpoint.

It does not call ML Analytics directly.

Enterprise Discovery belongs to default and may call ML Analytics
directly before handing an assessed event to Governance API.

The historical Appsmith direct GetApprovals action targeting
Automation must not be represented as an accepted working path.

## 9. Internal protocols and credential boundaries

| Communication | Protocol | Scope |
|---|---|---|
| Browser to published services | Local HTTP/TCP as configured | Loopback interfaces |
| Appsmith proxy to Appsmith | HTTP | Restricted network |
| Appsmith proxy to API Caddy | HTTP | Restricted network |
| API Caddy to replicas | HTTP | Default network |
| Portal to API and Automation | HTTP | Default network |
| Discovery to Appsmith | HTTP | Restricted network |
| Discovery to API Caddy | HTTP | Shared network membership |
| Enterprise Discovery and analysis services | HTTP/JSON | Default network |
| API replicas to OPA | HTTP/JSON | Default network |
| Gateway to DLP | HTTP/JSON | Default network |
| Workloads to Vault | HTTP | Default network |
| Governance database clients | PostgreSQL/TCP | Default network |
| Monitoring requests | HTTP | Default network |
| Scoped external execution | HTTPS | Approved external destination |

Governance API A, Governance API B, Enterprise Discovery and
Governance Automation are direct PostgreSQL clients.

Vault issues and manages their applicable dynamic credentials.

Vault does not proxy ordinary application SQL.

Discovery retrieves its scoped Appsmith integration credential.

The local deployment does not establish universal TLS or mTLS.

The inspected governance database configuration uses sslmode=disable.

Loopback binding and private Docker networks reduce exposure
but do not provide transport encryption or authenticated
service-to-service authorization.

## 10. Monitoring and functional network dependencies

Prometheus directly scrapes:

- Governance API A.
- Governance API B.
- OPA.
- Integration Gateway.
- Prometheus itself.

It does not scrape the API Caddy endpoint as a substitute for
the two application replicas.

Grafana queries Prometheus.

The separate API functional-status capability probes four
inventory interfaces:

- governance-api-a:8000/applications
- governance-api-b:8000/applications
- governance-api:8000/applications
- governance-portal:8080/api/applications

The separate functional OPA probe evaluates bounded policy scenarios.

These relationships correspond to REL-38 through REL-42.

The host status collector inspects Docker runtime state and
writes the platform-status snapshot consumed by the API.

The snapshot is a filesystem dependency, not a network API
or direct Docker-socket connection from Governance API.

No monitoring-to-ML operational telemetry pipeline is implemented.

## 11. Controlled external egress

The scoped controlled-egress execution capability is owned by
the Governance API replicas.

The Integration Gateway evaluates transfer policy with DLP evidence.

It does not execute the external HTTP request.

The API-controlled operation evaluates applicable identity,
export privilege, OPA application policy, transfer verdict
and approved destination requirements.

The implemented destination safeguards include public-address
validation, connection address pinning, original-host TLS validation
and restrictions on redirects and proxy use.

Only the applicable permitted operation may proceed to the
approved external HTTPS receiver.

A blocked transfer evaluation cannot authorize scoped execution.

An evaluation-only request performs no external delivery.

Transfer permission, execution receipt and remote business
success are separate evidence states.

The default network is non-internal. Therefore, controlled
egress is an application-layer enforcement capability, not
a demonstrated network-wide mandatory outbound firewall.

## 12. Network trust boundaries and residual risks

| Boundary | Implemented protection | Residual concern |
|---|---|---|
| TB-01 Host-facing interfaces | Loopback publication | Local caller identity not implied |
| TB-02 Appsmith restricted network | Internal network and governed proxy | Indirect communication and privileged host access |
| TB-03 Governance routing and backend | Stable endpoint and private service connectivity | Shared network and incomplete universal authentication |
| TB-04 Vault identity boundary | AppRole and scoped credential operations | Local unencrypted transport and development deployment |
| TB-05 PostgreSQL boundary | Scoped workload database access | Shared stateful dependency and local transport |
| TB-07 External egress boundary | Scoped identity, policy, DLP and destination controls | Other outbound paths are not universally mediated |
| TB-10 Host management boundary | Host-based operational collector | Local operator and Docker administrative trust |
| TB-11 Isolated native acceptance | Separate validation environment | Not deployed within stock operational Appsmith |

Network segmentation is one part of security architecture.

Logical trust boundaries are not necessarily separate Docker networks.

The full threat model and remaining trust boundaries will be
reconciled in Step 190F.

## 13. Network dependency failure considerations

| Dependency | Consequence |
|---|---|
| Appsmith proxy | Governed browser entry becomes unavailable |
| API Caddy | Stable routing and preflight dependency become unavailable |
| One API replica | Caddy may route to the remaining healthy replica |
| Both API replicas | Application-level governance processing unavailable |
| PostgreSQL | Durable governance state operations may fail |
| Vault | Credential-dependent operations may become unavailable |
| OPA | Mandatory policy evaluation cannot be assumed successful |
| DLP or Gateway | Mandatory controlled-transfer checks cannot be bypassed |
| Discovery network path | Fresh application observations cannot be established |
| Prometheus or Grafana | Operational metrics collection or visibility affected |

These describe architectural failure dependencies.

They do not establish measured recovery times or acceptance
of every combined failure scenario.

## 14. Network design justification

The local Docker Compose network architecture is appropriate
for demonstrating the existing MVP on one host.

Restricted Appsmith connectivity reduces direct exposure.

Separate Caddy endpoints distinguish Appsmith publication
enforcement from general Governance API routing.

Two API replicas demonstrate local application service redundancy
without requiring distributed infrastructure.

Loopback publication supports local administration and demonstration.

Private network membership reduces unnecessary host exposure.

The trade-off is a shared backend network with bounded
application-layer controls, limited transport protection and
shared single-host infrastructure dependencies.

Cloud, hybrid and enterprise on-premises networking remain
proposed alternatives only where applicable.

No additional network infrastructure is required by this
documentation reconciliation.

## 15. Traceability

Primary implementation references:

- ../docker-compose.yml
- ../docker-compose.override.yml
- ../appsmith/publish-guard.Caddyfile
- ../governance-api/caddy/Caddyfile
- ../governance-portal/nginx.conf
- ../governance-api/app/integration.py
- ../governance-api/app/destination_policy.py
- ../governance-api/app/functional_status.py
- ../governance-api/app/opa_functional.py
- ../monitoring/prometheus.yml
- system-architecture.md
- architecture-reference-register.md
- diagrams/01-executive-architecture.md
- diagrams/02-technical-components.md

The shared register preserves CMP, CAP, REL and TB identities.

Detailed payload movement belongs to Step 190D.

Detailed trust-boundary assessment belongs to Step 190F.

Final rendering, network diagram readability and cross-diagram
consistency acceptance remain pending.

No runtime assurance finding is closed by this document.
