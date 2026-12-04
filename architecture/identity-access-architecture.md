# LCNC Security Governance - Identity and Access Architecture

## 1. Purpose and baseline

This document describes the implemented identity, access-control,
workload credential and temporary privilege architecture.

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Master architecture:
d3e611fa2d3e2466d5275bee6fb78813bba96e0b

Workflow architecture:
194d504176b5d287af3bccd835ddf75fdd1584da

Security architecture:
2cd642dbb75135e59dca9e7d7ba3e7021265bb3e

STRIDE is the sole threat-modelling framework.

All component, capability, relationship and trust-boundary
identities are inherited from architecture-reference-register.md.

The seven identity views elaborate the existing MVP.

They do not introduce additional deployed services or
enterprise identity infrastructure.

## 2. IAM-01 - Identity and authority boundaries

```mermaid
flowchart LR

    DEV["Citizen developer"]
    USER["Verified governance access caller"]
    REVIEW["Applicable security reviewer"]
    BUSINESS["Business workflow participant"]
    OWNER["Application owner"]
    OPERATOR["Local platform operator"]

    PROXY["CMP-13 Appsmith proxy"]
    APP["CMP-01 Native Appsmith identity"]
    PORTAL["CMP-07 Governance Portal"]
    ROUTE["CMP-12 API routing"]

    API["CMP-05 / CMP-11 Governance API"]
    AUTO["CMP-16 Governance Automation"]
    VAULT["CMP-10 Vault"]
    OPA["CMP-06 OPA"]
    DB[("CMP-03 PostgreSQL")]

    DEV -->|"Native application interaction"| PROXY
    PROXY -->|"Conditional forwarding"| APP
    PROXY -->|"Scoped publication preflight"| ROUTE

    USER -->|"Access bearer credential"| ROUTE
    USER -->|"Authenticated JIT operations"| AUTO
    ROUTE --> API

    REVIEW -->|"Applicable reviewer bearer"| AUTO
    BUSINESS -->|"Business workflow decision"| AUTO

    OWNER -->|"Scoped owner credential"| PORTAL
    PORTAL --> ROUTE

    API -->|"Identity lookup"| VAULT
    AUTO -->|"Identity and reviewer lookup"| VAULT

    API -->|"Verified authorization facts"| OPA
    API -->|"Applicable grant lookup"| AUTO

    API -->|"Owner and access evidence"| DB
    AUTO -->|"Approval and privilege evidence"| DB

    OPERATOR -->|"Authorized local administration"| VAULT
    OPERATOR -->|"Scoped owner credential issuance"| DB

    classDef identity fill:#e0f2fe,stroke:#0369a1,color:#0c4a6e
    classDef policy fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef store fill:#cffafe,stroke:#0e7490,color:#164e63

    class VAULT,APP identity
    class OPA policy
    class DB store
```

### Identity mechanisms

| Identity domain | Verification boundary | Scope |
|---|---|---|
| Native Appsmith user | Native Appsmith authentication | Application workspace operations |
| Governance access principal | Vault bearer lookup | Applicable access and JIT endpoints |
| Security reviewer | Vault identity and required reviewer policy | Applicable security approval decisions |
| Business workflow participant | Existing business workflow contract | Business and confirmation decisions |
| Application owner | Application-scoped owner credential | Owner declarations and authenticated training |
| Workload | Vault AppRole | Scoped secret retrieval and database credentials |
| Local operator | Trusted administrative environment | Bootstrap, maintenance and scoped credential issuance |

These mechanisms do not share a universal identity namespace.

The native Appsmith identity is not automatically mapped
to a verified Vault governance access principal.

Owner credentials are not Vault reviewer credentials.

Business workflow actor attribution must not be represented
as equivalent to verified security reviewer identity.

Localhost access is not authentication.

Not all API routes are protected by the same identity mechanism.

The Appsmith proxy preflight does not establish a verified
citizen-developer Vault identity.

Governance access evaluation and JIT lifecycle operations
have distinct API entry points.

The applicable JIT requester interacts directly with
Governance Automation.

During API-mediated grant lookup, Governance API forwards
the applicable caller bearer credential to Automation.

Automation independently verifies the principal and
enforces the applicable subject-scoped lookup requirements.

This internal bearer forwarding is a security-sensitive
trust crossing. The local HTTP transport does not provide
encrypted bearer-token protection.

## 3. IAM-02 - Vault AppRole authentication and secret issuance

