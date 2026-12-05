import {icon, STATES} from "/design/icons.js";
import {reviewPill, severityPill} from "/design/finding-pills.js";

const labels = {hospital_discharge: "Hospital discharge", snf_admission: "SNF admission", snf_day4: "SNF day 4"};
const lanes = [["medication", "Medication"], ["monitoring", "Monitoring and communication"], ["facility", "Facility"]];
const dischargeStatuses = [
  ["needs_new_discharge", "Needs new discharge", "not_yet"],
  ["awaiting_snf_placement", "Awaiting SNF placement", "next"],
  ["tasks_pending_from_snf_nurse", "Tasks pending from SNF nurse", "needs_review"],
  ["placed_in_snf", "Placed in SNF", "confirmed"],
];
const offerLabels = {accepted: "Accepted", provisional: "Hospital decision pending",
  plan_denied: "Plan denied by hospital", placed_elsewhere: "Placed elsewhere", withdrawn: "Withdrawn", rejected: "Rejected"};
const $ = (id) => document.getElementById(id);
const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (c) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[c]));
const words = (value) => String(value ?? "").replaceAll("_", " ");
const list = (items) => `<ul>${items.map((item) => `<li>${esc(item)}</li>`).join("")}</ul>`;
const pill = (label, kind = "", glyph = "info") => `<span class="pill ${kind}">${icon(glyph)}${esc(label)}</span>`;
const cms = (id) => `<a href="https://data.cms.gov/provider-data/dataset/${id}">CMS ${id}</a>`;
let role = "hospital", facility = "", active = null;
let profiles = [], facilities = [], busy = false;
const patientName = (profile) => profile.name.replace(/ \(synthetic\)$/i, "");
const reviewSteps = {extraction: "Extraction and quote verification", medication: "Medication reconciliation",
  interactions: "Interaction rules", monitoring: "Monitoring tier", facility: "Facility fit", ranking: "SNF ranking"};
const refreshDuration = 5000, reviewStepCount = Object.keys(reviewSteps).length;
let refreshChecks = null;
let hospitalChats = {};
let snfGuides = new Set();
const snfDrafts = new Map();
const draftFields = {"reject-transfer": "rejection-note", "draft-call": "risk-synthesis", "amend-plan": "amendment-note"};
const activeProfile = () => profiles.find((item) => item.id === active);
const draftKey = (profile) => `${facility}:${profile.receipt.offer || profile.id}`;
const draftValue = (profile, field, fallback = "") => snfDrafts.get(draftKey(profile))?.[field] ?? fallback;
const sectionStates = new Map();
const sectionToggle = (section, title, expanded = true) => {
  const key = `${role}:${section}`;
  return `<details class="${section}" data-section-toggle="${key}" ${(sectionStates.get(key) ?? expanded) ? "open" : ""}>
    <summary><h2>${title}</h2></summary>`;
};

async function request(url, body) {
  const response = await fetch(url, body ? {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body),
  } : {});
  const result = await response.json();
  if (!response.ok) throw Object.assign(Error(result.error || "The request failed."), {status: response.status});
  return result;
}

async function refresh() {
  const data = await request(`/api/portal?${new URLSearchParams({role, facility})}`);
  ({profiles, facilities} = data);
  if (active && !profiles.some((item) => item.id === active)) active = null;
}

async function perform(work, loading = "") {
  if (busy) return;
  busy = true;
  $("message").textContent = loading;
  $("workspace").inert = true;
  $("workspace").setAttribute("aria-busy", "true");
  try {
    const message = await work();
    render();
    $("message").replaceChildren(message || "");
    return message;
  } catch (error) {
    $("message").textContent = error.message;
    if (error.status === 409) {
      try {
        await refresh();
        render();
      } catch {
        $("message").textContent += " The refresh failed. Refresh the inbox and reopen the profile.";
      }
    }
  } finally {
    $("workspace").inert = false;
    $("workspace").removeAttribute("aria-busy");
    busy = false;
  }
}

const mutate = (action, args = {}) => request("/api/portal", {action, role, facility, id: active,
  offer: role === "snf" ? activeProfile()?.receipt?.offer : undefined, ...args});
const facilityName = (ccn) => facilities.find((item) => item.ccn === ccn)?.name ?? ccn;

function evidence(items, periods = {}) {
  if (!items.length) return "";
  return `<details><summary>${icon("quote")} Source quotes (${items.length})</summary><div class="group">${items.map(({source, quote}) => `<figure class="evidence" data-state="suggested">
    <blockquote class="q">${esc(quote)}</blockquote><figcaption class="src">${esc(source)}
    ${source.startsWith("CMS 4pq5-n9py") ? `<br>${esc(periods.staffing || "Release date not provided")}. Measurement dates not supplied.` : ""}
    </figcaption>
  </figure>`).join("")}</div></details>`;
}

function heading(kicker, title, text) {
  return `<header class="page-title"><p class="eyebrow">${kicker}</p><h1 tabindex="-1">${esc(title)}</h1><p>${text}</p></header>`;
}

