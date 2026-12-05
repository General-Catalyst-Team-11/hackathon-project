import {periodLabel, publicRecord as publicRecordLabel, sourceLabels} from "/design/source-labels.js";
import {$, cms, displayAnnotation, esc, evidence, patientName, pill} from "./portal-ui.js";

const supportOrder = {yes: 0, with_plan: 1, gap: 2, no: 3};
const criteriaOrder = {yes: 0, unknown: 1, watch: 2, no: 3};
const filters = [["best", "Best match"], ["support", "Can support"], ["programs", "Our programs"], ["all", "All"]];
const programs = {
  wound_care_program: "Wound care", respiratory_therapy: "Respiratory therapy", stroke_rehab_program: "Stroke rehab",
  iv_therapy: "IV therapy", memory_care_unit: "Memory care", dialysis_on_site: "Dialysis",
};
const placeholder = "Placeholder, facility to set";

const display = (value) => Array.isArray(value) ? value.join(", ") || "Not reported" : value ?? "Not reported";
const patientParameter = (profile, key) => profile.exchange_patient?.parameters.find((item) => item.key === key)?.value;
const bedDate = (facility) => facility.capabilities.synthetic_as_of || "Not reported";
const status = (label, tone = "review", icon = "clock") => pill(label, tone, icon);
const known = (label) => status(label, "confirmed", "check");

export function rankMarket(profiles) {
  return [...profiles].sort((a, b) =>
    (supportOrder[a.can_support] ?? 4) - (supportOrder[b.can_support] ?? 4) ||
    (criteriaOrder[a.criteria_fit] ?? 4) - (criteriaOrder[b.criteria_fit] ?? 4) ||
    (b.receiving_fit?.score ?? -1) - (a.receiving_fit?.score ?? -1) || a.patient_id.localeCompare(b.patient_id));
}

function supportBadge(profile) {
  switch (profile.can_support) {
    case "yes": return known("Yes");
    case "with_plan": return status("With a plan");
    case "gap": return status(`${profile.support_gaps} ${profile.support_gaps === 1 ? "gap" : "gaps"}`);
    default: return status("Can't support", "critical", "alert");
  }
}

function criteriaBadge(profile) {
  switch (profile.criteria_fit) {
    case "yes": return known("Yes");
    case "unknown": return status("Payer?");
    case "watch": return status("Watch");
    default: return status("Payer not accepted", "critical", "alert");
  }
}

const openButton = (profile, selected, label, best = false) => `
  <button type="button" class="button ${best ? "button-default button-lg button-pill" : "button-outline"}"
    data-open="${esc(profile.id)}" ${best ? 'data-best-match' : 'data-card-review'}
    aria-controls="patient-sidebar" ${selected ? 'aria-current="true"' : ""}>${label}</button>`;

function patientCard(profile, best, active) {
  const patient = profile.exchange_patient;
  const tier = patientParameter(profile, "tier");
  return `<article class="card snf-market-referral${best ? " snf-market-best" : ""}" data-referral="${esc(profile.id)}">
    <div class="section-title"><h3>${esc(patientName(profile))}</h3>${best ? known("Best match") : ""}</div>
    <p class="muted">${esc([patient.age, patient.sex, patient.reason, tier == null ? "Tier unassessed" : `Tier ${tier}`].filter(Boolean).join(" · "))}</p>
    <div class="group">
      <div class="row"><div class="row-main"><strong>Can we support them?</strong><small>${esc(displayAnnotation(profile.support_reason))}</small></div>${supportBadge(profile)}</div>
      <div class="row"><div class="row-main"><strong>Fits our criteria?</strong><small>${esc(profile.criteria_reason)}</small></div>${criteriaBadge(profile)}</div>
    </div>
    ${openButton(profile, active === profile.id, "Review and make an offer")}
  </article>`;
}

export function marketWaiting(profiles) {
  return rankMarket(profiles).filter((item) => item.receipt?.status === "pending" && item.can_support && item.can_support !== "no");
}

