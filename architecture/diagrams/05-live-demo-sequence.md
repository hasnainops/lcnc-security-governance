# Integrated Examination Demonstration Architecture

## 1. Purpose and scope

This proposed examination demonstration replaces the
original fixed-score demonstration narrative.

Source architecture checkpoint:
c959c768f466d81c63a5a9950d4ad09ea00e5d25

Previous demonstration SHA-256:
f15d56c72ab16fd49db07b3f5d29c9567ea5f521f5ae6b1e54f287149b0c8f24

STRIDE is the sole threat-modelling framework.

This is not a newly executed acceptance test.

The final demonstration preparation and rehearsal
belong to Steps 197 and 199.

Separate controlled fixtures may be used for different
learning objectives.

## 2. DEMO-01 - Integrated demonstration sequence

```mermaid
sequenceDiagram

    actor Operator
    actor Owner
    actor Reviewer

    participant Proxy as Appsmith Proxy
    participant App as Appsmith
    participant Disc as Discovery
    participant Route as API Caddy
    participant API as Governance API
    participant Vault
    participant ML as ML Analytics
    participant Risk as Risk Engine
    participant Scan as Scanner
    participant OPA
    participant Auto as Automation
    participant DB as PostgreSQL
    participant Portal
    participant GW as Gateway
    participant DLP
    participant Receiver as Approved Test Receiver

    Note over Operator,Portal: Proposed demonstration modules using separate controlled fixtures

    Note over Owner,App: LO1 fixture creation requires a supported authorized test path

    Owner->>Proxy: Exercise prohibited creation or clone request
    Proxy-->>Owner: Expected rejection under current guard

    Note over Disc,App: Use an independently prepared authorized source fixture

    loop Applicable scheduled discovery cycle
        Disc->>App: Collect supported source observations
        App-->>Disc: Actual observed metadata
        Disc->>Route: Inventory and observation handoff
        Route->>API: Applicable evidence request
        API->>DB: Persist applicable source evidence
    end

    Note over API,Scan: Applicable assessment orchestration as defined by WF-01

    API->>ML: Applicable assessment request
    ML-->>API: Advisory result or unavailable evidence

    API->>Risk: Evaluate actual application facts
    Risk-->>API: Actual deterministic risk

    API->>Scan: Inspect applicable source evidence
    Scan-->>API: Actual findings

    API->>OPA: Applicable application policy evaluation
    OPA-->>API: Policy result or evaluation failure

    alt Valid mandatory evaluation and current evidence
        API->>DB: Commit new or reused governance decision
        API->>DB: Reconcile applicable required training

        alt Assignment reconciliation succeeds
            API->>Auto: Route applicable governance outcome
            Auto-->>API: Applicable routing result
        else Assignment reconciliation fails
            Note over API,DB: Preserve decision and applicable stale or pending state
        end
    else Mandatory evaluation unsuccessful
        Note over API,DB: No successful new authorization
    end

    Portal->>Route: Retrieve applicable evidence
    Route->>API: Read persisted records
    API->>DB: Read applicable current and historical evidence
    API-->>Route: Actual evidence response
    Route-->>Portal: Actual application state

    Note over Owner,App: LO2 governed publication fixture

    Owner->>Proxy: Request governed publication
    Proxy->>Route: Mandatory publication preflight
    Route->>API: Applicable current eligibility request
    API-->>Route: Applicable preflight result
    Route-->>Proxy: Applicable authorization response

    alt Denied or unavailable
        Proxy-->>Owner: Reject governed publication
    else Valid applicable permission
        Proxy->>App: Forward corresponding publish request
        App-->>Proxy: Actual native operation result
        Proxy-->>Owner: Actual operation response
    end

    Note over Owner,Auto: LO6 and LO3 controlled owner and review fixtures

    Owner->>Portal: Submit owner declaration
    Portal->>Route: Authenticated scoped operation
    Route->>API: Verify applicable current owner credential

    alt Owner authorization valid
        API->>DB: Persist applicable declaration
    else Authorization invalid
        API-->>Route: Reject owner operation
    end

    Owner->>Proxy: Applicable authorized source remediation
    Proxy->>App: Permitted edit

    Note over Disc,DB: Obtain fresh observations and complete applicable reassessment

    Note over API,Auto: Decision persistence and training assignment precede applicable routing

    Reviewer->>Auto: Attempt applicable review with required training incomplete
    Auto->>Vault: Verify applicable security reviewer
    Vault-->>Auto: Verified identity and policy or rejection
    Auto->>DB: Inspect applicable current request and training readiness
    Auto-->>Reviewer: Expected rejection when training gate remains unsatisfied

    Owner->>Portal: Submit required training completion
    Portal->>Route: Authenticated completion request
    Route->>API: Verify current owner and matching active assignment

    alt Valid required completion
        API->>DB: Commit completion, assignment update and event
        API-->>Route: Actual completion response
        Route-->>Portal: Actual result
    else Unauthorized or duplicate completion
        API-->>Route: Reject completion
        Route-->>Portal: Actual rejection
    end

    Reviewer->>Auto: Submit applicable authorized review
    Auto->>Vault: Verify required reviewer authority
    Vault-->>Auto: Applicable identity result

    alt Applicable review requirements satisfied
        Auto->>DB: Persist applicable review decision
        Auto-->>Reviewer: Actual decision
    else Mandatory review requirement unsatisfied
        Auto-->>Reviewer: Reject or retain unresolved review
    end

    Note over Owner,App: Recheck current publication eligibility independently

    Note over Operator,Receiver: LO4 controlled synthetic transfer fixture

    Operator->>Auto: Request application-scoped export privilege
    Reviewer->>Auto: Submit authorized privilege decision

    Note over Auto,DB: Verify issued grant identity, scope and active state

    Operator->>Route: Controlled egress request
    Route->>API: Applicable authenticated request

    API->>Vault: Verify caller identity
    Vault-->>API: Applicable identity result

    alt Caller identity valid

        API->>OPA: Applicable access authorization
        Note over API,Auto: Access evaluation can use an applicable JIT lookup
        OPA-->>API: Applicable access decision
        API->>DB: Persist applicable access evidence

        alt Access permitted

            API->>Auto: Independently require matching active export grant
            Auto-->>API: Applicable grant result

            alt Required grant valid

                API->>OPA: Mandatory application policy evaluation
                OPA-->>API: Applicable policy result

                alt Application policy allows

                    Note over API,GW: Apply initial destination validation before evaluation

                    alt Initial destination valid

                        API->>GW: Applicable transfer evaluation
                        GW->>DLP: Applicable content inspection
                        DLP-->>GW: Inspection result or failure
                        GW-->>API: Evaluation result or failure

                        alt Evaluation valid

                            API->>DB: Persist transfer evaluation

                            alt Evaluation persisted

                                alt Transfer BLOCK

                                    API->>DB: Attempt blocked_before_send receipt
                                    Note over API,Receiver: No outbound send

                                else Transfer ALLOW

                                    alt Final destination validation rejects

                                        Note over API,Receiver: No unsafe connection
                                        API->>DB: Attempt rejected_after_allow receipt
                                        Note over API,DB: Preserve ALLOW verdict; record final rejection separately

                                    else Final destination validation succeeds

                                        API->>Receiver: Authorized controlled HTTPS execution

                                        alt HTTP response observed
                                            Receiver-->>API: Actual upstream HTTP response
                                            API->>DB: Attempt forwarded_upstream receipt
                                        else Transport failure or uncertain delivery
                                            Note over API,Receiver: Delivery not established
                                            API->>DB: Attempt delivery_unconfirmed receipt
                                        end

                                    end

                                end

                            else Evaluation persistence fails
                                Note over API,Receiver: Stop before outbound execution
                            end

                        else Gateway evaluation unavailable or invalid
                            Note over API,Receiver: No valid evaluation and no controlled send
                        end

                    else Initial destination rejected
                        Note over API,Receiver: Reject before Gateway evaluation
                    end

                else Application policy denied or unavailable
                    Note over API,Receiver: Stop controlled operation
                end

            else Required grant absent or invalid
                Note over API,Receiver: Stop controlled operation
            end

        else Access denied or unavailable
            Note over API,Receiver: Stop controlled operation
        end

    else Caller identity invalid or unavailable
        Note over API,Receiver: Reject protected request
    end

    Note over API,DB: Receipt persistence failure is independent of execution outcome

    API-->>Route: Actual operation result or failure
    Route-->>Operator: Actual response

    Operator->>Auto: Revoke applicable temporary grant
    Note over Operator,Auto: Verify subsequent applicable denial

    Portal->>Auto: Read executive summary through exact Nginx route
    Auto->>DB: Aggregate persisted governance records
    Auto-->>Portal: Actual executive results

    Note over Operator,Portal: Inspect operational health, functions and metrics separately

    Note over Operator,Portal: Present LO5 CI evidence and isolated native acceptance
```

