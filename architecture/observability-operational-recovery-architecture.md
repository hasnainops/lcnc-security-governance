# LCNC Security Governance - Observability and Operational Recovery Architecture

## 1. Purpose and baseline

This document describes the implemented monitoring,
platform health, functional status, dependency failure,
maintenance and recoverability architecture.

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Architecture checkpoint:
359c455df51e69222817f8ef924beda1687ded47

STRIDE is the sole threat-modelling framework.

The seven operational views inherit the existing component,
capability, relationship and trust-boundary identities.

Operational monitoring primarily belongs to L2.

Host administration and runtime infrastructure belong
to L1, with applicable cross-layer responsibilities.

The document distinguishes implemented behavior,
historical observations and proposed operator procedures.

No additional runtime service is introduced.

## 2. OP-01 - Overall operational monitoring architecture

```mermaid
flowchart TD

    APIA["CMP-05 Governance API A"]
    APIB["CMP-11 Governance API B"]
    GW["CMP-17 Integration Gateway"]
    OPA["CMP-06 OPA"]

    PROM["CMP-08 Prometheus"]
    GRAF["CMP-19 Grafana"]

    HOST["Trusted host management boundary"]
    DOCKER["Docker runtime"]
    COLLECT["CAP-09 Host status collector"]
    SNAP[("Platform-status snapshot")]

    API["Governance API status processing"]
    FUNC["CAP-10 Functional probes"]
    ROUTE["CMP-12 API routing"]
    PORTAL["CMP-07 Governance Portal"]

    OPERATOR["Authorized platform operator"]
    MAINT["CAP-11 Credential maintenance"]
    VAULT["CMP-10 Vault"]

    PROM -->|"REL-27 Scrape"| APIA
    PROM -->|"REL-27 Scrape"| APIB
    PROM -->|"REL-28 Scrape"| GW
    PROM -->|"REL-29 Scrape"| OPA
    PROM -->|"REL-34 Self scrape"| PROM

    GRAF -->|"REL-30 Query"| PROM
    PROM -->|"Metrics results"| GRAF

    HOST --> COLLECT
    COLLECT -->|"REL-31 Inspect"| DOCKER
    COLLECT -->|"REL-32 Write"| SNAP
    API -->|"REL-43 Read"| SNAP

    FUNC -->|"REL-38 Inventory"| APIA
    FUNC -->|"REL-39 Inventory"| APIB
    FUNC -->|"REL-40 Inventory"| ROUTE
    FUNC -->|"REL-41 Inventory"| PORTAL
    FUNC -->|"REL-42 Policy scenarios"| OPA

    API --> FUNC
    FUNC -->|"Independent probe results"| API

    PORTAL -->|"Status requests"| ROUTE --> API
    API -->|"Status response"| ROUTE --> PORTAL

    SNAP -->|"Qualified snapshot contents"| API

    GRAF -.->|"Operational visibility"| OPERATOR
    PORTAL -.->|"Status visibility"| OPERATOR

    HOST --> MAINT
    MAINT -->|"REL-33"| VAULT

    OPERATOR -.->|"Controlled maintenance"| HOST
```

Prometheus initiates metrics scrapes.

Grafana initiates queries to Prometheus.

CAP-09 is a host collection and API-reading capability,
not an additional Compose service.

CAP-10 executes inside the applicable Governance API
replica, not as an independent monitoring container.

The API status-processing node represents capabilities
within CMP-05 and CMP-11.

It does not introduce another deployed API service.

The functional probes are initiated by the applicable
functional-status request.

They are not Prometheus scrape jobs or an independently
scheduled comprehensive end-to-end test suite.

The status snapshot and functional results are distinct
evidence contracts.

CAP-11 performs host-side credential maintenance.

There is no implemented monitoring-to-ML telemetry
pipeline or autonomous incident remediation controller.

### Operational visibility mechanisms

| Mechanism | Evidence provided |
|---|---|
| Prometheus | Instrumented metrics and scrape availability |
| Grafana | Visualization of applicable Prometheus data |
| Docker health | Container-specific health-check results |
| Platform snapshot | Bounded host-generated container observations |
| Functional probes | Selected inventory and policy functionality |
| PostgreSQL | Structured governance decisions and lifecycle evidence |
| Maintenance logs | Applicable scheduled or operator activity |

These mechanisms have distinct purposes.

None independently establishes complete platform health,
security effectiveness or disaster recoverability.

## 3. OP-02 - Prometheus and Grafana metrics architecture

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 70, "rankSpacing": 100}}}%%
flowchart LR

    subgraph TARGETS["Prometheus scrape targets"]

        A["CMP-05 API A metrics"]
        B["CMP-11 API B metrics"]
        GW["CMP-17 Gateway metrics"]
        OPA["CMP-06 OPA metrics"]
        SELF["CMP-08 own metrics endpoint"]

    end

    subgraph PROM["CMP-08 Prometheus"]

        P["Metrics scraper"]
        TSDB[("Internal time-series database")]
        QUERY["Prometheus query interface"]

    end

    G["CMP-19 Grafana"]
    USER["Operational dashboard viewer"]

    P <-->|"GET metrics / response"| A
    P <-->|"GET metrics / response"| B
    P <-->|"GET metrics / response"| GW
    P <-->|"GET metrics / response"| OPA

    P <-->|"Self scrape / response"| SELF

    P -->|"Store samples"| TSDB

    QUERY -->|"Read stored samples"| TSDB

    G <-->|"PromQL query / response"| QUERY

    USER -->|"View dashboards"| G

    classDef monitoring fill:#e0f2fe,stroke:#0369a1,color:#0c4a6e
    class P,QUERY,G monitoring

    classDef storage fill:#cffafe,stroke:#0891b2,color:#164e63
    class TSDB storage

    classDef target fill:#f8fafc,stroke:#64748b,color:#1e293b
    class A,B,GW,OPA,SELF target

    style TARGETS fill:#f8fafc,stroke:#cbd5e1
    style PROM fill:#f0f9ff,stroke:#7dd3fc
