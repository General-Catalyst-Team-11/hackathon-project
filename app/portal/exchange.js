import {marketGlance} from "./snf-market.js";
import {icon, STATES} from "/design/icons.js";
import {severityPill} from "/design/finding-pills.js";
import {periodLabel, publicRecord, sourceLabels} from "/design/source-labels.js";
import {$, carePlanAmendments, displayAnnotation, displayName, esc, evidence, list, patientName, pill, planCard, words} from "./portal-ui.js";

const statuses = [
  ["needs_new_discharge", "Needs new discharge", "not_yet"],
  ["tasks_pending_from_snf_nurse", "Tasks pending from SNF nurse", "needs_review"],
  ["awaiting_snf_placement", "Awaiting SNF placement", "needs_review"],
  ["placed_in_snf", "Placed in SNF", "confirmed"],
];
const offerStates = {
  pending: ["Awaiting SNF review", "next"], provisional: ["Plan proposed", "needs_review"],
  accepted: ["Approved", "confirmed"], rejected: ["Declined by SNF", "not_discussed"],
  plan_denied: ["Denied by hospital", "not_discussed"], withdrawn: ["Withdrawn", "not_discussed"],
  placed_elsewhere: ["Placed elsewhere", "not_discussed"],
  candidate: ["Candidate", "not_yet"],
};
const statePill = (label, state) => pill(label, STATES[state].badge, STATES[state].icon);
const offerPill = (status) => statePill(...offerStates[status || "candidate"]);
const missing = () => statePill("Missing", "needs_review");
const parameter = (persona, key) => persona?.parameters.find((item) => item.key === key);
const value = (persona, key) => parameter(persona, key)?.value;
const path = (view, id) => `#${view}/${encodeURIComponent(id)}`;
const bestApproval = (profile) => profile.next_actions?.find((item) => item.kind === "approve_plan");
const candidates = (profile) => Object.entries(profile.marketplace?.offers ?? {});
const selectedCards = (profile) => candidates(profile).filter(([, o]) => o.status === "provisional");
const day = (date) => new Intl.DateTimeFormat("en-US", {month: "short", day: "numeric", timeZone: "UTC"}).format(date);

function tierPill(persona) {
  const tier = value(persona, "tier");
  return tier == null ? statePill("Tier not assessed", "not_discussed") :
    statePill(`Tier ${tier}`, tier === 1 ? "needs_review" : "confirmed");
}

function verdict(item) {
  if (!item) return statePill("Fit not assessed", "not_discussed");
  const glyphs = {critical: "alert", review: "dot-fill", confirmed: "check-circle-fill", neutral: "info"};
  return pill(item.label, item.state === "neutral" ? "" : item.state, glyphs[item.state]);
}

function offerFit(item) {
  return `${verdict(item)}${item ? ` <span class="t-footnote secondary">${item.score}/100</span>
    ${list(item.reasons.map(displayAnnotation))}${evidence(item.evidence, item.periods)}` : ""}`;
}

function patientCard(profile, name) {
  const persona = profile.exchange_patient;
  const offers = candidates(profile).filter(([ccn]) => profile.fit_verdict[ccn]?.state !== "critical");
  const awaiting = profile.discharge_status === "awaiting_snf_placement";
  const needs = [
    ...(value(persona, "needed_programs") ?? []),
    ...(value(persona, "caregiver_language") ? [`Caregiver: ${value(persona, "caregiver_language")}`] : []),
  ];
  return `<article class="card exchange-referral${awaiting ? " exchange-highlight" : ""}" data-referral="${esc(profile.id)}">
    <div class="badges"><h3><a href="${path("patient", profile.id)}">${esc(patientName(profile))}</a></h3>${tierPill(persona)}</div>
    <p class="t-subhead secondary">${esc(persona.age ?? "Age missing")} · ${esc(persona.reason ?? "Reason missing")}</p>
    ${needs.length ? `<div class="badges">${needs.map((need) => pill(need, "", "doc")).join("")}</div>` : ""}
    ${offers.length ? `<div class="group">${offers.map(([ccn, offer]) => `<div class="row"><div class="row-main">
      <strong class="row-title">${esc(name(ccn))}</strong><div class="badges">${offerPill(offer.status)}${verdict(profile.fit_verdict[ccn])}</div>
      </div></div>`).join("")}</div>` : ""}
    ${awaiting ? `<a class="button button-outline" href="${path("patient", profile.id)}">Compare offers ${icon("chevron-right")}</a>` : ""}
  </article>`;
}

