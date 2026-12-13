# LCNC Security Governance - DevSecOps and Software Supply-Chain Architecture

## 1. Purpose and baseline

This document defines the implemented software assurance,
security-testing, vulnerability-management, candidate-artifact
and deployment acceptance boundaries of the scoped MVP.

Implementation baseline:
38c04501ac4a59ec6bfdf14e3a90fe7bc8e57842

Architecture checkpoint:
181d6030d3fc9ca54f855203921a89d54cc24cb8

STRIDE is the sole threat-modelling framework.

CAP-12 represents software-validation and CI responsibilities.

TB-09 separates version-controlled source and candidate
validation from operational runtime acceptance.

The six views elaborate WF-05.

They do not introduce additional deployed services.

## 2. DS-01 - Secure software development lifecycle

```mermaid
flowchart LR

    CHANGE["Source, policy or dependency change"]
    GIT["Version-controlled candidate"]
    CI["CAP-12 Applicable CI workflows"]
    VALID{"Applicable validation successful?"}
    FAIL["Failure evidence and remediation"]
    PASS["Candidate-specific validation evidence"]

    REVIEW["Human review and acceptance decision"]
    OPERATOR["Explicit local deployment decision"]
    RUNTIME["Operational Compose runtime"]

    MON["CMP-08 Prometheus and CMP-19 Grafana"]
    STATUS["CAP-09 and CAP-10 Operational observations"]
    BACKLOG["Identified remediation requirements"]

    CHANGE --> GIT --> CI --> VALID
    VALID -->|"No"| FAIL
    FAIL -.-> CHANGE

    VALID -->|"Yes"| PASS
    PASS -.-> REVIEW
    REVIEW -.-> OPERATOR
    OPERATOR -.-> RUNTIME

    RUNTIME --> MON
    RUNTIME --> STATUS

    MON -.-> BACKLOG
    STATUS -.-> BACKLOG
    BACKLOG -.-> CHANGE
```

The diagram describes the secure development lifecycle.

It is not one universal sequential CI pipeline.

Different workflows have separate triggers, runners,
tests and artifact contracts.

Dashed arrows identify human decisions or conditional
feedback rather than automatic deployment integration.

Operational observations can motivate remediation.

No automated monitoring-to-patching feedback controller
is established.

## 3. DS-02 - Actual CI workflow triggers and gates

```mermaid
flowchart TD

    PUSH["Push to configured main or feature branch"]
    PRMAIN["Pull request targeting main"]
    PRANY["Pull request without branch filter"]
    PRPATH["Main-targeted PR matching scanner or workflow paths"]
    SCHEDULE["Tuesday 05:23 UTC schedule"]
    MANUAL["Applicable manual workflow dispatch"]

    GATE["DevSecOps Security Gate"]
    VALID["Security Validation"]
    OBJ["Objective 15 Remediation"]
    ZAP["OWASP ZAP Baseline"]

    PY["Python security tests"]
    OPA["OPA policy tests"]
    REPO["Tracked env check and Trivy filesystem scan"]

    CHECK["Syntax, risk, dependency and status tests"]
    CONFIG["OPA and Compose validation"]
    SECRET["Trivy vulnerability, secret and misconfiguration scan"]

    IMAGE["Scanner candidate validation and image gate"]
    DAST["Isolated API baseline scan"]

    GRESULT["DevSecOps workflow result"]
    VRESULT["Security Validation result"]
    ORESULT["Objective 15 workflow result"]
    ZRESULT["ZAP workflow result"]

    PUSH --> GATE
    PUSH --> VALID
    PUSH --> ZAP

    PRMAIN --> GATE
    PRMAIN --> ZAP
    PRANY --> VALID
    PRPATH --> OBJ

    SCHEDULE --> VALID

    MANUAL --> VALID
    MANUAL --> OBJ
    MANUAL --> ZAP

    GATE --> PY --> GRESULT
    GATE --> OPA --> GRESULT
    GATE --> REPO --> GRESULT

    VALID --> CHECK --> CONFIG --> SECRET --> VRESULT

    OBJ --> IMAGE --> ORESULT
    ZAP --> DAST --> ZRESULT
```

The four result nodes represent independent workflow results.

The three DevSecOps Security Gate jobs contribute to that
workflow's outcome.

The Security Validation steps belong to its separate
validation job.

A single repository event may satisfy multiple workflow
trigger conditions.