```

The bidirectional connections represent paired scrape
requests and metrics responses.

Prometheus initiates the scrape operations.

The own-metrics endpoint belongs to CMP-08 and is not
an additional deployed service.

The scrape-target grouping is a logical representation,
not a separate physical deployment boundary.

Grafana initiates PromQL queries and receives corresponding
responses.

The existing Integration Gateway dashboard-filter
discrepancy remains open for implementation remediation.

### Configured Prometheus target inventory

| Job | Target | Metrics path |
|---|---|---|
| governance-api | governance-api-a:8000 | /metrics |
| governance-api | governance-api-b:8000 | /metrics |
| opa | opa:8181 | /metrics |
| integration-gateway | integration-gateway:8005 | /metrics |
| prometheus | localhost:9090 | Default /metrics |

There are four jobs and five targets.

The configured scrape interval is five seconds.

The configured evaluation interval is five seconds.

An evaluation interval does not establish that alerting
rules or notification receivers are configured.

The stable Caddy API endpoint is not used as a substitute
for direct replica metrics scraping.

Historical inspection on November 25, 2026 recorded all
five targets as up.

That observation is not a current availability measurement.

### Exact committed Grafana dashboard

Dashboard title: LCNC Security Governance - Operational Overview.

Dashboard UID: lcnc-governance.

Configured refresh: five seconds.

Prometheus datasource: http://prometheus:9090.

Dashboard provisioning update interval: ten seconds.

| Panel | Type | Exact committed PromQL |
|---|---|---|
| Risk Assessments | stat | `sum(lcnc_risk_assessments_total)` |
| Policy Denies | stat | `sum(lcnc_policy_decisions_total{action="deny"}) or vector(0)` |
| Blocked | stat | `sum(lcnc_governance_outcomes_total{outcome="BLOCK"}) or vector(0)` |
| Auto Approved | stat | `sum(lcnc_governance_outcomes_total{outcome="AUTO_APPROVE"}) or vector(0)` |
| Risk Assessments by Level | bargauge | `sum by (level) (lcnc_risk_assessments_total)` |
| OPA Policy Decisions | bargauge | `sum by (action) (lcnc_policy_decisions_total)` |
| Average Governance Workflow Duration | stat | `sum(lcnc_governance_workflow_duration_seconds_sum) / sum(lcnc_governance_workflow_duration_seconds_count)` |
| Service Availability | bargauge | `up{instance=~"governance-api-a:8000\|governance-api-b:8000\|opa:8181\|localhost:9090"}` |

The expressions above are extracted from the tracked
Grafana dashboard JSON without executing PromQL.

### Metric interpretation

Governance API instrumentation includes risk assessments,
policy decisions, governance outcomes and workflow timing.

The Integration Gateway maintains transfer evaluation,
decision, DLP failure and rate-limiting metrics.

A Gateway evaluation ALLOW is not proof that an outbound
transfer was subsequently executed successfully.

A recorded AUTO_APPROVE outcome is not proof that native
publication occurred or every confirmation requirement
has been satisfied.

Metrics are process-local instrumented observations.

Counter resets can occur on process replacement or restart.

The metrics are not interchangeable with persisted
PostgreSQL audit and enforcement records.

Some dashboard expressions use zero-value fallbacks.

A displayed zero does not independently distinguish
absence of events from missing metric series.

The workflow timing calculation divides the sum of
observed workflow durations by the observation count.

The inspected expression contains no explicit zero-count
guard.

An empty or missing observation population requires
targeted dashboard behavior verification.

The proposed correction must distinguish unavailable
timing data from a genuinely observed zero duration.

It must not invent a successful timing observation.

The existing exact PromQL expression remains preserved
until an implementation change is separately accepted.

The inspected Service Availability expression filters
the Prometheus instance label using a regular expression.

Its configured alternatives include both API replicas,
OPA and Prometheus itself.

The integration-gateway:8005 instance is omitted.

This is a concrete dashboard coverage discrepancy:
five scrape targets are configured, but the expression
selects only four of those configured instances.

The exact committed expression is retained above.

The proposed remediation must reconcile the panel with
the intended complete target inventory and verify the
rendered dashboard against the applicable scrape results.

A missing target series must not be interpreted as a
healthy target.

The availability panel represents scrape availability,
not complete service business-function availability.

### Monitoring security boundaries

The local monitoring interfaces have scoped network
exposure but do not establish universal monitoring IAM.

The monitoring configuration does not establish a
complete incident notification, escalation or
automated remediation integration.

TM-16 and TM-24 remain subject to their existing
security limitations.

## 4. OP-03 - Docker health and platform status collection

```mermaid
flowchart TD

    SCHED["Host platform-status LaunchAgent"]
    COLLECT["CAP-09 Host collector"]

    CATALOG["Expected Compose service catalog"]
    STATE["Docker container inventory and selected state"]

    VALID{"Collection and catalog valid?"}
    BAD["Produce bounded unavailable observation"]
    GOOD["Produce normalized service snapshot"]

    WRITE["Attempt atomic snapshot replacement"]
    WRITEOK{"Snapshot published successfully?"}
    WRITEFAIL["No new successfully published snapshot"]

    SNAP[("Host-generated platform-status JSON")]

    REQUEST["GET status platform"]
    READ["Governance API reads mounted snapshot"]

    READOK{"Snapshot readable and within size limit?"}
    SCHEMA{"Valid schema and non-future timestamp?"}

    MISSING["Unavailable observation"]
    COLLECTOK{"Collection result successful?"}
    SERVICEOK{"Service entries satisfy validation contract?"}

    AGE{"Observation age at most 30 seconds?"}
    STALE["Stale historical observation"]
    CURRENT["Current observation"]

    RESPONSE["Return qualified status and service summary"]
    PORTAL["Portal platform overview"]

    SCHED --> COLLECT
    CATALOG --> COLLECT
    COLLECT -->|"Inspect runtime"| STATE
    STATE --> VALID

    VALID -->|"No"| BAD --> WRITE
    VALID -->|"Yes"| GOOD --> WRITE

    WRITE --> WRITEOK

    WRITEOK -->|"Yes"| SNAP
    WRITEOK -->|"No"| WRITEFAIL

    WRITEFAIL -.->|"Previous snapshot may remain"| SNAP

    REQUEST --> READ
    SNAP -->|"Available snapshot contents"| READ

    READ --> READOK

    READOK -->|"No"| MISSING
    READOK -->|"Yes"| SCHEMA

    SCHEMA -->|"No"| MISSING
    SCHEMA -->|"Yes"| COLLECTOK

    COLLECTOK -->|"No or invalid"| MISSING
    COLLECTOK -->|"Yes"| SERVICEOK

    SERVICEOK -->|"No"| MISSING
    SERVICEOK -->|"Yes"| AGE

    AGE -->|"No"| STALE
    AGE -->|"Yes"| CURRENT

    MISSING --> RESPONSE
    STALE --> RESPONSE
    CURRENT --> RESPONSE

    RESPONSE --> PORTAL