function roster(items, isSnf = false) {
  if (!items.length) return `<p class="empty">${isSnf ? "No transfers for this facility." : "No patients in this status."}</p>`;
  return `<div class="roster group">${items.map((item) => {
    const accepted = item.receipt?.status === "accepted";
    const status = isSnf ? (item.receipt?.plan?.status === "approved" ? "Approved by hospital" :
      offerLabels[item.receipt?.status] || (item.seen ? "Awaiting decision" : "New")) :
      item.assigned ? facilityName(item.assigned) : "";
    const fit = isSnf && item.receiving_fit;
    return `<button type="button" class="row profile-link${isSnf ? " inbox-referral" : ""}" data-open="${esc(item.id)}"${isSnf ? "" : ' aria-controls="patient-sidebar"'}${active === item.id ? ' aria-current="true"' : ""}>
      <span class="row-main"><strong class="row-title">${esc(patientName(item))}</strong><small class="row-sub">${esc(item.patient_id)} · ${esc(labels[item.stage])}
        ${item.referral && isSnf ? ` · ${esc(item.referral.hospital)}` : ""}</small></span>
      ${status ? pill(status, accepted ? "confirmed" : "review", accepted ? "check" : "clock") : ""}
      ${!isSnf && item.discharge_status === "awaiting_snf_placement" ? pill("Hospital review needed", "review", "clock") : ""}
      ${!isSnf && item.referral?.hero ? pill("Care-plan walkthrough", "suggested", "sparkle") : ""}
      ${fit ? `<span class="row-sub fit-reasons"><strong>Fit score: ${esc(fit.score)}</strong> · ${esc(fit.reasons.join(" · "))}</span>` : ""}
    </button>`;
  }).join("")}</div>`;
}

function assessmentNotice(profile) {
  if (profile.assessment.limits.length) return `<div class="banner review">${icon("alert")}<div><strong>Partial assessment</strong>${list(profile.assessment.limits)}</div></div>`;
  return `<p class="muted">Findings use verified source quotes. Rules determine flags and monitoring tiers.</p>`;
}

function matchCard(item) {
  const {context, periods} = item;
  const flags = [...item.hard, ...item.fit, ...item.other];
  return `<article class="row match-card">
    <div class="row-main">
    <strong class="row-title">${esc(item.name)}</strong><span class="row-sub">${esc(item.city)} · CCN ${esc(item.ccn)} · CMS 4pq5-n9py</span>
    <div class="badges">
      ${item.top ? pill("Top pick", "suggested", "sparkle") : ""}
      ${pill(item.available ? "Open beds reported" : "No open bed reported", item.available ? "" : "critical")}
    </div>
    <p><strong>Fit score: ${esc(item.placement_fit.score)}</strong></p>
    ${list(item.placement_fit.reasons)}
    <details class="match-details"><summary>Facility details and evidence</summary>
    <dl class="metrics"><div><dt>Adjusted RN hours per resident day</dt><dd>${context.adjusted_rn_hours == null ? "Not reported" : esc(context.adjusted_rn_hours.toFixed(2))}</dd></div>
      <div><dt>Overall rating</dt><dd>${esc(context.overall_rating || "Not reported")}${context.overall_rating ? " / 5" : ""}</dd></div></dl>
    <p class="citation">${cms("4pq5-n9py")} · ${esc(periods.staffing)} · Measurement dates not supplied</p>
    <dl class="metrics"><div><dt>Discharged to community</dt><dd>${context.discharge_to_community_pct ? esc(context.discharge_to_community_pct) + "%" : "Not reported"}</dd></div></dl>
    <p class="citation">${cms("fykj-qjee")} · Measurement period: ${esc(periods.qrp_dtc || "Not provided")}</p>
    <dl class="metrics"><div><dt>Infections requiring hospitalization (info only)</dt><dd>${context.hai_pct ? esc(context.hai_pct) + "%" : "Not reported"}</dd></div></dl>
    <p>${esc(context.hai_vs_national)}</p>
    <p class="citation">${cms("fykj-qjee")} · Measurement period: ${esc(periods.qrp_hai || "Not provided")}</p>
    <div class="capabilities"><strong>Reported beds and languages</strong><p>${esc(context.beds_open_today_synthetic ?? "Not reported")} open beds · Languages: ${esc(context.staff_languages_synthetic?.join(", ") || "Not reported")}</p>
      <p>Distance: ${item.distance ? esc(item.distance) : "Not reported"}</p></div>
    <div class="reasons"><strong>Match review</strong>
      <p>${item.tier ? `Evaluated for Tier ${esc(item.tier)}.` : "Monitoring tier not assessed. This match is provisional."}</p>
      ${flags.length ? list(flags) : "<p>No flags in the available facility checks.</p>"}
      ${item.top ? "<p>Highest-ranked available option.</p>" : ""}
      ${item.evidence.some(({source}) => source.startsWith("CMS fykj-qjee")) ?
        '<p class="citation">Outcome measurement periods are included with each source quote below.</p>' : ""}
      ${evidence(item.evidence, periods)}
    </div>
    </details></div>
  </article>`;
}

function hospital(profile) {
  const lastSynced = profiles.find((item) => item.patient_id === "SYN-001")?.epic_synced_at;
  const epic = `<section class="feed panel" aria-labelledby="epic-feed"><div><h2 id="epic-feed">Epic live feed · FHIR</h2>
      <p>Last synced: ${lastSynced ? `<time datetime="${esc(lastSynced)}">${esc(new Date(lastSynced).toLocaleString())}</time>` : "Not yet synced"}</p>
      </div><button class="btn btn-filled" type="button" data-action="epic">${icon("reset")}Refresh</button></section>`;
  return `${heading("Hospital to skilled nursing", "Discharge workspace", "Track patient transfers from discharge review through SNF admission.")}
    <div class="landing-actions"><button class="btn btn-plain" type="button" data-action="reset-demo">Reset demo</button></div>
    ${epic}
    <div class="hospital-layout${profile ? " has-sidebar" : ""}">
    <div class="discharge-board card">${dischargeStatuses.map(([key, label, state]) => {
      const items = profiles.filter((item) => item.discharge_status === key);
      return `${sectionToggle(`status-section ${key}`, `${label} ${pill(items.length, STATES[state].pill, STATES[state].icon)}`)}
        ${roster(items)}</details>`;
    }).join("")}</div>
    <aside id="patient-sidebar"${profile ? ' aria-labelledby="sidebar-title"' : " hidden"}>${profile ? `
      <div class="sidebar-bar"><strong id="sidebar-title">Patient actions</strong>
        <button class="btn btn-tinted" type="button" data-action="close-sidebar">Close</button></div>
      ${hospitalProfile(profile)}` : ""}</aside></div>`;
}

