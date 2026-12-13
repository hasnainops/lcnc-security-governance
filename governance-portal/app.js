let selectedApplicationId = null;
let selectionGeneration = 0;
let evaluationPending = false;
let inventoryGeneration = 0;
const selector = document.getElementById("applicationSelector");
const selectionStatus = document.getElementById("selectionStatus");

async function portalRead(url) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 10000);
  try {
    const response = await fetch(url, { signal: controller.signal, cache: "no-store" });
    if (!response.ok) throw new Error(`Request failed (HTTP ${response.status})`);
    return await response.json();
  } finally {
    clearTimeout(timer);
  }
}

function clearSelection() {
  selectionGeneration += 1;
  selectedApplicationId = null;
  selector.value = "";
  detailPanel.classList.add("hidden");
  selectionStatus.textContent = "Select an application to inspect its stored evidence.";
}
selector.addEventListener("change", () => {
  if (selector.value) loadHistory(selector.value);
  else clearSelection();
});

const rows = document.getElementById("applicationRows");
const detailPanel = document.getElementById("detailPanel");
const message = document.getElementById("message");

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function badge(value) {
  const text = value ?? "unknown";
  const css = String(text).toLowerCase();

  return `<span class="badge ${escapeHtml(css)}">${escapeHtml(text)}</span>`;
}

function showMessage(text) {
  message.textContent = text;
  message.classList.remove("hidden");

  setTimeout(() => {
    message.classList.add("hidden");
  }, 3000);
}

let executiveGeneration = 0;

function executiveMetricGroup(container, heading, entries) {
  const title = document.createElement("h3");
  title.textContent = heading;
  container.appendChild(title);

  const group = document.createElement("div");
  group.className = "summary";

  for (const [label, value] of entries) {
    const metric = document.createElement("div");
    metric.className = "metric";

    const number = document.createElement("span");
    number.textContent = String(value);

    const description = document.createElement("small");
    description.textContent = label;

    metric.append(number, description);
    group.appendChild(metric);
  }

  container.appendChild(group);
}

function executiveDistribution(counts, labels) {
  return [
    ...Object.entries(labels).map(
      ([key, label]) => [label, counts[key] ?? 0]
    ),
    ...Object.entries(counts)
      .filter(([key]) => !Object.hasOwn(labels, key))
      .map(([key, value]) => [key, value])
  ];
}

async function loadExecutiveSummary() {
  const generation = ++executiveGeneration;
  const status = document.getElementById("executiveStatus");
  const metrics = document.getElementById("executiveMetrics");

  status.textContent = "Refreshing executive analytics…";
  metrics.replaceChildren();

  try {
    const data = await portalRead("/api/executive-summary");

    if (generation !== executiveGeneration) return;

    const total = data.inventory_total;
    const assessed = data.risk_status.assessed ?? 0;
    const high = data.risk_levels.high ?? 0;
    const critical = data.risk_levels.critical ?? 0;

    const coverage = total
      ? `${(100 * assessed / total).toFixed(1)}%`
      : "N/A";

    executiveMetricGroup(metrics, "Portfolio summary", [
      ["Applications", total],
      ["Risk assessment coverage", coverage],
      ["High and critical risk", high + critical],
      ["Blocked applications", data.governance_status.blocked ?? 0]
    ]);

    executiveMetricGroup(metrics, "Assessment coverage",
      executiveDistribution(data.risk_status, {
        assessed: "Assessed",
        stale: "Stale",
        not_assessed: "Not assessed"
      })
    );

    executiveMetricGroup(metrics, "Assessed risk distribution",
      executiveDistribution(data.risk_levels, {
        critical: "Critical",
        high: "High",
        medium: "Medium",
        low: "Low"
      })
    );

    executiveMetricGroup(metrics, "Governance status",
      executiveDistribution(data.governance_status, {
        pending_review: "Pending review",
        blocked: "Blocked",
        completed: "Completed",
        stale: "Stale",
        not_evaluated: "Not evaluated"
      })
    );

    executiveMetricGroup(metrics, "Governance outcomes",
      executiveDistribution(data.governance_outcomes, {
        AUTO_APPROVE: "Auto approve",
        BUSINESS_REVIEW: "Business review",
        SECURITY_REVIEW: "Security review",
        BLOCK: "Block",
        not_current: "No current decision",
        not_evaluated: "Not evaluated"
      })
    );

    const approvals = data.approval_status;

    executiveMetricGroup(metrics, "Recorded open approval requests", [
      ["Open requests", (approvals.pending ?? 0)
        + (approvals.escalated ?? 0)],
      ["Pending", approvals.pending ?? 0],
      ["Escalated", approvals.escalated ?? 0],
      ["Pending overdue", data.pending_overdue]
    ]);

    executiveMetricGroup(metrics, "Approval record history", [
      ["Total approval records", data.approval_total],
      ...executiveDistribution(approvals, {
        pending: "Pending",
        escalated: "Escalated",
        approved: "Approved",
        rejected: "Rejected",
        changes_requested: "Changes requested",
        superseded: "Superseded"
      })
    ]);

    status.textContent =
      `Database snapshot: ${data.snapshot_at}`;

  } catch (error) {
    if (generation !== executiveGeneration) return;

    metrics.replaceChildren();
    status.textContent =
      `Executive analytics unavailable: ${error.message}`;
  }
}


