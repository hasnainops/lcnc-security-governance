(function (root) {
  "use strict";
  function parseFields(text, scope) {
    if (scope === "no_data_fields") return [];
    const fields = text.split(/\r?\n/).filter(line => line.trim()).map(line => {
      const colon = line.indexOf(":");
      if (colon < 1) throw new Error("Use field_name: description on each line.");
      const name = line.slice(0, colon).trim();
      const description = line.slice(colon + 1).trim();
      if (!/^[A-Za-z]\w{0,63}$/.test(name) || !description || description.length > 255) {
        throw new Error("Use a valid field name and a description of 1–255 characters.");
      }
      return { name, description };
    });
    if (!fields.length || fields.length > 100) throw new Error("Describe between 1 and 100 fields, or select no data fields.");
    if (new Set(fields.map(field => field.name.toLowerCase())).size !== fields.length) throw new Error("Field names must be unique.");
    return fields;
  }
  function validateCredential(value, applicationId) {
    if (!value || value.application_id !== applicationId) throw new Error("This credential belongs to a different application.");
    if (!/^lo1_[A-Za-z0-9_-]{43}$/.test(value.token || "")) throw new Error("Invalid owner credential file.");
    if (!Number.isFinite(Date.parse(value.expires_at)) || Date.parse(value.expires_at) <= Date.now()) throw new Error("This credential has expired. Request a new file from your operator.");
    return value;
  }
  if (typeof module !== "undefined" && module.exports) module.exports = { parseFields, validateCredential };
  if (!root.document) return;
  const doc = root.document, get = id => doc.getElementById(id);
  let credential = null, generation = 0, saving = false, polling = false;
  async function request(path, options = {}) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 30000);
    try {
      const response = await fetch(path, { ...options, cache: "no-store", signal: controller.signal });
      if (!response.ok) {
        const messages = { 401: "Owner credential is missing, expired or revoked.", 403: "Owner credential does not cover this application.",
                           422: "Check the business purpose, field definitions and attestation.", 404: "Application is no longer in inventory." };
        throw new Error(messages[response.status] || `Service unavailable (HTTP ${response.status}). Your declaration may already be saved; refresh before retrying.`);
      }
      return await response.json();
    } finally { clearTimeout(timer); }
  }
  function render(state) {
    get("classificationStatus").textContent = `Status: ${state.ml_classification_status || "unavailable"}`;
    get("classificationDetails").replaceChildren();
    let reviewLabel = "Pending assessment";
    if (state.review_required === true) reviewLabel = "Required";
    else if (state.review_required === false) reviewLabel = "No additional model review flagged";
    const rows = [
      ["AI suggestion", state.ml_classification_status === "assessed" ? state.suggested_classification : "Awaiting current evidence"],
      ["Confidence", state.ml_classification_status === "assessed" && Number.isFinite(state.confidence) ? `${(state.confidence * 100).toFixed(1)}%` : "—"],
      ["Human review", reviewLabel],
      ["Governed classification", state.authoritative_classification || "unknown"],
      ["Assessed at", state.ml_classification_status === "assessed" ? state.classified_at : "—"]
    ];
    for (const [label, value] of rows) {
      const term = doc.createElement("dt"), description = doc.createElement("dd");
      term.textContent = label; description.textContent = value || "—";
      get("classificationDetails").append(term, description);
    }
    get("classificationEvidence").textContent = JSON.stringify({ pending_reasons: state.pending_reasons || [], provenance: state.provenance || null }, null, 2);
  }
  async function refreshState() {
    const id = get("ownerApplication").value, version = generation;
    if (!id || polling) return;
    polling = true;
    try {
      const state = await request(`/api/applications/${id}/classification-state`);
      if (version === generation) render(state);
    } catch (error) {
      if (version === generation) { render({ ml_classification_status: "unavailable" }); get("classificationStatus").textContent = error.message; }
    } finally { polling = false; }
  }
  let achievementGeneration = 0;

  function clearAchievements(message) {
    achievementGeneration += 1;
    get("achievementStatus").textContent = message;
    for (const id of [
      "achievementScore",
      "achievementBadge",
      "achievementAward",
      "achievementTraining",
      "achievementOutstanding"
    ]) {
      get(id).textContent = "—";
    }
    get("refreshAchievement").disabled = !credential;
    get("trainingModules").replaceChildren();
    get("trainingStatus").textContent = message;
  }

  async function refreshAchievements() {
    const applicationId = get("ownerApplication").value;
    const current = credential;
    const version = generation;

    clearAchievements("Loading verified security achievements.");
    const ticket = achievementGeneration;

    if (!applicationId || !current) {
      clearAchievements("Select an application and load its private owner credential.");
      return;
    }

    try {
      validateCredential(current, applicationId);

      const data = await request(
        `/api/applications/${encodeURIComponent(applicationId)}/training/status/detail`,
        {
          headers: {
            Authorization: `Bearer ${current.token}`
          }
        }
      );

      if (
        ticket !== achievementGeneration ||
        version !== generation ||
        current !== credential
      ) return;

      if (
        String(data.application_id).toLowerCase() !==
        applicationId.toLowerCase()
      ) {
        throw new Error("Training status belongs to a different application.");
      }

      const score = data.security_score;
      const completed = data.completed_recommended_count;
      const recommended = data.recommended_training_count;
      const outstanding = data.required_incomplete_count;
      const percentage = data.completion_rate;

      if (
        !Number.isInteger(score) || score < 0 || score > 100 ||
        !Number.isInteger(completed) || completed < 0 ||
        !Number.isInteger(recommended) || recommended < completed ||
        !Number.isInteger(outstanding) || outstanding < 0 ||
        !Number.isInteger(percentage) || percentage < 0 || percentage > 100
      ) {
        throw new Error("Invalid security achievement response.");
      }

      const badges = {
        gold: "Gold",
        silver: "Silver",
        bronze: "Bronze",
        needs_attention: "Needs Attention"
      };

      const achievements = {
        secure_builder: "Secure Builder",
        security_progress: "Security Progress",
        training_pending: "Training Pending"
      };

      if (
        !Object.hasOwn(badges, data.badge) ||
        !Object.hasOwn(achievements, data.achievement)
      ) {
        throw new Error("Unknown security achievement status.");
      }

      get("achievementScore").textContent = `${score}/100`;
      get("achievementBadge").textContent = badges[data.badge];
      get("achievementAward").textContent = achievements[data.achievement];
      get("achievementTraining").textContent = recommended
        ? `${completed} of ${recommended} (${percentage}%)`
        : "No training currently recommended";
      get("achievementOutstanding").textContent = String(outstanding);
      get("achievementStatus").textContent =
        "Security achievements verified using your owner credential.";
      // Load training guidance only after owner authentication.
      try {
        const catalog = await request(
          `/api/applications/${encodeURIComponent(applicationId)}/training/catalog`,
          {
            headers: {
              Authorization: `Bearer ${current.token}`
            }
          }
        );

        if (
          ticket !== achievementGeneration ||
          version !== generation ||
          current !== credential
        ) return;

        renderTrainingModules(
          data,
          catalog,
          current,
          version,
          ticket
        );

      } catch (trainingError) {
        if (
          ticket !== achievementGeneration ||
          version !== generation ||
          current !== credential
        ) return;

        get("trainingStatus").textContent =
          trainingError.message ||
          "Unable to load assigned training.";
      }


    } catch (error) {
      if (
        ticket !== achievementGeneration ||
        version !== generation ||
        current !== credential
      ) return;

      clearAchievements(error.message || "Unable to load security achievements.");
    }
  }


  function renderTrainingModules(status, catalog, current, version, ticket) {
    const applicationId = get("ownerApplication").value;
    const container = get("trainingModules");

    if (
      !Array.isArray(status.assignments) ||
      !Array.isArray(catalog.modules) ||
      typeof status.subject_id !== "string" ||
      String(catalog.application_id).toLowerCase() !==
        applicationId.toLowerCase()
    ) {
      throw new Error("Invalid authenticated training response.");
    }

    const modules = new Map();

    for (const item of catalog.modules) {
      if (
        !item ||
        typeof item.module_id !== "string" ||
        typeof item.title !== "string" ||
        !Array.isArray(item.guidance) ||
        !item.guidance.every(
          instruction => typeof instruction === "string"
        ) ||
        modules.has(item.module_id)
      ) {
        throw new Error("Invalid training catalog.");
      }

      modules.set(item.module_id, item);
    }

    const seen = new Set();
    let visible = 0;

    for (const assignment of status.assignments) {
      if (
        !assignment ||
        typeof assignment.module_id !== "string" ||
        assignment.subject_id !== status.subject_id
      ) {
        throw new Error("Invalid owner training assignment.");
      }

      if (seen.has(assignment.module_id)) continue;
      seen.add(assignment.module_id);

      const module = modules.get(assignment.module_id);

      if (!module) {
        throw new Error("Assigned training guidance is unavailable.");
      }

      const article = doc.createElement("article");
      const heading = doc.createElement("h4");
      const summary = doc.createElement("p");
      const instructions = doc.createElement("ul");

      heading.textContent = module.title;

      const due = Date.parse(assignment.due_at);
      const deadline = Number.isFinite(due)
        ? new Date(due).toLocaleString()
        : "Not specified";

      summary.textContent =
        `Status: ${assignment.status}; Due: ${deadline}; ` +
        `Required: ${assignment.required ? "Yes" : "No"}`;

      article.append(heading, summary);

      for (const instruction of module.guidance) {
        const item = doc.createElement("li");
        item.textContent = instruction;
        instructions.appendChild(item);
      }

      article.appendChild(instructions);

      const eligible =
        assignment.required === true &&
        (
          assignment.status === "assigned" ||
          assignment.status === "overdue"
        );

      if (eligible) {
        const label = doc.createElement("label");
        const checkbox = doc.createElement("input");
        const submit = doc.createElement("button");

        checkbox.type = "checkbox";

        label.append(
          checkbox,
          doc.createTextNode(
            " I confirm that I reviewed this module and " +
            "understand the required security practices."
          )
        );

        submit.type = "button";
        submit.textContent = "Record training completion";
        submit.disabled = true;

        checkbox.addEventListener("change", () => {
          submit.disabled = !checkbox.checked;
        });

        submit.addEventListener("click", async () => {
          if (!checkbox.checked) return;

          if (
            ticket !== achievementGeneration ||
            version !== generation ||
            current !== credential ||
            applicationId !== get("ownerApplication").value
          ) return;

          submit.disabled = true;

          try {
            validateCredential(current, applicationId);

            await request(
              `/api/applications/${encodeURIComponent(applicationId)}/training/complete`,
              {
                method: "POST",
                headers: {
                  "Content-Type": "application/json",
                  Authorization: `Bearer ${current.token}`
                },
                body: JSON.stringify({
                  subject_id: status.subject_id,
                  module_id: assignment.module_id
                })
              }
            );

            if (
              ticket !== achievementGeneration ||
              version !== generation ||
              current !== credential
            ) return;

            await refreshAchievements();

          } catch (error) {
            if (
              ticket !== achievementGeneration ||
              version !== generation ||
              current !== credential
            ) return;

            get("trainingStatus").textContent =
              error.message || "Training completion failed.";

            submit.disabled = !checkbox.checked;
          }
        });

        article.append(label, submit);
      }

      container.appendChild(article);
      visible += 1;
    }

    get("trainingStatus").textContent = visible
      ? `${visible} training module(s) loaded for this owner.`
      : "No training assignments for this application owner.";
  }

  function selectionChanged() {
    generation += 1; credential = null; get("ownerCredential").value = "";
    clearAchievements("Select an application and load its owner credential.");
    get("credentialStatus").textContent = "Load the private owner credential for the selected application.";
    get("ownerMessage").textContent = "";
    get("businessPurpose").value = ""; get("fieldDefinitions").value = ""; get("attested").checked = false;
    render({ ml_classification_status: "loading" }); void refreshState();
  }
  async function loadApplications() {
    try {
      const applications = await request("/api/applications");
      if (!Array.isArray(applications)) throw new Error("Invalid inventory response.");
      const selected = get("ownerApplication").value;
      get("ownerApplication").replaceChildren(new Option("Choose an application", ""));
      for (const app of applications.filter(item => item.platform === "appsmith")) {
        get("ownerApplication").append(new Option(`${app.name} · ${app.id}`, app.id));
      }
      get("ownerApplication").value = selected;
      if (!get("ownerApplication").value) selectionChanged();
    } catch (error) { get("ownerMessage").textContent = error.message; }
  }
  get("refreshAchievement").addEventListener("click", () => { void refreshAchievements(); });
  get("ownerApplication").addEventListener("change", selectionChanged);
  get("reloadApplications").addEventListener("click", loadApplications);
  get("ownerCredential").addEventListener("change", async () => {
    credential = null;
    clearAchievements("Load a valid owner credential.");
    const version = generation, file = get("ownerCredential").files[0];
    try {
      if (!file || file.size > 4096) throw new Error("Select the small JSON credential file issued by your operator.");
      const parsed = JSON.parse(await file.text());
      if (version !== generation) return;
      credential = validateCredential(parsed, get("ownerApplication").value);
      get("credentialStatus").textContent = "Credential loaded for this application. It will be verified when you save.";
        void refreshAchievements();
    } catch (error) { get("credentialStatus").textContent = error instanceof SyntaxError ? "Invalid credential file." : error.message; }
  });
  get("fieldScope").addEventListener("change", () => {
    const enabled = get("fieldScope").value === "declared_schema";
    get("fieldDefinitions").disabled = !enabled; get("fieldDefinitions").required = enabled;
  });
  get("ownerForm").addEventListener("submit", async event => {
    event.preventDefault();
    if (saving) return;
    const id = get("ownerApplication").value, version = generation;
    try {
      validateCredential(credential, id);
      const body = { contract_version: "owner-context-v1", business_purpose: get("businessPurpose").value.trim(),
                     field_scope: get("fieldScope").value, data_fields: parseFields(get("fieldDefinitions").value, get("fieldScope").value),
                     attested: get("attested").checked };
      saving = true; get("saveContext").disabled = true;
      get("ownerMessage").textContent = "Saving declaration and requesting assessment…";
      const result = await request(`/api/applications/${id}/owner-context`, { method: "POST",
        headers: { "Content-Type": "application/json", "Authorization": `Bearer ${credential.token}` }, body: JSON.stringify(body) });
      if (version !== generation) return;
      render(result.classification);
      get("ownerMessage").textContent = result.classification.action === "assessed" || result.classification.ml_classification_status === "assessed"
        ? "Declaration saved. Automatic classification is available." : "Declaration saved. Classification is pending; scheduled discovery will retry automatically.";
    } catch (error) { if (version === generation) get("ownerMessage").textContent = error.message; }
    finally { saving = false; get("saveContext").disabled = false; }
  });
  setInterval(() => { if (!doc.hidden) void refreshState(); }, 5000);
  void loadApplications();
})(typeof globalThis !== "undefined" ? globalThis : this);