function patientSummary(profile) {
  const {age, home_area, lives_with, languages, history} = profile.summary;
  return `${sectionToggle("patient-summary", "Patient summary", false)}
    <dl class="metrics">${[["Age", age], ["Home area", home_area], ["Lives with", lives_with],
      ["Languages", languages?.join(", ")], ["Medical history", history?.join(", ")]].map(([label, value]) =>
      `<div><dt>${label}</dt><dd>${esc(value || "Not reported")}</dd></div>`).join("")}</dl></details>`;
}

function placementLog(profile) {
  const messages = profile.placement_messages ?? [];
  if (!messages.length) return "";
  return `<section class="panel card" aria-labelledby="placement-log"><h3 id="placement-log">Placement agent messages</h3>
    <ol class="group">${messages.map(({ccn, author, message}) => `<li class="row"><div class="row-main">
      <strong>Placement assistant · ${author === "hospital" ? "Hospital" : "Receiving"} · ${esc(facilityName(ccn))}</strong>
      <p>${esc(message)}</p></div></li>`).join("")}</ol></section>`;
}

function hospitalProfile(profile) {
  const {assessment} = profile;
  const pending = Object.entries(profile.marketplace?.offers ?? {}).filter(([, offer]) => offer.status === "pending");
  const drafts = Object.entries(profile.marketplace?.offers ?? {}).filter(([, offer]) => offer.status === "provisional");
  const candidates = assessment.recommendations.filter((item) => profile.marketplace_candidates.includes(item.ccn));
  return `<section id="profile" data-patient="${esc(profile.id)}" tabindex="-1">
    <header class="section-title"><div><p class="eyebrow">Discharge assessment</p><h2>${esc(patientName(profile))}</h2></div>
      ${pill(labels[profile.stage], "", "clock")}</header>
    ${patientSummary(profile)}
    ${assessment.limits.length ? assessmentNotice(profile) : ""}
    ${profile.rejections?.length ? `<section class="notice card"><h3>Receiving decisions</h3>
      ${profile.rejections.map((item) => `<p><strong>${item.by_hospital ? "Plan denied for" : "Rejected by"} ${esc(facilityName(item.ccn))}</strong>: ${esc(item.reason)}</p>`).join("")}
      <p>These facilities are excluded from new offers for this transfer.</p></section>` : ""}
    ${profile.receipt?.amendments?.length ? `<section class="notice card"><h3>Care plan amended by SNF</h3>
      ${list(profile.receipt.amendments)}</section>` : ""}
    ${hospitalAgent(profile)}
    ${drafts.map(([ccn, offer]) => planCard(offer.plan, facilityName(ccn), `<div class="plan-decisions">
      <label for="denial-${esc(ccn)}">Reason for denial (required to deny)</label>
      <textarea id="denial-${esc(ccn)}" class="input" maxlength="2000" rows="2"></textarea>
      <div class="agent-actions"><button class="btn btn-filled" type="button" data-action="approve-plan" data-ccn="${esc(ccn)}" data-offer="${esc(offer.offer)}">Approve plan</button>
      <button class="btn btn-tinted" type="button" data-action="deny-plan" data-ccn="${esc(ccn)}" data-offer="${esc(offer.offer)}">Deny plan</button></div></div>`)).join("")}
    ${profile.receipt?.plan ? planCard(profile.receipt.plan, facilityName(profile.assigned)) : ""}
    ${placementLog(profile)}
    ${riskProfile(profile, false)}
    ${sectionToggle("placement", "SNF Placement")}
    ${placementTier(profile)}
    ${profile.assigned ? `<div class="notice card"><strong>Receiving facility: ${esc(facilityName(profile.assigned))}</strong><p>This profile is in the receiving SNF inbox. No real placement was changed.</p>
      ${profile.receipt?.status === "pending" ? `<button class="btn btn-tinted" type="button" data-action="undo-assignment" data-ccn="${esc(profile.assigned)}" data-offer="${esc(profile.receipt.offer)}">Undo SNF selection</button>` : ""}
      <button class="btn btn-tinted" type="button" data-action="receiving-inbox">Open receiving SNF inbox</button></div>` : pending.length || drafts.length ?
      `<section class="notice card"><h3>Marketplace offers</h3>${pending.length ? list(pending.map(([ccn]) => facilityName(ccn))) : "<p>No other offers are open.</p>"}
        ${drafts.length ? "" : '<button class="btn btn-tinted" type="button" data-action="withdraw-marketplace">Withdraw marketplace offer</button>'}</section>` : `<section class="match">
      <h3>Eligible marketplace recipients</h3>
      ${candidates.length ? `<p>${candidates.length} eligible facilities will receive this offer. Placement is recorded only after the hospital approves a receiving facility’s plan.</p>` : "<p>No eligible recommended SNFs have a reported open bed.</p>"}
      ${assessment.recommendations.length ? `<div class="group">${assessment.recommendations.map(matchCard).join("")}</div>` : ""}
      <div class="action-bar chrome decision"><div class="container"><span class="hint">Offers do not reserve a bed or change orders.</span>
        <button class="btn btn-filled" type="button" data-action="send-marketplace" ${candidates.length ? "" : "disabled"}>Send to SNF marketplace</button></div></div>
    </section>`}
    </details>
  </section>`;
}