```

### Exact platform service inventory

- governance-portal
- appsmith
- appsmith-proxy
- discovery
- enterprise-discovery
- governance-api
- governance-api-a
- governance-api-b
- risk-engine
- ml-analytics
- security-scanner
- opa
- governance-automation
- integration-gateway
- dlp-engine
- postgres
- vault
- prometheus
- grafana
- sonarqube

The service inventory is extracted from the committed
platform-status source.

The collector reconciles the expected service catalog
with observed Docker container state.

It uses bounded subprocess execution and selected
container inspection fields.

The collector does not need to return container
environment variables or reusable credentials.

The applicable snapshot is consumed at:

/run/observability/platform-status.json

The API consumes a read-only mounted filesystem snapshot.

The API does not require direct Docker-socket access for
this status capability.

Snapshot publication uses atomic replacement.

This reduces partially written document exposure.

A failed publication cannot establish a new current
observation.

The previous successfully published snapshot may remain
available until its freshness boundary is exceeded.

Snapshot freshness describes the age of an observation.

It does not guarantee that the underlying runtime state
has remained unchanged since collection.

The reader separately checks schema, timestamp,
collection result and applicable service entry validity.

A valid unavailable collection result is not equivalent
to a successful service-state observation.

It does not provide cryptographic authenticity against
a privileged host operator.

### Snapshot validation contract

| Property | Configured or implemented boundary |
|---|---|
| Schema version | 1 |
| Maximum snapshot size | 128 KiB |
| Freshness threshold | 30 seconds |
| Missing snapshot | Unavailable |
| Unreadable snapshot | Unavailable |
| Invalid snapshot | Unavailable |
| Future observation timestamp | Unavailable |
| Valid collection failure | Unavailable with bounded reason |
| Valid but old snapshot | Stale |
| Valid fresh observation | Current |

A stale snapshot may contain historical container states.

Those states must not be represented as current
verified health.

The platform-status route attaches observation status
to the returned service entries.

Functional availability remains a separate observation.

The platform-status implementation initializes the
functional-check fields as not_configured.

Actual functional observations are obtained through
the separate functional-status capability.

A current platform snapshot can contain unhealthy,
stopped or otherwise non-healthy services.

Current is an observation freshness classification,
not a health verdict.

### Docker health interpretation

Container lifecycle state and health-check state
are separate properties.

A container can be running while reporting unhealthy,
starting or no configured health check.

Different health checks have different depth.

Some check HTTP responsiveness or local process state.

Governance Automation and Enterprise Discovery use
applicable database connectivity checks.

A successful database connectivity check is not
complete approval or discovery workflow verification.

ML Analytics health and model metadata availability
do not independently establish successful inference.

The historical inspection recorded twenty healthy
containers with zero observed restarts, failing health
streaks and OOM-killed states at that inspection.

This is point-in-time evidence, not a guarantee of
continuous availability.

### Host collector dependency

The platform-status collector depends on the local
host, Docker availability and its scheduler.

The historical LaunchAgent inspection recorded an
active persistent platform-status process.

It is not a multi-host monitoring collector.

Host failure can prevent both new collection and
availability of the local application stack.

## 5. OP-04 - Functional availability and policy probes

```mermaid
flowchart TD

    VIEW["Portal functional overview"]
    ROUTE["CMP-12 Stable API routing"]
    API["Applicable Governance API replica"]
    PROBE["CAP-10 Concurrent bounded probes"]

    A["CMP-05 Direct replica A inventory"]
    B["CMP-11 Direct replica B inventory"]
    C["CMP-12 Stable endpoint inventory"]
    D["CMP-07 Portal proxied inventory"]
    O["CMP-06 Synthetic OPA policy scenarios"]

    INV{"Individual inventory response valid?"}
    OPAOK{"Applicable policy scenarios successful?"}

    IPASS["Individual inventory check passed"]
    IFAIL["Individual bounded inventory failure"]

    OPASS["OPA functional check passed"]
    OFAIL["Bounded OPA functional failure"]

    RESULTS["Collect five independent check results"]
    RESPONSE["Return qualified functional observations"]

    VIEW --> ROUTE --> API --> PROBE

    PROBE --> A
    PROBE --> B
    PROBE --> C
    PROBE --> D
    PROBE --> O

    A --> INV
    B --> INV
    C --> INV
    D --> INV

    INV -->|"Yes for individual check"| IPASS
    INV -->|"No for individual check"| IFAIL

    O --> OPAOK

    OPAOK -->|"Yes"| OPASS
    OPAOK -->|"No"| OFAIL

    IPASS --> RESULTS
    IFAIL --> RESULTS
    OPASS --> RESULTS
    OFAIL --> RESULTS

    RESULTS --> RESPONSE
    RESPONSE --> VIEW
```

The inventory validation contract applies independently
to each of the four inventory responses.

The OPA check applies its separate synthetic policy
evaluation contract.

A passed inventory check cannot override a failed
OPA check or another failed inventory check.

The response retains the independent results.

The response is not a universal platform acceptance
decision.

### Exact functional target inventory

| Functional target | Configured endpoint |
|---|---|
| governance-api-a | `http://governance-api-a:8000/applications` |
| governance-api-b | `http://governance-api-b:8000/applications` |
| governance-api | `http://governance-api:8000/applications` |
| governance-portal | `http://governance-portal:8080/api/applications` |
| OPA | Separate bounded policy evaluation probe |

The functional collector launches its applicable checks
concurrently.

The collector uses bounded internal HTTP requests and
returns summarized results.

The configured freshness threshold does not establish
a continuously running independent functional monitor.

If the status API or its routing path is unavailable,
the Portal may be unable to obtain a fresh functional
observation at all.

Successful retrieval of the status response does not
mean that every reported check passed.

The configured HTTP timeout is three seconds.

Inventory responses are bounded to two MiB.

The client does not follow redirects or use environment
HTTP proxy configuration.

The inventory probe requires a successful response
with a valid application-list structure.

Application identifiers must be valid and unique UUIDs.

Applicable application names must satisfy the implemented
inventory contract.

An empty inventory can be valid.

The probe returns application count and summarized
status rather than returning the complete records.

A passed inventory probe does not establish that the
returned inventory is complete or semantically correct.

### OPA functional scenarios

The separate OPA probe exercises bounded access and
application-policy evaluation scenarios.

Historical inspection identified six synthetic cases,
including permitted internal access, prohibited external
integration and applicable temporary privilege decisions.

The probe verifies its expected policy response contract.

It does not create a real JIT grant or execute a real
privileged application action.

Policy availability and correct synthetic evaluation
are not complete authorization enforcement acceptance.

### Operational API boundaries

| Method | Endpoint | Responsibility |
|---|---|---|
| GET | /status/platform | Read validated host snapshot |
| GET | /status/functional | Run bounded functional probes |

The applicable routes use Cache-Control: no-store.

The functional route returns a set of current probe
observations rather than durable acceptance evidence.

The response includes a thirty-second freshness contract.

These routes do not themselves establish dedicated
operator authentication.

The probe results must not expose raw upstream response
bodies, credential values or detailed exception content.

The local Portal presents these results as separate
platform and functional observations.

## 6. OP-05 - Dependency failure and security enforcement