This sequence composes complementary capabilities rather than
claiming a literal universal execution trace.

The assessment and authorization interactions are illustrative.

The sequence composes separately applicable scenarios.

It is not an executable script requiring every depicted
operation to succeed sequentially against one application.

The creation rejection is an expected security outcome
under the currently inspected proxy guard.

An independently prepared source fixture must originate
from a supported authorized test path.

Do not disable or evade the operational publication
guard to prepare that fixture.

The actual automatic discovery sequence and assessment
ordering remain defined by WF-01.

The controlled-egress handler verifies the caller,
evaluates access authorization, independently requires
the matching active export grant, and checks application
policy before controlled transfer evaluation.

The access-authorization implementation can itself
consult the applicable JIT service.

The later mandatory export grant check is distinct.

Initial destination validation precedes Gateway evaluation.

An invalid evaluation is not a persisted BLOCK verdict.

Evaluation persistence is required before controlled
outbound execution can proceed.

Receipt persistence is a subsequent evidence operation.

No successful receipt may be assumed when its write fails.

The corrected receipt constraint distinguishes an ALLOW
evaluation from a subsequent destination rejection.
Confirm migration 029 is applied in the target database.

WF-01 through WF-07 retain the detailed operation-specific
ordering, transaction and failure contracts.

The separate historical fixtures must not be described
as one previously accepted continuous execution.