function planCard(plan, receivingName, actions = "") {
  const approved = plan.status === "approved";
  const careItems = plan.care_plan_items ?? [];
  const missing = plan.missing_information ?? [];
  const provenance = plan.source === "llm"
    ? pill(`SNF assistant draft · ${plan.model || "LLM"}`, "suggested", "info")
    : "";
  return `<section class="panel card"><h3>${approved ? "Approved care plan" : "Adapted care plan"} · ${esc(receivingName)}</h3>
    <div class="badges">${pill(approved ? "Approved" : "Draft pending clinician sign-off", approved ? "confirmed" : "review", approved ? "check" : "clock")}${provenance}</div>
    ${plan.summary ? `<p>${esc(plan.summary)}</p>` : ""}
    ${careItems.length ? `<div class="group">${careItems.map((item) => `<div class="evidence" data-state="suggested">
      <p><strong>${esc(words(item.area))} · ${esc(item.owner)} (${esc(item.timing)})</strong></p>
      <p>${esc(item.action)}</p>${evidence(item.evidence)}</div>`).join("")}</div>` : ""}
    ${plan.adjustments.length ? plan.adjustments.map((item) => `<div class="evidence" data-state="suggested">
      <p><strong>Capability gap:</strong> ${esc(item.gap)}</p><p>${esc(item.proposal)}</p>${evidence(item.evidence)}</div>`).join("") :
      careItems.length ? "" : "<p>No capability-based adjustment was flagged. Review the existing plan before sign-off.</p>"}
    ${missing.length ? `<div class="follow-up"><strong>Needs confirmation at handoff</strong>${list(missing)}</div>` : ""}
    ${actions}</section>`;
}

