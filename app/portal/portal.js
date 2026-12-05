import {icon} from "/design/icons.js";
import {reviewPill, severityPill} from "/design/finding-pills.js";

const labels = {hospital_discharge: "Hospital discharge", snf_admission: "SNF admission", snf_day4: "SNF day 4"};
const lanes = [["medication", "Medication"], ["monitoring", "Monitoring and communication"], ["facility", "Facility"]];
const $ = (id) => document.getElementById(id);
const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (c) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[c]));
const words = (value) => String(value ?? "").replaceAll("_", " ");
const list = (items) => `<ul>${items.map((item) => `<li>${esc(item)}</li>`).join("")}</ul>`;
const cms = (id) => `<a href="https://data.cms.gov/provider-data/dataset/${id}">CMS ${id}</a>`;
let role = "hospital", facility = "", active = null, selected = null;
let profiles = [], facilities = [], busy = false;
const patientName = (profile) => profile.name.replace(/ \(synthetic\)$/i, "");
const reviewSteps = {extraction: "Extraction and quote verification", medication: "Medication reconciliation",
  interactions: "Interaction rules", monitoring: "Monitoring tier", facility: "Facility fit", ranking: "SNF ranking"};
let refreshChecks = null;
let hospitalChats = {};
const sectionStates = new Map();
const sectionToggle = (section, title) => {
  const key = `${role}:${section}`;
  return `<details class="${section}" data-section-toggle="${key}" ${sectionStates.get(key) !== false ? "open" : ""}>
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

const mutate = (action, args = {}) => request("/api/portal", {action, role, facility, id: active, ...args});
const facilityName = (ccn) => facilities.find((item) => item.ccn === ccn)?.name ?? ccn;

function evidence(items, periods = {}) {
  if (!items.length) return "";
  return `<details><summary>Source quotes (${items.length})</summary>${items.map(({source, quote}) => `<figure>
    <blockquote>${esc(quote)}</blockquote><figcaption>${esc(source)}
    ${source.startsWith("CMS 4pq5-n9py") ? `<br>${esc(periods.staffing || "Release date not provided")}. Measurement dates not supplied.` : ""}
    ${source.startsWith("SYNTHETIC ") ? "<br>Synthetic, for demonstration" : ""}</figcaption>
  </figure>`).join("")}</details>`;
}

function heading(kicker, title, text) {
  return `<header class="page-title"><p class="eyebrow">${kicker}</p><h1>${esc(title)}</h1><p>${text}</p></header>`;
}

function roster(items, isSnf) {
  if (!items.length) return `<p class="empty">${isSnf ? "No transfers assigned to this facility." : "No transfer profiles yet."}</p>`;
  return `<div class="roster">${items.map((item) => `<button type="button" class="profile-link" data-open="${esc(item.id)}"${active === item.id ? ' aria-current="true"' : ""}>
    <span><strong>${esc(patientName(item))}</strong><small>${esc(item.patient_id)} · ${esc(labels[item.stage])}</small></span>
    <span class="badge ${isSnf && !item.seen ? "new" : ""}">${isSnf ? (item.seen ? "Opened" : "New") : (item.assigned ? "SNF selected" : "Needs SNF choice")}</span>
  </button>`).join("")}</div>`;
}

function assessmentNotice(profile) {
  if (profile.assessment.limits.length) return `<div class="notice"><strong>Partial assessment</strong>${list(profile.assessment.limits)}</div>`;
  return `<p class="muted">Findings use verified source quotes. Rules determine flags and monitoring tiers.</p>`;
}

function matchCard(item, enabled) {
  const {context, periods} = item;
  const flags = [...item.hard, ...item.fit, ...item.other];
  return `<article class="card match-card${item.top ? " top-pick" : ""}">
    <div class="badges">
      ${item.top ? '<span class="badge new">Top pick</span>' : ""}
      <span class="badge ${item.available ? "good" : "high"}">${item.available ? "Open beds reported" : "No open bed reported"}</span>
    </div>
    <h3>${esc(item.name)}</h3>
    <p class="muted">${esc(item.city)} · CCN ${esc(item.ccn)}</p>
    <dl class="metrics"><div><dt>Adjusted RN hours per resident day</dt><dd>${context.adjusted_rn_hours == null ? "Not reported" : esc(context.adjusted_rn_hours.toFixed(2))}</dd></div>
      <div><dt>Overall rating</dt><dd>${esc(context.overall_rating || "Not reported")}${context.overall_rating ? " / 5" : ""}</dd></div></dl>
    <p class="citation">${cms("4pq5-n9py")} · ${esc(periods.staffing)} · Measurement dates not supplied</p>
    <dl class="metrics"><div><dt>Discharged to community</dt><dd>${context.discharge_to_community_pct ? esc(context.discharge_to_community_pct) + "%" : "Not reported"}</dd></div></dl>
    <p class="citation">${cms("fykj-qjee")} · Measurement period: ${esc(periods.qrp_dtc || "Not provided")}</p>
    <dl class="metrics"><div><dt>Infections requiring hospitalization (info only)</dt><dd>${context.hai_pct ? esc(context.hai_pct) + "%" : "Not reported"}</dd></div></dl>
    <p>${esc(context.hai_vs_national)}</p>
    <p class="citation">${cms("fykj-qjee")} · Measurement period: ${esc(periods.qrp_hai || "Not provided")}</p>
    <div class="capabilities"><strong>Synthetic, for demonstration</strong><p>${esc(context.beds_open_today_synthetic ?? "Not reported")} open beds · Languages: ${esc(context.staff_languages_synthetic?.join(", ") || "Not reported")}</p>
      <p>Distance: ${item.distance ? esc(item.distance) : "Not reported"}</p></div>
    <div class="reasons"><strong>Match review</strong>
      <p>${item.tier ? `Evaluated for Tier ${esc(item.tier)}.` : "Monitoring tier not assessed. This match is provisional."}</p>
      ${flags.length ? list(flags) : "<p>No flags in the available facility checks.</p>"}
      ${item.top ? "<p>Highest-ranked available option.</p>" : ""}
      ${item.evidence.some(({source}) => source.startsWith("CMS fykj-qjee")) ?
        '<p class="citation">Outcome measurement periods are included with each source quote below.</p>' : ""}
      ${evidence(item.evidence, periods)}
    </div>
    ${enabled ? `<button type="button" data-choose="${esc(item.ccn)}" aria-pressed="${selected === item.ccn}" ${item.available ? "" : "disabled"}>${selected === item.ccn ? "Selected for review" : "Select SNF"}</button>` : ""}
  </article>`;
}

function hospital(profile) {
  const lastSynced = profiles.find((item) => item.patient_id === "SYN-001")?.epic_synced_at;
  return `${heading("Hospital to skilled nursing", "Discharge workspace", "Refresh the patient record, review risks and mitigations, then choose the receiving facility.")}
    <section class="panel"><h2>Epic live feed · FHIR</h2>
      <p>Last synced: ${lastSynced ? `<time datetime="${esc(lastSynced)}">${esc(new Date(lastSynced).toLocaleString())}</time>` : "Not yet synced"}</p>
      <button class="btn ${profile && !profile.assigned ? "btn-tinted" : "btn-filled"}" type="button" data-action="epic">${icon("reset")}Refresh</button>
    </section>
    <section class="panel">
      <h2><button type="button" data-action="transfer-profiles">Transfer profiles</button></h2>
      ${roster(profiles, false)}
    </section>
    ${profile ? hospitalProfile(profile) : ""}`;
}

function hospitalProfile(profile) {
  const {assessment} = profile;
  return `<section id="profile" tabindex="-1">
    <header class="section-title"><div><p class="eyebrow">Discharge assessment</p><h2>${esc(patientName(profile))}</h2></div>
      <span class="badge">${esc(labels[profile.stage])}</span></header>
    ${assessment.limits.length ? assessmentNotice(profile) : ""}
    ${hospitalAgent(profile)}
    ${riskProfile(profile, false)}
    ${sectionToggle("placement", "SNF Placement")}
    ${placementTier(profile)}
    ${profile.assigned ? `<div class="notice"><strong>Nurse's decision: ${esc(facilityName(profile.assigned))}</strong><p>This profile is in the receiving SNF inbox. No real placement was changed.</p>
      ${profile.stage === "hospital_discharge" ? `<button type="button" data-action="undo-assignment" data-ccn="${esc(profile.assigned)}">Undo SNF selection</button>` : ""}
      <button type="button" data-action="receiving-inbox">Open receiving SNF inbox</button></div>` : `<section class="match">
      <h3>Match to an SNF</h3>
      <p>Ranked by safety flags, reported availability, fit for the monitoring tier, and distance when known.</p>
      <div class="match-grid">${assessment.recommendations.map((item) => matchCard(item, true)).join("")}</div>
      <div class="decision"><span>${selected ? `Nurse's choice: <strong>${esc(facilityName(selected))}</strong>` : "Select a facility to record the nurse's choice."}</span>
        <button class="btn btn-filled" type="button" data-action="assign" ${selected ? "" : "disabled"}>Record choice and send to SNF</button></div>
    </section>`}
    </details>
  </section>`;
}

function hospitalAgent(profile) {
  const risks = visibleRisks(profile);
  if (!risks.length) return "";
  const chat = hospitalChats[profile.id] ?? {};
  const risk = risks.find((item) => item.key === chat.key) ??
    risks.find((item) => !profile.hospital_review?.[item.key]) ?? risks[0];
  const review = profile.hospital_review?.[risk.key];
  const index = risks.indexOf(risk);
  return `<section class="panel agent" aria-labelledby="hospital-guide">
    <h3 id="hospital-guide">Risk review assistant</h3>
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
        `<button type="button" data-action="hospital-agent" data-decision="${decision}" data-key="${esc(risk.key)}">${label}</button>`).join("")}
      <button type="button" data-action="next-risk" data-key="${esc(risks[(index + 1) % risks.length].key)}">Next risk</button>
    </div>
  </section>`;
}

function checklistItem(key, description, profile, version = key) {
  return `<label class="check"><input type="checkbox" data-complete="${esc(key)}" data-stage="${esc(profile.stage)}" data-version="${esc(version)}" ${profile.completed?.[key] ? "checked" : ""}> ${esc(description)}</label>`;
}

function taskCard(task, profile, editable) {
  const details = task.stage_details?.[profile.stage] ?? task;
  const status = task.stage_statuses?.[profile.stage] ?? task.status;
  return `<article class="task-card">
    <div class="badges"><strong>${esc(task.concerns.join(", "))} · ${esc(words(task.type))}</strong>
      <span class="badge ${status === "overdue" ? "high" : ""}">${esc(status)}</span>
      ${profile.changes?.tasks.includes(task.key) ? '<span class="badge new">Updated</span>' : ""}</div>
    <p>${esc(details.description)}</p>
    ${evidence(details.evidence)}
    ${editable ? checklistItem(task.key, "Mark checked", profile, task.version) : ""}
  </article>`;
}

function reviewControls(item, profile) {
  const status = profile.reviews?.[item.key] ?? item.review_status;
  return `<div class="review">${reviewPill(status)}
    <button type="button" data-review="${esc(item.key)}" data-status="${status === "approved" ? "pending" : "approved"}" aria-pressed="${status === "approved"}" aria-label="Approve ${esc(item.id)}">Approve</button>
    <button type="button" data-review="${esc(item.key)}" data-status="${status === "dismissed" ? "pending" : "dismissed"}" aria-pressed="${status === "dismissed"}" aria-label="Dismiss ${esc(item.id)}">Dismiss</button>
  </div>`;
}

function riskCard(item, profile, editable) {
  const hospitalNote = role === "snf" && profile.hospital_review?.[item.key]?.note;
  const followups = profile.assessment.followups?.[item.key] ?? [];
  const relevant = profile.assessment.findings.tasks.filter((task) =>
    item.mitigation_task ? task.key === item.mitigation_task :
      editable && task.concerns.some((concern) => item.concerns.includes(concern)));
  const ccn = item.concerns.join(" ").match(/\bCCN (\d+)\b/)?.[1];
  const periods = profile.assessment.findings.facilities.find((f) => f.ccn === ccn)?.periods;
  const qrpPeriods = [...new Set(item.evidence.filter(({source}) => source.startsWith("CMS fykj-qjee"))
    .map(({quote}) => quote.match(/\(([^()]+)\)$/)?.[1] ?? "Not provided"))];
  return `<article class="card risk" id="risk-${esc(item.key)}">
    <div class="badges">${item.severity ? severityPill(item.severity) : `<span class="pill review">${icon("alert")}Handoff risk · not graded</span>`}
      ${profile.changes?.risks.includes(item.key) ? '<span class="badge new">New or changed</span>' : ""}<small>${esc(item.id)}</small></div>
    <h4>${esc(item.title ?? (item.type === "communication_gap" ? "Caregiver update missing" : item.concerns.join(", ") || words(item.type)))}</h4>
    <p class="citation">${item.stages.map((stage) => esc(labels[stage] ?? words(stage))).join(" · ")}</p>
    <p>${esc(item.explanation)}</p>
    ${hospitalNote ? `<p><strong>Hospital note:</strong> ${esc(hospitalNote)}</p>` : ""}
    ${item.evidence.some(({source}) => source.startsWith("CMS 4pq5-n9py")) ?
      `<p class="citation">${cms("4pq5-n9py")} · ${esc(periods?.staffing || "Release date not provided")} · Measurement dates not supplied</p>` : ""}
    ${qrpPeriods.length ? `<p class="citation">${cms("fykj-qjee")} · Measurement period: ${esc(qrpPeriods.join("; "))}</p>` : ""}
    ${item.evidence.some(({source}) => source.startsWith("SYNTHETIC ")) ? '<p class="citation">Facility capabilities: Synthetic, for demonstration</p>' : ""}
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
  return tier ? `<div class="tier"><strong>Monitoring tier ${esc(tier.tier)} · ${esc(tier.cadence)}</strong><p>Setting considered: ${esc(tier.setting)}.</p>
      ${blockers.length ? `<div class="banner critical">${icon("alert")}<p><strong>Step-down blocked:</strong> ${esc(blockers.join(", "))} must be resolved.</p></div>` : ""}
      ${tier.missing.length ? `<strong>Missing information</strong>${list(tier.missing)}` : ""}
      ${finding ? `<p>${esc(finding.explanation)}</p>${evidence(finding.evidence)}` : ""}
      ${followups.length ? `<div class="follow-up"><strong>Monitoring follow-ups</strong>
        <p class="muted">Draft follow-ups, pending clinician sign-off</p>
        ${editable ? followups.map(({key, description}) => checklistItem(key, description, profile)).join("") :
          list(followups.map(({description}) => description))}</div>` : ""}
      ${finding && editable ? reviewControls(finding, profile) :
        savedReview ? `<p>Review status: ${esc(savedReview)}</p>` : ""}</div>` : "";
}

const visibleRisks = (profile) => (profile.assessment.risks ?? profile.assessment.findings.findings).filter((item) => item.type !== "tier");

function riskProfile(profile, editable) {
  const {assessment, stage, changes} = profile;
  const risks = visibleRisks(profile);
  return `${sectionToggle("risk-profile", "Risk Profile")}
    <p>Risks that need review and mitigation before or during transfer.</p>
    ${changes ? `<div class="notice"><strong>What changed since the previous review</strong>
      <p>${changes.documents} new documents · ${changes.risks.length} new or changed risks · ${changes.tasks.length} new or updated tasks</p></div>` : ""}
    ${editable && assessment.findings.tasks.length ? `<section class="checklist"><h3>Tasks and follow-ups</h3>
      ${assessment.findings.tasks.map((item) => taskCard(item, profile, editable)).join("")}</section>` : ""}
    <div class="lanes">${lanes.map(([key, name]) => {
      const items = risks.filter((item) => item.vector === key);
      const unscored = key !== "medication" && assessment.limits.length;
      const unknownFacilities = key === "facility" ? assessment.findings.facilities.filter((item) =>
        item.stage === stage && item.context.assessment_status === "unscored") : [];
      return `<section class="lane"><h3>${name}</h3>
        ${unknownFacilities.map((item) => `<p class="notice">CCN ${esc(item.ccn)} unscored: not in the facility dataset.</p>`).join("")}
        ${items.length ? items.map((item) => riskCard(item, profile, editable)).join("") : unknownFacilities.length ? "" :
        `<p class="empty">${unscored ? "Not assessed. Verified extraction unavailable." : "No findings reported."}</p>`}</section>`;
    }).join("")}</div>
  </details>`;
}

function snf(profile) {
  return `${heading("Receiving care team", "SNF transfer inbox", "Open an assigned profile and verify its risks and follow-ups.")}
    <section class="panel">
      <div class="inbox-toolbar"><label for="facility">Demo facility</label><select id="facility">
        <option value="">Choose facility</option>${facilities.map((item) => `<option value="${esc(item.ccn)}" ${facility === item.ccn ? "selected" : ""}>${esc(item.name)}</option>`).join("")}
        </select><button type="button" data-action="refresh">Refresh inbox</button></div>
      ${facility ? roster(profiles, true) : '<p class="empty">Choose a facility to see its assigned transfers.</p>'}
    </section>
    ${profile ? `<section id="profile" tabindex="-1">
      <header class="section-title"><div><p class="eyebrow">Assigned transfer</p><h2>${esc(profile.name)}</h2><p>${esc(facilityName(profile.assigned))}</p></div></header>
      ${assessmentNotice(profile)}
      ${sectionToggle("placement", "SNF Placement")}${placementTier(profile, true)}</details>
      <div class="notice"><strong>Daily documents</strong>
      ${stageNext(profile.stage) ? `<p>Load the bundled synthetic documents for ${esc(stageNext(profile.stage))} and reassess.</p>
        <button class="btn btn-filled" type="button" data-action="advance" data-stage="${esc(profile.stage)}">Load ${esc(stageNext(profile.stage))} documents</button>` :
        "<p>No later documents are bundled for this demo profile.</p>"}</div>
      ${riskProfile(profile, true)}
    </section>` : ""}`;
}

function stageNext(stage) {
  return stage === "hospital_discharge" ? "SNF admission" : stage === "snf_admission" ? "SNF day 4" : "";
}

function render() {
  for (const section of $("workspace").querySelectorAll("[data-section-toggle]")) {
    sectionStates.set(section.dataset.sectionToggle, section.open);
  }
  const profile = profiles.find((item) => item.id === active);
  for (const button of document.querySelectorAll("[data-role]")) {
    button.setAttribute("aria-pressed", String(button.dataset.role === role));
  }
  $("workspace").innerHTML = role === "hospital" ? hospital(profile) : snf(profile);
  renderChecks();
}

async function switchTo(nextRole, nextFacility = facility) {
  const previous = {role, facility, active, selected};
  role = nextRole;
  facility = nextFacility;
  active = selected = null;
  try {
    await refresh();
  } catch (error) {
    ({role, facility, active, selected} = previous);
    throw error;
  }
}

function openProfile(id) {
  if (busy) return;
  perform(async () => {
    if (role === "snf") await mutate("open", {id});
    active = id;
    selected = null;
    await refresh();
  }).then(() => $("profile")?.focus());
}

function renderChecks() {
  $("refresh-checks").hidden = !refreshChecks || role !== "hospital";
  if (!refreshChecks) return;
  const completed = Object.values(refreshChecks).filter((step) => step !== "running").length;
  $("refresh-checks").innerHTML = `<h2>Assessment checks</h2>
    <progress aria-label="Assessment checks" value="${completed}" max="${Object.keys(reviewSteps).length}"></progress>
    <ol>${Object.entries(reviewSteps).map(([key, label]) =>
      `<li class="${refreshChecks[key] === "running" ? "running" : ""}">${label}: ${esc(refreshChecks[key] ?? "waiting")}</li>`).join("")}</ol>`;
}

async function refreshEpic() {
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
        if (event.step) refreshChecks[event.step] = event.status;
        if (event.id) id = event.id;
        renderChecks();
      }
    }
  } finally {
    await reader.cancel();
  }
  if (!id) throw Error("Could not refresh the profile. Try again.");
  active = id;
  selected = null;
  await refresh();
  return "Epic profile synced. Review risks before recording a placement choice.";
}

$("roles").onclick = ({target}) => {
  const next = target.closest("[data-role]")?.dataset.role;
  if (next && next !== role) perform(() => switchTo(next));
};
$("workspace").onclick = ({target}) => {
  const button = target.closest("button");
  if (!button || busy) return;
  const {action, open, choose, review, status} = button.dataset;
  if (choose) {
    selected = selected === choose ? null : choose;
    render();
    document.querySelector(`[data-choose="${choose}"]`)?.focus();
    return;
  }
  if (open) {
    openProfile(open);
  } else if (review) {
    perform(async () => {
      await mutate("review", {key: review, status});
      await refresh();
      return "Review recorded.";
    });
  } else if (action) {
    const resetFocus = ["epic", "advance"].includes(action);
    perform(async () => {
      if (action === "receiving-inbox") return switchTo("snf", profiles.find((item) => item.id === active)?.assigned);
      if (action === "transfer-profiles") return switchTo("snf", facility || profiles.find((item) => item.assigned)?.assigned || "");
      if (action === "refresh") return refresh();
      if (action === "epic") return refreshEpic();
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
      const args = action === "assign" ? {ccn: selected} :
        action === "undo-assignment" ? {ccn: button.dataset.ccn} : {stage: button.dataset.stage};
      const result = await mutate(action, args);
      if (action === "assign") facility = result.assigned;
      if (action === "undo-assignment") selected = null;
      await refresh();
      if (action === "assign") return "Nurse's choice recorded. The profile is visible in the receiving SNF inbox.";
      if (action === "undo-assignment") return "SNF selection cleared.";
      return "New documents assessed.";
    }, resetFocus ? "Assessing documents." : "").then((message) => {
      if (action === "advance" && message) $("profile")?.focus();
      if (["hospital-agent", "next-risk"].includes(action)) document.querySelector("[data-action=next-risk]")?.focus();
    });
  }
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