The pull-request nodes describe trigger filters rather than
mutually exclusive types of pull request.

No shared aggregate required repository check is implied.

The configured schedule and manual dispatch mechanisms remain
subject to GitHub Actions repository and workflow availability.

### Actual workflow trigger matrix

| Workflow | Push | Pull request | Schedule | Manual |
|---|---|---|---|---|
| devsecops-security.yml | main and feature/mvp-v3-enterprise-automation | main | No | No |
| security-validation.yml | main and feature/mvp-v3-enterprise-automation | Configured without branch filter | Tuesday 05:23 UTC | Yes |
| objective15-remediation.yml | No | main; scanner and own workflow path filters | No | Yes |
| zap-baseline.yml | main and feature/mvp-v3-enterprise-automation | main | No | Yes |

The Objective 15 manual dispatch accepts a boolean
deploy input, default false.

An arbitrary push to the architecture assurance branch
does not match the listed push branch filters.

The weekly schedule is a configured GitHub Actions
trigger, not proof that every scheduled run occurs.

### DevSecOps Security Gate

The workflow contains three independent jobs:

- Python Security Tests.
- OPA Policy Tests.
- Repository Security Scan.

Python 3.13 test dependencies are installed using
ci/python-security-requirements.lock.txt with binary-only
and required-hash restrictions.

The selected tests cover ML Analytics, Security Scanner,
DLP Engine and Integration Gateway.

OPA policy tests use OPA 1.19.0.

The repository job explicitly fails if a runtime .env
file is tracked by Git.

The Trivy filesystem scan evaluates vulnerabilities
and misconfigurations.

It does not configure the Trivy secret scanner in this job.

### Security Validation

The workflow contains a separate validation job.

It compiles applicable Python source and runs selected
risk-engine, dependency-failure and platform-status tests.

It checks and tests OPA policies.

It validates Docker Compose configuration.

Its Trivy filesystem scan includes vulnerability,
secret and misconfiguration scanners.

It uses Trivy v0.73.0 and OPA 1.19.0.

Its Python dependency installation is not equivalent
to the hash-locked test installation in the dedicated
DevSecOps and Objective 15 workflows.

### Mandatory gate interpretation

A blocking step or job failure prevents successful
completion of the applicable workflow or dependent job.

It does not independently establish that every repository
branch is protected against merging.

Current branch protection, environment reviewer settings
and repository bypass permissions are external
configuration boundaries.

The historical required-reviewer evidence must not be
represented as a fresh inspection of those settings.

## 4. DS-03 - Security testing architecture

```mermaid
flowchart TD

    SOURCE["Version-controlled candidate source"]

    PY["Pytest selected regressions"]
    OPA["OPA policy checks and tests"]
    COMPOSE["Compose configuration validation"]
    FS["Trivy filesystem analysis"]
    SONAR["CMP-20 Separate SonarQube analysis"]

    SCANNERBUILD["Objective 15 Security Scanner image build"]
    IMAGE["Trivy Security Scanner image vulnerability scan"]

    APIBUILD["Separate Governance API DAST image build"]
    ISOLATED["Isolated Governance API runtime"]
    READY{"Local docs endpoint reachable?"}
    ZAP["OWASP ZAP baseline"]
    ZFAIL["DAST preparation unsuccessful"]

    EVIDENCE["Separate validation results and reports"]

    SOURCE --> PY --> EVIDENCE
    SOURCE --> OPA --> EVIDENCE
    SOURCE --> COMPOSE --> EVIDENCE
    SOURCE --> FS --> EVIDENCE
    SOURCE --> SONAR --> EVIDENCE

    SOURCE --> SCANNERBUILD --> IMAGE --> EVIDENCE

    SOURCE --> APIBUILD --> ISOLATED --> READY

    READY -->|"No"| ZFAIL --> EVIDENCE
    READY -->|"Yes"| ZAP --> EVIDENCE
```

The image and isolated API branches refer to different
applicable workflow build contexts.

The Objective 15 image gate builds Security Scanner.

The ZAP workflow separately builds Governance API.

The two build paths have distinct candidate image identities
and distinct validation objectives.

The isolated API readiness check establishes availability of
the local docs endpoint, not successful database connectivity
or complete business-function availability.

The separate SonarQube result is not a mandatory dependency
of either image build workflow.

No single image is implied to satisfy every branch.