```mermaid
flowchart TD

    HOST["Trusted host credential preparation"]
    FILES["Protected SecretID files"]
    ROLE["Configured RoleID"]

    APIA["CMP-05 Governance API A"]
    APIB["CMP-11 Governance API B"]
    ENT["CMP-14 Enterprise Discovery"]
    AUTO["CMP-16 Governance Automation"]
    DISC["CMP-02 Appsmith Discovery"]

    LOGIN["CMP-10 Vault AppRole login"]
    LOGINOK{"AppRole authentication succeeded?"}
    LOGINFAIL["No new scoped token; applicable recovery required"]
    TOKEN["Scoped Vault service token"]
    POLICY{"Requested secret permitted by policy?"}

    DBSECRET["Dynamic database credentials"]
    APPSECRET["Vault-managed Appsmith integration credential"]
    DENIED["Reject unauthorized secret request"]

    HOST --> FILES
    HOST --> ROLE

    FILES --> APIA
    FILES --> APIB
    FILES --> ENT
    FILES --> AUTO
    FILES --> DISC

    ROLE --> APIA
    ROLE --> APIB
    ROLE --> ENT
    ROLE --> AUTO
    ROLE --> DISC

    APIA --> LOGIN
    APIB --> LOGIN
    ENT --> LOGIN
    AUTO --> LOGIN
    DISC --> LOGIN

    LOGIN --> LOGINOK
    LOGINOK -->|"No"| LOGINFAIL
    LOGINOK -->|"Yes"| TOKEN --> POLICY

    POLICY -->|"Authorized database path"| DBSECRET
    POLICY -->|"Authorized integration path"| APPSECRET
    POLICY -->|"Not authorized"| DENIED

    DBSECRET --> APIA
    DBSECRET --> APIB
    DBSECRET --> ENT
    DBSECRET --> AUTO

    APPSECRET --> DISC
```

The diagram abstracts separate role-specific exchanges.

It does not represent a shared Vault token or shared
database credential across every workload.

### Workload identity and secret scope

| AppRole | Consuming instances | Authorized secret responsibility |
|---|---|---|
| governance-api | Governance API A and B | Applicable governance-api dynamic DB credentials |
| enterprise-discovery | Enterprise Discovery | Applicable enterprise-discovery dynamic DB credentials |
| governance-automation | Governance Automation | Applicable governance-automation dynamic DB credentials |
| appsmith-discovery | Appsmith Discovery | Scoped Appsmith integration secret from Vault KV v2 |

There are four workload AppRoles and five consuming
workload instances.

The API replicas share the configured AppRole identity
and SecretID delivery boundary.

Their runtime credential caches are process-local.

The four roles must not be represented as a universal
credential shared by all workloads.

The inspected workload policies permit their applicable
role-specific paths:

| Workload AppRole | Principal secret-read path |
|---|---|
| governance-api | database/creds/governance-api |
| enterprise-discovery | database/creds/enterprise-discovery |
| governance-automation | database/creds/governance-automation |
| appsmith-discovery | secret/data/integrations/appsmith |

These paths identify the respective credential scope.

Applicable token renewal and lifecycle permissions
remain separate from secret-read permissions.

An unsuccessful AppRole login cannot issue a new
authorized workload token.

Existing cached credentials may remain usable until
their applicable validity or authorization expires.

Appsmith Discovery does not receive a governance
database credential through its integration-secret role.

### Configured credential lifecycle

| Credential | Configured initial TTL | Configured maximum or usage bound |
|---|---|---|
| AppRole SecretID | 24 hours | 50 uses |
| AppRole service token | 20 minutes | 1 hour maximum TTL |
| Dynamic PostgreSQL credential | 15 minutes | 1 hour maximum TTL |
| JIT application privilege | Request-specific | 5 to 480 minutes |

These are inspected source configuration values.

Actual runtime leases depend on effective Vault
configuration, issuance time and validity.

The JIT privilege duration is not a Vault credential lease.

The SecretID use count is not a database connection count.

SecretID expiry, Vault token expiry, database credential
expiry and application privilege expiry are separate
security events.

SecretID material is delivered using protected runtime files.

The inspected host secret-file mode is 0600 and the
runtime-secret directory is restricted.

The applicable workloads consume the files through
read-only mount configurations.

No credential values are included in this document.

## 4. IAM-03 - Dynamic database credentials and least privilege

```mermaid
sequenceDiagram

    participant W as Authorized database workload
    participant V as CMP-10 Vault
    participant DB as CMP-03 PostgreSQL

    W->>V: AppRole login using configured identity material
    V-->>W: Scoped service token

    W->>V: Request role-specific dynamic database credential
    V->>DB: Create applicable leased database identity
    DB-->>V: Credential-management result
    V-->>W: Database credential and lease metadata

    W->>DB: Direct authenticated SQL connection

    alt Database identity and permissions permit operation
        DB-->>W: Authorized database result
    else Identity or operation not permitted
        DB-->>W: Authentication or authorization failure
    end

    Note over W,V: Applicable credential refresh is workload-specific
    Note over V,DB: Lease lifecycle and credential-management operations
```

### Database client responsibilities