async function loadApplications() {
  void loadExecutiveSummary();
  const generation = ++inventoryGeneration;
  document.getElementById("inventoryStatus").textContent = "Refreshing application inventory…";
  try {
    const applications = await portalRead("/api/applications");
    if (generation !== inventoryGeneration) return;
    if (!Array.isArray(applications)) throw new Error("Invalid application inventory");
    selector.innerHTML = '<option value="">Choose an application</option>';
    for (const app of applications) {
      const option = document.createElement("option");
      option.value = app.id;
      option.textContent = `${app.name} · ${app.id}`;
      selector.appendChild(option);
    }
    if (selectedApplicationId && !applications.some(app => app.id === selectedApplicationId)) clearSelection();
    selector.value = selectedApplicationId || "";
    document.getElementById("inventoryStatus").textContent =
      `Inventory retrieved ${new Date().toISOString()} · ${applications.length} applications. Select one below.`;

    document.getElementById("applicationCount").textContent =
      applications.length;

    document.getElementById("criticalCount").textContent =
      applications.filter(app => app.risk_status === "assessed" && app.risk_level === "critical").length;

    document.getElementById("blockedCount").textContent =
      applications.filter(app => app.governance_status === "blocked").length;

    document.getElementById("unregisteredCount").textContent =
      applications.filter(app => app.registration_status === "unregistered").length;

    rows.innerHTML = "";

    for (const app of applications) {
      const row = document.createElement("tr");

      row.innerHTML = `
        <td><strong>${escapeHtml(app.name)}</strong></td>
        <td>${escapeHtml(app.platform)}</td>
        <td>${badge(app.registration_status)}</td>
        <td>${escapeHtml(app.owner_name || "Unknown")}</td>
        <td>
          ${badge(app.risk_level || "not assessed")}
          ${app.risk_score !== null ? ` ${escapeHtml(app.risk_score)}` : ""}
        </td>
        <td>${badge(app.governance_outcome || "not evaluated")}</td>
      `;

      row.addEventListener("click", () => loadHistory(app.id));
      rows.appendChild(row);
    }
  } catch (error) {
    if (generation !== inventoryGeneration) return;
    document.getElementById("inventoryStatus").textContent = `Inventory unavailable: ${error.message}`;
    for (const id of ["applicationCount", "criticalCount", "blockedCount", "unregisteredCount"]) {
      document.getElementById(id).textContent = "—";
    }
    rows.innerHTML = "";
    selector.innerHTML = '<option value="">Inventory unavailable</option>';
    clearSelection();
  }
}


function renderDetail(label, value, id = "") {
  return `
    <div class="detail-item"${id ? ` id="${escapeHtml(id)}"` : ""}>
      <strong>${escapeHtml(label)}</strong>
      ${escapeHtml(value ?? "Unknown")}
    </div>
  `;
}

