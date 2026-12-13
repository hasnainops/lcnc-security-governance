# Governance Decision Flow

## 1. Purpose

WF-01 decision-precedence detail.

This diagram distinguishes the shared deterministic governance
decision function from the additional automatic Appsmith
governance evidence safeguards.

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Master logical architecture:
d3e611fa2d3e2466d5275bee6fb78813bba96e0b

## 2. Decision authority and automatic evidence safeguards

```mermaid
flowchart TD

    INPUT["Application facts and deterministic risk assessment"]
    OPA["Evaluate mandatory governance policy"]
    VALID{"Valid policy response?"}
    ERROR["Evaluation failure; no new automatic clearance"]

    DENY{"Policy denies?"}
    BLOCK["BLOCK"]

    CLASS{"Classification review required?"}
    DIAG{"Diagnostic anomaly status?"}
    ANOM{"Assessed anomaly detected?"}
    LEVEL{"Deterministic risk level"}

    LOW["Base AUTO_APPROVE"]
    MED["Base BUSINESS_REVIEW"]
    HIGH["Base SECURITY_REVIEW"]

    MODE{"Automatic Appsmith evaluation?"}
    COMPLETE{"Applicable assessment evidence complete?"}

    REVIEW["SECURITY_REVIEW with applicable reasons"]
    PRESERVE["Preserve selected base outcome"]

    PERSIST["Applicable decision persistence"]
    ROUTE["Separate training and approval-routing operations"]

    INPUT --> OPA --> VALID

    VALID -->|"No"| ERROR
    VALID -->|"Yes"| DENY

    DENY -->|"Yes"| BLOCK --> PERSIST
    DENY -->|"No"| CLASS

    CLASS -->|"Yes"| HIGH
    CLASS -->|"No"| DIAG

    DIAG -->|"Yes"| HIGH
    DIAG -->|"No"| ANOM

    ANOM -->|"Yes"| HIGH
    ANOM -->|"No"| LEVEL

    LEVEL -->|"Low"| LOW
    LEVEL -->|"Medium"| MED
    LEVEL -->|"Other risk levels"| HIGH

    LOW --> MODE
    MED --> MODE
    HIGH --> MODE

    MODE -->|"No"| PRESERVE
    MODE -->|"Yes"| COMPLETE

    COMPLETE -->|"No"| REVIEW
    COMPLETE -->|"Yes"| PRESERVE

    REVIEW --> PERSIST
    PRESERVE --> PERSIST

    PERSIST --> ROUTE

    classDef success fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef review fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef failure fill:#fee2e2,stroke:#dc2626,color:#7f1d1d

    class LOW success
    class MED,HIGH,REVIEW review
    class BLOCK,ERROR failure
```

## 3. Shared decision function

The inspected determine_outcome function applies this order:

1. Mandatory governance policy denial.
2. Advisory classification review requirement.
3. Diagnostic anomaly status.
4. Assessed anomaly detection.
5. Deterministic risk-level routing.

The first applicable rule determines the base outcome.

| Condition | Base outcome | Decision status |
|---|---|---|
| Policy denies | BLOCK | blocked |
| Classification review required | SECURITY_REVIEW | pending_review |
| Diagnostic anomaly state | SECURITY_REVIEW | pending_review |
| Assessed anomalous state | SECURITY_REVIEW | pending_review |
| Otherwise low risk | AUTO_APPROVE | completed |
| Otherwise medium risk | BUSINESS_REVIEW | pending_review |
| Otherwise other risk levels | SECURITY_REVIEW | pending_review |

The diagnostic branch remains part of the inspected decision
function.

Its existence does not establish that every current anomaly
assessment uses that diagnostic path.

AI/ML is advisory.

A deterministic risk score does not override hard policy.

## 4. Additional automatic governance safeguards

The automatic Appsmith path validates applicable observation
freshness before evaluating the base outcome.

For a valid policy ALLOW, incomplete evidence requires
SECURITY_REVIEW.

The inspected additional review conditions include:

- Incomplete discovery collection.
- Unavailable current classification assessment.
- Unknown or absent authoritative classification.
- Unavailable current anomaly assessment.
- Incomplete or unsuccessful security scan.

These conditions supplement the base decision function.

They do not override mandatory BLOCK.

Observation freshness is checked again before the applicable
decision transaction completes.

Missing or stale observations and dependency failures are
distinct from valid governance policy denial.

The decision may be newly persisted or reused under the
applicable fingerprint contract.

See ../governance-workflow.md for the transaction boundary,
training assignment and routing retry behavior.

## 5. Decision status versus human approval

AUTO_APPROVE is an automatic governance decision.

A separate human confirmation request can be created
when downstream routing succeeds.

The initial completed governance status does not mean that
the human confirmation request has been completed.

BUSINESS_REVIEW and SECURITY_REVIEW require applicable
human accountability through the approval lifecycle.

BLOCK cannot be overridden by human approval.

An approved review does not automatically establish publication
eligibility.

The separate publication preflight applies its own release,
policy, evidence and training requirements.

## 6. Implementation traceability

- ../../governance-api/app/workflow.py
- ../../governance-api/app/automatic_governance.py
- ../../governance-api/app/policy.py
- ../../governance-api/app/appsmith_publish.py
- ../../governance-automation/app/
- ../../policies/
- ../governance-workflow.md
- ../architecture-reference-register.md

This is a source-level architecture reconciliation.

It does not establish new runtime acceptance or final
portfolio rendering.