export function marketGlance(facility, profiles, active) {
  if (!facility) return "";
  if (active?.exchange_patient) {
    const patient = active.exchange_patient, tier = patientParameter(active, "tier");
    const language = patientParameter(active, "caregiver_language");
    return `${status(tier == null ? "Tier not assessed" : `Tier ${tier}`)}
      <span>${esc([patientName(active), patient.age, patient.sex, patient.reason].filter(Boolean).join(" · "))}</span>
      <span class="next">Caregiver language: ${esc(display(language))}</span>`;
  }
  const best = marketWaiting(profiles)[0];
  const beds = facility.capabilities.beds_open_today;
  return `${pill(facility.name, "", "clock")}
    ${beds === null ? status("Beds not reported") : beds === 0 ? status("0 beds open") : known(`${beds} beds open`)}
    ${facility.beds_stale ? status(`Beds last reported: ${bedDate(facility)}`) : ""}
    <span class="next">Agent: ${best ? `<strong>${esc(patientName(best))}</strong> is your strongest match · ${esc(displayAnnotation(best.support_reason))}` :
      "No reviewable referrals for this facility."}</span>`;
}

function marketRail(facility, profiles, active) {
  const caps = facility.capabilities, criteria = facility.criteria;
  const remaining = criteria.tier_1_admissions_per_day.value;
  const offers = profiles.filter((item) => ["provisional", "accepted"].includes(item.receipt?.status));
  return `<aside class="snf-market-rail">
    <section class="card"><div class="section-title"><h2>Capacity today</h2><button class="button button-outline button-sm" type="button" data-action="update-beds">Update</button></div>
      <div class="stats"><div class="stat"><strong>${esc(caps.beds_open_today ?? "Not reported")}</strong><span>Beds open</span></div>
        <div class="stat"><strong data-held>${facility.held}</strong><span>Held by open offers</span></div></div>
      <p class="muted">Beds last reported: ${esc(bedDate(facility))}. Confirm today's count before relying on stale capacity.</p>
    </section>
    <section class="card"><div class="section-title"><h2>Our criteria</h2><a class="button button-link" href="#our-criteria">Edit</a></div>
      <dl class="group"><div class="row"><dt>Payers accepted</dt><dd>${esc(display(criteria.payers_accepted.value))}</dd></div>
        <div class="row"><dt>Programs to fill</dt><dd>${esc(display(criteria.programs_to_fill.value))}</dd></div>
        <div class="row"><dt>Tier 1 admissions left today</dt><dd>${remaining == null ? "Not set" : Math.max(remaining - facility.tier_1_admissions_today, 0)}</dd></div></dl>
    </section>
    <section class="card"><h2>Our offers</h2><div class="group">
      ${offers.length ? offers.map((item) => `<div class="row">${item.receipt.status === "provisional" ? status("Waiting") : known("Admitting")}
        <button class="button button-link" type="button" data-open="${esc(item.id)}" aria-controls="patient-sidebar"
          ${active === item.id ? 'aria-current="true"' : ""}>${esc(patientName(item))}</button></div>`).join("") :
        '<p class="row muted">No plans waiting or admitting yet.</p>'}</div>
      ${criteria.bed_hold.value ? `<p class="muted">Bed hold: until ${esc(criteria.bed_hold.value)} local · ${placeholder}</p>` : ""}
    </section>
  </aside>`;
}