```mermaid
flowchart TD

    OP["Applicable governance or protected operation"]
    DEP["Invoke applicable dependency"]
    VALID{"Valid applicable evidence returned?"}

    REQUIRED{"Mandatory dependency for this operation?"}
    ERROR["Required evaluation or operation unsuccessful"]
    UNKNOWN["Retain unavailable or incomplete evidence"]
    QUALIFY["Apply operation-specific review or freshness safeguards"]

    POLICY{"Applicable decision or evidence permits progression?"}
    DENIED["Explicit policy denial or failed control"]
    NEXT["Continue remaining applicable checks"]

    STATE["Preserve applicable persisted state and evidence"]
    DIAG["Bounded diagnostic information"]

    RETRYOK{"Recovery established and retry safe?"}
    HOLD["Retain failure or uncertain state for investigation"]
    RETRY["Re-evaluate current evidence and authorization"]

    OP --> DEP --> VALID

    VALID -->|"No"| REQUIRED

    REQUIRED -->|"Yes"| ERROR
    REQUIRED -->|"No"| UNKNOWN --> QUALIFY

    QUALIFY --> POLICY

    VALID -->|"Yes"| POLICY

    POLICY -->|"No"| DENIED
    POLICY -->|"Yes"| NEXT

    ERROR --> STATE
    ERROR --> DIAG

    DIAG -.-> RETRYOK

    RETRYOK -->|"No"| HOLD
    RETRYOK -->|"Yes"| RETRY

    RETRY -.-> OP
```

The diagram describes operation-specific failure
responsibilities.

It is not a claim that every dependency has an identical
failure response, retry policy or database transaction.

A valid policy denial must not be confused with failure
to obtain a policy decision.

An unavailable advisory assessment must not be
converted into an invented successful assessment.

Applicable automatic-governance safeguards can require
additional review when supporting evidence is incomplete.

Mandatory authorization, inspection and persistence
requirements remain independently applicable.

Dependency recovery does not override an explicit
policy denial.

The diagram represents logical failure treatment.

Exact HTTP responses, database transactions and
state transitions remain operation-specific.

### Dependency failure matrix

| Dependency | Scoped consequence | Recovery or assurance boundary |
|---|---|---|
| CMP-01 Appsmith | Fresh source observation cannot be established | Restore source access and rediscover |
| CMP-02 Discovery | Continuous observation interrupted | Verify worker recovery and fresh evidence |
| CMP-04 ML Analytics | Applicable assessment unavailable or pending | Restore inference without fabricating output |
| CMP-09 Security Scanner | Scan failure cannot establish clean assessment | Repeat applicable scan after recovery |
| CMP-15 Risk Engine | Required risk assessment unavailable | Restore valid deterministic assessment |
| CMP-06 OPA | Mandatory authorization cannot obtain valid permission | Restore policy service and re-evaluate |
| CMP-18 DLP Engine | Required inspection failure prevents protected send | Restore inspection and validate request again |
| CMP-17 Gateway | Invalid or unavailable evaluation prevents controlled send | Restore valid transfer evaluation |
| CMP-10 Vault | New identity verification or credential issuance may fail | Follow applicable credential recovery contract |
| CMP-03 PostgreSQL | Required state retrieval or persistence fails | Restore connectivity and validate state |
| CMP-16 Governance Automation | Routing, review or grant operation may fail | Inspect applicable persisted lifecycle state |
| CMP-12 API Caddy | Stable API and preflight access may fail | Restore routing and verify selected functions |
| CMP-05 or CMP-11 | One replica may become unavailable | Verify remaining backend and affected operations |
| CAP-06 Training assignment | Automatic path cannot claim successful routing | Reconcile stale decision and assignment state |
| CAP-09 Snapshot | Current platform status unavailable or stale | Restore collector and verify fresh snapshot |
| CMP-08 Prometheus | Metrics collection and queries affected | Restore metrics service and scrape coverage |
| CMP-19 Grafana | Metrics visualization affected | Restore visualization and datasource access |

### Security enforcement failure boundaries

Mandatory OPA failure cannot authorize a protected
operation merely because a previous decision allowed it.

Existing persisted state requires its applicable
freshness and invalidation checks.

DLP or Gateway inspection failure cannot be treated
as successful controlled forwarding.

Missing ML evidence is not a negative anomaly finding.

Missing scanner evidence is not a passed scan.

Credential service failure does not necessarily invalidate
all previously issued credentials immediately.

Cached credential validity and static fallback paths
remain workload-specific.

### Transaction and receipt boundaries

A governance decision may already be committed before
training assignment or approval routing fails.

An HTTP response failure does not prove that no database
transaction committed.

Likewise, a failed outbound request does not always
establish that the receiver processed no data.

Recovery must distinguish known rejection, completed
operation and uncertain delivery.

A retry of a state-changing or externally visible
operation requires operation-specific safety assessment.

For a previously committed operation, reconcile the
persisted state before attempting an additional write.

For uncertain external delivery, do not assume that
automatic repetition is safe.

The current architecture does not establish universal
exactly-once execution or automatic idempotent recovery.

TM-21's original constraint mismatch is corrected in source
and migration 029. Final runtime migration and receipt persistence
remain to be verified.

The final destination check prevents the unsafe send.

Successful rejection and successful receipt persistence
are separate assurance requirements.

No runtime closure is claimed here.

## 7. OP-06 - Maintenance and controlled operational recovery

```mermaid
flowchart TD

    OBSERVE["Metrics, health or functional failure observed"]
    TRIAGE["Operator identifies affected dependency and scope"]

    CLASSIFY{"Applicable failure category"}

    PROCESS["Stopped or exited container"]
    HEALTH["Running but unhealthy container"]
    CRED["Credential or authentication failure"]
    DATA["Persistence or data integrity concern"]
    APP["Application, policy or routing failure"]

    RESTART["Inspect restart policy and safe recovery options"]
    DIAGNOSE["Inspect health failure and underlying dependency"]
    VAULT["Assess applicable IAM-06 credential recovery options"]
    PRESERVE["Preserve state and assess restore requirement"]
    CORRECT["Prepare applicable controlled correction"]

    DECISION{"Recovery action explicitly authorized?"}
    HOLD["Retain state and await authorized action"]
    ACTION["Apply narrow authorized recovery action"]

    HEALTHCHECK["Verify affected health and dependency state"]
    FUNCTION["Verify applicable business function and security behavior"]
    EVIDENCE["Verify persistence and operation-specific evidence"]

    OK{"All applicable recovery checks passed?"}

    FAIL["Recovery unsuccessful; retain failure and reassess"]
    PASS["Retain successful scoped recovery evidence"]

    OBSERVE --> TRIAGE --> CLASSIFY

    CLASSIFY -->|"Process exit"| PROCESS --> RESTART
    CLASSIFY -->|"Unhealthy"| HEALTH --> DIAGNOSE
    CLASSIFY -->|"Credential"| CRED --> VAULT
    CLASSIFY -->|"Data"| DATA --> PRESERVE
    CLASSIFY -->|"Application"| APP --> CORRECT

    RESTART --> DECISION
    DIAGNOSE --> DECISION
    VAULT --> DECISION
    PRESERVE --> DECISION
    CORRECT --> DECISION

    DECISION -->|"No"| HOLD
    DECISION -->|"Yes"| ACTION

    ACTION --> HEALTHCHECK --> FUNCTION --> EVIDENCE --> OK

    OK -->|"No"| FAIL
    FAIL -.-> TRIAGE

    OK -->|"Yes"| PASS
```