| Component | Database responsibility | Permission boundary |
|---|---|---|
| CMP-05 Governance API A | Inventory and governance processing | Scoped application and evidence operations |
| CMP-11 Governance API B | Equivalent API processing | Same workload permission contract |
| CMP-14 Enterprise Discovery | Enterprise discovery records | Scoped enterprise discovery operations |
| CMP-16 Governance Automation | Approval and privilege lifecycle | Scoped review and privilege operations |

Vault performs credential-management operations against
PostgreSQL.

Ordinary workload SQL goes directly to PostgreSQL.

Vault is not a database query proxy.

The Appsmith Discovery worker is not a direct governance
database client.

Neither the Governance Portal nor OPA requires direct
governance database access.

### Least-privilege considerations

Governance API uses scoped data access for applicable
inventory, assessment, owner context and evidence writes.

Ordinary application workload permissions do not establish
unrestricted database administration.

Governance Automation requires access to approval and
privilege state without unrestricted application mutation.

The review-lock database function introduced by migration
025 supports the applicable application locking operation
without requiring broad application-table update privileges.

The function is a narrowly scoped SECURITY DEFINER boundary.

The inspected migration defines:

public.lock_application_for_review(UUID)

Public execution is revoked.

Execution is granted to the applicable restricted
governance review-access role.

This is a controlled database permission boundary,
not unrestricted elevation to database administrator.

Its authorization depends on the actual function grants,
ownership and implementation.

The inspected database clients use role-specific credentials.

The local database transport uses sslmode=disable.

Dynamic credentials reduce long-lived password exposure,
but do not provide encrypted transport or per-user SQL identity.

### Credential caching and failure behavior

Credential caches and renewal behavior belong to the
applicable workload process.

The inspected workload recovery contracts differ:

| Workload | Credential recovery behavior |
|---|---|
| Governance API A and B | Process-local synchronized credential cache, applicable token renewal and bounded authentication-related connection retry |
| Governance Automation | Process-local credential state and applicable database authentication recovery |
| Enterprise Discovery | Process-local credential cache and lease-aware refresh, without an equivalent general authentication retry |
| Appsmith Discovery | Vault token and integration-secret handling rather than database credential issuance |

The API can invalidate applicable cached credential
state and retry an authentication-related connection
failure within its bounded recovery contract.

Governance Automation has its own narrower
authentication recovery behavior.

Enterprise Discovery does not inherit the API's
connection retry contract.

The Appsmith integration secret remains a platform-issued
credential retrieved through its scoped Vault policy.

A failed renewal, expired token or exhausted SecretID
may require a separate authentication or maintenance path.

A successful credential refresh does not authorize
blind replay of arbitrary failed SQL transactions.

The inspected implementations do not provide one
identical retry contract across all workloads.

A static database configuration fallback exists in
applicable source paths.

Its existence must remain distinct from the accepted
Vault-backed operational configuration.

No universal absence of static credentials is claimed.

## 5. IAM-04 - RBAC and mandatory OPA authorization

```mermaid
flowchart TD

    REQUEST["Scoped governance access request"]
    AUTH["Verify bearer through Vault lookup-self"]
    VALID{"Identity and supported role verified?"}
    INVALID["Reject identity or return dependency failure"]

    PRINCIPAL["Bind Vault entity UUID and derived access role"]
    APP["Load authoritative application facts"]
    GRANT["Query CMP-16 for applicable active grant"]
    GRANTOK{"Applicable active grant returned?"}
    NOGRANT["Use inactive JIT context"]
    ACTIVEGRANT["Use applicable active grant context"]
    INPUT["Construct trusted access-policy context"]

    OPA["CMP-06 Evaluate lcnc.access.decision"]
    RESPONSE{"Valid policy response?"}
    ERROR["Return evaluation failure"]

    VERDICT{"Policy permits action?"}
    DENY["Persist applicable denial evidence"]
    ALLOW["Persist applicable allow evidence"]

    RETDENY["Return denial; no protected execution"]
    RETALLOW["Return applicable authorization permission"]
    OPERATION{"Operation handler consuming current authorization?"}
    EVALONLY["Return evaluation result only"]
    GATES["Evaluate operation-specific mandatory requirements"]
    GATEOK{"All additional requirements satisfied?"}
    STOP["Reject protected operation"]
    END["Proceed with scoped protected operation"]

    REQUEST --> AUTH --> VALID
    VALID -->|"No"| INVALID
    VALID -->|"Yes"| PRINCIPAL --> APP --> GRANT --> GRANTOK

    GRANTOK -->|"No or handled HTTP lookup failure"| NOGRANT --> INPUT
    GRANTOK -->|"Yes"| ACTIVEGRANT --> INPUT

    INPUT --> OPA --> RESPONSE

    RESPONSE -->|"No"| ERROR
    RESPONSE -->|"Yes"| VERDICT

    VERDICT -->|"No"| DENY --> RETDENY
    VERDICT -->|"Yes"| ALLOW --> RETALLOW

    RETALLOW --> OPERATION
    OPERATION -->|"No; evaluation endpoint"| EVALONLY
    OPERATION -->|"Yes; applicable operation handler"| GATES --> GATEOK

    GATEOK -->|"No or unavailable mandatory dependency"| STOP
    GATEOK -->|"Yes"| END
```

