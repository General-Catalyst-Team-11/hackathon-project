import {icon, STATES} from "/design/icons.js";
import {reviewPill, severityPill} from "/design/finding-pills.js";
import {periodLabel, publicRecord, sourceLabels} from "/design/source-labels.js";

export const labels = {hospital_discharge: "Hospital discharge", snf_admission: "SNF admission", snf_day4: "SNF day 4"};
const lanes = [["medication", "Medication"], ["monitoring", "Monitoring and communication"], ["facility", "Facility"]];
export const $ = (id) => document.getElementById(id);
export const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (c) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[c]));
export const words = (value) => String(value ?? "").replaceAll("_", " ");
export const list = (items) => `<ul>${items.map((item) => `<li>${esc(item)}</li>`).join("")}</ul>`;
export const pill = (label, kind = "", glyph = "info") => `<span class="badge ${kind}">${icon(glyph)}${esc(label)}</span>`;
export const cms = (id) => `<a href="https://data.cms.gov/provider-data/dataset/${id}">${publicRecord}</a>`;
export const displayName = (name) => name?.replace(/ \(synthetic\)$/i, "");
export const patientName = (profile) => displayName(profile.name);
export const displayAnnotation = (text) => String(text ?? "").replaceAll(" (synthetic capability data)", "")
  .replace("Simulated receiving nurse review for the demo.", "Receiving review recorded.")
  .replace(/; synthetic (?:SNF-managed )?profile\)/g, ")")
  .replace("and synthetic SNF-managed profile", "and the SNF-managed profile")
  .replace(/(?:SYNTHETIC )?snf_capabilities_synthetic\.csv/g, "Facility profile");
export function evidence(items, periods = {}) {
  if (!items.length) return "";
  return `<details><summary>Source quotes (${items.length})</summary><div class="group">${items.map(({source, quote}) => `<figure class="evidence" data-state="suggested">
    <blockquote class="q">${esc(quote)}</blockquote><figcaption class="src">${esc(sourceLabels(source))}
    ${source.startsWith("CMS 4pq5-n9py") ? `<br>${esc(periodLabel(periods.staffing) || "Release date not provided")}. Measurement dates not supplied.` : ""}
    </figcaption>
  </figure>`).join("")}</div></details>`;
}

export function heading(kicker, title, text) {
  return `<header class="page-title"><p class="eyebrow">${kicker}</p><h1 tabindex="-1">${esc(title)}</h1><p>${text}</p></header>`;
}

export function statusBoard(className, sections, items, statusOf, roster, sectionToggle) {
  return `<div class="${className} patient-board card">${sections.map(([key, label, state]) => {
    const group = items.filter((item) => statusOf(item) === key);
    return `${sectionToggle(`status-section ${key}`, `${label} ${pill(group.length, STATES[state].badge, STATES[state].icon)}`)}
      ${roster(group)}</details>`;
  }).join("")}</div>`;
}

export function patientLayout(board, profile, title, content) {
  return `<div class="patient-layout${profile ? " has-sidebar" : ""}">
    ${board}
    <aside id="patient-sidebar" class="scroll-area"${profile ? ' aria-labelledby="sidebar-title"' : " hidden"}>${profile ? `
      <div class="sidebar-bar"><strong id="sidebar-title">${title}</strong>
        <button class="button button-outline" type="button" data-action="close-sidebar">Close</button></div>
      ${content(profile)}` : ""}</aside></div>`;
}

export function closePatientSidebar(portal) {
  const previous = portal.active;
  portal.active = null;
  portal.render();
  const row = $("workspace").querySelector(`[data-open="${CSS.escape(previous)}"]`);
  (row?.closest("details")?.open ? row : row?.closest("details")?.querySelector("summary"))?.focus();
}

export function capturePatientSidebar() {
  return {patient: $("profile")?.dataset.patient, scroll: $("patient-sidebar")?.scrollTop};
}

export function restorePatientSidebar(profile, {patient, scroll}) {
  if (profile?.id === patient && scroll) $("patient-sidebar").scrollTop = scroll;
}

export function assessmentNotice(profile) {
  if (profile.assessment.limits.length) return `<div class="alert review">${icon("alert")}<div><strong>Partial assessment</strong>${list(profile.assessment.limits)}</div></div>`;
  return `<p class="muted">Findings use verified source quotes. Rules determine flags and monitoring tiers.</p>`;
}