async function loadComplianceEvidence(applicationId, generation) {
  const data = await portalRead(`/api/applications/${applicationId}/compliance-evidence`);
  if (generation !== selectionGeneration) return;
  const container = document.getElementById("complianceEvidence");

  container.innerHTML = "";

  for (const control of data.controls) {
    const element = document.createElement("div");
    element.className = "history-entry";

    const nist = control.framework_mapping.nist_csf_2_0.join(", ");
    const iso = control.framework_mapping.iso_iec_27001.join(", ");
    const owasp =
      control.framework_mapping.owasp_citizen_development.join(", ");

    element.innerHTML = `
      <p>
        <strong>
          ${escapeHtml(control.id)}
          — ${escapeHtml(control.control_objective)}
        </strong>
      </p>

      <p>
        Evidence:
        ${badge(control.evidence_status)}
      </p>

      <p>
        ${escapeHtml(control.evidence_summary)}
      </p>

      <p>
        Responsible role:
        ${escapeHtml(control.responsible_role)}
      </p>

      <p>
        NIST CSF 2.0:
        ${escapeHtml(nist)}
      </p>

      <p>
        ISO/IEC 27001 alignment:
        ${escapeHtml(iso)}
      </p>

      <p>
        OWASP Citizen Development:
        ${escapeHtml(owasp || "Not specifically mapped")}
      </p>
    `;

    container.appendChild(element);
  }
}

async function loadHistory(applicationId) {
  selectedApplicationId = applicationId;
  selector.value = applicationId;
  const generation = ++selectionGeneration;
  selectionStatus.textContent = `Loading evidence for ${applicationId}…`;
  detailPanel.classList.add("hidden");
  document.getElementById("evaluateButton").disabled = true;
  try {
    const data = await portalRead(`/api/applications/${applicationId}/history`);
    if (generation !== selectionGeneration) return;
    const app = data.application;

    document.getElementById("detailName").textContent = app.name;
    document.getElementById("detailPlatform").textContent =
      `${app.platform} · ${app.external_id} · UUID: ${applicationId}`;

    document.getElementById("applicationDetails").innerHTML =
      renderDetail("Registration", app.registration_status) +
      renderDetail("Owner", app.owner_name || "Unknown") +
      renderDetail("Business Unit", app.business_unit || "Unknown") +
      renderDetail("Data Classification", app.data_classification) +
      renderDetail(
        "External Integration",
        app.external_integration === null
          ? "Unknown"
          : app.external_integration ? "Yes" : "No"
      ) +
      renderDetail("Risk", `${app.risk_score ?? "—"} / ${app.risk_level ?? "not assessed"}`) +
      renderDetail("Governance", app.governance_outcome || "Not evaluated") +
      renderDetail("Workflow Route", app.governance_status) +
      renderDetail("Human Review", data.recorded_review?.status === "approved" &&
        String(data.recorded_review.governance_decision_id) ===
          String(data.governance_decisions?.[0]?.id)
        ? "Reviewed · approved (recorded)"
        : app.governance_outcome === "SECURITY_REVIEW"
          ? "No approved review recorded"
          : "Not required") +
      renderDetail("Last Seen", app.last_seen_at);

    renderSecurityFindings(data);

    const riskHistory = document.getElementById("riskHistory");
    riskHistory.innerHTML = "";

    for (const risk of data.risk_assessments) {
      const element = document.createElement("div");
      element.className = "history-entry";

      element.innerHTML = `
        <p><strong>${escapeHtml(risk.score)} / ${escapeHtml(risk.level)}</strong></p>
        <p>Model: ${escapeHtml(risk.model_version)}</p>
        <p>${escapeHtml(risk.assessed_at)}</p>
      `;

      riskHistory.appendChild(element);
    }

    const policyHistory = document.getElementById("policyHistory");
    policyHistory.innerHTML = "";

    for (const policy of data.policy_decisions) {
      const element = document.createElement("div");
      element.className = "history-entry";

      element.innerHTML = `
        <p><strong>${escapeHtml(policy.action.toUpperCase())}</strong></p>
        <p>${escapeHtml(policy.reasons.join(" ") || "No policy violations")}</p>
        <p>Policy: ${escapeHtml(policy.policy_version)}</p>
        <p>${escapeHtml(policy.evaluated_at)}</p>
      `;

      policyHistory.appendChild(element);
    }

    const governanceHistory =
      document.getElementById("governanceHistory");

    governanceHistory.innerHTML = "";

    for (const governance of data.governance_decisions) {
      const element = document.createElement("div");
      element.className = "history-entry";

      element.innerHTML = `
        <p><strong>${escapeHtml(governance.outcome)}</strong></p>
        <p>Status: ${escapeHtml(governance.status)}</p>
        <p>Required role: ${escapeHtml(governance.required_role || "None")}</p>
        <p>${escapeHtml(governance.reasons.join(" "))}</p>
        <p>${escapeHtml(governance.created_at)}</p>
      `;

      governanceHistory.appendChild(element);
    }

    try {
      await loadComplianceEvidence(applicationId, generation);
    } catch {
      if (generation === selectionGeneration) {
        document.getElementById("complianceEvidence").textContent = "Control evidence unavailable.";
      }
    }
    if (generation !== selectionGeneration) return;

    await loadV2Evidence(
      applicationId,
      data,
      generation
    );
    if (generation !== selectionGeneration) return;
    for (const id of ["riskHistory", "policyHistory", "governanceHistory"]) {
      if (!document.getElementById(id).children.length) {
        document.getElementById(id).textContent = "No stored records returned.";
      }
    }
    selectionStatus.textContent = `Selected UUID: ${applicationId} · evidence retrieved ${new Date().toISOString()}`;
    detailPanel.classList.remove("hidden");
  } catch (error) {
    if (generation === selectionGeneration) {
      selectionStatus.textContent = `Evidence unavailable for ${applicationId}: ${error.message}`;
    }
  } finally {
    if (generation === selectionGeneration) {
      document.getElementById("evaluateButton").disabled = evaluationPending || detailPanel.classList.contains("hidden");
    }
  }
}