### Security testing responsibilities

| Tool or capability | Inspected asset | Coverage limitation |
|---|---|---|
| Pytest | Selected source behavior | Not an exhaustive repository regression |
| OPA | Applicable policy rules | Not universal runtime enforcement validation |
| Compose validation | Deployment configuration syntax and resolution | Not runtime security or health proof |
| Trivy filesystem | Repository dependencies, configuration and applicable secrets | Not every deployed image or runtime state |
| Trivy image | Exact selected candidate image | Limited by scan filters and vulnerability data |
| SonarQube | Separately submitted source analysis | No mandatory tracked CI quality gate |
| OWASP ZAP | Isolated API baseline | Not authenticated end-to-end operational DAST |
| CMP-09 Security Scanner | Observed citizen-application configuration | Distinct from software dependency vulnerability scanning |

### Trivy scan contract

| Scan | Scanner configuration | Severity | Ignore unfixed | Exit code on qualifying findings |
|---|---|---|---|---|
| DevSecOps repository | vuln,misconfig | HIGH,CRITICAL | true | 1 |
| Security Validation repository | vuln,secret,misconfig | HIGH,CRITICAL | true | 1 |
| Objective 15 pre-deployment | vuln | HIGH,CRITICAL | true | 1 |
| Objective 15 post-deployment | vuln | HIGH,CRITICAL | true | 1 |

The ignore-unfixed setting limits applicable vulnerability
findings considered by these gates.

The configured severity filter excludes findings outside
the selected HIGH and CRITICAL gate scope.

Consequently, a successful result is a statement about
the applicable scan configuration and candidate, not an
unconditional security certification.

The same candidate can produce different results when
the vulnerability database or effective scanner configuration
changes.

A successful gate means that the configured failure
conditions were not triggered.

It does not establish zero vulnerabilities of every
severity, including unfixed vulnerabilities.

The DevSecOps Trivy action is commit-pinned, but the
workflow does not explicitly pin a Trivy binary version.

Security Validation and Objective 15 explicitly select
Trivy v0.73.0.

### OWASP ZAP boundary

The tracked ZAP workflow:

- Builds a separate Governance API image.
- Starts it inside the CI runner.
- Publishes its port 8000.
- Waits for the local /docs endpoint.
- Runs the ZAP baseline using host networking.
- Targets http://127.0.0.1:8000/docs.
- Produces JSON and HTML reports.
- Uploads available reports through its always-run step.

The workflow waits for the docs endpoint using its bounded
30-attempt loop and two-second retry sleep.

The runner publishes the API using 8000:8000.

This is a runner-local test deployment context, but the
publication is not explicitly restricted to loopback binding.

The ZAP target itself uses the local loopback address.

The baseline uses ghcr.io/zaproxy/zaproxy:stable.

The workflow prepares report-directory ownership for the
ZAP container user and restores runner ownership before
attempting report upload.

An always-run report upload step does not guarantee that
a valid report exists after every preparation or scan failure.

The -I option makes warnings alone non-blocking.

Scan execution errors or qualifying failures can still
fail the applicable job.

The workflow does not provision the complete operational
database, Vault, OPA and application integration environment.

It does not establish complete authenticated API DAST
or penetration-testing coverage.

The stable ZAP image tag is not an immutable digest pin.

The checkout step does not explicitly disable
persist-credentials in this workflow.

### SonarQube boundary

CMP-20 SonarQube is separately deployed analysis tooling.

sonar-project.properties provides tracked analysis
configuration.

The four inspected GitHub Actions workflow definitions
do not establish a mandatory SonarQube quality gate.

Historical SonarQube remediation and quality results
remain attributable to their specific analyses.

Runtime availability is not proof of a new successful scan.

## 5. DS-04 - Container hardening and supply-chain security

```mermaid
flowchart TD

    SRC["Version-controlled service source"]
    DEP["Service dependency definitions"]
    LOCK["Applicable hash-locked dependencies"]
    BASE["Selected base image"]
    BUILD["Service Dockerfile build"]
    USER["Applicable non-root runtime configuration"]
    IMAGE["Candidate container image"]

    SCAN["Applicable vulnerability validation"]
    ID["Candidate image identity and evidence"]
    REVIEW["Separate operational acceptance"]

    SRC --> BUILD
    DEP --> BUILD
    LOCK --> BUILD
    BASE --> BUILD

    BUILD --> USER --> IMAGE
    IMAGE -.-> SCAN --> ID
    ID -.-> REVIEW
```

