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
    <span><strong>${esc(item.name)}</strong><small>${esc(item.patient_id)} · ${esc(labels[item.stage])}</small></span>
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
      <p>Distance: ${item.distance ? esc(item.distance) + " (synthetic demo profile)" : "Not reported"}</p></div>
    <div class="reasons"><strong>Match review</strong>
      <p>${item.tier ? `Evaluated for Tier ${esc(item.tier)}.` : "Monitoring tier not assessed. This match is provisional."}</p>
      ${flags.length ? list(flags) : "<p>No flags in the available facility checks.</p>"}
      ${item.top ? "<p>Highest-ranked available option among the three demo facilities.</p>" : ""}
      ${item.evidence.some(({source}) => source.startsWith("CMS fykj-qjee")) ?
        '<p class="citation">Outcome measurement periods are included with each source quote below.</p>' : ""}
      ${evidence(item.evidence, periods)}
    </div>
    ${enabled ? `<button type="button" data-choose="${esc(item.ccn)}" aria-pressed="${selected === item.ccn}" ${item.available ? "" : "disabled"}>${selected === item.ccn ? "Selected for review" : "Select SNF"}</button>` : ""}
  </article>`;
}

function hospital(profile) {
  return `${heading("Hospital to skilled nursing", "Discharge workspace", "Create a synthetic transfer profile, review risks, and choose its receiving facility.")}
    <div class="setup">
      <section class="panel"><h2>New discharge</h2>
        <form id="upload"><label for="record">Synthetic discharge packet</label>
          <input id="record" type="file" accept=".json,application/json" required>
          <p class="muted">Download a synthetic packet and upload it unchanged.</p>
          <div class="cluster">
            <a class="btn btn-plain" href="/samples/SYN-001-discharge-packet.json" download>Download SYN-001</a>
            <a class="btn btn-plain" href="/samples/SYN-002-discharge-packet.json" download>Download SYN-002</a>
          </div>
          <button class="btn btn-tinted" type="submit">Upload and assess</button>
        </form>
      </section>
      <section class="panel"><h2>Import from Epic</h2><p>Simulated Epic import, no live connection.</p>
        <p class="muted">Loads the bundled SYN-001 discharge packet and runs the same assessment as an upload.</p>
        <button class="btn ${profile && !profile.assigned ? "btn-tinted" : "btn-filled"}" type="button" data-action="epic">Import from Epic</button>
      </section>
    </div>
    <section class="panel"><h2>Transfer profiles</h2>${roster(profiles, false)}</section>
    ${profile ? hospitalProfile(profile) : ""}`;
}

function hospitalProfile(profile) {
  const {assessment} = profile;
  return `<section id="profile" tabindex="-1">
    <header class="section-title"><div><p class="eyebrow">Discharge assessment</p><h2>${esc(profile.name)}</h2></div>
      <span class="badge">${esc(profile.source)}</span></header>
    ${assessmentNotice(profile)}
    ${profile.assigned ? `<div class="notice"><strong>Nurse's decision: ${esc(facilityName(profile.assigned))}</strong><p>This profile is in the receiving SNF inbox. No real placement was changed.</p>
      <button type="button" data-action="receiving-inbox">Open receiving SNF inbox</button></div>` : `<section class="match">
      <h2>Match to an SNF</h2>
      <p>Three demo facilities ranked by safety flags, reported availability, fit for the monitoring tier, and distance when known.</p>
      <div class="match-grid">${assessment.recommendations.map((item) => matchCard(item, true)).join("")}</div>
      <div class="decision"><span>${selected ? `Nurse's choice: <strong>${esc(facilityName(selected))}</strong>` : "Select a facility to record the nurse's choice."}</span>
        <button class="btn btn-filled" type="button" data-action="assign" ${selected ? "" : "disabled"}>Record choice and send to SNF</button></div>
    </section>`}
    ${riskProfile(profile, false)}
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

function riskCard(item, profile, editable) {
  const status = profile.reviews?.[item.key] ?? item.review_status;
  const followups = profile.assessment.followups?.[item.key] ?? [];
  const relevant = profile.assessment.findings.tasks.filter((task) =>
    task.concerns.some((concern) => item.concerns.includes(concern)));
  const ccn = item.concerns.join(" ").match(/\bCCN (\d+)\b/)?.[1];
  const periods = profile.assessment.findings.facilities.find((f) => f.ccn === ccn)?.periods;
  const qrpPeriods = [...new Set(item.evidence.filter(({source}) => source.startsWith("CMS fykj-qjee"))
    .map(({quote}) => quote.match(/\(([^()]+)\)$/)?.[1] ?? "Not provided"))];
  return `<article class="card risk">
    <div class="badges">${severityPill(item.severity)}
      ${profile.changes?.risks.includes(item.key) ? '<span class="badge new">New or changed</span>' : ""}<small>${esc(item.id)}</small></div>
    <h4>${esc(item.type === "communication_gap" ? "Caregiver update missing" : item.concerns.join(", ") || words(item.type))}</h4>
    <p class="citation">${item.stages.map((stage) => esc(labels[stage] ?? words(stage))).join(" · ")}</p>
    <p>${esc(item.explanation)}</p>
    ${item.evidence.some(({source}) => source.startsWith("CMS 4pq5-n9py")) ?
      `<p class="citation">${cms("4pq5-n9py")} · ${esc(periods?.staffing || "Release date not provided")} · Measurement dates not supplied</p>` : ""}
    ${qrpPeriods.length ? `<p class="citation">${cms("fykj-qjee")} · Measurement period: ${esc(qrpPeriods.join("; "))}</p>` : ""}
    ${item.evidence.some(({source}) => source.startsWith("SYNTHETIC ")) ? '<p class="citation">Facility capabilities: Synthetic, for demonstration</p>' : ""}
    ${item.risk_factors?.length ? `<div class="follow-up"><strong>Risk factors</strong>${list(item.risk_factors.map(({reason}) => reason))}</div>` : ""}
    ${evidence([...item.evidence, ...(item.risk_factors ?? []).map((factor) => factor.evidence).filter(Boolean)], periods)}
    ${followups.length || item.missing_information.length || relevant.length ? `<div class="follow-up">
      ${followups.length ? `<strong>Draft follow-ups, pending clinician sign-off</strong>
        ${editable ? followups.map(({key, description}) => checklistItem(key, description, profile)).join("") :
          list(followups.map(({description}) => description))}` : ""}
      ${item.missing_information.length ? `<p>Confirm missing information:</p>${list(item.missing_information)}` : ""}
      ${relevant.length ? `<p>Related checklist items:</p>${list(relevant.map((task) => task.concerns.join(", ") + " · " + words(task.type) + " (" + task.status + ")"))}` : ""}
    </div>` : ""}
    ${editable ? `<div class="review">${reviewPill(status)}
      <button type="button" data-review="${esc(item.key)}" data-status="${status === "approved" ? "pending" : "approved"}" aria-pressed="${status === "approved"}" aria-label="Approve ${esc(item.id)}">Approve</button>
      <button type="button" data-review="${esc(item.key)}" data-status="${status === "dismissed" ? "pending" : "dismissed"}" aria-pressed="${status === "dismissed"}" aria-label="Dismiss ${esc(item.id)}">Dismiss</button>
    </div>` : ""}
  </article>`;
}

function riskProfile(profile, editable) {
  const {assessment, stage, changes} = profile;
  const tier = assessment.tiers[stage];
  const blockers = tier?.blocked_by ?? assessment.findings.findings.filter((item) => item.stages.includes(stage)).flatMap((item) => item.blocked_by || []);
  return `<section class="risk-profile">
    <h2>Risk profile</h2>
    <div class="badges"><span class="badge">${esc(labels[stage])}</span><span>${assessment.documents.length} source documents assessed</span></div>
    ${tier ? `<div class="tier"><strong>${tier.tier == null ? "Tier not assessed" : `Tier ${esc(tier.tier)} · ${esc(tier.cadence)}`}</strong>${tier.setting ? `<p>Setting considered: ${esc(tier.setting)}.</p>` : ""}
      ${blockers.length ? `<div class="banner critical">${icon("alert")}<p><strong>Step-down blocked:</strong> ${esc(blockers.join(", "))} must be resolved.${tier.allowed_tier ? ` Tier ${esc(tier.allowed_tier)} remains the allowed setting.` : ""}</p></div>` : ""}
      ${tier.missing.length ? `<strong>Missing information</strong>${list(tier.missing)}` : ""}</div>` : ""}
    ${changes ? `<div class="notice"><strong>What changed since the previous review</strong>
      <p>${changes.documents} new documents · ${changes.risks.length} new or changed risks · ${changes.tasks.length} new or updated tasks</p></div>` : ""}
    ${assessment.findings.tasks.length ? `<section class="checklist"><h3>Tasks and follow-ups</h3>
      ${assessment.findings.tasks.map((item) => taskCard(item, profile, editable)).join("")}</section>` : ""}
    <div class="lanes">${lanes.map(([key, name]) => {
      const items = assessment.findings.findings.filter((item) => item.vector === key);
      const unscored = key !== "medication" && assessment.limits.length;
      const unknownFacilities = key === "facility" ? assessment.findings.facilities.filter((item) =>
        item.stage === stage && item.context.assessment_status === "unscored") : [];
      return `<section class="lane"><h3>${name}</h3>
        ${unknownFacilities.map((item) => `<p class="notice">CCN ${esc(item.ccn)} unscored: not in the facility dataset.</p>`).join("")}
        ${items.length ? items.map((item) => riskCard(item, profile, editable)).join("") : unknownFacilities.length ? "" :
        `<p class="empty">${unscored ? "Not assessed. Verified extraction unavailable." : "No findings reported."}</p>`}</section>`;
    }).join("")}</div>
  </section>`;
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
  const profile = profiles.find((item) => item.id === active);
  for (const button of document.querySelectorAll("[data-role]")) {
    button.setAttribute("aria-pressed", String(button.dataset.role === role));
  }
  $("workspace").innerHTML = role === "hospital" ? hospital(profile) : snf(profile);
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

async function submitPacket(action, args, success) {
  const result = await mutate(action, args);
  active = result.id;
  selected = null;
  await refresh();
  if (result.already_exists) {
    const notice = document.createDocumentFragment();
    const link = document.createElement("a");
    link.href = "#profile";
    link.textContent = "Open existing profile";
    link.onclick = (event) => {
      event.preventDefault();
      openProfile(result.id);
    };
    notice.append("Profile already exists. ", link);
    return notice;
  }
  return success;
}

$("roles").onclick = ({target}) => {
  const next = target.closest("[data-role]")?.dataset.role;
  if (next && next !== role) perform(() => switchTo(next));
};
$("workspace").addEventListener("submit", (event) => {
  if (event.target.id !== "upload") return;
  event.preventDefault();
  const file = $("record").files[0];
  if (!file) return;
  perform(async () => {
    if (file.size > 990_000) throw Error("Choose a synthetic packet smaller than 1 MB.");
    let record;
    try { record = JSON.parse(await file.text()); } catch { throw Error("The packet is not valid JSON."); }
    return submitPacket("upload", {record}, "Synthetic upload assessed. Review the facility recommendations.");
  }, "Assessing discharge packet.").then((message) => {
    if (message) $("profile")?.focus();
  });
});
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
      if (action === "refresh") return refresh();
      if (action === "epic") {
        return submitPacket(action, {}, "Simulated Epic import assessed. No live connection.");
      }
      const args = action === "assign" ? {ccn: selected} : {stage: button.dataset.stage};
      const result = await mutate(action, args);
      if (action === "assign") facility = result.assigned;
      await refresh();
      if (action === "assign") return "Nurse's choice recorded. The profile is visible in the receiving SNF inbox.";
      return "New documents assessed.";
    }, resetFocus ? "Assessing synthetic documents." : "").then((message) => {
      if (resetFocus && message) $("profile")?.focus();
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