async function runGovernanceEvaluation() {
  if (!selectedApplicationId || evaluationPending) {
    return;
  }

  const applicationId = selectedApplicationId;
  evaluationPending = true;
  const button = document.getElementById("evaluateButton");
  button.disabled = true;
  button.textContent = "Evaluating...";

  try {
    const response = await fetch(
      `/api/applications/${applicationId}/governance-evaluate`,
      {
        method: "POST"
      }
    );

    if (!response.ok) {
      throw new Error("Governance evaluation failed");
    }

    const result = await response.json();

    showMessage(
      `${result.application_name}: ${result.governance.outcome}`
    );

    await loadApplications();
    if (selectedApplicationId === applicationId) await loadHistory(applicationId);

  } catch (error) {
    showMessage(`${applicationId}: ${error.message}. Check stored history before retrying.`);
  } finally {
    evaluationPending = false;
    button.disabled = detailPanel.classList.contains("hidden");
    button.textContent = "Run Governance Evaluation";
  }
}

document
  .getElementById("refreshButton")
  .addEventListener("click", async () => {
    await loadApplications();

    if (selectedApplicationId) {
      await loadHistory(selectedApplicationId);
    }
  });

document
  .getElementById("evaluateButton")
  .addEventListener("click", runGovernanceEvaluation);

loadApplications().catch(error => {
  showMessage(error.message);
});


async function fetchJsonOrNull(url) {
  try {
    return await portalRead(url);
  } catch {
    return null;
  }
}


function latest(items) {
  if (!Array.isArray(items) || items.length === 0) {
    return null;
  }

  return items[0];
}


function displayPercent(value) {
  if (
    value === null ||
    value === undefined ||
    Number.isNaN(Number(value))
  ) {
    return "—";
  }

  return `${(Number(value) * 100).toFixed(1)}%`;
}


function renderEvidenceCard(label, primary, secondary = "", id = "") {
  return `
    <div class="evidence-card"${id ? ` id="${escapeHtml(id)}"` : ""}>
      <strong>${escapeHtml(label)}</strong>

      <div class="primary">
        ${escapeHtml(primary ?? "Not assessed")}
      </div>

      ${
        secondary
          ? `<div class="secondary">${escapeHtml(secondary)}</div>`
          : ""
      }
    </div>
  `;
}


function classificationCard(state) {
  const assessed = state?.ml_classification_status === "assessed";
  const reviewState = state?.review_required ? "required" : "not flagged";
  return renderEvidenceCard(
    "AI Classification · advisory",
    assessed ? state.suggested_classification : (state?.ml_classification_status || "Current evidence unavailable"),
    assessed
      ? `Confidence: ${displayPercent(state.confidence)} · Human review: ${reviewState}`
      : (state?.pending_reasons || []).join(", "),
    "classificationCurrentSummary"
  );
}