function hospitalAgent(profile) {
  const risks = visibleRisks(profile);
  if (!risks.length) return "";
  const chat = hospitalChats[profile.id] ?? {};
  const risk = risks.find((item) => item.key === chat.key) ??
    risks.find((item) => !profile.hospital_review?.[item.key]) ?? risks[0];
  const review = profile.hospital_review?.[risk.key];
  const index = risks.indexOf(risk);
  return `<section class="panel card agent" aria-labelledby="hospital-guide">
    <h3 id="hospital-guide">Placement assistant · Hospital risk review</h3>
    <p class="muted">Guided review · Risk ${index + 1} of ${risks.length} ·
      ${risks.filter((item) => profile.hospital_review?.[item.key]).length} reviewed</p>
    <p class="agent-message"><strong>Assistant:</strong> ${esc(risk.title ?? (risk.concerns.join(", ") || words(risk.type)))}.
      ${esc(risk.explanation)} Review the mitigation before recording your decision.</p>
    <a href="#risk-${esc(risk.key)}">See risk and mitigation tasks</a>
    ${chat.reply ? `<p class="agent-message" role="status"><strong>Assistant:</strong> ${esc(chat.reply)}</p>` : ""}
    ${review ? `<p class="agent-message"><strong>Your review:</strong> ${review.decision === "accept" ? "Accepted for handoff" : esc(review.note)}</p>` : ""}
    <label for="hospital-note">Proposed mitigation note</label>
    <textarea class="input" id="hospital-note" maxlength="2000" rows="2">${esc(review?.note)}</textarea>
    <div class="agent-actions">
      ${[["accept", "Accept risk review"], ["why", "Ask why"], ["adjust", "Record adjustment"]].map(([decision, label]) =>
        `<button class="btn btn-tinted" type="button" data-action="hospital-agent" data-decision="${decision}" data-key="${esc(risk.key)}">${label}</button>`).join("")}
      <button class="btn btn-tinted" type="button" data-action="next-risk" data-key="${esc(risks[(index + 1) % risks.length].key)}">Next risk</button>
    </div>
  </section>`;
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
    <p>${esc(details.description)}</p>
    ${evidence(details.evidence)}
    ${editable ? checklistItem(task.key, "Mark checked", profile, task.version) : ""}
  </article>`;
}

function reviewControls(item, profile) {
  const status = profile.reviews?.[item.key] ?? item.review_status;
  return `<div class="review">${reviewPill(status)}
    <button class="btn btn-tinted" type="button" data-review="${esc(item.key)}" data-status="${status === "approved" ? "pending" : "approved"}" aria-pressed="${status === "approved"}" aria-label="Approve ${esc(item.id)}">Approve</button>
    <button class="btn btn-tinted" type="button" data-review="${esc(item.key)}" data-status="${status === "dismissed" ? "pending" : "dismissed"}" aria-pressed="${status === "dismissed"}" aria-label="Dismiss ${esc(item.id)}">Dismiss</button>
  </div>`;
}

function riskCard(item, profile, editable) {
  const hospitalNote = role === "snf" && item.hospital_note;
  const followups = profile.assessment.followups?.[item.key] ?? [];
  const relevant = profile.assessment.findings.tasks.filter((task) => task.key === item.mitigation_task);
  const ccn = item.concerns.join(" ").match(/\bCCN (\d+)\b/)?.[1];
  const periods = profile.assessment.findings.facilities.find((f) => f.ccn === ccn)?.periods;
  const qrpPeriods = [...new Set(item.evidence.filter(({source}) => source.startsWith("CMS fykj-qjee"))
    .map(({quote}) => quote.match(/\(([^()]+)\)$/)?.[1] ?? "Not provided"))];
  return `<article class="card risk" id="risk-${esc(item.key)}">
    <div class="badges">${item.severity ? severityPill(item.severity) : pill("Handoff risk · not graded", "review", "alert")}
      ${profile.changes?.risks.includes(item.key) ? pill("New or changed", "review", "clock") : ""}<small>${esc(item.id)}</small></div>
    <h4>${esc(item.title ?? (item.type === "communication_gap" ? "Caregiver update missing" : item.concerns.join(", ") || words(item.type)))}</h4>
    <p class="citation">${item.stages.map((stage) => esc(labels[stage] ?? words(stage))).join(" · ")}</p>
    <p>${esc(item.explanation)}</p>
    ${hospitalNote ? `<p><strong>Hospital note:</strong> ${esc(hospitalNote)}</p>` : ""}
    ${item.evidence.some(({source}) => source.startsWith("CMS 4pq5-n9py")) ?
      `<p class="citation">${cms("4pq5-n9py")} · ${esc(periods?.staffing || "Release date not provided")} · Measurement dates not supplied</p>` : ""}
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

function placementTier(profile, editable = false) {
  const {assessment, stage} = profile;
  const tier = assessment.tiers[stage];
  const finding = assessment.tier_finding;
  const blockers = finding?.blocked_by ?? [];
  const followups = assessment.followups?.[finding?.key] ?? [];
  const savedReview = role === "snf" && profile.reviews?.[finding?.key];
  return tier ? `<div class="tier card"><strong>Monitoring tier ${esc(tier.tier)} · ${esc(tier.cadence)}</strong><p>Setting considered: ${esc(tier.setting)}.</p>
      ${blockers.length ? `<div class="banner critical">${icon("alert")}<p><strong>Step-down blocked:</strong> ${esc(blockers.join(", "))} must be resolved.</p></div>` : ""}
      ${tier.missing.length ? `<strong>Missing information</strong>${list(tier.missing)}` : ""}
      ${finding ? `<p>${esc(finding.explanation)}</p>${evidence(finding.evidence)}` : ""}
      ${followups.length ? `<div class="follow-up"><strong>Monitoring follow-ups</strong>
        <p class="muted">Draft follow-ups, pending clinician sign-off</p>
        ${editable ? followups.map(({key, description}) => checklistItem(key, description, profile)).join("") :
          list(followups.map(({description}) => description))}</div>` : ""}
      ${finding && editable ? reviewControls(finding, profile) :
        savedReview ? `<p>Review status: ${reviewPill(savedReview)}</p>` : ""}</div>` : "";
}

const visibleRisks = (profile) => (profile.assessment.risks ?? profile.assessment.findings.findings).filter((item) => item.type !== "tier");

function riskProfile(profile, editable) {
  const {assessment, stage, changes} = profile;
  const risks = visibleRisks(profile);
  const unattachedTasks = assessment.findings.tasks.filter((task) => !risks.some((risk) => risk.mitigation_task === task.key));
  return `${sectionToggle("risk-profile", "Risk Profile")}
    <p>Risks that need review and mitigation before or during transfer.</p>
    ${changes ? `<div class="notice card"><strong>What changed since the previous review</strong>
      <p>${changes.documents} new documents · ${changes.risks.length} new or changed risks · ${changes.tasks.length} new or updated tasks</p></div>` : ""}
    ${role === "snf" && unattachedTasks.length ? `<section class="checklist card"><h3>Other follow-ups</h3>
      ${unattachedTasks.map((item) => taskCard(item, profile, editable)).join("")}</section>` : ""}
    <div class="lanes">${lanes.map(([key, name]) => {
      const items = risks.filter((item) => item.vector === key);
      const unscored = key !== "medication" && assessment.limits.length;
      const unknownFacilities = key === "facility" ? assessment.findings.facilities.filter((item) =>
        item.stage === stage && item.context.assessment_status === "unscored") : [];
      return `<section class="lane"><h3>${name}</h3>
        ${unknownFacilities.map((item) => `<p class="notice card">CCN ${esc(item.ccn)} unscored: not in the facility dataset.</p>`).join("")}
        ${items.length ? items.map((item) => riskCard(item, profile, editable)).join("") : unknownFacilities.length ? "" :
        `<p class="empty">${unscored ? "Not assessed. Verified extraction unavailable." : "No findings reported."}</p>`}</section>`;
    }).join("")}</div>
  </details>`;
}

function snfReview(profile) {
  const {receipt, assessment} = profile;
  const expanded = snfGuides.has(receipt.offer || profile.id);
  const guidance = assessment.snf_guidance;
  return `<section class="panel card agent" aria-labelledby="snf-guide">
    <h3 id="snf-guide">Placement assistant · Receiving review</h3>
    <p class="agent-message"><strong>Assistant:</strong> Review this transfer's risks and staffing needs. You decide whether the facility can accept.</p>
    <button class="btn btn-tinted" type="button" data-action="snf-guide" data-key="${esc(receipt.offer || profile.id)}" aria-expanded="${expanded}">
      ${expanded ? "Hide review guidance" : "Help me review this transfer"}</button>
    ${expanded ? `<div class="agent-message" role="status"><strong>Assistant:</strong> ${esc(guidance.question)}
      ${guidance.risks.length ? list(guidance.risks) : "<p>No risks were flagged in the available assessment.</p>"}
      ${guidance.limits.length ? list(guidance.limits) : ""}</div>` : ""}
    <div class="agent-actions"><button class="btn btn-filled" type="button" data-action="review-transfer">Review and accept transfer</button></div>
    <label for="rejection-note">Reason for rejection (required to reject)</label>
    <textarea class="input" id="rejection-note" maxlength="2000" rows="2">${esc(draftValue(profile, "rejection-note"))}</textarea>
    <button class="btn btn-tinted" type="button" data-action="reject-transfer">Reject transfer</button>
  </section>`;
}

function snfCarePlan(profile) {
  const {receipt} = profile;
  return `<section class="panel card agent" aria-labelledby="snf-plan">
    <h3 id="snf-plan">Review and amend the care plan</h3>
    <p class="agent-message"><strong>Assistant:</strong> Write your synthesis of the risks you want to discuss with the hospital nurse. I can draft a call script from your notes.</p>
    <label for="risk-synthesis">Your synthesis of the risks</label>
    <textarea class="input" id="risk-synthesis" maxlength="2000" rows="3">${esc(draftValue(profile, "risk-synthesis", receipt.synthesis))}</textarea>
    <button class="btn ${receipt.script ? "btn-tinted" : "btn-filled"}" type="button" data-action="draft-call">Draft call script</button>
    ${receipt.script ? `<div class="agent-message"><strong>Assistant · Draft call script</strong><p>${esc(receipt.script)}</p></div>
      ${receipt.call_done ? pill("Call recorded as done", "confirmed", "check") :
        '<button class="btn btn-tinted" type="button" data-action="finish-call">Mark call done</button>'}` : ""}
    ${receipt.call_done ? `<label for="amendment-note">Agreed care-plan amendment</label>
      <textarea class="input" id="amendment-note" maxlength="2000" rows="3">${esc(draftValue(profile, "amendment-note"))}</textarea>
      <button class="btn btn-tinted" type="button" data-action="amend-plan">Record amendment</button>` : ""}
    ${receipt.amendments?.length ? `<h4>Amendments shared with the hospital</h4>${list(receipt.amendments)}` : ""}
  </section>`;
}

function snf(profile) {
  const accepted = profile?.receipt?.status === "accepted";
  const provisional = profile?.receipt?.status === "provisional";
  const closed = profile && !["pending", "provisional", "accepted"].includes(profile.receipt?.status);
  return `${heading("Receiving care team", "SNF transfer inbox", "Review incoming transfers, decide whether to accept, and coordinate the care plan.")}
    <section class="panel card">
      <div class="inbox-toolbar"><label for="facility">Receiving facility</label><select class="input" id="facility">
        <option value="">Choose facility</option>${facilities.map((item) => `<option value="${esc(item.ccn)}" ${facility === item.ccn ? "selected" : ""}>${esc(item.name)}</option>`).join("")}
        </select><button class="btn btn-tinted" type="button" data-action="refresh">Refresh inbox</button></div>
      ${facility ? roster(profiles, true) : '<p class="empty">Choose a facility to see its assigned transfers.</p>'}
    </section>
    ${closed ? `<section id="profile" class="panel card" tabindex="-1"><h2>${esc(patientName(profile))}</h2>
      <p>${esc(offerLabels[profile.receipt.status])}</p>${profile.receipt.reason ? `<p>${esc(profile.receipt.reason)}</p>` : ""}</section>` : profile ? `<section id="profile" tabindex="-1">
      <header class="section-title"><div><p class="eyebrow">${accepted ? "Approved transfer" : provisional ? "Hospital decision pending" : "Incoming transfer"}</p><h2>${esc(patientName(profile))}</h2><p>${esc(facilityName(facility))}</p></div></header>
      ${assessmentNotice(profile)}
      ${sectionToggle("placement", "SNF Placement")}${placementTier(profile, accepted)}</details>
      ${profile.receipt?.status === "pending" ? snfReview(profile) : ""}
      ${profile.receipt?.plan ? planCard(profile.receipt.plan, facilityName(facility)) : ""}
      ${placementLog(profile)}
      ${riskProfile(profile, accepted)}
      ${accepted ? snfCarePlan(profile) : ""}
    </section>` : ""}`;
}

function render() {
  const sidebarPatient = $("profile")?.dataset.patient;
  const sidebarScroll = $("patient-sidebar")?.scrollTop;
  for (const section of $("workspace").querySelectorAll("[data-section-toggle]")) {
    sectionStates.set(section.dataset.sectionToggle, section.open);
  }
  const profile = profiles.find((item) => item.id === active);
  for (const button of document.querySelectorAll("[data-role]")) {
    button.setAttribute("aria-pressed", String(button.dataset.role === role));
  }
  $("workspace").innerHTML = role === "hospital" ? hospital(profile) : snf(profile);
  if (role === "hospital" && profile?.id === sidebarPatient && sidebarScroll) {
    $("patient-sidebar").scrollTop = sidebarScroll;
  }
  const pending = role === "snf" && facility ? profiles.filter((item) => item.receipt?.status === "pending").length : 0;
  const glance = role === "snf" && facility ? `${profiles.length} transfers · ${pending} need review` : "Role preview. No live login.";
  if ($("glance-status").textContent !== glance) $("glance-status").textContent = glance;
  renderChecks();
}

async function switchTo(nextRole, nextFacility = facility) {
  const previous = {role, facility, active};
  role = nextRole;
  facility = nextFacility;
  active = null;
  try {
    await refresh();
  } catch (error) {
    ({role, facility, active} = previous);
    throw error;
  }
}

function openProfile(id) {
  if (busy) return;
  if (role === "hospital") {
    active = id;
    render();
    $("profile")?.focus({preventScroll: true});
    return;
  }
  perform(async () => {
    const receipt = profiles.find((item) => item.id === id)?.receipt;
    if (role === "snf" && ["pending", "accepted"].includes(receipt?.status)) {
      await mutate("open", {id, offer: receipt.offer});
    }
    active = id;
    await refresh();
  }).then(() => $("profile")?.focus());
}

const completedChecks = () => Object.values(refreshChecks).filter((step) => step !== "running").length;

function renderChecks() {
  $("refresh-checks").hidden = !refreshChecks || role !== "hospital";
  if (!refreshChecks) return;
  $("refresh-checks").innerHTML = `<h2>Assessment checks</h2>
    <progress aria-label="Assessment checks" value="${completedChecks()}" max="${reviewStepCount}"></progress>
    <ol>${Object.entries(reviewSteps).map(([key, label]) =>
      `<li class="${refreshChecks[key] === "running" ? "running" : ""}">${label}: ${esc(refreshChecks[key] ?? "waiting")}</li>`).join("")}</ol>`;
}

async function refreshEpic() {
  const start = performance.now();
  async function waitForProgress(fraction) {
    const remaining = start + refreshDuration * fraction - performance.now();
    if (remaining > 0) await new Promise((resolve) => setTimeout(resolve, Math.ceil(remaining)));
  }
  refreshChecks = {};
  renderChecks();
  const response = await fetch("/api/portal/epic-refresh", {
    method: "POST", headers: {"Content-Type": "application/json"}, body: "{}",
  });
  if (!response.ok || !response.body) throw Error("Could not refresh the profile. Try again.");
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "", id;
  try {
    while (true) {
      const {done, value} = await reader.read();
      if (done) break;
      buffer += value;
      let end;
      while ((end = buffer.indexOf("\n")) !== -1) {
        const event = JSON.parse(buffer.slice(0, end));
        buffer = buffer.slice(end + 1);
        if (event.error) throw Error(event.error);
        if (event.step) {
          if (event.status !== "running") await waitForProgress((completedChecks() + 1) / reviewStepCount);
          refreshChecks[event.step] = event.status;
          renderChecks();
        }
        if (event.id) id = event.id;
      }
    }
  } finally {
    await reader.cancel();
  }
  if (!id) throw Error("Could not refresh the profile. Try again.");
  await waitForProgress(1);
  active = id;
  await refresh();
  return "Epic profile synced. Review risks before sending the marketplace offer.";
}

$("roles").onclick = ({target}) => {
  const next = target.closest("[data-role]")?.dataset.role;
  if (next && next !== role) perform(() => switchTo(next));
};
const transferSheet = $("transfer-sheet");
transferSheet.addEventListener("cancel", (event) => {
  if ($("confirm-transfer").disabled) event.preventDefault();
});
$("confirm-transfer").onclick = async () => {
  const button = $("confirm-transfer");
  const cancel = transferSheet.querySelector("button[type=submit]");
  const receipt = activeProfile()?.receipt;
  if (!receipt || button.disabled) return;
  button.disabled = true;
  cancel.disabled = true;
  $("transfer-sheet-message").textContent = "Preparing the draft plan.";
  try {
    await mutate("accept-transfer", {offer: receipt.offer, reason: $("acceptance-reason").value});
    transferSheet.close();
    await perform(async () => {
      await refresh();
      return activeProfile()?.receipt?.status === "provisional"
        ? "Draft sent for hospital review. Placement is not yet approved." : "Transfer accepted.";
    });
    $("profile")?.focus();
  } catch (error) {
    $("transfer-sheet-message").textContent = error.message;
    if (error.status === 409) {
      transferSheet.close();
      await perform(async () => {
        await refresh();
        return error.message;
      });
    }
  } finally {
    button.disabled = false;
    cancel.disabled = false;
  }
};
$("workspace").onclick = ({target}) => {
  const button = target.closest("button");
  if (!button || busy) return;
  const {action, open, review, status} = button.dataset;
  if (open) {
    openProfile(open);
  } else if (review) {
    perform(async () => {
      await mutate("review", {key: review, status});
      await refresh();
      return "Review recorded.";
    });
  } else if (action) {
    if (action === "close-sidebar") {
      const previous = active;
      active = null;
      render();
      const row = $("workspace").querySelector(`[data-open="${CSS.escape(previous)}"]`);
      (row?.closest("details")?.open ? row : row?.closest("details")?.querySelector("summary"))?.focus();
      return;
    }
    if (action === "review-transfer") {
      const profile = activeProfile();
      const risks = visibleRisks(profile).filter((risk) => risk.vector !== "facility");
      const match = profile.assessment.recommendations.find((item) => item.ccn === facility);
      const facilityFlags = match ? [...match.hard, ...match.fit, ...match.other] : [];
      const tier = profile.assessment.tiers[profile.stage];
      const provisional = profile.marketplace_receipt;
      $("transfer-sheet-body").innerHTML = `<div class="card stack"><h3>${esc(patientName(profile))}</h3>
        <p>${esc(facilityName(facility))} · ${esc(labels[profile.stage])}</p>
        <p>${tier ? `Monitoring tier ${esc(tier.tier)} · ${esc(tier.cadence)}` : "Monitoring tier not assessed."}</p>
        <p>Confirm that your team can carry out the monitoring and mitigation plan. ${provisional ? "Provisional acceptance sends a draft for hospital review." : "Acceptance records your decision here."} It does not book a bed or change orders.</p></div>
        ${profile.assessment.limits.length ? assessmentNotice(profile) : ""}
        ${risks.length ? `<div class="group">${risks.map((risk) => `<div class="evidence" data-state="suggested">
          <strong>${esc(risk.title ?? (risk.concerns.join(", ") || words(risk.type)))}</strong><p>${esc(risk.explanation)}</p>
          ${evidence(risk.evidence)}</div>`).join("")}</div>` : '<p class="muted">No medication or monitoring risks flagged in the available assessment.</p>'}
        <div class="card stack"><h3>Receiving facility fit</h3>
          ${match ? (facilityFlags.length ? list(facilityFlags) : "<p>No flags in the available facility checks.</p>") +
            evidence(match.evidence, match.periods) : '<p class="muted">Facility fit not assessed for this offer.</p>'}</div>
        <label class="field">Acceptance rationale (optional)
          <textarea id="acceptance-reason" class="input" maxlength="2000" rows="2"></textarea></label>`;
      $("confirm-transfer").textContent = provisional ? "Accept provisionally" : "Accept transfer";
      $("transfer-sheet-message").textContent = "";
      transferSheet.showModal();
      return;
    }
    if (action === "reset-demo" && !window.confirm("Restore the sample referrals and discard changes made during this demo?")) return;
    perform(async () => {
      if (action === "reset-demo") {
        await mutate(action);
        active = null;
        refreshChecks = null;
        hospitalChats = {};
        snfGuides.clear();
        snfDrafts.clear();
        await refresh();
        return "Demo reset. Sample referrals restored.";
      }
      if (action === "approve-plan" || action === "deny-plan") {
        const {ccn, offer} = button.dataset;
        await mutate(action, {ccn, offer, note: action === "deny-plan" ? $(`denial-${ccn}`).value : undefined});
        await refresh();
        return action === "approve-plan" ? "Plan approved. Placement recorded." : "Plan denied. Other offers remain open.";
      }
      if (action === "receiving-inbox") return switchTo("snf", profiles.find((item) => item.id === active)?.assigned);
      if (action === "refresh") return refresh();
      if (action === "epic") {
        button.disabled = true;
        try {
          return await refreshEpic();
        } catch (error) {
          refreshChecks = null;
          renderChecks();
          throw error;
        } finally {
          button.disabled = false;
        }
      }
      if (action === "next-risk") {
        hospitalChats[active] = {key: button.dataset.key};
        return;
      }
      if (action === "hospital-agent") {
        const {key, decision} = button.dataset;
        const result = await mutate(action, {key, decision, note: $("hospital-note").value});
        hospitalChats[active] = {key, reply: result.hospital_reply};
        await refresh();
        return;
      }
      if (action === "snf-guide") {
        const key = button.dataset.key;
        if (snfGuides.has(key)) snfGuides.delete(key);
        else snfGuides.add(key);
        return;
      }
      const receiptActions = ["reject-transfer", "draft-call", "finish-call", "amend-plan"];
      if (receiptActions.includes(action)) {
        const profile = activeProfile();
        const receipt = profile?.receipt;
        if (!receipt) throw Error("Reopen the current transfer.");
        const input = draftFields[action];
        const result = await mutate(action, {offer: receipt.offer, note: input ? $(input).value : undefined,
          script: action === "finish-call" ? receipt.script : undefined});
        const drafts = snfDrafts.get(draftKey(profile));
        if (input && drafts) delete drafts[input];
        await refresh();
        return {"reject-transfer": result.receipt?.status === "rejected" ? "This facility's offer was declined." : "Transfer returned to the hospital queue.",
          "draft-call": "Draft call script ready for review.", "finish-call": "Call recorded as done.",
          "amend-plan": "Amendment shared with the hospital."}[action];
      }
      const args = ["send-marketplace", "withdraw-marketplace"].includes(action) ? {offer: activeProfile().marketplace?.offer ?? null} :
        action === "undo-assignment" ? {ccn: button.dataset.ccn, offer: button.dataset.offer} : {stage: button.dataset.stage};
      await mutate(action, args);
      await refresh();
      if (action === "send-marketplace") return "Offer sent to all eligible SNFs.";
      if (action === "withdraw-marketplace") return "Open marketplace offers withdrawn.";
      if (action === "undo-assignment") return "SNF selection cleared.";
      return "New documents assessed.";
    }, action === "epic" ? "Assessing documents." : "").then(() => {
      if (["hospital-agent", "next-risk"].includes(action)) document.querySelector("[data-action=next-risk]")?.focus();
      if (action === "snf-guide") document.querySelector("[data-action=snf-guide]")?.focus();
      if (action === "reset-demo") document.querySelector(".page-title h1")?.focus();
      if (["epic", "send-marketplace", "withdraw-marketplace", "approve-plan", "deny-plan"].includes(action)) {
        $("profile")?.focus({preventScroll: true});
      }
    });
  }
};
$("workspace").oninput = ({target}) => {
  const profile = role === "snf" && activeProfile();
  if (!profile?.receipt || !Object.values(draftFields).includes(target.id)) return;
  const key = draftKey(profile);
  const drafts = snfDrafts.get(key) ?? {};
  drafts[target.id] = target.value;
  snfDrafts.set(key, drafts);
};
$("workspace").onchange = ({target}) => {
  if (target.id === "facility") {
    const value = target.value;
    perform(() => switchTo("snf", value));
  } else if (target.dataset.complete) {
    const done = target.checked;
    const {complete: key, stage, version} = target.dataset;
    perform(async () => {
      await mutate("complete", {key, done, stage, version});
      await refresh();
      return "Checklist updated.";
    });
  }
};
perform(refresh);