### Verified role mapping

| Vault policy | Effective access role |
|---|---|
| lcnc-access-viewer | viewer |
| lcnc-access-developer | developer |
| lcnc-security-reviewer | security_admin |
| lcnc-senior-security-reviewer | security_admin |

The verified application subject is represented as:

vault:<entity_uuid>

Role and subject are derived from verified identity
rather than trusted solely from caller declarations.

The access identity implementation prioritizes the
supported security_admin, developer and viewer mappings.

The four tracked human role policies provide the
applicable lookup-self permission.

The policy name participates in application role mapping.

It does not itself grant unrestricted access to Vault
secrets or database credential paths.

### Base role permissions

| Role | Read | Modify | Export | Review | Approve |
|---|---|---|---|---|---|
| viewer | Yes | No | No | No | No |
| developer | Yes | Yes | Yes | No | No |
| security_admin | Yes | Yes | Yes | Yes | Yes |

The table describes role_permits, not the final verdict.

The policy also considers authoritative classification,
registration and applicable active temporary privilege.

### Mandatory policy restrictions

The privileged actions are modify, export and approve.

Privileged actions require a registered application.

Restricted application modify and export operations are
denied for developers.

A matching JIT grant cannot authorize restricted modify
or export for a non-security_admin role.

The generic approve action is not equivalent to
the human governance approval operation.

The access policy evaluates registration, role permission,
applicable JIT context and its defined classification
restrictions.

It must not be interpreted as enforcing the complete
approval lifecycle or publication release contract.

A matching JIT grant can supplement base role permission
for the permitted privileged action.

The final access decision still depends on the absence
of applicable mandatory denial reasons.

### Exact committed access-policy denial rules

The following rules are extracted from the committed
policies/access.rego source at the security architecture
checkpoint.

All conditions in each individual rule must be satisfied
for that rule to produce its denial reason.

Source SHA-256:
9f4058d2e95a01dadc9aec5487b71d9530b6ed8539881d871f0798407fedc998

| Committed denial reason | Required rule conditions |
|---|---|
| Role is not permitted to perform this action. | `not effective_permission` |
| Privileged actions require a registered application. | `registration != "registered"`; `privileged_action` |
| Developers cannot modify restricted applications. | `role == "developer"`; `requested_action == "modify"`; `classification == "restricted"` |
| Developers cannot export restricted applications. | `role == "developer"`; `requested_action == "export"`; `classification == "restricted"` |
| JIT grants cannot modify restricted applications. | `jit_permits`; `role != "security_admin"`; `requested_action == "modify"`; `classification == "restricted"` |
| JIT grants cannot export restricted applications. | `jit_permits`; `role != "security_admin"`; `requested_action == "export"`; `classification == "restricted"` |

These rules describe the generic access-policy decision.

Separate governance approval, publication and controlled
egress requirements remain independently applicable.

The table is static source evidence, not a newly executed
policy regression result.

OPA evaluates the supplied authorization facts.

OPA does not independently establish the human identity
or look up the authoritative PostgreSQL grant.

Governance API retrieves and validates the applicable
context before sending it to OPA.

### Identity and policy failure boundaries

Missing, invalid or unsupported identity is rejected.

A Vault transport failure must not be treated as a
verified identity.

An invalid or unavailable mandatory OPA result must not
authorize a protected operation.

Identity rejection, explicit policy denial and dependency
failure are distinct outcomes.

The inspected access identity implementation rejects missing
or malformed bearer credentials and unverified principals.

It uses bounded Vault lookup requests without following
redirects or using an environment HTTP proxy.

Handled HTTP failures during applicable JIT lookup result
in inactive grant context.

This does not necessarily deny a request already permitted
by its base role and all remaining policy conditions.

An operation that independently requires an active grant
cannot use an inactive grant context as authorization.

Mandatory OPA evaluation failure is different: it cannot
provide a valid access permission.

The identity and grant checks do not establish complete
schema validation for every possible malformed dependency
response.

The evaluation endpoint and a protected operation handler
must not be confused with a reusable authorization token.

Applicable authorization evidence must be persisted
successfully before it can be treated as a successfully
recorded access decision.

Early identity or dependency failures do not necessarily
create a persisted access_decisions record.

Applicable access evidence includes the verified subject,
derived role, requested action and policy outcome.

The jit_grant_used indicator is a policy-context result.

It is not necessarily proof that a particular grant was
the only reason the request was permitted.

### Authorization versus execution

The access evaluation endpoint returns authorization evidence.