function renderSecurityFindings(history) {
  const container = document.getElementById("securityFindings");
  const scan = latest(history.security_scans);

  if (!scan) {
    container.textContent = "No security scan recorded for this application.";
    return;
  }

  const findings = (history.security_findings || [])
    .filter(finding => finding.scan_id === scan.id);
  const expected = Number(scan.finding_count);

  if (!Number.isInteger(expected) || expected < 0 || findings.length !== expected) {
    container.textContent = "Latest scan findings are incomplete; inspect the stored scan evidence.";
    return;
  }

  if (expected === 0) {
    container.textContent = "Latest scan recorded zero findings.";
    return;
  }

  container.innerHTML =
    `<p>Latest scan: ${escapeHtml(scan.scanned_at)} · ${expected} finding(s)</p>` +
    findings.map(finding => `
      <div class="history-entry">
        <p><strong>${escapeHtml(finding.rule_id)} · ${escapeHtml(finding.title)}</strong>
          ${badge(finding.severity)}</p>
        <p><strong>Evidence:</strong> ${escapeHtml(finding.evidence)}</p>
        <p><strong>Remediation:</strong> ${escapeHtml(finding.remediation)}</p>
      </div>
    `).join("");
}

function renderV2Summary(history, compliance, guidance, classificationState) {
  const container =
    document.getElementById("v2Summary");

  if (!container) {
    return;
  }

  const anomaly =
    latest(history.ml_assessments);

  const scan =
    latest(history.security_scans);

  const transfer =
    latest(history.integration_transfer_events);

  const access =
    latest(history.access_decisions);

  let html = "";

  html += renderEvidenceCard(
    "AI Anomaly Detection",
    anomaly
      ? (
          anomaly.anomaly_detected === true
            ? "Anomaly detected"
            : "No anomaly detected"
        )
      : "Not assessed",
    anomaly
      ? `Model: ${
          anomaly.model_version ||
          anomaly.ml_model_version ||
          "isolation-forest-v1"
        }`
      : ""
  );

  html += classificationCard(classificationState);

  html += renderEvidenceCard(
    "Security Scanner",
    scan
      ? `${scan.finding_count ?? "—"} finding(s)`
      : "Not assessed",
    scan
      ? `Highest: ${
          scan.highest_severity || "none"
        }`
      : ""
  );

  html += renderEvidenceCard(
    "Latest Transfer",
    transfer
      ? (
          transfer.decision ||
          (
            transfer.allowed === true
              ? "allow"
              : transfer.allowed === false
                ? "block"
                : "Not assessed"
          )
        )
      : "Not assessed",
    transfer
      ? `Sensitivity: ${
          transfer.effective_sensitivity ||
          transfer.highest_sensitivity ||
          "unknown"
        }`
      : ""
  );

  html += renderEvidenceCard(
    "OPA Access",
    access
      ? (
          access.decision ||
          (
            access.allowed === true
              ? "allow"
              : access.allowed === false
                ? "deny"
                : "Not assessed"
          )
        )
      : "Not assessed",
    access
      ? `${
          access.role || "unknown role"
        } / ${
          access.action ||
          access.requested_action ||
          "unknown action"
        }`
      : ""
  );

  html += renderEvidenceCard(
    "Dynamic Compliance",
    compliance
      ? compliance.overall_status
      : "Not assessed",
    compliance
      ? `Pass ${
          compliance.summary?.pass ?? 0
        } · Fail ${
          compliance.summary?.fail ?? 0
        } · Not assessed ${
          compliance.summary?.not_assessed ?? 0
        }`
      : ""
  );

  if (guidance) {
    html += `
      <div class="evidence-card">
        <strong>Citizen Security Score</strong>

        <div class="score-card">
          <span class="score-value">
            ${escapeHtml(
              guidance.security_score ?? "—"
            )}
          </span>

          <span class="badge security-badge ${escapeHtml(
            guidance.badge || "needs_attention"
          )}">
            ${escapeHtml(
              guidance.badge || "Not assessed"
            )}
          </span>
        </div>

        <div class="secondary">
          ${escapeHtml(
            guidance.recommended_training_count ?? 0
          )} targeted training recommendation(s)
        </div>
      </div>
    `;
  }

  container.innerHTML = html;
}


