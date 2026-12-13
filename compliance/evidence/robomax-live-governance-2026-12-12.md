# Robomax live governance demonstration — 2026-12-12

## Application and scope

- Appsmith source ID: `6b1cf83edafcfd5ac7b666da`
- Governance UUID: `1270772a-c2e2-436e-8750-fd4656d650e1`
- Purpose: a fleet operator enters and displays a fleet inventory label.
- This is a sanitized record of a local live demonstration. Runtime records remain in the local system.

## Observed journey

1. Scheduled discovery found Robomax. Initially it was unregistered, with unknown classification and security findings.
2. The owner declared the business purpose and the `label` field using an application-specific owner credential. No credential contents are retained here.
3. AI suggested `public` with approximately 29% confidence and required human review. The governed classification was set to `internal`; the AI suggestion remained advisory.
4. Robomax was registered. A later assessment showed risk `0/low` and a scan with zero findings.
5. The owner completed the assigned required training. Governance routed the app to Security Review under decision `72bcf9cc-398c-415a-b649-2be52af815e4`.
6. An authenticated Security/GRC reviewer approved request `c3d28eb2-97d8-4726-949a-7c594e08ba17`. The recorded review is approved; `pending_review` describes the workflow route.
7. Native Appsmith publication through the governance proxy was verified under decision `534fe57f-b38c-4691-a49d-c88d170e65d4`, release SHA-256 `1f498f69bce5b7cab7fb996c54a2f39c871b57dc88e3cf230d34df84ba109d01`, and upstream HTTP 200 at `2026-12-12T11:10:46.117852+00:00`.
8. The final portal showed seven of seven dynamic controls passing, including CTRL-06 and CTRL-07, zero scan findings, and a security score of 100/Gold.

## Limits

- The 100/Gold score applies to Robomax's assessed controls, not all exam objectives.
- Robomax had zero external integrations; its result does not demonstrate a DLP transfer. The separate controlled export case provides that evidence.
- The AI classification was advisory and low confidence.
- This file contains no owner credential, Vault token, raw payload, or database export.