It does not independently execute every application action.

The controlled-egress operation additionally requires an
active export grant, including when the base role permits export.

Application policy, DLP, transfer policy and destination
requirements remain independent mandatory safeguards.

The publication preflight has its own release and
governance eligibility conditions.

A generic access ALLOW is not publication permission.

## 6. IAM-05 - JIT privilege lifecycle

```mermaid
flowchart TD

    REQUEST["Authenticated privilege request"]
    VALID{"Caller and request scope valid?"}
    REJECT["Reject invalid request"]
    PENDING["Persist pending request and lifecycle event"]

    REVIEW["Authenticated applicable reviewer"]
    AUTH{"Reviewer authorized and request eligible?"}
    DENY["Reject invalid reviewer operation"]
    DECISION{"Reviewer decision"}

    REJECTED["Persist rejected request"]
    GRANTED["Persist approved request and active grant"]

    CHECK["Applicable active-grant lookup"]
    MATCH{"Subject, application, action and time match?"}
    INACTIVE["No applicable active grant"]
    ACTIVE["Return active grant context to API"]

    EXPIRE["Expiry lifecycle worker or maintenance operation"]
    REVOKE["Authorized revocation"]
    CLOSED["Persist terminal grant state and event"]

    REQUEST --> VALID
    VALID -->|"No"| REJECT
    VALID -->|"Yes"| PENDING

    PENDING --> REVIEW --> AUTH
    AUTH -->|"No"| DENY
    AUTH -->|"Yes"| DECISION

    DECISION -->|"Reject"| REJECTED
    DECISION -->|"Approve"| GRANTED

    GRANTED --> CHECK --> MATCH
    MATCH -->|"No"| INACTIVE
    MATCH -->|"Yes"| ACTIVE

    GRANTED --> EXPIRE --> CLOSED
    GRANTED --> REVOKE --> CLOSED

    CLOSED -.->|"Subsequent lookup"| INACTIVE
```

CAP-07 is implemented within CMP-16 Governance Automation.

It is not an independent JIT service.

### Request and grant scope

A privilege request is associated with an application,
verified requesting subject, privileged action,
requested duration and justification.

The supported duration is 5 to 480 minutes.

The relevant privilege lifecycle routes use verified
caller identity.

Requester-controlled values cannot independently establish
a different verified subject.

The request's asserted subject and base role must match
the verified Vault principal.

The requested privileged action is modify, export or approve.

The inspected request contract also requires applicable
justification and duration information.

Grant decisions require an eligible pending request.

Grant approval requires the applicable reviewer authority.

The JIT reviewer path accepts the implemented ordinary
or senior security-reviewer authority.

This is separate from the role-specific escalation
authority used for governance approval requests.

The database uniqueness constraint limits duplicate
grant creation for the same privilege request.

It does not independently serialize every conflicting
reviewer decision.

The requester cannot establish their own entitlement merely
by submitting a privilege request.

The applicable request and grant records remain distinct.

One privilege request can produce at most one grant under
the database uniqueness constraint.

### Active-grant requirements

An active grant is relevant only when the applicable:

- Application identity matches.
- Verified subject identity matches.
- Granted action matches the requested action.
- Grant state is active.
- Grant validity has not expired.

The current access role is derived independently
from the verified identity.

The grant lookup is bound to application, subject,
action, active state and validity.

The inspected grant lookup does not independently bind
the grant to the historical base role declared when
the privilege request was created.

Current role-based and mandatory restrictions remain
applicable during authorization.

The grant is not a general permanent role assignment.

The grant does not independently override OPA.

The API obtains the applicable grant context through
Governance Automation and evaluates access policy.

### Expiration and revocation

Expiration eligibility is evaluated using the grant
validity time.

An expired grant must not become usable merely because
the background expiry worker has not updated its state.

The inspected implementation includes a periodic
expiry worker.

The previously inspected interval is 30 seconds.

That interval is not a guaranteed exact revocation SLA.

The active-grant validity predicate remains important
even if the periodic lifecycle worker is delayed.

A successful historical expiry test does not establish
that every future worker cycle completes successfully.

Applicable authorized revocation updates the grant state.

Request, grant and lifecycle evidence is retained in:

- privilege_requests
- privilege_grants
- privilege_events

The nullable event references and database constraints
do not independently guarantee every lifecycle transition.

The inspected implementation does not establish complete
concurrent-transition or separation-of-duty assurance.

TM-17 and TM-30 therefore retain their documented limitations.

## 7. IAM-06 - Credential maintenance and recovery