function renderDynamicCompliance(compliance) {
  const container =
    document.getElementById(
      "dynamicCompliance"
    );

  if (!container) {
    return;
  }

  if (
    !compliance ||
    !Array.isArray(compliance.controls)
  ) {
    container.innerHTML = `
      <div class="empty-state">
        Dynamic compliance evidence unavailable.
      </div>
    `;
    return;
  }

  container.innerHTML = "";

  for (const control of compliance.controls) {
    const element =
      document.createElement("div");

    element.className =
      `control-card ${control.status}`;

    element.innerHTML = `
      <p>
        <strong>
          ${escapeHtml(control.control_id)}
        </strong>
        ${badge(control.status)}
      </p>

      <p>
        ${escapeHtml(
          control.control_name ||
          control.title ||
          ""
        )}
      </p>

      <p>
        ${escapeHtml(
          control.evidence ||
          control.evidence_summary ||
          ""
        )}
      </p>

      ${
        control.remediation
          ? `
            <p>
              <strong>Action:</strong>
              ${escapeHtml(control.remediation)}
            </p>
          `
          : ""
      }
    `;

    container.appendChild(element);
  }
}


function renderCitizenGuidance(guidance) {
  const container =
    document.getElementById(
      "citizenGuidance"
    );

  if (!container) {
    return;
  }

  if (!guidance) {
    container.innerHTML = `
      <div class="empty-state">
        Citizen-developer guidance unavailable.
      </div>
    `;
    return;
  }

  const recommendations =
    guidance.recommended_training || [];

  let html = `
    <div class="evidence-card">
      <strong>Security posture</strong>

      <div class="score-card">
        <span class="score-value">
          ${escapeHtml(
            guidance.security_score ?? "—"
          )}
        </span>

        <span class="badge security-badge ${escapeHtml(
          guidance.badge || "needs_attention"
        )}">
          ${escapeHtml(
            guidance.badge || "Not assessed"
          )}
        </span>
      </div>

      <div class="secondary">
        Guidance version:
        ${escapeHtml(
          guidance.guidance_version || "unknown"
        )}
      </div>
    </div>
  `;

  if (recommendations.length === 0) {
    html += `
      <div class="empty-state">
        No targeted training is currently required.
      </div>
    `;

    container.innerHTML = html;
    return;
  }

  for (const item of recommendations) {
    const guidanceItems =
      Array.isArray(item.guidance)
        ? item.guidance
        : [];

    html += `
      <div class="training-card">
        <p>
          <strong>
            ${escapeHtml(item.title)}
          </strong>

          ${badge(item.control_status)}
        </p>

        <p>
          Trigger:
          ${escapeHtml(item.trigger_control)}
        </p>

        <p>
          ${escapeHtml(item.reason || "")}
        </p>

        ${
          item.remediation
            ? `
              <p>
                <strong>Remediation:</strong>
                ${escapeHtml(item.remediation)}
              </p>
            `
            : ""
        }

        ${
          guidanceItems.length
            ? `
              <ul>
                ${guidanceItems
                  .map(
                    line =>
                      `<li>${escapeHtml(line)}</li>`
                  )
                  .join("")}
              </ul>
            `
            : ""
        }
      </div>
    `;
  }

  container.innerHTML = html;
}


async function loadV2Evidence(applicationId, history, generation) {
  const [
    compliance,
    guidance,
    classificationState
  ] = await Promise.all([
    fetchJsonOrNull(
      `/api/applications/${applicationId}/compliance/dynamic`
    ),
    fetchJsonOrNull(
      `/api/applications/${applicationId}/citizen-guidance`
    ),
    fetchJsonOrNull(
      `/api/applications/${applicationId}/classification-state`
    )
  ]);

  if (generation !== selectionGeneration) return;

  renderV2Summary(
    history,
    compliance,
    guidance,
    classificationState
  );

  renderDynamicCompliance(
    compliance
  );

  renderCitizenGuidance(
    guidance
  );
}

let classificationRefreshPending = false;
setInterval(async () => {
  if (document.hidden || !selectedApplicationId || classificationRefreshPending) return;
  const applicationId = selectedApplicationId, generation = selectionGeneration;
  classificationRefreshPending = true;
  try {
    const state = await fetchJsonOrNull(`/api/applications/${applicationId}/classification-state`);
    if (generation !== selectionGeneration) return;
    const card = document.getElementById("classificationCurrentSummary");
    if (card) card.outerHTML = classificationCard(state);
  } finally { classificationRefreshPending = false; }
}, 10000);