export function marketLanding(facility, profiles, excluded, active, filter, sectionToggle, board) {
  const pending = marketWaiting(profiles), best = pending[0];
  const visible = pending.filter((item) => item.id === active || (filter === "support" ?
    ["yes", "with_plan"].includes(item.can_support) : filter === "programs" ? item.program_fit : true));
  const blocked = [...profiles.filter((item) => item.receipt?.status === "pending" && item.can_support === "no"), ...excluded];
  return `<div class="snf-market-grid"><div>
    <header class="exchange-heading"><div><p class="eyebrow">SNF · Admissions</p><h1 tabindex="-1">Patients seeking placement</h1>
      <p>Ranked by what we can safely support and what fits our criteria. You make an offer; the hospital decides.</p></div>
      ${best ? openButton(best, active === best.id, "Review best match", !active) : ""}</header>
    <fieldset class="radio-group snf-market-filter"><legend>Filter patients</legend>
      ${filters.map(([key, label]) => `<label><input type="radio" name="snf-filter" value="${key}" ${filter === key ? "checked" : ""}><span>${label}</span></label>`).join("")}
    </fieldset>
    <section class="snf-market-cards" aria-label="Ranked referrals">${visible.length ? visible.map((profile) =>
      patientCard(profile, profile.id === best?.id, active)).join("") : '<p class="card empty">No referrals in this view.</p>'}</section>
    ${blocked.length ? `<div class="card snf-market-closed">${sectionToggle("snf-cant-support", "Can’t support", false)}
      <div class="group">${blocked.map((item) => `<div class="row"><div class="row-main"><strong>${esc(patientName(item))}</strong>
        <small>${esc(displayAnnotation(item.support_reason))}</small></div>${status("Can’t support", "critical", "alert")}</div>`).join("")}</div></details></div>` : ""}
    ${board}
  </div>${marketRail(facility, profiles, active)}</div>`;
}

export function evaluation(profile, sectionToggle) {
  const rows = profile.needs;
  if (!rows) return "";
  return `${sectionToggle("snf-evaluation-needs", "Needs and facility fit", true)}
    <div class="collapsible-content scroll-area snf-needs" role="region" aria-label="Needs compared with facility capabilities" tabindex="0">
      <table class="table"><thead><tr>${["Patient needs", "What we offer", "Source", "Verdict"].map((item) =>
        `<th class="table-head" scope="col">${item}</th>`).join("")}</tr></thead><tbody>${rows.map((row) => `<tr class="table-row">
          <th class="table-cell" scope="row">${esc(row.need)}</th><td class="table-cell">${esc(row.offered || "Not reported")}</td>
          <td class="table-cell">${esc(sourceLabels(row.source))}${evidence(row.evidence)}</td>
          <td class="table-cell">${row.verdict === "Fits" ? known("Fits") : status(row.verdict)}</td></tr>`).join("")}</tbody></table>
    </div></details>
    ${sectionToggle("snf-market-agent", "Placement agent")}<div class="collapsible-content"><div class="alert info">${supportBadge(profile)}
      <p>${esc(displayAnnotation(profile.support_reason))}</p></div>
      <p class="muted">The agent suggests; you decide. Nothing is sent outside the portal.</p></div></details>
    ${profile.snf_next_actions?.length ? `${sectionToggle("snf-next-actions", "Next best actions")}<div class="group collapsible-content">
        ${profile.snf_next_actions.map((action) => `<div class="row"><div class="row-main"><strong>${esc(action.title)}</strong>
          <small>${esc(action.reason)}</small>${evidence(action.evidence)}
          ${action.kind === "update_beds" ? '<button type="button" class="button button-link" data-action="update-beds">Open our criteria</button>' : ""}
        </div></div>`).join("")}</div></details>` : ""}`;
}