```mermaid
flowchart TD

    HOST["Authorized local host operator"]
    SCHEDULE["CAP-11 macOS maintenance automation"]
    CHECK["Inspect configured workload credential metadata"]
    DUE{"Credential maintenance required?"}

    KEEP["Retain current credential configuration"]
    ENABLED{"Rotation enabled?"}
    REPORT["Report credential condition without rotation"]
    ROTATE["Applicable authorized rotation procedure"]
    ISSUE["Issue replacement role-specific SecretID"]
    UPDATE["Securely replace protected runtime credential file"]
    RELOAD["Apply applicable workload reload or recovery"]
    VERIFY["Verify scoped authentication and functional recovery"]

    SUCCESS{"Recovery established?"}
    READY["Retain successful maintenance evidence"]
    FAILED["Report failure and preserve operator recovery path"]

    HOST --> CHECK
    SCHEDULE --> CHECK

    CHECK --> DUE
    DUE -->|"No"| KEEP
    DUE -->|"Yes"| ENABLED
    ENABLED -->|"No"| REPORT
    ENABLED -->|"Yes"| ROTATE

    ROTATE --> ISSUE --> UPDATE --> RELOAD
    RELOAD -.->|"Applicable recovery verification"| VERIFY

    ISSUE -.->|"Issuance failure"| FAILED
    UPDATE -.->|"Replacement failure"| FAILED
    RELOAD -.->|"Recovery failure"| FAILED

    VERIFY --> SUCCESS
    SUCCESS -->|"Yes"| READY
    SUCCESS -->|"No"| FAILED
```

### Existing maintenance responsibilities

The host maintenance automation inspects the applicable
four workload roles.

The maintenance scripts support reporting and explicitly
enabled rotation behavior.

The previously inspected maintenance schedule uses
a 300-second interval.

The installed local LaunchAgent is dependent on the
host, user session, Docker runtime and Vault availability.

The inspected rotation logic considers remaining
SecretID validity and remaining permitted uses.

The previously inspected due thresholds include the
two-hour remaining-lifetime boundary and low remaining uses.

These are maintenance conditions, not new credential TTLs.

Replacement runtime secret material must remain protected.

Applicable manual rotation can require stopping or
reloading the affected workload instances.

For the shared Governance API role, both replicas
must be considered by the applicable recovery procedure.

Rotation and credential reload are not a distributed
atomic operation across all services.

A failed maintenance action does not establish a
successful credential replacement.

The diagram represents the maintenance and recovery
responsibilities, not one universal automatic sequence.

### Distinct credential lifecycle operations

| Operation | Purpose |
|---|---|
| Vault token renewal | Extend applicable service-token validity |
| Dynamic DB credential refresh | Obtain usable leased database credentials |
| SecretID replacement | Restore applicable AppRole login capability |
| SecretID revocation | Invalidate the applicable login credential |
| Owner credential revocation | Disable the scoped owner credential |
| JIT grant revocation | Remove applicable temporary application privilege |
| Appsmith integration credential change | Update platform-issued account credential through its own lifecycle |

Destroying an AppRole SecretID does not independently
establish immediate revocation of every previously
issued Vault token or database credential.

Likewise, a JIT revocation is not a Vault token revocation.

Appsmith integration secret management in Vault does
not independently rotate the source-platform account password.

The historical acceptance includes scoped SecretID
revocation and credential recovery evidence.

The periodic maintenance mechanism is not a guarantee
of enterprise-grade credential availability.

A successful scheduled process exit does not independently
prove that a credential rotation was required or performed.

It also does not establish successful functional recovery
of every affected workload.

The operator must distinguish report-only execution,
credential replacement and verified application recovery.

The maintenance architecture does not establish automatic
recovery from every expired, exhausted or invalid credential
configuration.

See docs/runbooks/credential-maintenance.md.

## 8. IAM-07 - Application-owner and reviewer authority

```mermaid
flowchart TD

    OPERATOR["Authorized local credential operator"]
    ISSUE["Issue scoped owner credential"]
    OWNER["Application owner"]
    PORTAL["CMP-07 Governance Portal"]
    ROUTE["CMP-12 API routing"]

    OWNERAPI["CAP-06 Owner identity verification"]
    OWNEROK{"Credential and current owner binding valid?"}
    OWNERNO["Reject unauthorized owner operation"]
    DECLARE["Applicable owner declaration or training completion"]

    REVIEWER["Applicable security reviewer"]
    AUTO["CMP-16 Governance Automation"]
    VAULT["CMP-10 Vault lookup-self"]
    ROLEOK{"Required ordinary or senior authority verified?"}
    REVIEWNO["Reject unauthorized reviewer operation"]
    GATES["Current review state, policy and training gates"]
    DECIDE["Applicable approval lifecycle transition"]

    DB[("CMP-03 PostgreSQL")]

    OPERATOR --> ISSUE
    ISSUE -->|"Plaintext delivered through protected issuance path"| OWNER
    ISSUE -->|"Digest and credential scope"| DB

    OWNER -->|"Scoped owner credential"| PORTAL
    PORTAL --> ROUTE --> OWNERAPI
    DB -->|"Stored digest and current application owner"| OWNERAPI

    OWNERAPI --> OWNEROK
    OWNEROK -->|"No"| OWNERNO
    OWNEROK -->|"Yes"| DECLARE --> DB

    REVIEWER -->|"Reviewer bearer credential"| AUTO
    AUTO -->|"Lookup applicable reviewer identity"| VAULT
    VAULT -->|"Identity and policy response"| AUTO
    AUTO --> ROLEOK

    ROLEOK -->|"No"| REVIEWNO
    ROLEOK -->|"Yes"| GATES

    DB -->|"Applicable request and training evidence"| GATES
    GATES --> DECIDE --> DB
```

