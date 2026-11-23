# LO6.2 — Citizen Developer Secure Development Guide

## Purpose

This MVP guide translates the existing governance training catalog into actionable secure-development practices.

It is aligned with the application's control-triggered training recommendations.

## Developer workflow

1. Review the application's current governance and security-control findings.
2. Follow the practices associated with each applicable control.
3. Resolve identified security findings and re-evaluate the application.
4. Complete required training using the application's authorized owner credential.
5. Do not bypass outstanding training or governance approval requirements.
6. Escalate unavailable controls or unclear findings rather than marking them complete without evidence.

## Control-aligned development practices

### CTRL-01 — Application Ownership Basics

Training module: `ownership-basics`

- [ ] Assign a named accountable owner.
- [ ] Keep owner contact information current.
- [ ] Define who approves security and business changes.

### CTRL-02 — Data Classification for Citizen Apps

Training module: `data-classification`

- [ ] Identify the most sensitive data handled by the app.
- [ ] Classify data before enabling external integrations.
- [ ] Escalate restricted or regulated data for review.

### CTRL-03 — Secure Integration Practices

Training module: `integration-security`

- [ ] Use only approved integrations and destinations.
- [ ] Remove unused or unapproved connectors.
- [ ] Use encrypted HTTPS connections for external services.

### CTRL-04 — Secure Low-Code Development

Training module: `secure-lcnc-development`

- [ ] Resolve high-severity scanner findings before release.
- [ ] Avoid embedded credentials in application configuration.
- [ ] Rescan after security-relevant application changes.

### CTRL-05 — DLP and Safe Data Sharing

Training module: `dlp-egress-protection`

- [ ] Route sensitive outbound transfers through the DLP gateway.
- [ ] Do not send restricted data to external destinations without approval.
- [ ] Use only the minimum data required for the business purpose.

### CTRL-06 — Least Privilege and Access Control

Training module: `least-privilege-access`

- [ ] Request only the permissions required for the task.
- [ ] Use role-based access rather than shared privileged accounts.
- [ ] Route sensitive actions through the OPA authorization control.

### CTRL-07 — Citizen App Governance Workflow

Training module: `governance-workflow`

- [ ] Re-run governance after material application changes.
- [ ] Resolve denied or stale controls before production use.
- [ ] Keep risk, policy, and compliance evidence current.

## Enforcement and evidence boundaries

The existing MVP includes control-triggered training recommendations, completion records and approval gating.

This guide provides development practices but does not itself technically enforce every recommendation.

A control must not be described as enforced solely because it appears in this guide.

Training completion is self-attested; it is not evidence of an independently scored learning assessment.

LO6.2 acceptance requires separate verification of the underlying policy and workflow enforcement.

## Source of truth

- `governance-api/app/citizen_guidance.py`
- `compliance/learning-objective-assurance-matrix.md`
