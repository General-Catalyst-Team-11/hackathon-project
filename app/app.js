import {icon, STATES} from "./design/icons.js";

const stageLabels = {
  home: "Before admission",
  inpatient: "Inpatient",
  hospital_discharge: "Hospital discharge",
  snf_admission: "SNF admission",
  snf_day4: "SNF day 4",
};
const lanes = [
  ["medication", "Medication"],
  ["monitoring", "Monitoring and communication"],
  ["facility", "Facility"],
];
const cmsProvider = "https://data.cms.gov/provider-data/dataset/4pq5-n9py";
const cmsQrp = "https://data.cms.gov/provider-data/dataset/fykj-qjee";
const $ = (id) => document.getElementById(id);
const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (c) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[c]));
const words = (key) => key.replaceAll("_", " ");
const stageName = (key) => stageLabels[key] ?? words(key);
const present = (value) => value !== "" && value != null;
const list = (items) => `<ul>${items.map((item) => `<li>${esc(item)}</li>`).join("")}</ul>`;
const flaggedPlan = (item) => item.role === "planned" && (item.hard.length || item.fit.length || item.other.length);
const severityPill = (severity, text = severity) =>
  `<span class="pill ${severity === "high" ? "critical" : severity === "medium" ? "review" : ""}">${icon(severity === "high" ? "alert" : "info")}${esc(text)}</span>`;
function reviewPill(status) {
  const state = STATES[status === "approved" ? "confirmed" : status === "dismissed" ? "not_discussed" : "suggested"];
  return `<span class="pill ${state.pill}">${icon(state.icon)}<span class="review-status">${esc(status)}</span></span>`;
}

function providerCitation(periods) {
  return `<a href="${cmsProvider}">CMS 4pq5-n9py</a> · ${esc(periods?.staffing || "Release date not provided")} · Measurement dates not supplied`;
}

function evidence(items, periods) {
  return `<details><summary>${icon("quote")} Evidence quotes (${items.length})</summary><div class="group">
    ${items.map(({ source, quote }) => `<figure class="evidence" data-state="suggested">
      <blockquote class="q">${esc(quote)}</blockquote>
      <figcaption class="src">${esc(source)}${source.startsWith("CMS 4pq5-n9py") ? `<br>${providerCitation(periods)}` : ""}
        ${source.startsWith("SYNTHETIC ") ? '<br>Synthetic, for demonstration' : ""}</figcaption>
    </figure>`).join("")}</div>
  </details>`;
}

function facilityCard(facility, role, distance, selected, overrideReason) {
  const { name, city, ccn, context, periods } = facility;
  if (context.assessment_status === "unscored") {
    return `<article class="card facility-card">
      <p class="eyebrow">${esc(role)}</p><h4>${esc(name)} (CCN ${esc(ccn)})</h4>
      <p>Unscored: this CCN is not in the facility dataset.</p>
    </article>`;
  }
  const excluded = context.assessment_status === "excluded";
  const metrics = [
    ["Overall rating", context.overall_rating, " / 5"],
    ["Staffing rating", context.staffing_rating, " / 5"],
    ["Adjusted RN hours per resident day", present(context.adjusted_rn_hours) ? Number(context.adjusted_rn_hours).toFixed(2) : ""],
    ["Nursing staff turnover", context.total_nursing_staff_turnover, "%"],
    ["Fines (past 3 years)", context.number_of_fines],
  ];
  return `<article class="card facility-card">
    <p class="eyebrow">${esc(role)}</p><h4>${esc(name)}</h4>
    <p class="muted">${esc(city)} · CCN ${esc(ccn)}</p>
    ${excluded ? `${severityPill("high", "Excluded: Special Focus Facility")}
      <p><label class="field">Override reason <input class="input" type="text" data-override-reason required value="${esc(selected ? overrideReason : "")}"></label></p>` : ""}
    <p class="source">Distance: ${distance ? `${esc(distance)} · <a href="../data/synthetic/facility_profiles_synthetic.json">Synthetic demo profile</a>` : "Not reported"}</p>
    <div class="actions">
      <button class="btn btn-tinted" type="button" data-placement="${esc(ccn)}" aria-pressed="${selected}" aria-label="${excluded ? "Record override" : "Record placement choice"}: ${esc(name)}">${excluded ? "Record override" : "Record placement choice"}</button>
      ${excluded ? `<button class="btn btn-plain" type="button" data-clear-override="${esc(ccn)}"${selected ? "" : " hidden"}>Clear override</button>` : ""}
    </div>
    <dl class="metrics">${metrics.map(([label, value, unit = ""]) =>
      `<div><dt>${label}</dt><dd>${present(value) ? esc(value) + unit : "Not reported"}</dd></div>`).join("")}</dl>
    <p class="source">${providerCitation(periods)}</p>
    <dl class="metrics"><div><dt>Discharged to community</dt><dd>${present(context.discharge_to_community_pct) ?
      esc(context.discharge_to_community_pct) + "%" : "Not reported"}</dd></div></dl>
    <p>${esc(context.discharge_to_community_vs_national)}</p>
    <p class="source"><a href="${cmsQrp}">CMS fykj-qjee</a> · Measurement period: ${esc(periods?.qrp_dtc || "Not provided")}</p>
    <dl class="metrics"><div><dt>Infections requiring hospitalization (info only)</dt><dd>${present(context.hai_pct) ?
      esc(context.hai_pct) + "%" : "Not reported"}</dd></div></dl>
    <p>${esc(context.hai_vs_national)}</p>
    <p class="source"><a href="${cmsQrp}">CMS fykj-qjee</a> · Measurement period: ${esc(periods?.qrp_hai || "Not provided")}</p>
    <div class="capabilities"><p class="eyebrow">Synthetic, for demonstration</p>
      <dl class="metrics">
        <div><dt>Staff languages</dt><dd>${esc(context.staff_languages_synthetic?.join(", ") || "Not reported")}</dd></div>
        <div><dt>Open beds</dt><dd>${esc(context.beds_open_today_synthetic ?? "Not reported")}</dd></div>
      </dl>
    </div>
  </article>`;
}