### Application-owner credential boundary

The existing local operator helper issues the scoped
application-owner credential.

The inspected issuance contract permits a validity
duration from 1 to 30 days, with a default of 7 days.

The reusable token is not stored as plaintext in the
governance database.

The credential record contains its SHA-256 digest
and applicable scope and lifecycle information.

Verification considers the supplied credential,
current application ownership, validity and revocation.

A credential for one application is not automatically
valid for another application.

Owner declarations and training completion remain
subject to their respective request contracts.

The owner credential is not a general administrator
or reviewer credential.

The local operator remains a trusted issuance boundary.

The credential helper uses a protected local issuance
artifact rather than an enterprise identity-enrolment service.

Database storage retains the credential digest.

The issuance artifact can contain the reusable credential
and must therefore remain protected.

The owner credential is a bearer-style scoped credential,
not proof of MFA or independent user-device identity.

The browser-side credential handling and issuance
procedures remain relevant to TM-23.

Training completion is authenticated self-attestation,
not independent verification of learning mastery.

### Reviewer authority

| Required approval role | Applicable verified Vault policy |
|---|---|
| Security/GRC Reviewer | lcnc-security-reviewer |
| Senior Security/GRC Reviewer | lcnc-senior-security-reviewer |

The two policies map to security_admin for general
access evaluation.

The approval workflow nevertheless distinguishes the
ordinary and senior reviewer requirements.

A generic security_admin role does not automatically
satisfy an escalated senior review requirement.

The applicable verified reviewer subject and policy
are retained in approval evidence.

Assigned reviewer identity, where present, must be
consistent with the applicable verified subject.

Review authorization does not remove mandatory
policy or required-training restrictions.

A verified reviewer decision is not sufficient by
itself to establish current publication eligibility.

The reviewed-release preflight must also evaluate
the applicable current evidence and release binding.

Business and confirmation workflow actor attribution
must remain distinct from the verified security
reviewer path.

## 9. Security-sensitive relationship traceability

| Relationship | Identity or credential significance |
|---|---|
| REL-12 | Enterprise Discovery direct database operation |
| REL-13 | Governance API direct database operation |
| REL-14 | Governance Automation direct database operation |
| REL-18 | API-to-OPA applicable policy evaluation |
| REL-19 | Approval routing and privilege-context interaction |
| REL-23 | API Vault credential and identity operations |
| REL-24 | Automation workload and reviewer identity operations |
| REL-25 | Enterprise Discovery workload credentials |
| REL-26 | Appsmith Discovery integration credentials |
| REL-33 | Host credential maintenance |
| REL-36 | Vault database credential management |

The arrows in the identity views describe the relevant
logical authentication, authorization and credential exchanges.

They do not introduce additional independent network services.

## 10. Trust-boundary reconciliation

| Boundary | Identity and access significance |
|---|---|
| TB-01 | User-facing identity and credential entry |
| TB-02 | Appsmith native authentication and scoped proxy checks |
| TB-03 | Backend access and mandatory policy evaluation |
| TB-04 | Vault identity and workload credential management |
| TB-05 | Direct SQL identity and scoped database permissions |
| TB-07 | Export authorization and mandatory transfer controls |
| TB-08 | Reviewer authority, owner identity and temporary grants |
| TB-10 | Privileged local maintenance and credential issuance |
| TB-11 | Separate native publication acceptance |

The remaining shared trust boundaries retain their
definitions in the architecture reference register.

## 11. STRIDE threat traceability

| Threat | Identity architecture treatment |
|---|---|
| TM-01 | Verified identity for applicable protected access paths |
| TM-02 | Workload-specific AppRoles and protected secret delivery |
| TM-04 | Separate policy, approval and operation gates |
| TM-17 | Scoped and time-limited temporary privilege |
| TM-18 | Verified security reviewer and escalation authority |
| TM-19 | Scoped Vault and dynamic database credentials |
| TM-20 | Authenticated completion and required-training gate |
| TM-23 | Scoped owner credential verification |
| TM-24 | Explicit internal transport security limitations |
| TM-25 | Trusted host and administrative boundary |
| TM-27 | Credential service and shared dependency availability |
| TM-30 | Privilege lifecycle integrity and concurrency limitations |