export function placementLog(profile, facilityName) {
  const messages = profile.placement_messages ?? [];
  if (!messages.length) return "";
  return `<section class="panel card" aria-labelledby="placement-log"><h3 id="placement-log">Placement agent messages</h3>
    <ol class="group">${messages.map(({ccn, author, message}) => `<li class="row"><div class="row-main">
      <strong>Placement assistant · ${author === "hospital" ? "Hospital" : "Receiving"} · ${esc(facilityName(ccn))}</strong>
      <p>${esc(displayAnnotation(message))}</p></div></li>`).join("")}</ol></section>`;
}

export function carePlanAmendments(profile) {
  const amendments = profile.receipt?.amendments ?? [];
  return amendments.length ? `<section class="notice card"><h3>Care plan amended by SNF</h3>${list(amendments)}</section>` : "";
}

export function planCard(plan, receivingName, actions = "", options = {}) {
  const approved = plan.status === "approved";
  const snfDraft = Boolean(options.snfDraft);
  const careItems = plan.care_plan_items ?? [];
  const missing = plan.missing_information ?? [];
  const provenance = plan.source === "llm"
    ? pill(`SNF assistant draft · ${plan.model || "LLM"}`, "suggested", "info")
    : "";
  const statusPill = snfDraft
    ? pill("SNF review · Not yet sent to hospital", "review", "clock")
    : pill(approved ? "Approved" : "Draft pending clinician sign-off", approved ? "confirmed" : "review", approved ? "check" : "clock");
  const title = snfDraft
    ? `Draft adapted care plan · ${esc(receivingName)}`
    : `${approved ? "Approved care plan" : "Adapted care plan"} · ${esc(receivingName)}`;
  const cmi = plan.case_mix_assessment;
  const cmiFitTone = cmi?.fit_level === "strong" ? "confirmed" : cmi?.fit_level === "stretch" ? "critical" : "review";
  const cmiFitLabel = cmi?.fit_level ? `${words(cmi.fit_level)} case-mix fit (operational aid)` : "";
  const steps = plan.reasoning_steps ?? [];
  const secs = typeof plan.generation_ms === "number" ? `${(plan.generation_ms / 1000).toFixed(1)}s` : "";
  const traceTitle = plan.source === "llm"
    ? `Case Mix Index care-plan adaptation${secs ? ` · Thought for ${secs}` : ""} (${steps.length} steps · ${plan.model || "LLM"})`
    : `Case Mix Index care-plan adaptation (${steps.length} steps · deterministic fallback)`;
  const traceBlock = steps.length ? `<details class="agent-trace"${snfDraft ? " open" : ""}>
    <summary>${esc(traceTitle)}</summary>
    <ol class="trace-steps">${steps.map((s) => `<li><strong>${esc(s.step)}:</strong> ${esc(s.detail)}</li>`).join("")}</ol>
  </details>` : "";
  return `<section class="panel card"><h3>${title}</h3>
    <div class="badges">${statusPill}${provenance}</div>
    ${traceBlock}
    ${plan.summary ? `<p>${esc(plan.summary)}</p>` : ""}
    ${cmi ? `<div class="evidence" data-state="suggested">
      <div class="badges"><strong>Case Mix Index &amp; patient fit</strong>${cmiFitLabel ? pill(cmiFitLabel, cmiFitTone, cmi.fit_level === "strong" ? "check" : "alert") : ""}</div>
      <p><strong>Facility CMS Case-Mix Ratio:</strong> ${cmi.facility_cms_cmi_ratio != null ? esc(cmi.facility_cms_cmi_ratio) : "Not available"}
        (NYC metro median ${esc(cmi.metro_cmi_median)}, p75 ${esc(cmi.metro_cmi_p75)}; ${cms("4pq5-n9py")}${cmi.cms_period ? ` · ${esc(periodLabel(cmi.cms_period))}` : ""})</p>
      <p><strong>SNF-managed target:</strong> ${esc(cmi.target_cmi_band)} · Routine up to Tier ${esc(cmi.max_monitoring_tier)}</p>
      ${cmi.patient_acuity_summary ? `<p><strong>Target patient acuity:</strong> ${esc(cmi.patient_acuity_summary)}</p>` : ""}
      ${cmi.rationale ? `<p>${esc(cmi.rationale)}</p>` : ""}
      <p class="citation">${esc(displayAnnotation(cmi.operational_aid_note || "Operational fit aid, not a clinical probability."))}</p>
    </div>` : ""}
    ${plan.snf_note ? `<p><strong>Receiving SNF note:</strong> ${esc(plan.snf_note)}</p>` : ""}
    ${careItems.length ? `<div class="group">${careItems.map((item) => `<div class="evidence" data-state="suggested">
      <p><strong>${esc(words(item.area))} · ${esc(item.owner)} (${esc(item.timing)})</strong></p>
      <p>${esc(item.action)}</p>${evidence(item.evidence)}</div>`).join("")}</div>` : ""}
    ${plan.adjustments.length ? plan.adjustments.map((item) => `<div class="evidence" data-state="suggested">
      <p><strong>Capability gap:</strong> ${esc(displayAnnotation(item.gap))}</p><p>${esc(item.hospital_note ?? item.proposal)}</p>${evidence(item.evidence)}</div>`).join("") :
      careItems.length ? "" : "<p>No capability-based adjustment was flagged. Review the existing plan before sign-off.</p>"}
    ${missing.length ? `<div class="follow-up"><strong>Needs confirmation at handoff</strong>${list(missing)}</div>` : ""}
    ${actions}</section>`;
}