This is an operator recovery procedure.

It is not an implemented automated remediation
or self-healing controller.

### Container restart behavior

The previously inspected services use the
unless-stopped restart policy.

A restart policy responds to applicable process exit
and daemon lifecycle conditions.

An unhealthy health-check result alone does not
cause Docker Compose to restart a running container.

A restart does not correct every configuration,
dependency or data integrity problem.

An existing-container restart and recreation from an
image reference are different operations.

The accepted local image-reference reconciliation must
remain applicable to any proposed recovery procedure.

A general Compose startup command can introduce
additional deployment effects depending on the current
configuration and container state.

The operator must not assume that recovery requires
an image pull, build or database replacement.

Before recovery, the operator must distinguish an
existing-container restart from image recreation,
rebuilding, upgrading or database restoration.

### Credential maintenance

The local credential-maintenance LaunchAgent uses
a 300-second interval.

The historical inspection recorded RunAtLoad enabled,
rotation enabled and 2340 scheduler runs with the
last observed exit code zero.

This does not mean that 2340 credential rotations
were performed.

A successful scheduled process exit is not proof
that every affected business function recovered.

IAM-06 defines the applicable credential replacement,
renewal, revocation and recovery boundaries.

The local scheduler depends on host and user-session
availability.

The implementation does not establish distributed
credential lifecycle recovery.

### Background worker visibility

The inspected Governance Automation implementation
includes periodic approval escalation and JIT expiry
workers.

The applicable worker intervals are thirty seconds.

These are configured worker intervals rather than
guaranteed lifecycle transition deadlines.

The workers contain exception-handling paths that can
suppress failures.

A healthy service endpoint does not independently
establish successful execution of each background cycle.

JIT active-grant expiry predicates remain important
even when the expiry worker is delayed.

The implementation does not establish complete worker
failure instrumentation or reliable failure notification.

The retained source-level concern is that exception
suppression can obscure failed escalation or expiry
processing cycles.

The proposed remediation should introduce bounded,
credential-free diagnostic evidence and appropriate
worker outcome visibility.

Failure reporting must not expose bearer credentials,
database secrets or sensitive application payloads.

Acceptance must distinguish:

- Successful worker cycle.
- Failed dependency operation.
- Failed worker cycle.
- Subsequent successful processing after recovery.
- Correct approval and privilege lifecycle state.

Any new monitoring must avoid reporting failed
processing as successful processing.

These are proposed remediation requirements, not
already implemented worker instrumentation.

Training overdue-state refresh does not establish
an independent guaranteed training scheduler.

Retain worker failure visibility and lifecycle
processing for final operational assurance.

### Recovery verification requirements

A recovery operation must be evaluated against the
specific failed capability.

A container restart is not sufficient acceptance evidence.

A successful health check must be accompanied by
applicable functional and security verification.

Failed mandatory recovery or acceptance checks require
investigation, remediation and successful revalidation.

The failure paths remain part of the operational design.

## 8. OP-07 - Availability, resilience and backup recovery

```mermaid
flowchart TD

    CLIENT["Appsmith proxy or Portal"]
    CADDY["CMP-12 Health-aware API Caddy"]
    A["CMP-05 Governance API A"]
    B["CMP-11 Governance API B"]

    DB[("CMP-03 Shared PostgreSQL")]
    VAULT["CMP-10 Shared Vault"]
    OPA["CMP-06 Shared OPA"]
    HOST["Single local host and Docker runtime"]

    BACKUP[("Historical database backup")]
    MANIFEST[("Deployment and rollback evidence")]

    RESTORE["Proposed isolated restore verification"]
    AUTH{"Isolated restoration authorized and environment ready?"}
    HOLD["Restoration assurance pending"]
    ISOLATED["Restore into separate protected environment"]
    CHECK{"Restore, integrity and applicable function checks successful?"}
    FAIL["Restore assurance incomplete"]
    PASS["Retain verified restoration evidence"]

    CLIENT --> CADDY
    CADDY -->|"Eligible backend A"| A
    CADDY -->|"Eligible backend B"| B

    A --> DB
    B --> DB

    A --> VAULT
    B --> VAULT

    A --> OPA
    B --> OPA

    HOST -.-> CADDY
    HOST -.-> A
    HOST -.-> B
    HOST -.-> DB
    HOST -.-> VAULT
    HOST -.-> OPA

    DB -.->|"Historical backup creation"| BACKUP

    BACKUP -.-> RESTORE
    MANIFEST -.-> RESTORE

    RESTORE --> AUTH

    AUTH -->|"No"| HOLD
    AUTH -->|"Yes"| ISOLATED --> CHECK

    CHECK -->|"No"| FAIL
    CHECK -->|"Yes"| PASS

    FAIL -.->|"Investigate and reassess"| RESTORE
```

The backup and restore portion distinguishes recorded
backup evidence from proposed verification.

It does not depict an implemented automatic backup
or failover service.

### API redundancy configuration

| Caddy setting | Inspected value |
|---|---|
| Load-balancing policy | round_robin |
| Health endpoint | /health |
| Active health interval | 2 seconds |
| Health timeout | 2 seconds |
| Passive failure duration | 10 seconds |
| Maximum failures | 1 |
| Load-balancer try duration | 5 seconds |
| Retry interval | 250 milliseconds |

The two API replicas support scoped local redundancy.

If one backend becomes unavailable, the routing layer
may use the remaining eligible backend.

The scoped failover acceptance must separately verify
the direct replica observations, the stable Caddy
endpoint and the Portal-proxied inventory path.

It must establish the intended behavior while one
replica is unavailable and after that replica returns.

A successful stable-endpoint response alone does not
prove that both replicas are functioning.

A backend health check does not establish successful
execution of every state-changing governance operation.

Any failure simulation must be separately authorized
and preserve the operational image and data boundaries.

The configuration does not establish measured failover
times, transparent retry safety for every request or
zero interruption of all application operations.

Both replicas depend on shared stateful and routing
components.