Hash-lock enforcement applies only to the applicable
service build definitions.

A Dockerfile is not itself proof of the effective
running image configuration.

### Committed service build inventory

| Build context | Final declared USER | Hash-enforced Python installation | Dockerfile SHA-256 |
|---|---|---|---|
| discovery | `10001:10001` | No | `37939c9c15a82c859ea9c1291e4db4a06e003940d1ebc5a53710d14a366411fd` |
| dlp-engine | `10001:10001` | Yes | `36cd77264617cc59434c359b4eb61c9b77e9de49e93ecb88a3e7da74b33a6388` |
| enterprise-discovery | `10001:10001` | Yes | `0823da4f519f78dd1ff9d09fe76e20ca00c9d404dbd55cada16662eb6ae1b4f1` |
| governance-api | `10001:10001` | No | `ff5ff386a57c50fff7170c1e6b92bcefb08aff0fd54ec531c6851b7f59b26a9b` |
| governance-automation | `10001:10001` | Yes | `23bbe0caef81838bb38de3725ea6e058b3980042250877c965612693fcd0c76c` |
| governance-portal | `101` | Not applicable | `d1055195d39190dd374b1bf206417c9172a5651983525506483555c1795c0ea3` |
| integration-gateway | `10001:10001` | Yes | `e67418847ef898de9d716748d890554bd2dd2631254a75a661d94dd39df02b80` |
| ml-analytics | `10001:10001` | Yes | `7d66e37d507b0a17cc418bbd43142bccc505a99be106ea0f126f084d3f61d807` |
| risk-engine | `10001:10001` | No | `df1d104e74502df8e59436f2017991b71335daeb8d042b1371e61bf32dc1ca1d` |
| security-scanner | `10001:10001` | Yes | `a91d6118e905f83424e1367ceace73dcb0a7fbd6f3d56616e07ee6e80bbf05f9` |

The final declared USER and hash-enforcement columns
are extracted from the tracked Dockerfiles.

They describe static source configuration, not a
new runtime container inspection.

There are ten service build contexts.

All ten inspected Dockerfiles declare a non-root final USER.

The nine Python service build contexts declare 10001:10001.

The Governance Portal declares user 101.

These declarations do not establish that every deployed
third-party image or effective container configuration
uses the same non-root identity.

The ten service build contexts represent eleven operational
service instances because Governance API has two replicas.

Governance API A and B use the same API build context.

The CI test Dockerfile is separate from the operational
service Dockerfile inventory.

Six Python service build contexts enforce dependency hashes.

Discovery, Governance API and Risk Engine do not have
equivalent inspected hash-lock installation coverage.

The Governance Portal does not use this Python
dependency-installation mechanism.

### Security Scanner image patching

The inspected security-scanner Dockerfile uses
python:3.13-slim.

Its documented security-package update procedure
uses Debian's signed security repository for the
applicable targeted package upgrades.

The inspected package scope includes OpenSSL-related
packages and zlib1g.

The build restores the original repository configuration
after the applicable security update.

Python dependencies are installed through the
hash-locked requirement contract.

The runtime is configured for a non-root user.

This represents an implemented container hardening
and targeted security update mechanism.

It does not guarantee that every future build is
vulnerability-free or reproducible bit-for-bit.

### CI action provenance

| Workflow | Action references | Full commit-SHA references |
|---|---:|---:|
| devsecops-security | 6 | 6 |
| objective15-remediation | 9 | 9 |
| security-validation | 4 | 4 |
| zap-baseline | 2 | 2 |

All 21 inspected Action references use full commit SHAs.

This is a count of reference occurrences, not a count
of distinct third-party Action implementations.

Full action commit-SHA references reduce reliance
on mutable action release tags.

This does not establish immutable runner images,
immutable base images, pinned vulnerability databases
or complete dependency provenance.

There is no claim of universal signed image
attestation, SBOM enforcement or SLSA compliance.

## 6. DS-05 - Vulnerability and patch management