function activity(profiles, name) {
  const messages = profiles.flatMap((profile) => [...(profile.placement_messages ?? [])].reverse().map((event) => ({...event, profile})));
  messages.sort((a, b) => (b.at ?? "").localeCompare(a.at ?? ""));
  return `<section class="exchange-activity"><h2 class="group-header">Market activity</h2>
    ${messages.length ? `<ol class="group">${messages.slice(0, 6).map((event) => `<li class="row">
      ${statePill(event.kind === "draft" ? "Draft only" : event.author === "snf" ? "SNF" : "Hospital", event.author === "snf" ? "next" : "not_yet")}
      <div class="row-main"><p class="row-title"><strong>${esc(name(event.ccn))}</strong> ·
        <a href="${path("patient", event.profile.id)}">${esc(patientName(event.profile))}</a></p><p class="row-sub">${esc(displayAnnotation(event.message))}</p></div>
      <span class="row-trail">${event.at ? `<time datetime="${esc(event.at)}">${esc(new Date(event.at).toLocaleTimeString([], {hour: "numeric", minute: "2-digit"}))}</time>` : "Time not recorded"}</span></li>`).join("")}</ol>` :
      '<p class="card empty">No marketplace activity yet.</p>'}</section>`;
}

function landing(profiles, name) {
  return `<header class="exchange-heading">
    <div><p class="eyebrow">Hospital discharge nurse</p><h1 class="t-large-title" tabindex="-1">Referrals and offers</h1>
      <p class="secondary">Send a referral, compare the receiving plans, and approve one with its evidence.</p></div>
    <button type="button" class="button button-default button-pill button-lg" data-exchange="choose">${icon("arrow")}Send a patient to the marketplace</button>
    </header>
    <div class="stats exchange-stats">${statuses.map(([key, label, state]) => `<div class="stat ${key === "placed_in_snf" ? "confirmed" : key === "awaiting_snf_placement" ? "review" : ""}">
      <strong class="n">${profiles.filter((p) => p.discharge_status === key).length}</strong>
      <div>${statePill(label, state)}</div></div>`).join("")}</div>
    <div class="exchange-board">${statuses.map(([key, label, state]) => {
      const rows = profiles.filter((p) => p.discharge_status === key);
      return `<section data-status="${key}" aria-labelledby="${key}"><h2 class="group-header" id="${key}">${icon(STATES[state].icon)} ${label}</h2>
        ${rows.map((profile) => patientCard(profile, name)).join("") || (key === "placed_in_snf" ?
          '<div class="card empty"><h3>No placements yet</h3><p>Approved plans land here with the admitting facility.</p></div>' :
          '<p class="card empty">No referrals in this status.</p>')}</section>`;
    }).join("")}</div>${activity(profiles, name)}
    <div class="exchange-tools">
      <a class="button button-ghost" href="/?workspace=legacy">Discharge workspace and Epic refresh</a>
    </div>`;
}

function display(value) {
  if (typeof value === "boolean") return value ? "Yes" : "No";
  if (Array.isArray(value)) return value.join(", ");
  if (value && typeof value === "object") return Object.entries(value).map(([key, v]) =>
    `${words(key)}: ${v == null ? "Missing" : display(v)}`).join(" · ");
  return value;
}

function parameterValue(item) {
  if (!item) return missing();
  if (item.status === "placeholder") return statePill("Placeholder, team to set", "not_discussed");
  if (item.value == null) return `${missing()}${item.note ? ` <span>${esc(item.note)}</span>` : ""}`;
  if (item.key === "adjusted_rn_hours") return Number(item.value).toFixed(2);
  if (item.key === "discharge_to_community") return `${Number(item.value).toFixed(2)}%${item.comparison ? ` · ${esc(item.comparison)}` : ""}`;
  return esc(display(item.value));
}