The single host remains a shared failure domain.

The system does not establish multi-host high availability,
database replication or automatic regional failover.

### Historical backup and rollback evidence

The retained LO6 rollout included a PostgreSQL
custom-format backup and deployment rollback artifacts.

Previously inspected local artifact:

.git/cr002-lo6-operational-rollout/before-lo6-rollout.dump

Recorded size:

5228115 bytes

Recorded SHA-256:

2cb5d14c3a915f5f12555dedc177d5cb17e9484731322b59753f156a34fc8d12

The previous inspection confirmed the custom-format
header and retained checksum.

The rollout also retained the backup catalog,
deployment Compose fragment, rollback Compose fragment
and rollout manifest.

These artifacts were inspected previously.

Their current existence and integrity are not newly
verified by this documentation step.

The backup may contain sensitive governance data and
must remain within its protected local storage boundary.

The local artifact must not be committed to Git
or included in a public release.

### Backup versus restoration

Backup creation is not a verified restoration.

A checksum confirms correspondence to recorded bytes.

It does not independently prove that all objects can
be restored or that the restored application functions.

A governance PostgreSQL backup does not automatically
include Appsmith internal persistence, Vault state,
Prometheus history or every required runtime artifact.

### Proposed restoration acceptance

Before claiming database recoverability, perform the
applicable isolated restoration verification.

The verification must establish:

1. Backup availability and integrity.
2. Compatible PostgreSQL restoration environment.
3. Successful restoration without modifying the live database.
4. Applicable schema and constraint reconciliation.
5. Applicable governance data integrity checks.
6. Verified functional and security operations.
7. Protected handling and cleanup of restored sensitive data.
8. Retained restoration result and limitations.

These are proposed acceptance requirements, not completed
restoration steps.

No destructive restoration into the live operational
database is authorized by this document.

The isolated restoration must use a separate database
instance or equivalently isolated database environment.

Database roles, ownership, extensions and applicable
schema dependencies must be reconciled as necessary.

Historical backup contents must be handled as sensitive.

The old backup's expected schema and data state must
be interpreted at its own creation checkpoint.

Differences from the current live database are not
automatically restoration defects.

Applicable migration and functional compatibility
requirements must be evaluated separately.

Restoration acceptance must not accidentally reconnect
test workers to operational applications, production
receivers or live governance state.

Successful restoration does not independently establish
recovery of the entire Compose environment.

### Recovery objectives

No measured recovery time objective or recovery
point objective has been established for the entire MVP.

The existing configuration must not be presented as
an enterprise disaster recovery SLA.

## 9. Operational relationship traceability

| Relationship | Operational responsibility |
|---|---|
| REL-27 | Prometheus direct API replica scraping |
| REL-28 | Prometheus Gateway metrics scraping |
| REL-29 | Prometheus OPA metrics scraping |
| REL-30 | Grafana metrics queries |
| REL-31 | Host collector Docker state inspection |
| REL-32 | Host-generated snapshot publication |
| REL-33 | Host credential-maintenance interaction with Vault |
| REL-34 | Prometheus self-metrics scraping |
| REL-38 | Direct API A functional inventory probe |
| REL-39 | Direct API B functional inventory probe |
| REL-40 | Stable API functional inventory probe |
| REL-41 | Portal proxied inventory probe |
| REL-42 | OPA functional policy probe |
| REL-43 | API snapshot consumption |

Request arrows represent the initiating component.

Responses are distinct from request initiation.

The operational views do not establish additional
physical network dependencies beyond the implementation.

## 10. Trust-boundary and STRIDE traceability

| Boundary | Operational significance |
|---|---|
| TB-01 | Operator and user-facing monitoring access |
| TB-03 | API routing, probes and mandatory service decisions |
| TB-04 | Credential availability and maintenance |
| TB-05 | Persistence, backup and restoration |
| TB-07 | Controlled-transfer dependency failures |
| TB-08 | Approval and temporary privilege lifecycle |
| TB-09 | Runtime artifact provenance |
| TB-10 | Trusted host, Docker and operational collector |

| Threat | Operational architecture treatment |
|---|---|
| TM-02 | Protected maintenance credential handling |
| TM-12 | Fail-closed mandatory transfer inspection |
| TM-13 | Mandatory policy availability and failure |
| TM-15 | Structured evidence and protected backup handling |
| TM-16 | Monitoring information exposure |
| TM-19 | Credential service and database identity |
| TM-21 | Source corrected; final migration and receipt verification outstanding |
| TM-24 | Internal transport limitations |
| TM-25 | Trusted host administration |
| TM-26 | Snapshot schema, freshness and qualified health |
| TM-27 | Shared dependency and recoverability limitations |
| TM-28 | Runtime image provenance |
| TM-30 | Background privilege lifecycle and concurrency |

These mappings retain the authoritative threat-model
coverage classifications.

No new threat acceptance is established.

## 11. Outstanding operational assurance

| Concern | Required treatment |
|---|---|
| Dashboard target coverage | Reconcile the target-health filter with the complete configured scrape inventory |
| Background worker failure visibility | Assess exception handling and applicable failure reporting |
| Workflow duration metrics | Assess empty observation and missing-series behavior |
| API replica recovery | Verify scoped routing and recovery without overstating HA |
| Snapshot and collector recovery | Verify stale, unavailable and recovered observations |
| Credential maintenance | Distinguish successful execution from demonstrated recovery |
| Backup restoration | Perform protected isolated restore acceptance |
| Portable deployment provenance | Retain ARC-I32 and related packaging concerns |
| Outstanding image upgrades | Assess and validate applicable changes |
| TM-21 | Verify migration 029 and final receipt persistence |
| Training ownership-change lifecycle | Confirm current-owner training-gate correctness |

These items are assurance requirements or existing
limitations, not newly demonstrated runtime failures.

The following classifications govern subsequent work:

| Item | Current classification | Required closure evidence |
|---|---|---|
| Integration Gateway dashboard omission | Confirmed static configuration discrepancy | Corrected query and verified target visibility |
| Workflow timing empty population | Source-level concern | Targeted metric behavior verification and applicable correction |
| Suppressed worker exceptions | Confirmed source-level visibility limitation | Failed-cycle visibility and successful recovery evidence |
| API replica recovery | Acceptance evidence gap | Controlled failover and recovery verification |
| Snapshot collector recovery | Acceptance evidence gap | Unavailable, stale and recovered observation verification |
| Credential recovery | Scoped historical evidence; remaining assurance | Applicable credential and functional recovery verification |
| PostgreSQL restoration | Acceptance evidence gap | Successful isolated restore and integrity evidence |
| TM-21 | Source corrected; deployment unverified | Verify migration 029 and final receipt persistence |
| Current-owner training lifecycle | Open suspected lifecycle defect | Ownership-change and approval-gate regression |
| Portable artifact provenance | Outstanding supply-chain assurance | Applicable reproducible packaging and identity verification |
| Six image upgrade candidates | Outstanding maintenance assessment | Compatibility, vulnerability and accepted-version evidence |