```mermaid
flowchart TD

    DEPENDABOT["Weekly dependency update automation"]
    SCHEDULE["Scheduled Security Validation"]
    FINDING["Vulnerability or dependency finding"]
    MANUAL["Operator or security review"]

    TRIAGE["Assess severity, applicability and available fix"]
    FIX{"Suitable remediation available?"}
    BACKLOG["Retain unresolved finding and risk"]
    PATCH["Prepare controlled source or dependency change"]

    CI["Applicable regression and security gates"]
    PASS{"Validation successful?"}
    RETRY["Investigate and revise candidate"]

    ACCEPT["Candidate acceptance evidence"]
    DEPLOY["Separately authorized operational deployment"]
    RESCAN["Applicable deployment verification and re-scan"]

    DEPENDABOT --> TRIAGE
    SCHEDULE --> FINDING --> TRIAGE
    MANUAL --> TRIAGE

    TRIAGE --> FIX
    FIX -->|"No"| BACKLOG
    FIX -->|"Yes"| PATCH --> CI --> PASS

    PASS -->|"No"| RETRY
    RETRY -.-> PATCH

    PASS -->|"Yes"| ACCEPT
    ACCEPT -.-> DEPLOY
    DEPLOY -.-> RESCAN
    RESCAN -.-> TRIAGE
```

The diagram represents the controlled maintenance lifecycle.

Dependabot is configured for weekly grouped updates
across applicable GitHub Actions, Python, Docker
and Docker Compose dependencies.

Python major-version exclusions apply to the
configured Docker update policy.

Dependency update proposals are not equivalent to
automatic safe installation into the operational MVP.

The scheduled validation workflow can identify findings.

It does not automatically modify or deploy patched images.

A vulnerable dependency, a proposed update, a validated
candidate and an accepted deployed image are separate states.

### Retained image upgrade backlog

| Component | Previously inspected version | Historical upgrade candidate |
|---|---|---|
| CMP-01 Appsmith | 2.2 | 2.4 |
| CMP-19 Grafana | 13.1.3 | 13.3.0 |
| CMP-06 OPA | 1.19.0 | 1.21.4 |
| CMP-03 PostgreSQL | 18.4 | 18.6 |
| CMP-08 Prometheus | 3.13.2 | 3.15.1 |
| CMP-20 SonarQube | 26.7 | 26.9 |

These are previously identified upgrade candidates.

They are not represented as freshly verified current
versions, current latest releases or confirmed fixes
for particular vulnerabilities.

Compatibility, migration, rollback and applicable
security regression requirements remain necessary.

The backlog remains open for targeted assurance
and remediation before the final freeze.

The six historical version transitions are candidates
for further assessment, not an authorization to install
all six upgrades without compatibility review.

A version change alone does not demonstrate that a
particular vulnerability has been remediated.

Applicable image identity, database compatibility,
functional regression and rollback evidence must remain
attributable to each accepted change.

## 7. DS-06 - Validated artifact acceptance and deployment

```mermaid
flowchart TD

    START["Objective 15 applicable PR or manual dispatch"]

    TEST["Scanner tests, OPA tests and Compose validation"]
    TESTOK{"Required checks passed?"}

    BUILD["Build SHA-tagged scanner candidate with pull"]
    BUILDOK{"Candidate build successful?"}

    SCAN["Trivy pre-deployment image gate"]
    SCANOK{"Pre-deployment gate passed?"}

    DIAG["Attempt available scan diagnostic upload"]
    DIAGOK{"Applicable diagnostic step successful?"}
    FAILED["Validation unsuccessful"]

    SAVE["Save exact image archive and image ID"]
    UPLOAD["Upload validated candidate artifact"]
    RETAIN{"Save and upload successful?"}

    MODE{"Manual dispatch with deploy true?"}
    HOLD["Validation-only result"]

    ENV["security-remediation environment"]
    REVIEW{"Applicable environment requirements satisfied?"}
    WAIT["Waiting, rejected or unavailable authorization"]

    LOAD["Download and load exact candidate artifact"]
    MATCH{"Artifact loaded and image ID matches?"}

    RUN["Run isolated scanner container"]
    HEALTH{"Container started, running ID matches and health succeeds?"}

    POST["Trivy scan of running image ID"]
    CLEAN{"Post-deployment gate passed?"}

    FINAL["Create and upload final remediation evidence"]
    FINALOK{"Final evidence steps successful?"}

    ACCEPT["Successful isolated acceptance result"]
    REJECT["Isolated acceptance unsuccessful"]

    OPERATOR["Separate operational acceptance decision"]

    START --> TEST --> TESTOK

    TESTOK -->|"No"| FAILED
    TESTOK -->|"Yes"| BUILD --> BUILDOK

    BUILDOK -->|"No"| FAILED
    BUILDOK -->|"Yes"| SCAN --> SCANOK

    SCANOK -->|"No"| FAILED
    SCANOK -.->|"Available diagnostics when not cancelled"| DIAG

    SCANOK -->|"Yes"| DIAG --> DIAGOK

    DIAGOK -->|"No"| FAILED
    DIAGOK -->|"Yes; preceding validation successful"| SAVE --> UPLOAD --> RETAIN

    RETAIN -->|"No"| FAILED
    RETAIN -->|"Yes"| MODE

    MODE -->|"No"| HOLD
    MODE -->|"Yes"| ENV --> REVIEW

    REVIEW -->|"No or pending"| WAIT
    REVIEW -->|"Yes"| LOAD --> MATCH

    MATCH -->|"No"| REJECT
    MATCH -->|"Yes"| RUN --> HEALTH

    HEALTH -->|"No"| REJECT
    HEALTH -->|"Yes"| POST --> CLEAN

    CLEAN -->|"No"| REJECT
    CLEAN -->|"Yes"| FINAL --> FINALOK

    FINALOK -->|"No"| REJECT
    FINALOK -->|"Yes"| ACCEPT

    ACCEPT -.-> OPERATOR

    classDef failure fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef success fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef pending fill:#fef3c7,stroke:#b45309,color:#78350f

    class FAILED,REJECT failure
    class HOLD,ACCEPT success
    class WAIT pending
```