const numField = (id, val) => `<input class="input" id="${id}" type="number" min="0" max="9999" step="1" value="${esc(val ?? "")}">`;
const opt = (value, text, checked) => `<option value="${esc(value)}" ${checked ? "selected" : ""}>${esc(text)}</option>`;
export function facilityScreen(facility) {
  const caps = facility.capabilities, criteria = facility.criteria;
  const publicRecord = facility.public_record;
  return `<form id="snf-market-settings">
    <header class="exchange-heading"><div><p class="eyebrow">${esc(facility.name)}</p><h1 tabindex="-1">How we're matched</h1>
    <p>Our criteria decide which patients the marketplace ranks first for us.</p></div>
    <button class="button button-default button-pill" type="button" data-action="save-market-settings">Save changes</button></header>
    ${facility.beds_stale ? `<div class="alert review"><strong>Beds last reported: ${esc(bedDate(facility))}</strong>
      <p>Confirm the open bed count for today.</p></div>` : ""}
    <div class="snf-persona-grid">
      <section><h2>${publicRecordLabel}</h2><dl class="card group">
        ${publicRecord.map((item) => `<div class="row"><dt class="row-main"><strong>${esc(item.label)}</strong><small>${cms(item.source.startsWith("CMS fykj-qjee") ? "fykj-qjee" : "4pq5-n9py")} · ${esc(periodLabel(item.period))}</small></dt>
          <dd>${item.value == null ? "Not reported" : esc(`${item.value}${item.unit}`)}${item.comparison ? `<small>${esc(item.comparison)}</small>` : ""}</dd></div>`).join("")}
      </dl></section>
      <section><h2>What we offer</h2><div class="card group">
        <label class="row"><span class="row-main">Open beds today<small>Last reported: ${esc(bedDate(facility))}</small></span>${numField("snf-beds", caps.beds_open_today)}</label>
        <label class="row"><span class="row-main">Staff languages<small>Separate languages with commas</small></span><input class="input" id="snf-market-languages" value="${esc((caps.staff_languages ?? []).join(", "))}"></label>
        <label class="row"><span>Interpreter access</span><input class="input" id="snf-interpreter" maxlength="120" value="${esc(caps.interpreter_access ?? "")}"></label>
        ${Object.entries(programs).map(([key, label]) => `<label class="row"><span>${label}</span>${caps[key] == null ?
          `<select class="select" name="${key}">${opt("", "Not reported", true)}${opt("yes", "Offered")}${opt("no", "Not offered")}</select>` :
          `<input class="switch" role="switch" type="checkbox" name="${key}" ${caps[key] ? "checked" : ""}>`}</label>`).join("")}
      </div></section>
      <section><h2>Our criteria</h2><div class="card group">
        <div class="row"><strong>Payers accepted</strong><span>${esc(display(criteria.payers_accepted.value))}</span></div>
        <fieldset class="snf-programs"><legend>Programs we want to fill</legend><p class="muted">${placeholder}</p>
          ${Object.values(programs).map((label) => `<label class="check"><input class="checkbox" type="checkbox" name="snf-program" value="${label}"
            ${criteria.programs_to_fill.value?.includes(label) ? "checked" : ""}>${label}</label>`).join("")}</fieldset>
        <label class="row"><span class="row-main">Tier 1 admissions per day<small>${placeholder}</small></span>
          ${numField("snf-tier-limit", criteria.tier_1_admissions_per_day.value)}</label>
        <label class="row"><span class="row-main">Hold a bed for an open offer (local)<small>${placeholder}</small></span>
          <input type="time" class="input" id="snf-bed-hold" value="${esc(criteria.bed_hold.value ?? "")}"></label>
        <div class="row"><strong>Readmission risk</strong><span>${esc(display(criteria.readmission_risk.value))}</span></div>
        <p class="row muted">Criteria rank patients; they never hide a patient we can safely support.</p>
      </div></section>
    </div>
  </form>`;
}

export function settingsForm() {
  const form = $("snf-market-settings");
  const int = (id) => $(id).value === "" ? null : Number($(id).value);
  return {capabilities: {
    beds_open_today: int("snf-beds"),
    staff_languages: $("snf-market-languages").value.split(",").map((item) => item.trim()).filter(Boolean),
    interpreter_access: $("snf-interpreter").value,
    ...Object.fromEntries(Object.keys(programs).map((key) => {
      const item = form.elements[key];
      return [key, item.type === "checkbox" ? item.checked : item.value ? item.value === "yes" : null];
    })),
  }, criteria: {
    programs_to_fill: [...form.querySelectorAll('[name="snf-program"]:checked')].map((item) => item.value),
    tier_1_admissions_per_day: int("snf-tier-limit"),
    bed_hold: $("snf-bed-hold").value || null,
  }};
}