## 3. Demonstration preparation

Before the final authorized demonstration:

1. Establish the accepted post-remediation source checkpoint.
2. Confirm image provenance and applicable runtime configuration.
3. Verify readiness of required services.
4. Identify controlled synthetic fixtures and initial states.
5. Establish scoped owner and reviewer authority.
6. Prepare an independently observable approved test receiver.
7. Record actual policy, model and source versions.
8. Prepare historical CI and native acceptance evidence.
9. Define applicable cleanup and recovery requirements.
10. Investigate any unexpected mandatory failure.

Do not reset the operational database simply to produce
a clean-looking demonstration.

Do not change risk calculations or weaken policies to
force predetermined outcomes.

Do not include reusable credentials in published evidence.

## 4. Demonstration modules

| Module | Objective | Expected observation |
|---|---|---|
| DEMO-A | LO1 | Scheduled discovery and persisted inventory |
| DEMO-B | LO2 | Security findings, dynamic compliance and publication denial |
| DEMO-C | LO3 | Actual risk, governance routing and accountable review |
| DEMO-D | LO6 | Guidance, required training and authenticated completion |
| DEMO-E | LO2 / LO3 | Fresh reassessment and applicable publication eligibility |
| DEMO-F | LO4 | Scoped access and temporary privilege lifecycle |
| DEMO-G | LO4 | Permitted and prohibited controlled transfers |
| DEMO-H | LO5 | CI, credential and vulnerability acceptance |
| DEMO-I | Cross-cutting | Executive and operational visibility |

## 5. Required demonstration evidence

### LO1 - Discovery and AI-assisted assessment

Establish that the new fixture was absent from the
applicable inventory baseline.

Use a designated new source fixture prepared through
a supported and explicitly authorized test path.

Establish the inventory baseline before its applicable
scheduled discovery observation.

The current operational proxy intentionally rejects
identified application creation and clone routes that
can automatically publish.

If a supported live creation path is not available,
retain the original scoped creation and discovery evidence
and identify the remaining live-demo fixture limitation.

A pre-existing fixture does not by itself prove newly
created application detection.

Record source identity, application UUID, observation
timestamps and applicable assessment provenance.

Distinguish unregistered inventory from an ML-supported
Shadow IT candidate.

Do not assume every unregistered application is anomalous.

Show actual model status and incomplete evidence.

Model evaluation uses scoped synthetic datasets, not
certified enterprise telemetry.

Deterministic risk is not an ML probability.

### LO2 - Policy, scanning and publication

Show actual findings from supported application evidence.

Distinguish pass, fail and not_assessed.

Demonstrate applicable publication denial using a
controlled prohibited configuration.

Apply supported remediation and obtain fresh evidence.

The isolated native Appsmith release guard acceptance
belongs to the separate implementation commit:

c43614b584bb708c0873110d6383c2df3ab2af56

The native patch is not deployed in stock operational Appsmith.

The isolated release-binding acceptance remains distinct
from the current stock proxy demonstration.

The expected guarded creation and clone rejection must
not be described as an implementation failure.

The ability to demonstrate supported new application
creation in an authorized environment must be reconciled
with LO1 and LO2 during final assurance.

Conditional preflight permission is not proof of
native publication commit.

### LO3 - Risk and approval

Present actual deterministic risk and contributing factors.

Do not require a predetermined score of 90 or 20.

Show the applicable policy result, governance outcome,
approval request and reviewer authority.

Use retained escalation evidence where a new controlled
escalation is not authorized for the demonstration.

Do not manipulate deadlines or database records to
simulate a successful escalation.

Distinguish AUTO_APPROVE from human confirmation,
current eligibility and actual execution.

Executive aggregates are not Prometheus event totals.

### LO6 - Citizen developer enablement

Show applicable control evidence, secure development
guidance, score, badge and achievement.

Use the scoped current-owner credential.