These are control mappings, not new threat acceptance decisions.

The existing STRIDE threat model remains authoritative
for coverage classifications and residual risks.

TM-21 is corrected in source and migration 029; verify final
deployment and receipt persistence separately. Identity
verification does not establish either outcome.

## 12. Historical assurance evidence

The scoped LO4.2 acceptance established the applicable
Vault-backed caller identity and privilege enforcement.

The LO5.2 acceptance established scoped secrets-management
and workload credential controls.

The previous source inspection identified operation-specific
authentication, role mapping, dynamic credentials and
maintenance boundaries.

These historical results must not be presented as freshly
executed tests.

The implementation anchors and linked acceptance artifacts
remain authoritative for detailed test results.

No new token, grant, credential or application record
was created by this architecture step.

## 13. Design justification and residual limitations

The identity architecture separates human authority,
workload secret access, application authorization and
database permissions.

This prevents a valid credential from being treated as
unrestricted authority across every system operation.

Scoped role policies and temporary privilege reduce
unnecessary persistent privilege.

Dynamic database credentials reduce long-lived
database-secret exposure.

The additional verification and credential dependencies
introduce availability and operational maintenance costs.

The current local environment does not establish:

- Enterprise SSO or MFA.
- Universal API authentication.
- Universal service-to-service identity.
- Production-hardened persistent Vault.
- Internal TLS or mTLS.
- Complete enterprise PAM integration.
- Universal separation-of-duty enforcement.
- Complete concurrent privilege-transition assurance.
- Guaranteed immediate credential and privilege revocation.
- Complete non-repudiation of human decisions.

These are residual limitations or production boundaries,
not silently implemented capabilities.

## 14. Learning-objective traceability

| Objective | Identity architecture contribution |
|---|---|
| LO1 | Scoped Appsmith Discovery credential and workload identity |
| LO2 | Applicable publication, access and security enforcement boundaries |
| LO3 | Verified security review and escalation authority |
| LO4 | RBAC, JIT, access evaluation and controlled-export authorization |
| LO5 | Vault, protected secret delivery and dynamic credentials |
| LO6 | Scoped owner identity and authenticated training completion |

This mapping establishes architecture coverage only.

It does not supersede the scoped learning-objective
assurance matrix.

## 15. Implementation and evidence references

- ../governance-api/app/access.py
- ../governance-api/app/access_identity.py
- ../governance-api/app/owner_context.py
- ../governance-api/app/owner_context_routes.py
- ../governance-api/app/appsmith_publish.py
- ../governance-automation/app/jit.py
- ../governance-automation/app/reviewer_identity.py
- ../policies/access.rego
- ../policies/access_test.rego
- ../policies/appsmith_publish_review_test.rego
- ../scripts/bootstrap-vault.sh
- ../scripts/configure-lo1-vault-grants.py
- ../scripts/install-credential-maintenance-launchagent.py
- ../scripts/issue-owner-context-credential.py
- ../scripts/maintain-vault-credentials.py
- ../scripts/vault_credential_rotation.py
- ../scripts/provision-lo4-access-policies.sh
- ../scripts/verify-lo4-jit-lifecycle.py
- ../scripts/verify-lo4-live-vault-identity.py
- ../vault/appsmith-discovery.hcl
- ../vault/enterprise-discovery.hcl
- ../vault/governance-api.hcl
- ../vault/governance-automation.hcl
- ../vault/policies/lcnc-access-developer.hcl
- ../vault/policies/lcnc-access-viewer.hcl
- ../vault/policies/lcnc-security-reviewer.hcl
- ../vault/policies/lcnc-senior-security-reviewer.hcl
- ../database/migrations/010_access_decisions.sql
- ../database/migrations/015_jit_privileges.sql
- ../database/migrations/022_owner_context_classification.sql
- ../database/migrations/025_governance_review_lock.sql
- ../database/migrations/027_lo2_verified_reviewer_authority.sql
- ../compliance/evidence/CR-003-LO4.2-access-privilege-acceptance.md
- ../compliance/evidence/lo5-2-secrets-management-acceptance.md
- ../compliance/evidence/objective14-secrets-management.md
- ../compliance/lo4-3-egress-acceptance.md
- ../docs/runbooks/credential-maintenance.md

Supporting architecture:

- architecture-reference-register.md
- security-architecture.md
- threat-model.md
- diagrams/04-security-trust-boundaries.md
- governance-workflow.md
- database-architecture.md
- data-flow-diagram.md
- network-architecture.md

## 16. Remaining acceptance

- Final identity and privilege branch review.
- Exact role and policy semantic reconciliation.
- Credential maintenance and recovery consistency.
- Final Mermaid parsing and rendering.
- Cross-diagram consistency verification.
- Existing residual-risk and assurance follow-through.

No application, database, identity or deployment changes
are introduced by this architecture document.