An outstanding assurance item is not closed by
writing a diagram or passing documentation checks.

Step 192 consolidates and assesses outstanding concerns.

Step 193 performs applicable implementation remediation
and retains successful regression evidence.

Step 194 requires successful mandatory MVP acceptance
before the final freeze.

Production extensions must remain distinct from defects
within the required MVP scope.

No implementation defect or acceptance gap is closed
by this document.

Confirmed defects affecting mandatory MVP acceptance
must be remediated and successfully revalidated before
the final architecture and MVP freeze.

Negative security tests must continue to demonstrate
the intended rejection and failure behavior.

## 12. Learning-objective traceability

| Objective | Operational architecture contribution |
|---|---|
| LO1 | Discovery continuity and availability of assessment dependencies |
| LO2 | Evidence freshness, policy evaluation and enforcement failures |
| LO3 | Governance outcome metrics, approval routing and escalation |
| LO4 | Access evaluation, DLP failures and temporary privilege lifecycle |
| LO5 | Credential maintenance, runtime provenance and controlled recovery |
| LO6 | Training assignment, persistence and enablement failure boundaries |

Operational monitoring is cross-cutting.

It does not supersede the scoped learning-objective
acceptance and evidence records.

## 13. Design justification

Separate metrics, platform and functional observations
reduce reliance on a single simplistic health signal.

Direct API replica metrics provide visibility that
would be hidden by aggregated stable-endpoint scraping.

A host-generated status snapshot avoids exposing the
Docker socket to Governance API for platform monitoring.

Bounded functional probes reduce data exposure and
distinguish service state from selected functionality.

Credential maintenance reduces operational interruption
from applicable credential lifecycle conditions.

Local replica redundancy improves resilience against
some individual API process failures.

These controls introduce additional configuration,
maintenance and dependency responsibilities.

The current architecture does not establish a complete
AIOps, SIEM, automated incident response, enterprise HA
or disaster recovery platform.

## 14. Exact source provenance

| Tracked source | SHA-256 |
|---|---|
| `compliance/evidence/ARC-F21-discovery-runtime-remediation.md` | `75b94a35f8d963abe57be8a67cf45bab9cc59b1cc131cef2d87d59c658e3f6d3` |
| `compliance/evidence/ARC-I31-I32-image-reconciliation.md` | `bb454af424040dfcdf0d9a76e09eb8cbe98f664b4fd255b46d9df787b7706900` |
| `compliance/evidence/CR-002-LO6-training-enablement-acceptance.md` | `193f767fbf8e9896374a1e64588f69177ce8d4ef42dd697fa1af91301b35795d` |
| `compliance/evidence/lo6-operational-acceptance-receipt.json` | `84db22b0a48a8af25e9572c44f64372ce423dbbd08c81b975a14f90ff9bf6763` |
| `discovery/discovery_health.py` | `6d501c76ba963404f327bd4ffc213645a00044013ced5c4fb0cd8c8a08ae10c0` |
| `docker-compose.override.yml` | `cc45f2bae4f7a989c3370b5a2cc4162a71c482e90f67948cbc0edb36c7a810c0` |
| `docker-compose.yml` | `1801b355efcd162f195e098431d039abac14ec5f46f8afa31237d46ef3be95c0` |
| `docs/runbooks/credential-maintenance.md` | `b47909fd688e6b2f92a9d009f8eb89b8da012ac1e23b403d9214717921ecfdd6` |
| `docs/runbooks/platform-status-launchagent.md` | `311aece2c453e1145f83a00988e9958f76255466cea59f276dd3a05c1937f4bd` |
| `docs/runbooks/unified-security-governance-status.md` | `43597ec1a0df1ac014936035bf660a460c3732830d131fd33ab24b7df8acd2ea` |
| `governance-api/app/automatic_governance.py` | `47d801a712633dfd1aa4448cf50fdca64a02b09ecad03e3aeb1a7adddceedf81` |
| `governance-api/app/functional_status.py` | `0044e17472eec62aedc93e783b79a4b865655d69f518a671f58a30019d03eadb` |
| `governance-api/app/integration.py` | `4bb25d1f870c5ed035cbd69918858fd78f003981789226df34f12630dc13f6b5` |
| `governance-api/app/main.py` | `d84757166d01a98721db847ea4486a825917b83539dcd2033df85070e3805008` |
| `governance-api/app/metrics.py` | `3a3b10b49433bed13f6e121f3b2c6cc2d496d3a65c2f7eed05e44d68c595c9c0` |
| `governance-api/app/opa_functional.py` | `952ad8d35db47b9b1dd2c1839e124888794d5cd0b26179cf5bb3c5e9ca38fefe` |
| `governance-api/app/platform_status.py` | `dec559e6b0e3a9a0afa4082506910fe960ea5001bca0d43e36d7828e1150c133` |
| `governance-api/app/status_routes.py` | `2a3523b2069455aa1da90aeba72ce94f36c88b2a62508cec963d32d0451e2cdb` |
| `governance-api/app/workflow.py` | `468f068fcdcced2133f08b22dafbdf9bdc112a42c04dacafe283001aaf85c350` |
| `governance-automation/app/jit.py` | `58accac7e2d903013c1e090f7fcb66bb0f091058e5823720a8974ac83bc0cb5a` |
| `governance-automation/app/main.py` | `dd74fb5e11846877263b966437ef91416bc662eea033e25f7af1b319cb5d96d1` |
| `governance-portal/functional-overview.js` | `15d9032fd637dbf4978cb80db761ee8705954f399b12371361042239e64d2901` |
| `governance-portal/nginx.conf` | `f88b6eece676ad3d4283eae69e7c2e527c3ecf8df851d5902ff9a0e54aafd6f5` |
| `governance-portal/platform-overview.js` | `818ce301049f4fbd034e17ea4706311e4cad52c52cf765aef0a68efe881a7e62` |
| `governance/change-management/CR-001-appsmith-proxy-health.md` | `4a2d2d775ed2bd2be5c376deea210f18c7f2a01f48f88e3a01968e875510c5ee` |
| `governance/change-management/CR-001-discovery-health.md` | `48636784c1bedbc01d1b1526879318689808ce35a3b350e1ad63f24acc3a06c0` |
| `governance/change-management/CR-001-grafana-health.md` | `3c7ed2dffc05fd2840b60ad73dabfc8e48e6681a5b81bd626828945846d6f02c` |
| `governance/change-management/CR-001-opa-health.md` | `712f0c8154f335c92aac2fdc83e74e0a9587e7329e55e538745a84e2c8eed27b` |
| `governance/change-management/CR-001-prometheus-health.md` | `f99fdba912942d3454148cadfb1d88af4df96b9cd37e2513ef24604ef5e37baf` |
| `governance/change-management/CR-001-sonarqube-health.md` | `8b995d762226f0022cc0d22bbc733a0e855bc5610e79da01450bffa80bb1b5e3` |
| `governance/change-management/CR-002-automation-credential-recovery.md` | `84909543a67d1319135e8f5b182345adc30d98dbf8b81af15d458935593cd0ae` |
| `integration-gateway/app/main.py` | `1e157897b85d39341ca0b7fef1bb120b903e8df366345cf3bf243c7aa1e34e4b` |
| `monitoring/grafana/dashboards/lcnc-governance.json` | `f39b970b4f5a5f6c40247281dd21872d27aee3a35811582d54baacbb8c26b46d` |
| `monitoring/grafana/provisioning/dashboards/dashboards.yml` | `49934390de821bc4accd234d54f334d4d24a00c189023d0bd386b48a41f72884` |
| `monitoring/grafana/provisioning/datasources/prometheus.yml` | `72305a9fded6b40fe740ec82dac495f006990e6e37de754d1fcd01d93da4834a` |
| `monitoring/prometheus.yml` | `c472f9bcc1dfbf2f600ac0a6623fd642ec4a5ff3b3dbc6d8fb9e1b422c2f9c6e` |
| `scripts/collect-platform-status.py` | `a87a82077ce1673c6426a9ad95d6410a593ddcfc1914c7b3e06758e95b02db07` |
| `scripts/install-credential-maintenance-launchagent.py` | `30e7f8f2e5087410d7c9e5021719f9a5f73a6e6e0704dfd6739a7ea0ac3ca4cb` |
| `scripts/install-platform-status-launchagent.py` | `9600b6ecfca94f219463f89f9dda017fdeda0526949d63e7bad0265430e2f85f` |
| `scripts/maintain-vault-credentials.py` | `f0e657a0b09404f79e7e5bcf21a136deff8499f26f599752825429da5854c3c3` |
| `scripts/vault_credential_rotation.py` | `163b3dcf26a00510cb80bac58279a7eed6b5fbf7545cea7e6e5d5b3f0e8b0992` |
| `tests/test_credential_maintenance.py` | `0f2e18caf9e51b73339e86132b60dd67f1c5b066f8688981c2ab57c8905ffe2d` |
| `tests/test_dependency_failures.py` | `15ede70aaab0d5fce01969d8f05137c069e21f600d3b0b91f45a48dfe6042f5b` |
| `tests/test_discovery_health.py` | `af9b71cf49db2bba2836fd1f06a6fc07f92b86e0e2a35939471559a0f80285e5` |
| `tests/test_functional_overview.cjs` | `6e13370509b0fe7edb524d01c59beef1a674a0082671c8beae88b6dbf2ed4d9e` |
| `tests/test_functional_status.py` | `a9bd208fb576d8e69ebd862c2bdc50a9d115966194aadee2a7135c85b5a45d70` |
| `tests/test_functional_status_route.py` | `0a12a40ea58d4b11b818e6996dc95121cdefedb3ab8b28b4ef7ce08cdc077332` |
| `tests/test_platform_status.py` | `a6455cb6d487d68ba9540f182f42df6086d7c8b7ff9f52896ab87b1a7858e92d` |