### Objective 15 candidate validation

The workflow validates the Security Scanner candidate.

The candidate image tag incorporates the source
workflow SHA.

The build uses docker build --pull.

This does not establish an immutable base-image reference.

The pre-deployment Trivy scan evaluates vulnerabilities
using the configured HIGH and CRITICAL gate.

The workflow attempts to preserve available scan diagnostics
when its not-cancelled condition is satisfied.

This diagnostic step can run even after preceding validation
failure.

Its missing-file behavior is configured as warn.

A successful diagnostic upload does not override a failed
test, build or vulnerability gate.

The validated-image preservation and upload steps require
successful preceding workflow execution.

A successful validation job preserves the candidate
image archive, image ID and pre-deployment scan report.

Failure to retain the required validated artifact prevents
successful completion of the validation job.

Diagnostic evidence and validated-image acceptance are
separate outcomes.

### Conditional isolated deployment

The approved-deployment job depends on successful
validate-remediation completion.

It is selected only for manual dispatch with
deploy explicitly enabled.

The job references the security-remediation
GitHub Environment.

The historical acceptance recorded required-reviewer
protection and successful reviewer-controlled progression.

Current external GitHub Environment settings are not
freshly verified by this architecture document.

The environment reference in YAML is not itself proof
that required-reviewer protection is currently configured.

The diagram's authorization gate represents satisfaction
of applicable environment requirements.

The historical acceptance specifically demonstrated the
configured reviewer-controlled path.

A pending review is not necessarily a rejected deployment.

The isolated deployment job downloads the retained
candidate artifact and loads it.

It checks the loaded image ID against the validated ID.

It starts the scanner container and verifies the
running image ID and health.

The final Trivy scan targets the running image ID.

Successful final evidence includes the source SHA,
approved environment, image identity, health and
applicable scan outcomes.

The workflow creates its final remediation evidence after
the applicable post-deployment scan succeeds.

Final evidence upload is a distinct required workflow step.

An image may have been successfully started and scanned
even if final evidence retention subsequently fails.

Such a failure must not be reported as a fully successful
isolated acceptance.

The workflow does not establish an automatic rollback
of an operational deployment after a failed post-deployment
scan or evidence upload.

The deployment under this workflow is an isolated
CI runner container.

This isolated CI runner deployment does not deploy
the operational local Compose environment.

### Artifact retention

| Artifact | Configured retention |
|---|---|
| Available pre-deployment diagnostics | 30 days |
| Validated image archive, ID and scan report | 7 days |
| Final isolated remediation evidence | 90 days |

These are configured retention periods.

Artifact existence and accessibility beyond retention
must not be assumed.

GitHub artifacts do not independently establish
immutable long-term evidence retention.

### Historical acceptance