Demonstrate expected rejection while applicable required
training remains incomplete.

Complete legitimate synthetic fixture assignments through
the authenticated operation.

Show persisted completion, assignment state and event.

Training completion is authenticated self-attestation,
not independently verified mastery.

An achievement improvement does not automatically improve
the underlying technical compliance score.

Subject-specific status and application-wide approval
readiness remain distinct.

The current-owner training lifecycle concern remains open.

### LO4 - Access and JIT

Show the verified identity and applicable action.

Exercise a matching temporary privilege under the
authorized request and reviewer contract.

Demonstrate expected denial without required privilege.

Demonstrate applicable permission when required grant
and policy conditions are satisfied.

Access evaluation is not execution.

Revoke the temporary grant after use.

Verify applicable subsequent denial.

Use retained expiry evidence or separately authorized
expiry verification.

### LO4 - Controlled egress

Use synthetic content and an approved controlled receiver.

Establish the independent receiver observation baseline.

Demonstrate applicable authorized execution and prohibited
transfer rejection.

Correlate actual evaluation and enforcement records.

Distinguish initial destination rejection, authorization
failure, invalid Gateway response, persisted BLOCK,
evaluation persistence failure, final destination rejection,
observed upstream response and uncertain delivery.

Verify receipt persistence independently.

An ALLOW followed by final destination rejection records
rejected_after_allow while preserving the original ALLOW.
Verify the database migration and receipt independently.

Do not infer delivery from ALLOW alone.

Do not infer absence of delivery from an uncertain response.

Any receipt write failure still requires separate assessment
before final MVP freeze.

Revoke temporary access and safely restore authorized
temporary destination configuration.

### LO5 - DevSecOps

Present actual workflow definitions and retained gate results.

Distinguish negative tests, corrected candidate results
and isolated deployment acceptance.

The Objective 15 accepted scanner deployment was isolated
inside the applicable CI runner environment.

It was not an automatic operational Compose update.

SonarQube availability is not a mandatory CI quality gate.

Explain Vault AppRole scope and dynamic database credentials
without exposing secrets.

Present attributable vulnerability remediation evidence.

Current runtime vulnerability status requires applicable
final assessment.

## 6. Demonstration acceptance matrix

| Category | Successful demonstration requirement |
|---|---|
| Positive operation | Actual permitted result and evidence |
| Negative operation | Expected rejection without prohibited execution |
| Incomplete evidence | Accurate pending or unavailable state |
| Dependency failure | Applicable failure behavior preserved |
| Review | Current request, authority and training gates retained |
| Publication | Conditional permission distinguished from commit |
| Transfer | Evaluation distinguished from delivery |
| Persistence | Records correlated using actual identities |
| Monitoring | Health, freshness and functional status distinguished |
| Cleanup | Temporary credentials, grants and fixture changes handled safely |

Expected negative security tests must remain negative.

Unexpected mandatory acceptance failure requires correction
and successful revalidation.

## 7. Evidence categories

| Category | Interpretation |
|---|---|
| LIVE | Observed in the current authorized session |
| HISTORICAL | Retained earlier acceptance |
| ISOLATED | Separately controlled acceptance environment |
| PROPOSED | Not yet executed design or procedure |
| OPEN | Unresolved defect or assurance requirement |

Every demonstration claim must retain its evidence category.

Historical receipts remain unchanged.

## 8. Failure and recovery procedure

If an unexpected operation fails:

1. Record the actual failure.
2. Determine whether execution or persistence occurred.
3. Inspect applicable evidence.
4. Identify the failed dependency or security prerequisite.
5. Correct the confirmed cause through an authorized change.
6. Repeat the applicable validation.
7. Retain the actual result.

Do not automatically repeat uncertain writes or external sends.

Do not weaken policy, remove training gates, bypass
authorization or substitute mock successful responses.

Historical fallback evidence must be identified as historical.

It does not close a current mandatory failure.

## 9. Final demonstration readiness

The final demonstration must be reconciled against the
accepted post-remediation implementation.

Step 197 prepares the detailed live runbook.

Step 199 performs the final rehearsal.

Verify migration 029 and current-owner training behavior in
the final environment before presenting their acceptance.

No new runtime acceptance has occurred.

## 10. Supporting architecture

- ../unified-security-governance-view-design.md
- 01-executive-architecture.md
- 02-technical-components.md
- 03-governance-decision-flow.md
- 04-security-trust-boundaries.md
- ../governance-workflow.md
- ../identity-access-architecture.md
- ../citizen-developer-enablement-architecture.md
- ../devsecops-architecture.md
- ../observability-operational-recovery-architecture.md
- ../enterprise-deployment.md
- ../threat-model.md

The unified architecture contains the source and
historical acceptance provenance.

No demonstration or acceptance record is modified.