function measurement(facility, key) {
  const field = parameter(facility, key);
  return `<div>${parameterValue(field)}</div><small class="t-footnote secondary">
    ${esc(sourceLabels(field?.source))}${field?.period ? ` · ${esc(periodLabel(field.period))}` : ""}${key === "adjusted_rn_hours" ? " · Measurement dates not supplied" : ""}
  </small>`;
}

function comparison(profile, data, name, showExcluded, receiving) {
  const offers = receiving ? {[receiving]: profile.receipt} : profile.marketplace?.offers ?? {};
  const best = bestApproval(profile)?.target.ccn;
  const snfs = (data?.snfs ?? []).filter(({id}) => showExcluded || profile.fit_verdict[id]?.state !== "critical");
  if (!snfs.length) return '<div class="card empty">No comparable facilities in this assessment.</div>';
  const rows = [
    ["Status", (snf) => offerPill(offers[snf.id]?.status)],
    ["Fit verdict", (snf) => offerFit(profile.fit_verdict[snf.id])],
    ["Adjusted RN hours", (snf) => measurement(snf, "adjusted_rn_hours")],
    ["Discharge to community", (snf) => measurement(snf, "discharge_to_community")],
    ["Staff languages", (snf) => parameterValue(parameter(snf, "staff_languages"))],
    ["Open beds", (snf) => parameterValue(parameter(snf, "beds_open_today"))],
    ["Plan changes proposed", (snf) => {
      const plan = offers[snf.id]?.plan;
      return plan ? (plan.adjustments.map((item) => `<p>${esc(item.hospital_note ?? item.proposal)}</p>`).join("") ||
        esc(plan.summary || "No capability-based changes proposed.")) : "No drafted plan";
    }],
    ...(!receiving ? [["Actions", (snf) => {
      const {id} = snf;
      const offer = offers[id];
      const contact = profile.next_actions.find((item) => item.kind === "contact_facility" && item.target.ccn === id);
      if (offer?.status === "provisional") return `${profile.fit_verdict[id]?.state !== "critical" ?
        `<button class="button ${id === best ? "button-default" : "button-outline"}" type="button" data-exchange="approve" data-ccn="${esc(id)}">${id === best ? "Approve this plan" : "Review plan"}</button>` : ""}
        <button class="button button-secondary" type="button" data-exchange="deny" data-ccn="${esc(id)}">Decline</button>`;
      return contact ? `<button class="button button-outline" type="button" data-exchange="suggestion" data-suggestion="${esc(contact.id)}">
        ${value(snf, "beds_open_today") == null ? "Ask about beds" : "Ask about programs"}</button>` : "";
    }]] : []),
  ];
  return `<div class="card"><header class="card-header"><div><h2 class="card-title" id="compare-heading">Compare offers</h2>
    <p class="card-description">${publicRecord}</p></div></header>
    <div class="card-content scroll-area exchange-table-scroll" tabindex="0" role="region" aria-labelledby="compare-heading"><table class="table exchange-table">
      <thead class="table-header"><tr class="table-row"><th class="table-head" scope="col">What to compare</th>${snfs.map((snf) => `<th class="table-head${snf.id === best ? ' exchange-suggested' : ""}" scope="col">
        ${snf.id === best ? statePill("Agent suggested", "suggested") : ""}<p>${esc(snf.name ?? name(snf.id))}</p></th>`).join("")}</tr></thead>
      <tbody class="table-body">${rows.map(([label, render]) => `<tr class="table-row"><th class="table-head" scope="row">${label}</th>${snfs.map((snf) =>
        `<td class="table-cell${snf.id === best ? ' exchange-suggested' : ""}">${render(snf)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>
    </div>`;
}

function risks(profile) {
  const findings = profile.assessment?.risks ?? [];
  const tasks = profile.assessment?.findings.tasks ?? [];
  const rows = [...findings.filter((item) => item.type !== "tier").map((item) =>
    ({title: item.title || item.concerns.join(", ") || words(item.type), text: item.explanation,
      badge: severityPill(item.severity), evidence: item.evidence})),
  ...tasks.map((item) => ({title: item.concerns.join(", ") || "Mitigation task",
    text: profile.hospital_task_notes?.[item.key] ?? item.description, badge: statePill("Mitigation task", "needs_review"),
    evidence: item.stage_details?.[profile.stage]?.evidence ?? item.evidence}))].filter((item) => item.evidence?.length);
  const periods = profile.assessment?.recommendations.find((item) => item.periods.staffing)?.periods;
  return `<section><h2 class="group-header">Risks and tasks for handoff</h2><div class="group">${rows.length ? rows.map((item) =>
    `<div class="row"><div class="row-main"><div class="badges">${item.badge}<strong>${esc(displayAnnotation(item.title))}</strong></div><p>${esc(displayAnnotation(item.text))}</p>
      ${item.evidence.map((e) => `<figure class="evidence"><blockquote class="q">${esc(e.quote)}</blockquote><figcaption class="src">${esc(sourceLabels(e.source))}
        ${e.source.startsWith("CMS 4pq5-n9py") ? ` · ${esc(periodLabel(periods?.staffing) || "Release date not provided")}` : ""}</figcaption></figure>`).join("")}
    </div></div>`).join("") : '<p class="row">No verified risks or tasks in the available assessment.</p>'}</div></section>`;
}

function agentRail(profile, data, name) {
  const suggestions = profile.next_actions;
  const best = bestApproval(profile);
  const periods = (action) => profile.assessment.recommendations.find((item) => item.ccn === action.target.ccn)?.periods;
  return `<aside class="card exchange-rail"><h2>Placement agent</h2>
    <div class="badges">${pill("Hospital", "", "doc")}${pill("Patient", "", "person")}${pill(`${data?.snfs.length ?? 0} SNF personas`, "", "doc")}</div>
    <div class="alert info">${icon("sparkle")}<div>${best ? `Review <strong>${esc(name(best.target.ccn))}</strong> first.
      ${esc(displayAnnotation(best.reason))}${evidence(best.evidence, periods(best))}` : "No plan is ready for approval. Review the open offers and anything still missing."}</div></div>
    <h3>Next best actions</h3>
    <div class="group">${suggestions.map((item) => `<div class="row"><div class="row-main">
      <button type="button" class="button button-ghost" data-exchange="suggestion" data-suggestion="${esc(item.id)}">${esc(item.title)}</button>
      <p class="row-sub">${esc(displayAnnotation(item.reason))}</p>${evidence(item.evidence, periods(item))}</div></div>`).join("") ||
      '<p class="row">No actions suggested.</p>'}</div>
    <p class="t-footnote secondary">The agent suggests; you approve. Every reason links to its CMS field or chart quote.</p>
    </aside>`;
}

function patientScreen(profile, data, name, showExcluded) {
  const eligible = profile.marketplace_candidates.length && profile.discharge_status === "needs_new_discharge";
  const withdraw = profile.marketplace && !profile.assigned && profile.discharge_status === "tasks_pending_from_snf_nurse";
  const hasExclusions = Object.values(profile.fit_verdict).some((item) => item.state === "critical");
  return `<section id="profile" tabindex="-1" class="exchange-profile">
    <header class="exchange-heading"><div><p class="eyebrow">Agentic patient profile</p>
      <h1 class="t-large-title" tabindex="-1">Placement options</h1></div>
      <div class="badges">
        ${eligible ? '<button class="button button-default" type="button" data-exchange="send">Send to the marketplace</button>' : ""}
        ${withdraw ? '<button class="button button-default" type="button" data-exchange="withdraw">Withdraw open offers</button>' : ""}
        <a class="button ${!eligible && !withdraw && !bestApproval(profile) ? "button-default" : "button-ghost"}" href="${path("personas", profile.id)}">View personas</a>
      </div></header>
    <div class="exchange-profile-grid"><div class="exchange-results">
      ${data ? comparison(profile, data, name, showExcluded) : '<p class="card">Loading facility personas.</p>'}
      ${hasExclusions ? `<label class="label checkbox-label"><input class="checkbox" type="checkbox" data-exchange-excluded ${showExcluded ? "checked" : ""}>Show excluded facilities for review</label>` : ""}
      ${profile.assessment.limits.length ? `<div class="alert review">${icon("info")}<div>${profile.assessment.limits.map((line) => `<p>${esc(line)}</p>`).join("")}</div></div>` : ""}
      ${carePlanAmendments(profile)}${risks(profile)}${activity([profile], name)}
    </div>${agentRail(profile, data, name)}</div></section>`;
}

function receivingScreen(profile, data, name, ccn) {
  return `<section id="profile" class="exchange-profile">
    <header class="exchange-heading"><div><p class="eyebrow">Receiving team</p>
      <h1 class="t-large-title" tabindex="-1">Placement options</h1></div><div class="badges">
      <a class="button button-default" href="#">Return to receiving actions</a>
      <a class="button button-ghost" href="${path("personas", profile.id)}">View personas</a></div></header>
    ${profile.assessment ? `<div class="exchange-profile-grid"><div class="exchange-results">
      ${comparison(profile, data, name, false, ccn)}${carePlanAmendments(profile)}${risks(profile)}
      </div>${agentRail(profile, data, name)}</div>` : '<div class="card empty">This offer is closed.</div>'}
  </section>`;
}

function personaIndex(profile, data, dictionary, ccn) {
  const chosen = data?.snfs.find((snf) => snf.id === ccn) ?? data?.snfs[0];
  const sets = [["Hospital", data?.hospital, data?.hospital?.name], ["Patient", data?.patient, profile?.name],
    ["Skilled nursing facility", chosen, chosen?.name]];
  const parameters = dictionary?.parameters ?? [];
  const ruleText = (item) => {
    const rule = parameters.find((p) => p.persona === "snf" && p.key === item.key)?.rule;
    if (item.key === "adjusted_rn_hours" && rule) return `Tier 1 fit flag below ${rule.NYC_metro_hours} hours (metro percentile: ${rule.tier_1_below_metro_percentile})`;
    if (item.key === "overall_rating" && rule) return `Exclude at or below ${rule.at_or_below} star`;
    if (item.key === "discharge_to_community" && rule) return "Tier 1 fit flag when worse than the national rate";
    if (item.key === "special_focus_status" && rule) return `Filter: ${rule.join(", ")}`;
    if (item.key === "abuse_icon" && rule) return `Filter when ${rule.join(", ")}`;
    return "";
  };
  return `<header class="exchange-heading"><div><p class="eyebrow">Persona index</p>
    <h1 class="t-large-title" tabindex="-1">What every offer is matched on</h1>
    <p class="secondary">Three personas show which inputs filter, flag, rank or gate placement.</p></div>
    <a class="button button-default" href="${profile ? path("patient", profile.id) : "#"}">${profile ? "Back to offers" : "Back to referrals"}</a></header>
    <div class="card exchange-ranking"><h2>How an offer is ranked</h2><div class="badges">
    ${statePill("1 · Hard filters", "needs_review")}<span>Safety flags and needed programs</span>${icon("chevron-right")}
    ${statePill("2 · Fit flags", "needs_review")}<span>Tier 1 staffing, outcomes and language</span>${icon("chevron-right")}
    ${statePill("3 · Rank", "next")}<span>Reported beds and other available fit data</span></div></div>
    ${data ? `<div class="exchange-personas">${sets.map(([title, persona, label]) => `<section>
      <div class="exchange-persona-head"><h2>${title}</h2><p class="t-footnote secondary">${esc(displayName(label))}</p></div>
      ${title === "Skilled nursing facility" && data.snfs.length > 1 ? `<label class="field">Show facility
        <select id="persona-facility" class="select">${data.snfs.map((snf) =>
          `<option value="${esc(snf.id)}" ${snf.id === chosen?.id ? "selected" : ""}>${esc(snf.name)}</option>`).join("")}</select></label>` : ""}
      <div class="group">${persona?.parameters.map((item) => `<div class="row" data-parameter="${esc(item.key)}"><div class="row-main">
        <p class="row-title">${esc(item.label)}</p><p class="row-sub">${esc(sourceLabels(item.source))} · ${esc(words(item.effect))}</p>
        ${item.applies_to ? `<p class="t-footnote secondary">${esc(item.applies_to)}</p>` : ""}
        ${[periodLabel(item.period), ruleText(item)].filter(Boolean).map((line) => `<p class="t-footnote secondary">${esc(line)}</p>`).join("")}
        ${item.evidence?.length && typeof item.evidence[0] === "object" ? evidence(item.evidence) :
          item.evidence?.length ? `<p class="t-footnote secondary">${esc([...new Set(item.evidence.map(sourceLabels))].join(", "))}</p>` : ""}
      </div><div class="row-trail">${parameterValue(item)}</div></div>`).join("") || '<p class="row">No facility persona available.</p>'}</div>
      </section>`).join("")}</div>` : '<p class="card">Loading persona parameters.</p>'}
    <p class="t-footnote secondary exchange-tools">${publicRecord} · Measurement periods or release dates shown where available.</p>`;
}

export function createExchange(portal) {
  let data, dictionary, loadedKey, showExcluded = false, ccn, pending;
  const dialog = $("exchange-sheet"), form = $("exchange-form");
  const view = () => location.hash.slice(1).split("/")[0] || "landing";
  const selected = () => location.hash.slice(1).split("/")[1] || "SYN-001";
  const profile = () => portal.profiles.find((p) => p.id === selected());
  const workspace = new URLSearchParams(location.search).get("workspace");
  const legacy = workspace === "legacy" || workspace === "";
  const showing = () => !legacy && (portal.role === "hospital" || ["patient", "personas"].includes(view()));
  const agentView = () => !legacy && (["patient", "personas"].includes(view()) ||
    (portal.role === "snf" && portal.snfMarket && view() === "our-criteria"));

  async function load() {
    const key = showing() && ["patient", "personas"].includes(view()) && `${portal.role}/${portal.facility}/${selected()}/${view()}`;
    if (!key || key === loadedKey || !profile()?.assessment) return;
    const params = new URLSearchParams({patient: selected(), role: portal.role, facility: portal.facility});
    const [result, index] = await Promise.all([
      portal.request(`/api/personas?${params}`),
      view() === "personas" ? portal.request(`/api/personas/index?${params}`) : null,
    ]);
    if (selected() !== params.get("patient")) return;
    data = result;
    dictionary = index;
    showExcluded = false;
    ccn = undefined;
    loadedKey = key;
  }

  function chrome() {
    $("legacy-roles").hidden = !legacy;
    $("exchange-roles").hidden = legacy || view() !== "landing";
    $("exchange-links").hidden = legacy;
    document.querySelectorAll("[data-exchange-role]").forEach((radio) => { radio.checked = radio.value === portal.role; });
    if (legacy) return;
    const current = profile();
    const snfMarket = portal.role === "snf" && portal.snfMarket;
    const ourCriteria = snfMarket && view() === "our-criteria";
    $("app-title").textContent = ourCriteria ? "Our facility persona" :
      view() === "patient" && current ? patientName(current) : "Placement marketplace";
    const links = view() === "landing" ?
      (portal.role === "hospital" || portal.active ? `<a class="button button-ghost" href="${path("personas", portal.active ?? "SYN-001")}">Personas</a>` : "") :
      '<a class="button button-ghost" href="#">Referrals</a>';
    $("exchange-links").innerHTML = `${snfMarket && view() === "landing" ?
      '<a class="button button-link" href="#our-criteria">Our criteria</a>' :
      ourCriteria ? '<a class="button button-link" href="#">Marketplace</a>' : links}<a class="button button-ghost" href="/pitch">Pitch</a>`;
    const glance = $("exchange-glance");
    const patient = current?.exchange_patient ?? data?.patient;
    glance.innerHTML = "";
    $("glance-bar").hidden = view() === "personas" || ourCriteria;
    if (view() === "patient" && current && patient) {
      const status = statuses.find(([id]) => id === current.discharge_status);
      glance.innerHTML = `${tierPill(patient)}<span>${esc(patient.age ?? "Age missing")} · ${esc(patient.reason ?? "Reason missing")} ·
        ${esc(value(patient, "home_area") ?? "Home area missing")}</span>${status ? statePill(...status.slice(1)) : ""}
        <span class="next">${esc(patient.caregiver ?? "Caregiver not documented")} · ${esc(value(patient, "caregiver_language") ?? "Language not documented")}</span>`;
    } else if (snfMarket && view() === "landing") {
      glance.innerHTML = marketGlance(snfMarket, portal.profiles, portal.activeProfile());
    } else if (portal.role === "hospital" && view() === "landing") {
      const hero = portal.profiles.find((p) => p.referral?.hero && selectedCards(p).length);
      const waiting = portal.profiles.filter((p) => selectedCards(p).length).sort((a, b) => selectedCards(b).length - selectedCards(a).length);
      const first = hero ?? waiting[0];
      const count = waiting.reduce((sum, item) => sum + selectedCards(item).length, 0);
      const anchor = waiting.flatMap((p) => (p.placement_messages ?? []).map((item) => item.at).filter(Boolean)).sort().at(-1);
      const week = new Date(anchor ?? Date.now());
      week.setUTCDate(week.getUTCDate() - (week.getUTCDay() + 6) % 7);
      glance.innerHTML = `${pill(`Discharges · Week of ${day(week)}`, "", "clock")}
        ${statePill(`${count} ${count === 1 ? "plan waiting" : "plans waiting"} for your approval`, "needs_review")}
        <span class="next">${first ? `Agent: <a href="${path("patient", first.id)}">${selectedCards(first).length} ${selectedCards(first).length === 1 ? "plan" : "plans"} for ${esc(patientName(first))} ready to review</a>` :
          "Agent: No plans are waiting for approval."}</span>`;
    }
    $("glance-status").hidden = Boolean(glance.innerHTML) || view() === "personas" || ourCriteria;
  }

  function render() {
    const current = profile();
    if (view() === "patient") {
      if (!current) return '<p class="card empty">This referral is not in the current workspace.</p>';
      return portal.role === "snf" ? receivingScreen(current, data, portal.facilityName, portal.facility) :
        patientScreen(current, data, portal.facilityName, showExcluded);
    }
    if (view() === "personas" && portal.role === "snf" && !current?.assessment) {
      return '<p class="card empty">Choose an active referral in the receiving inbox first.</p>';
    }
    if (view() === "personas") return personaIndex(current, data, dictionary, ccn);
    return landing(portal.profiles, portal.facilityName);
  }

  function sheet(title, body, label, submit) {
    pending = submit;
    $("exchange-sheet-title").textContent = title;
    $("exchange-sheet-body").innerHTML = body;
    $("exchange-sheet-message").textContent = "";
    $("exchange-confirm").textContent = label ?? "";
    $("exchange-confirm").hidden = !label;
    dialog.showModal();
  }

  const noteField = (label, content = "") => `<label class="field">${label}
    <textarea class="textarea" name="note" rows="3" maxlength="2000" required>${esc(content)}</textarea></label>`;

  function decision(current, id, approve) {
    const offer = current.marketplace?.offers[id];
    if (!offer || offer.status !== "provisional") return;
    sheet(approve ? "Review placement approval" : "Decline proposed plan",
      `${planCard(offer.plan, portal.facilityName(id))}${approve ?
        `<section class="card"><h3>Facility fit</h3>${offerFit(current.fit_verdict[id])}</section>` : ""}${approve ?
        '<label class="field">Approving nurse name<input class="input" name="nurse" required maxlength="120"></label>' :
        noteField("Reason for declining (required)")}`, approve ? "Approve plan" : "Decline plan",
      async (fields) => {
        await portal.mutate(approve ? "approve-plan" : "deny-plan", {id: current.id, ccn: id, offer: offer.offer, revision: offer.revision,
          nurse: fields.get("nurse") ?? undefined, note: fields.get("note") ?? undefined});
        return approve ? "Plan approved. Placement recorded." : "Plan denied. Other offers remain open.";
      });
  }

  function send(current, withdraw = false) {
    sheet(withdraw ? "Withdraw open offers" : "Send a patient to the marketplace",
      `<div class="card"><p><strong>${esc(patientName(current))}</strong></p><p>${withdraw ?
        "Open offers will close. No placement will be recorded." :
        `Eligible recipients reporting an open bed: ${esc(current.marketplace_candidates.map(portal.facilityName).join(", "))}.
        A human must approve a receiving plan before placement is recorded.`}</p></div>`,
      withdraw ? "Withdraw offers" : "Send to marketplace", async () => {
        await portal.mutate(withdraw ? "withdraw-marketplace" : "send-marketplace", {id: current.id, offer: current.marketplace?.offer});
        return withdraw ? "Open offers withdrawn." : "Offers recorded for eligible SNFs.";
      });
  }

  function suggestion(current, action) {
    const target = action.target;
    if (action.kind === "approve_plan") return decision(current, target.ccn, true);
    if (action.kind === "send_marketplace") return send(current);
    if (["contact_facility", "ask_caregiver"].includes(action.kind)) {
      const contact = action.kind === "contact_facility";
      return sheet(action.title, `<div class="card"><p>${esc(target.draft)}</p>
        <p class="secondary">Draft only. Nothing is sent to the facility.</p>${evidence(action.evidence)}</div>`,
      contact ? "Log draft" : "Done", contact ? async () => {
        await portal.mutate("contact-facility", {id: current.id, suggestion: action.id});
        return "Draft logged. Nothing was sent.";
      } : () => "");
    }
    const item = target.ccn ? current.marketplace.offers[target.ccn].plan.adjustments[target.adjustment] :
      current.assessment.findings.tasks.find((item) => item.key === target.key);
    if (!item) return;
    const previous = target.ccn ? item.hospital_note ?? item.proposal : current.hospital_task_notes?.[target.key] ?? item.description;
    sheet(action.title, `<div class="card"><p>${esc(displayAnnotation(action.reason))}</p>${evidence(action.evidence)}</div>${noteField("Review or edit the plan note", previous)}`,
      "Record plan change", async (fields) => {
        await portal.mutate("update-plan", {id: current.id, ...target, previous, note: fields.get("note")});
        return "Plan note recorded. No placement or orders changed.";
      });
  }

  function click(event) {
    const button = event.target.closest("[data-exchange]");
    if (!button) return;
    const action = button.dataset.exchange;
    if (action === "choose") {
      const eligible = portal.profiles.filter((p) => p.discharge_status === "needs_new_discharge" && p.marketplace_candidates.length);
      return sheet("Choose a referral", eligible.length ? `<label class="field">Patient
        <select name="patient" class="select" required><option value="">Choose a patient</option>${eligible.map((p) =>
        `<option value="${esc(p.id)}">${esc(patientName(p))}</option>`).join("")}</select></label>` :
        '<p class="empty">No new referrals have an eligible facility with a reported open bed.</p>', eligible.length ? "Review referral" : "Done",
      (fields) => { if (fields.has("patient")) location.hash = path("patient", fields.get("patient")); return ""; });
    }
    const current = profile();
    if (!current) return;
    if (["approve", "deny"].includes(action)) return decision(current, button.dataset.ccn, action === "approve");
    if (["send", "withdraw"].includes(action)) return send(current, action === "withdraw");
    const item = current.next_actions.find((item) => item.id === button.dataset.suggestion);
    if (item) suggestion(current, item);
  }

  function change({target}) {
    if (target.id === "persona-facility") ccn = target.value;
    else if (target.matches("[data-exchange-excluded]")) showExcluded = target.checked;
    else return;
    portal.render();
    $(target.id)?.focus();
    if (target.matches("[data-exchange-excluded]")) document.querySelector("[data-exchange-excluded]")?.focus();
  }

  function mount() {
    dialog.addEventListener("cancel", (event) => { if ($("exchange-confirm").disabled) event.preventDefault(); });
    $("exchange-cancel").addEventListener("click", () => dialog.close());
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (!pending) return;
      const button = $("exchange-confirm"), cancel = $("exchange-cancel");
      button.disabled = cancel.disabled = true;
      $("exchange-sheet-message").textContent = "Recording your decision…";
      try {
        const before = location.hash;
        const message = await pending(new FormData(form));
        dialog.close();
        const perform = before !== location.hash && agentView() ? portal.performAgent : portal.perform;
        await perform(async () => { await portal.refresh(); return message; });
        $("profile")?.focus({preventScroll: true});
      } catch (error) {
        $("exchange-sheet-message").textContent = error.message;
      } finally {
        button.disabled = cancel.disabled = false;
      }
    });
  }

  function reset() {
    data = dictionary = loadedKey = ccn = undefined;
    showExcluded = false;
  }

  return {showing, agentView, chrome, load, render, mount, reset, events: {click, change}, legacy};
}