function show(data, tierRules, distances) {
  const { findings, tasks, tiers, facilities, facility_alternatives: alternatives } = data;
  const stagesPresent = new Set([
    ...findings.flatMap((item) => item.stages),
    ...Object.keys(tiers),
    ...tasks.flatMap((task) => [...Object.keys(task.stage_statuses ?? {}), task.due_stage].filter(Boolean)),
    ...facilities.map((facility) => facility.stage),
  ]);
  const stages = [...Object.keys(stageLabels).filter((key) => stagesPresent.delete(key)), ...stagesPresent];
  const key = `transition-review:${data.patient_id}:${data.generated_at}`;
  let reviews = {}, completed = {}, placement = null, overrideReason = "";
  try {
    ({ reviews = {}, completed = {}, placement = null, overrideReason = "" } = JSON.parse(localStorage.getItem(key) || "{}"));
  } catch {
    // Review still works in memory if browser storage is unavailable.
  }
  function save() {
    try { localStorage.setItem(key, JSON.stringify({ reviews, completed, placement, overrideReason })); } catch {}
  }
  const reviewStatus = (finding) => reviews[finding.id] ?? finding.review_status;
  const findingsAt = (stage) => findings.filter((item) => item.stages.includes(stage));

  function findingCard(item, stageFacilities) {
    const { id, severity, type, subtype, concerns, explanation, missing_information } = item;
    const status = reviewStatus(item);
    const ccn = concerns.join(" ").match(/\bCCN (\d+)\b/)?.[1];
    const periods = stageFacilities.find((f) => f.ccn === ccn)?.periods;
    const providerEvidence = item.evidence.some(({ source }) => source.startsWith("CMS 4pq5-n9py"));
    const qrpPeriods = [...new Set(item.evidence
      .filter(({ source }) => source.startsWith("CMS fykj-qjee"))
      .map(({ quote }) => quote.match(/\(([^()]+)\)$/)?.[1] ?? "Not provided"))];
    return `<article class="row timeline-row finding">
      <div class="card-meta">${severityPill(severity)}<span class="row-sub">${esc(id)} · ${esc(words(subtype === "communication" ? type : (subtype ?? type)))}</span></div>
      <h4>${esc(type === "communication_gap" ? "Caregiver update missing" : concerns.join(", ") || words(type))}</h4>
      <p>${esc(explanation)}</p>
      ${providerEvidence ? `<p class="source">${providerCitation(periods)}</p>` : ""}
      ${qrpPeriods.length ? `<p class="source"><a href="${cmsQrp}">CMS fykj-qjee</a> · Measurement period: ${esc(qrpPeriods.join("; "))}</p>` : ""}
      ${item.evidence.some(({ source }) => source.startsWith("SYNTHETIC ")) ? '<p class="source">Facility capabilities: Synthetic, for demonstration</p>' : ""}
      <div class="missing"><strong>Missing information</strong>${missing_information.length ? list(missing_information) : "<p>None reported.</p>"}</div>
      ${(item.risk_factors || []).length ? `<div class="missing"><strong>Risk factors</strong>${list(item.risk_factors.map(({ reason }) => reason))}</div>` : ""}
      ${evidence([...item.evidence, ...(item.risk_factors || []).map((factor) => factor.evidence).filter(Boolean)], periods)}
      <div class="review">
        <span class="review-state" aria-live="polite">${reviewPill(status)}</span>
        <div class="actions">${[["approved", "Approve"], ["dismissed", "Dismiss"]].map(([value, label]) =>
          `<button class="btn btn-tinted" type="button" data-id="${esc(id)}" data-review="${value}" aria-pressed="${status === value}" aria-label="${label} ${esc(id)}">${label}</button>`).join("")}</div>
      </div>
    </article>`;
  }

  function tierCard(stage, stageFindings) {
    const tier = tiers[stage];
    if (!tier) return "";
    const rule = tierRules[tier.tier];
    const blocks = stageFindings.filter((item) => item.type === "tier").flatMap((item) => item.blocked_by || []);
    return `<aside class="tier card" aria-label="Monitoring tier">
      <div class="tier-main"><span class="pill review">${icon("clock")}Tier ${esc(tier.tier)}</span>
        ${rule ? `<div><strong>${esc(rule.cadence)}</strong><p>Setting considered: ${esc(rule.setting)}</p></div>` : ""}
      </div>
      ${blocks.length ? `<p class="blocked"><strong>Step-down blocked:</strong> ${esc(blocks.join(", "))} must be resolved.</p>` : ""}
      ${tier.missing.length ? `<div><strong>Missing information</strong>${list(tier.missing)}</div>` : ""}
    </aside>`;
  }

  function taskList(stage) {
    const stageTasks = tasks.flatMap((task) => {
      const latest = !task.due_stage || stages.indexOf(task.due_stage) <= stages.indexOf(stage);
      const status = task.stage_statuses?.[stage] ?? (latest ? task.status : null);
      const details = task.stage_details?.[stage] ?? (latest ? task : {
        description: task.condition, evidence: task.evidence.slice(0, 1),
      });
      return status ? [{ task, latest, status, details }] : [];
    });
    if (!stageTasks.length) return "";
    return `<section class="checklist" aria-labelledby="checklist-title">
      <h3 id="checklist-title">Tasks checklist</h3>
      <ul class="group checklist">${stageTasks.map(({ task, latest, status, details }) => `<li class="check-item" data-state="${completed[task.id] ? "confirmed" : "not_yet"}">
        <div class="state-icon" aria-hidden="true">${icon(STATES[completed[task.id] ? "confirmed" : "not_yet"].icon)}</div><article class="task">
        <label class="cluster"><input type="checkbox" data-task="${esc(task.id)}" ${completed[task.id] ? "checked" : ""}>
          <strong>${esc(task.concerns.join(", "))}</strong> · ${esc(words(task.type))}</label>
        <div>${severityPill(status === "overdue" ? "high" : "", `Engine status: ${words(status)}`)}</div>
        <p>${latest && task.due_stage ? `<strong>Due: ${esc(stageName(task.due_stage))}.</strong> ` : ""}${esc(details.description)}</p>
        ${evidence(details.evidence)}
      </article></li>`).join("")}</ul>
    </section>`;
  }

  function select(stage, focusStage = false) {
    const stageFindings = findingsAt(stage);
    const stageFacilities = facilities.filter((item) => item.stage === stage);
    const showAlternatives = facilities.find(flaggedPlan)?.stage === stage;
    const facilityCards = [
      ...stageFacilities.map((item) => [item, item.role + " facility"]),
      ...(showAlternatives ? alternatives.map((item) => [item, "Alternative"]) : []),
    ];
    for (const button of $("timeline").querySelectorAll("button")) {
      button.setAttribute("aria-pressed", String(button.dataset.stage === stage));
    }
    $("stage").innerHTML = `<header class="stage-heading">
      <div><p class="eyebrow">${stage === "snf_day4" ? "Day 4 alert" : "Stage review"}</p>
        <h2 id="stage-title" tabindex="-1">${esc(stageName(stage))}</h2></div>
      <span id="pending" role="status"></span>
    </header>
    ${tierCard(stage, stageFindings)}
    ${taskList(stage)}
    <div class="lanes">${lanes.map(([vector, label]) => {
      const laneFindings = stageFindings.filter((item) => item.vector === vector);
      return `<section class="lane ${vector}" aria-label="${label}">
        <header class="lane-heading"><h3>${label}</h3><span class="count tabular">${laneFindings.length}</span></header>
        ${laneFindings.length ? `<div class="group">${laneFindings.map((item) => findingCard(item, stageFacilities)).join("")}</div>` : '<p class="empty">No findings reported at this stage.</p>'}
        ${vector === "facility" && facilityCards.length ? `<p class="placement-record" id="placement-record" role="status"></p>
          ${facilityCards.map(([item, role]) => facilityCard(item, role, distances.get(item.ccn), placement === item.ccn, overrideReason)).join("")}` : ""}
      </section>`;
    }).join("")}</div>`;
    function updatePending() {
      const pending = stageFindings.filter((item) => reviewStatus(item) === "pending").length;
      $("pending").textContent = `${pending} of ${stageFindings.length} pending review`;
    }
    updatePending();
    function updatePlacement() {
      const record = $("placement-record");
      if (!record) return;
      const selected = [...facilities, ...alternatives].find((item) => item.ccn === placement);
      const reason = overrideReason ? ` Override reason: ${overrideReason}.` : "";
      record.textContent = selected ? `Placement decision record: ${selected.name}.${reason} This app does not change placement.` : "No placement choice recorded. Recording a choice does not change placement.";
      for (const button of $("stage").querySelectorAll("[data-placement]")) {
        button.setAttribute("aria-pressed", String(button.dataset.placement === placement));
      }
      for (const button of $("stage").querySelectorAll("[data-clear-override]")) {
        button.hidden = button.dataset.clearOverride !== placement;
      }
    }
    updatePlacement();
    $("stage").onclick = (event) => {
      const choice = event.target.closest("button[data-placement]");
      if (choice) {
        const ccn = choice.dataset.placement;
        const input = choice.closest(".facility-card").querySelector("[data-override-reason]");
        const reason = input?.value.trim() ?? "";
        if (input && !reason) {
          input.value = "";
          input.reportValidity();
          return;
        }
        placement = !input && placement === ccn ? null : ccn;
        overrideReason = reason;
        save();
        updatePlacement();
        return;
      }
      const clear = event.target.closest("button[data-clear-override]");
      if (clear && clear.dataset.clearOverride === placement) {
        placement = null;
        overrideReason = "";
        clear.closest(".facility-card").querySelector("[data-override-reason]").value = "";
        clear.closest(".facility-card").querySelector("[data-placement]").focus();
        save();
        updatePlacement();
        return;
      }
      const button = event.target.closest("button[data-review]");
      if (!button) return;
      const { id, review } = button.dataset;
      reviews[id] = reviews[id] === review ? "pending" : review;
      save();
      const card = button.closest(".finding");
      card.querySelector(".review-state").innerHTML = reviewPill(reviews[id]);
      for (const action of card.querySelectorAll("[data-review]")) {
        action.setAttribute("aria-pressed", String(action.dataset.review === reviews[id]));
      }
      updatePending();
    };
    $("stage").onchange = ({ target }) => {
      if (!target.dataset.task) return;
      completed[target.dataset.task] = target.checked;
      const item = target.closest(".check-item");
      const state = target.checked ? "confirmed" : "not_yet";
      item.dataset.state = state;
      item.querySelector(".state-icon").innerHTML = icon(STATES[state].icon);
      save();
    };
    if (focusStage) $("stage-title").focus();
  }

  $("patient").textContent = `Patient ${data.patient_id}`;
  if (!stages.length) {
    $("notice").textContent = "No care stages reported.";
    return;
  }
  $("timeline").innerHTML = stages.map((stage, index) => `<button class="btn btn-tinted" type="button" data-stage="${esc(stage)}">
    <span>${String(index + 1).padStart(2, "0")}</span>${esc(stageName(stage))}</button>`).join("");
  $("timeline").onclick = (event) => {
    const stage = event.target.closest("button")?.dataset.stage;
    if (stage) select(stage);
  };
  $("day4-banner").hidden = !stages.includes("snf_day4");
  $("day4-status").innerHTML = `${icon("alert")} SNF day 4 alert`;
  $("day4").onclick = () => select("snf_day4", true);
  $("notice").hidden = true;
  $("timeline").hidden = false;
  $("stage").hidden = false;
  select(stages.includes("hospital_discharge") ? "hospital_discharge" : stages[0]);
}

async function load() {
  const patient = new URLSearchParams(location.search).get("patient") ?? "SYN-001";
  if (!/^SYN-\d+$/.test(patient)) {
    $("notice").textContent = "Use a synthetic patient ID, such as SYN-001.";
    return;
  }
  async function read(path) {
    const response = await fetch(path, { cache: "no-cache" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return response.json();
  }
  try {
    const demoProfiles = patient === "SYN-001"
      ? read("../data/synthetic/facility_profiles_synthetic.json").catch(() => null)
      : null;
    const [data, rules, profiles] = await Promise.all([
      read(`../out/${patient}/findings.json`), read("../engine/rules.json"), demoProfiles,
    ]);
    if (!data._synthetic || data.patient_id !== patient) throw new Error("Synthetic patient ID does not match");
    const distances = new Map((profiles?.facilities ?? []).map(({ ccn, location_note }) => [
      ccn, location_note?.split("; ")[1],
    ]));
    show(data, rules.tiers, distances);
  } catch {
    $("notice").textContent = `Could not load findings for ${patient}. Generate the engine output and serve the repository root as described in the app README.`;
  }
}

load();