These hashes identify the tracked source and evidence
anchors used by this document.

They are not newly executed runtime acceptance results.

## 15. Implementation and evidence references

- ../compliance/evidence/ARC-F21-discovery-runtime-remediation.md
- ../compliance/evidence/ARC-I31-I32-image-reconciliation.md
- ../compliance/evidence/CR-002-LO6-training-enablement-acceptance.md
- ../compliance/evidence/lo6-operational-acceptance-receipt.json
- ../discovery/discovery_health.py
- ../docker-compose.override.yml
- ../docker-compose.yml
- ../docs/runbooks/credential-maintenance.md
- ../docs/runbooks/platform-status-launchagent.md
- ../docs/runbooks/unified-security-governance-status.md
- ../governance-api/app/automatic_governance.py
- ../governance-api/app/functional_status.py
- ../governance-api/app/integration.py
- ../governance-api/app/main.py
- ../governance-api/app/metrics.py
- ../governance-api/app/opa_functional.py
- ../governance-api/app/platform_status.py
- ../governance-api/app/status_routes.py
- ../governance-api/app/workflow.py
- ../governance-automation/app/jit.py
- ../governance-automation/app/main.py
- ../governance-portal/functional-overview.js
- ../governance-portal/nginx.conf
- ../governance-portal/platform-overview.js
- ../governance/change-management/CR-001-appsmith-proxy-health.md
- ../governance/change-management/CR-001-discovery-health.md
- ../governance/change-management/CR-001-grafana-health.md
- ../governance/change-management/CR-001-opa-health.md
- ../governance/change-management/CR-001-prometheus-health.md
- ../governance/change-management/CR-001-sonarqube-health.md
- ../governance/change-management/CR-002-automation-credential-recovery.md
- ../integration-gateway/app/main.py
- ../monitoring/grafana/dashboards/lcnc-governance.json
- ../monitoring/grafana/provisioning/dashboards/dashboards.yml
- ../monitoring/grafana/provisioning/datasources/prometheus.yml
- ../monitoring/prometheus.yml
- ../scripts/collect-platform-status.py
- ../scripts/install-credential-maintenance-launchagent.py
- ../scripts/install-platform-status-launchagent.py
- ../scripts/maintain-vault-credentials.py
- ../scripts/vault_credential_rotation.py
- ../tests/test_credential_maintenance.py
- ../tests/test_dependency_failures.py
- ../tests/test_discovery_health.py
- ../tests/test_functional_overview.cjs
- ../tests/test_functional_status.py
- ../tests/test_functional_status_route.py
- ../tests/test_platform_status.py

Supporting architecture:

- architecture-reference-register.md
- system-architecture.md
- network-architecture.md
- governance-workflow.md
- security-architecture.md
- identity-access-architecture.md
- devsecops-architecture.md
- database-architecture.md
- citizen-developer-enablement-architecture.md
- threat-model.md

## 16. Remaining acceptance

- Final semantic review of the seven operational diagrams.
- Exact operational configuration and failure-contract reconciliation.
- Final Mermaid rendering and portfolio consistency verification.
- Outstanding operational assurance and applicable remediation.
- Protected isolated backup restoration.
- Successful verification of confirmed mandatory acceptance defects.

No application, monitoring, database, credential,
container or deployment changes are introduced by
this documentation step.