The LO5.1 acceptance records negative and positive
security-gate scenarios and a successful reviewer-controlled
isolated deployment.

Historical accepted workflow run:

45025760057

Historical accepted workflow source commit:

c1374d2b0c54793003b926511658c74c9b19efbd

The corresponding source and candidate-image identity
remain distinct from the current architecture checkpoint.

The evidence record is:

../compliance/evidence/lo5-1-ci-gate-acceptance.md

The historical acceptance establishes the scoped isolated
Security Scanner validation and deployment lifecycle.

It does not establish universal image-gate acceptance
for all twenty operational services.

That evidence includes candidate validation, environment
approval, runtime image identity, health verification and
successful post-deployment scanning.

The evidence belongs to its historical source and image.

It is not a new scan of the currently running
operational scanner image.

### Local image reconciliation

ARC-I31-I32-image-reconciliation.md documents the
subsequent operational image-reference reconciliation.

The accepted local reconciliation addresses the scoped
local image-reference mismatch concern.

ARC-I31 concerns the locally reconciled image references.

ARC-I32 retains portable provenance and outstanding
image upgrade limitations.

The local reconciliation was not a new vulnerability
scan of all operational images.

The previously inspected Compose override must be
interpreted together with the accepted runtime
image inventory and its recorded provenance.

The retained Compose override aligns applicable
local image references with the inspected runtime.

Local image tags and project-generated image names
do not independently establish portable immutable
artifact provenance.

Fresh-clone packaging, portable image distribution
and outstanding image upgrades remain separate concerns.

The accepted image override must not be interpreted as
authorization to recreate or rebuild running services.

Operational deployment requires a separate explicit
decision and applicable verification.

## 8. Secrets-management integration

CMP-10 Vault supplies scoped workload credentials.

The identity-access-architecture.md document defines
the actual AppRole, dynamic database credential,
maintenance and applicable owner-identity boundaries.

Build-time source and repository credential protection
is distinct from runtime Vault credential management.

The tracked runtime .env rejection gate does not prove
that no secrets exist anywhere in repository history.

Applicable repository secret scanning reduces exposure
but does not establish complete secret detection.

The current development environment does not establish
production-grade CI workload identity, universal secret
rotation or enterprise signing-key management.

## 9. Trust-boundary traceability

| Boundary | DevSecOps significance |
|---|---|
| TB-03 | Applicable governance and policy implementation validation |
| TB-04 | Scoped runtime credential protection |
| TB-06 | ML artifacts and feature provenance |
| TB-09 | Source, dependencies, CI and candidate acceptance |
| TB-10 | Trusted local runtime administration |
| TB-11 | Separate isolated native Appsmith acceptance |

CAP-12 is not an additional Compose service.

CAP-13 native Appsmith acceptance belongs to the
separate Appsmith source and acceptance environment.

Objective 15 CI runner acceptance does not establish
CAP-13 native release-guard acceptance.

## 10. STRIDE threat traceability

| Threat | DevSecOps architecture contribution |
|---|---|
| TM-02 | Scoped secret handling and protected credential delivery |
| TM-05 | Version-controlled policy and applicable policy tests |
| TM-07 | Model-artifact provenance and advisory model validation |
| TM-11 | Applicable source secret scanning |
| TM-14 | Vulnerability analysis, candidate gates and controlled maintenance |
| TM-19 | Runtime Vault integration and credential boundaries |
| TM-25 | Explicit trusted operator and Docker administrative boundary |
| TM-28 | Candidate image identity and local runtime reconciliation |

The existing threat model remains authoritative for
residual-risk and evidence-coverage classifications.

TM-21 is corrected in source and migration 029.

Software validation documentation does not establish
final deployment or successful receipt persistence.

## 11. Learning-objective traceability

| Objective | DevSecOps contribution |
|---|---|
| LO1 | Selected ML and discovery-related implementation validation |
| LO2 | Policy, security scanning and applicable enforcement regression |
| LO3 | Risk-engine and governance-policy validation |
| LO4 | Access policy, DLP and integration policy tests |
| LO5 | Security gates, secrets management and vulnerability remediation |
| LO6 | General software assurance for the enablement implementation |

The principal learning-objective coverage is LO5.

LO5.1 concerns the scoped CI security-gate acceptance.

LO5.2 concerns scoped secrets management.

LO5.3 concerns vulnerability-management and patching automation.

These mappings are architectural.