function checklistItem(key, description, profile, version = key) {
  const checked = profile.completed?.[key];
  const state = checked ? "confirmed" : "suggested";
  return `<div class="check-item" data-state="${state}"><span class="state-icon">${icon(STATES[state].icon)}</span>
    <label class="check"><input type="checkbox" data-complete="${esc(key)}" data-stage="${esc(profile.stage)}" data-version="${esc(version)}" ${checked ? "checked" : ""}> ${esc(description)}</label></div>`;
}

function taskCard(task, profile, editable) {
  const details = task.stage_details?.[profile.stage] ?? task;
  const status = task.stage_statuses?.[profile.stage] ?? task.status;
  return `<article class="task-card">
    <div class="badges"><strong>${esc(task.concerns.join(", "))} · ${esc(words(task.type))}</strong>
      ${pill(status, status === "overdue" ? "critical" : "", status === "overdue" ? "alert" : "clock")}
      ${profile.changes?.tasks.includes(task.key) ? pill("Updated", "review", "alert") : ""}</div>
    <p>${esc(profile.hospital_task_notes?.[task.key] ?? details.description)}</p>
    ${evidence(details.evidence)}
    ${editable ? checklistItem(task.key, "Mark checked", profile, task.version) : ""}
  </article>`;
}

function reviewControls(item, profile) {
  const status = profile.reviews?.[item.key] ?? item.review_status;
  return `<div class="review">${reviewPill(status)}
    <button class="button button-outline" type="button" data-review="${esc(item.key)}" data-status="${status === "approved" ? "pending" : "approved"}" aria-pressed="${status === "approved"}" aria-label="Approve ${esc(item.id)}">Approve</button>
    <button class="button button-outline" type="button" data-review="${esc(item.key)}" data-status="${status === "dismissed" ? "pending" : "dismissed"}" aria-pressed="${status === "dismissed"}" aria-label="Dismiss ${esc(item.id)}">Dismiss</button>
  </div>`;
}

function riskCard(item, profile, editable, receiving) {
  const hospitalNote = receiving && item.hospital_note;
  const followups = profile.assessment.followups?.[item.key] ?? [];
  const relevant = profile.assessment.findings.tasks.filter((task) => task.key === item.mitigation_task);
  const ccn = item.concerns.join(" ").match(/\bCCN (\d+)\b/)?.[1];
  const periods = profile.assessment.findings.facilities.find((f) => f.ccn === ccn)?.periods;
  const qrpPeriods = [...new Set(item.evidence.filter(({source}) => source.startsWith("CMS fykj-qjee"))
    .map(({quote}) => quote.match(/\(([^()]+)\)$/)?.[1] ?? "Not provided"))];
  return `<article class="card risk" id="risk-${esc(item.key)}">
    <div class="badges">${item.severity ? severityPill(item.severity) : pill("Handoff risk · not graded", "review", "alert")}
      ${profile.changes?.risks.includes(item.key) ? pill("New or changed", "review", "clock") : ""}<small>${esc(item.id)}</small></div>
    <h4>${esc(displayAnnotation(item.title ?? (item.type === "communication_gap" ? "Caregiver update missing" : item.concerns.join(", ") || words(item.type))))}</h4>
    <p class="citation">${item.stages.map((stage) => esc(labels[stage] ?? words(stage))).join(" · ")}</p>
    <p>${esc(displayAnnotation(item.explanation))}</p>
    ${hospitalNote ? `<p><strong>Hospital note:</strong> ${esc(hospitalNote)}</p>` : ""}
    ${item.evidence.some(({source}) => source.startsWith("CMS 4pq5-n9py")) ?
      `<p class="citation">${cms("4pq5-n9py")} · ${esc(periodLabel(periods?.staffing) || "Release date not provided")} · Measurement dates not supplied</p>` : ""}
    ${qrpPeriods.length ? `<p class="citation">${cms("fykj-qjee")} · Measurement period: ${esc(qrpPeriods.join("; "))}</p>` : ""}
    ${item.risk_factors?.length ? `<div class="follow-up"><strong>Risk factors</strong>${list(item.risk_factors.map(({reason}) => reason))}</div>` : ""}
    ${evidence([...item.evidence, ...(item.risk_factors ?? []).map((factor) => factor.evidence).filter(Boolean)], periods)}
    ${followups.length || item.missing_information.length || relevant.length ? `<div class="follow-up">
      <strong>Mitigation tasks</strong>
      ${followups.length ? `<p class="muted">Draft follow-ups, pending clinician sign-off</p>
        ${editable ? followups.map(({key, description}) => checklistItem(key, description, profile)).join("") :
          list(followups.map(({description}) => description))}` : ""}
      ${item.missing_information.length ? `<p>Confirm missing information:</p>${list(item.missing_information)}` : ""}
      ${relevant.map((task) => taskCard(task, profile, editable && Boolean(item.mitigation_task))).join("")}
    </div>` : ""}
    ${editable ? reviewControls(item, profile) : ""}
  </article>`;
}