They do not imply that every learning-objective-specific
test is executed in the four tracked workflows.

## 12. Design justification and limitations

Separate workflows reduce unnecessary coupling and
allow specific security evidence to be attributed to
the applicable candidate and validation scope.

Commit-pinned actions and applicable hash-locked
dependencies improve supply-chain integrity.

Targeted vulnerability gates support remediation
prioritization but exclude portions of the total
vulnerability population.

Candidate image-ID checks reduce accidental substitution
between validation and isolated acceptance.

Separate human acceptance prevents successful CI from
being misrepresented as operational deployment.

The remaining limitations include:

- Non-universal hash-locked Python dependency installation.
- Mutable base-image and selected scanner image tags.
- No universal image signing or attestation enforcement.
- Incomplete authenticated DAST coverage.
- No mandatory current SonarQube CI gate.
- External repository merge-protection configuration.
- Time-limited CI artifact retention.
- Local image provenance and portability limitations.
- Six retained historical image upgrade candidates.
- No universal automatic patch deployment or rollback.

These limitations remain subject to the existing
assurance and remediation process.

## 13. Exact configuration provenance

| Configuration | SHA-256 |
|---|---|
| `.github/dependabot.yml` | `bea110f0a876b12fd6b7ae12f7b6beb4460e8f6380e9378c7558d7de1fcfca65` |
| `.github/workflows/devsecops-security.yml` | `ccbf1ad4c45cb2348b04b154198c95dd92df7c6d5325c8a5e5d876a670170ff9` |
| `.github/workflows/objective15-remediation.yml` | `f5a85d52d9e411af4a34223bdd942bcbc8fd18c79e07ebc8c5ac5db55fb06a52` |
| `.github/workflows/security-validation.yml` | `0e63428e55285b3fd4f8751f8899a8ed7613e30f946ebf765a022a2852615b37` |
| `.github/workflows/zap-baseline.yml` | `95f2b1c967de267ab6ee5dc72a54dff694a6a6e9f6b8b1b1427f25c84260637f` |

The recorded configuration hashes identify the
inspected source definitions.

They are not runtime scan reports or vulnerability
database provenance.

## 14. Implementation and evidence references

- ../.github/dependabot.yml
- ../.github/workflows/devsecops-security.yml
- ../.github/workflows/objective15-remediation.yml
- ../.github/workflows/security-validation.yml
- ../.github/workflows/zap-baseline.yml
- ../ci/python-security-requirements.lock.txt
- ../compliance/evidence/ARC-I31-I32-image-reconciliation.md
- ../compliance/evidence/lo5-1-ci-gate-acceptance.md
- ../compliance/evidence/lo5-2-secrets-management-acceptance.md
- ../compliance/evidence/lo5-3-vulnerability-management-acceptance.md
- ../compliance/evidence/objective14-secrets-management.md
- ../compliance/evidence/objective15-vulnerability-remediation.md
- ../compliance/learning-objective-assurance-matrix.md
- ../compliance/requirement-validation-matrix.md
- ../discovery/Dockerfile
- ../dlp-engine/Dockerfile
- ../dlp-engine/requirements.lock.txt
- ../docker-compose.override.yml
- ../docker-compose.yml
- ../enterprise-discovery/Dockerfile
- ../enterprise-discovery/requirements.lock.txt
- ../governance-api/Dockerfile
- ../governance-automation/Dockerfile
- ../governance-automation/requirements.lock.txt
- ../governance-portal/Dockerfile
- ../governance/change-management/CR-001-sonarqube-health.md
- ../integration-gateway/Dockerfile
- ../integration-gateway/requirements.lock.txt
- ../ml-analytics/Dockerfile
- ../ml-analytics/requirements.lock.txt
- ../risk-engine/Dockerfile
- ../security-scanner/Dockerfile
- ../security-scanner/requirements.lock.txt
- ../sonar-project.properties

Supporting architecture:

- architecture-reference-register.md
- governance-workflow.md
- security-architecture.md
- identity-access-architecture.md
- threat-model.md
- diagrams/02-technical-components.md
- network-architecture.md

## 15. Remaining acceptance

Final semantic review, source-traceability reconciliation,
Mermaid rendering and complete portfolio consistency
verification remain pending.

External GitHub settings and current vulnerability
status are not freshly verified.

No runtime, dependency, credential, policy or deployment
changes are introduced by this architecture document.