export const tierLabel = (tier) => tier?.tier == null ? "Monitoring tier not assessed" : `Monitoring tier ${esc(tier.tier)} · ${esc(tier.cadence)}`;

export function placementTier(profile, editable = false, receiving = false) {
  const {assessment, stage} = profile;
  const tier = assessment.tiers[stage];
  const finding = assessment.tier_finding;
  const blockers = tier?.blocked_by ?? finding?.blocked_by ?? [];
  const followups = assessment.followups?.[finding?.key] ?? [];
  const savedReview = receiving && profile.reviews?.[finding?.key];
  return tier ? `<div class="tier card"><strong>${tierLabel(tier)}</strong>${tier.setting ? `<p>Setting considered: ${esc(tier.setting)}.</p>` : ""}
      ${blockers.length ? `<div class="alert critical">${icon("alert")}<p><strong>Step-down blocked:</strong> ${esc(blockers.join(", "))} must be resolved.${tier.allowed_tier ? ` Tier ${esc(tier.allowed_tier)} remains the allowed setting.` : ""}</p></div>` : ""}
      ${tier.missing.length ? `<strong>Missing information</strong>${list(tier.missing)}` : ""}
      ${finding ? `<p>${esc(displayAnnotation(finding.explanation))}</p>${evidence(finding.evidence)}` : ""}
      ${followups.length ? `<div class="follow-up"><strong>Monitoring follow-ups</strong>
        <p class="muted">Draft follow-ups, pending clinician sign-off</p>
        ${editable ? followups.map(({key, description}) => checklistItem(key, description, profile)).join("") :
          list(followups.map(({description}) => description))}</div>` : ""}
      ${finding && editable ? reviewControls(finding, profile) :
        savedReview ? `<p>Review status: ${reviewPill(savedReview)}</p>` : ""}</div>` : "";
}

export const visibleRisks = (profile) => (profile.assessment.risks ?? profile.assessment.findings.findings).filter((item) => item.type !== "tier");

export function riskProfile(profile, editable, sectionToggle, receiving = false) {
  const {assessment, stage, changes} = profile;
  const risks = visibleRisks(profile);
  const unattachedTasks = assessment.findings.tasks.filter((task) => !risks.some((risk) => risk.mitigation_task === task.key));
  return `${sectionToggle("risk-profile", "Risk Profile")}
    <p>Risks that need review and mitigation before or during transfer.</p>
    ${changes ? `<div class="notice card"><strong>What changed since the previous review</strong>
      <p>${changes.documents} new documents · ${changes.risks.length} new or changed risks · ${changes.tasks.length} new or updated tasks</p></div>` : ""}
    ${receiving && unattachedTasks.length ? `<section class="checklist card"><h3>Other follow-ups</h3>
      ${unattachedTasks.map((item) => taskCard(item, profile, editable)).join("")}</section>` : ""}
    <div class="lanes">${lanes.map(([key, name]) => {
      const items = risks.filter((item) => item.vector === key);
      const unscored = key !== "medication" && assessment.limits.length;
      const unknownFacilities = key === "facility" ? assessment.findings.facilities.filter((item) =>
        item.stage === stage && item.context.assessment_status === "unscored") : [];
      return `<section class="lane"><h3>${name}</h3>
        ${unknownFacilities.map((item) => `<p class="notice card">CCN ${esc(item.ccn)} unscored: not in the facility dataset.</p>`).join("")}
        ${items.length ? items.map((item) => riskCard(item, profile, editable, receiving)).join("") : unknownFacilities.length ? "" :
        `<p class="empty">${unscored ? "Not assessed. Verified extraction unavailable." : "No findings reported."}</p>`}</section>`;
    }).join("")}</div>
  </details>`;
}
