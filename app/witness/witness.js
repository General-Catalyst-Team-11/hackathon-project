// Caregiver call (Handoff Witness) client. Synthetic data only. The server decides what counts; this page shows it.
import {icon, STATES} from "/design/icons.js";
import {withAgentThinking} from "/design/agent-thinking.js";

const $ = (id) => document.getElementById(id);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
let state = null, busy = false, playing = false, playStarted = 0, recognizer = null, picked = null, poll = null, voiceList = [];
let review = {accepted: new Set(), notDiscussed: new Set()};   // nurse decisions in the review sheet
let callStartedAt = null, timer = null;
let pendingTurns = 0;

// ---------------------------------------------------------------- server

async function api(url, body) {
  const res = await fetch(url, body ? {method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({...body, session: state?.session})} : {});
  const data = await res.json().catch(() => ({}));
  if (res.status === 409) { await load(); throw Error(data.error || "This call was reset."); }
  if (!res.ok) throw Error(data.error || `Request failed (${res.status}).`);
  return data;
}

async function load() {
  try {
    state = await api("/api/state");
    render();
    clearTimeout(poll);
    if (state.model_status === "warming") poll = setTimeout(load, 2000);
  } catch (e) {
    say(`Can't reach the call service. Start it with python3 -m app.witness.server, then reload. (${e.message})`, "critical");
  }
}

// ---------------------------------------------------------------- messages

function say(text, kind = "info") {
  const m = $("message");
  if (!text) { m.hidden = true; m.textContent = ""; return; }
  m.hidden = false;
  m.className = `alert ${kind}`;
  m.innerHTML = `${icon(kind === "critical" ? "alert" : kind === "review" ? "alert" : "info")}<span>${esc(text)}</span>`;
}
let toastTimer = null;
function toast(text) {
  $("toast").textContent = text;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { $("toast").textContent = ""; }, 3500);
}

// ---------------------------------------------------------------- derived state

const items = () => state.items;
const live = () => state.transcript.length > 0 && !state.finalized;
const covered = () => items().filter((i) => i.covered).length;
const needsReview = () => items().filter((i) => i.status === "needs_review");
function nextItem() {
  if (!live() && !playing) return null;
  return items().find((i) => !i.covered) || null;
}
const nextLabel = () => (playing || recognizer ? "Next" : "Not yet covered");
function phase() {
  if (state.finalized) return "saved";
  if (playing) return "calling";
  if (state.transcript.length) return "ended";
  return "ready";
}

// ---------------------------------------------------------------- render

function highlight(text, quotes) {
  const spans = [];
  for (const q of quotes) { const at = text.indexOf(q); if (q && at >= 0) spans.push([at, at + q.length]); }
  spans.sort((a, b) => a[0] - b[0]);
  let out = "", pos = 0;
  for (const [s, e] of spans) {
    if (s < pos) continue;
    out += esc(text.slice(pos, s)) + `<mark>${esc(text.slice(s, e))}</mark>`;
    pos = e;
  }
  return out + esc(text.slice(pos));
}

function renderChrome() {
  const p = phase();
  const n = items().length, c = covered(), r = needsReview().length;
  const chip = $("call-chip");
  const lang = state.caregiver?.preferred_language || "Spanish";
  if (p === "calling") { chip.className = "badge live"; chip.innerHTML = `<span class="dot"></span>Live · ${esc(lang)} <span class="tabular" id="clock"></span>`; tick(); }
  else if (p === "ended") { chip.className = "badge"; chip.innerHTML = `${icon("phone")}Call ended · ${esc(lang)}`; }
  else if (p === "saved") { chip.className = "badge confirmed"; chip.innerHTML = `${icon("check-circle-fill")}Saved to demo chart`; }
  else { chip.className = "badge"; chip.innerHTML = `${icon("phone")}Ready · ${esc(lang)}`; }
  const shown = state.finalized ? items().filter((i) => i.status === "confirmed").length : c;
  $("coverage-bar").style.setProperty("--value", n ? shown / n : 0);
  $("coverage-label").textContent = `${shown} of ${n} ${state.finalized ? "confirmed" : "covered"}`;
  $("coverage").setAttribute("aria-valuemax", n); $("coverage").setAttribute("aria-valuenow", shown);
  $("coverage").setAttribute("aria-valuetext", `${shown} of ${n} talking points ${state.finalized ? "confirmed" : "covered"}`);
  const rp = $("review-pill");
  rp.hidden = !r || Boolean(state.finalized);
  rp.innerHTML = `${icon("dot-fill")}${r} need${r === 1 ? "s" : ""} review`;
  const nx = nextItem();
  $("next").innerHTML = nx ? `${nextLabel()}: <button type="button" data-goto="${esc(nx.id)}">${esc(nx.label)}</button>` : "";

  const pill = $("model-pill");
  const fallback = state.stats.last?.mode === "keyword fallback";
  const st = fallback ? "fallback" : state.model_status;
  pill.className = `badge ${{ready: "confirmed", warming: "review", offline: "critical", fallback: "review"}[st] || ""}`;
  pill.innerHTML = `${icon(st === "ready" ? "shield" : st === "offline" ? "alert" : "clock")}<span class="badge-text">${
    {ready: "On-device model ready", warming: "Model warming up", offline: "Model offline", fallback: "Keyword fallback", unknown: "Checking model"}[st] || st}</span>`;
  const sel = $("model");
  if (document.activeElement !== sel) {
    const names = state.models.length ? state.models : [state.model];
    sel.innerHTML = names.map((m) => `<option ${m === state.model ? "selected" : ""}>${esc(m)}</option>`).join("");
  }
  sel.disabled = busy || playing || state.transcript.length > 0;
}

function renderHero() {
  const p = state.patient, cg = state.caregiver;
  $("context").textContent = `${state.stage_label} · ${p.name}, ${p.age}`;
  $("title").textContent = cg ? `Call ${cg.name.split(" ")[0]} about today's changes` : "Call about today's changes";
  $("who").textContent = cg ? `${cg.name}, ${cg.relationship.toLowerCase()}, prefers ${cg.preferred_language}. ${cg.distance || ""}` : "";
}

function renderPrep() {
  const picks = state.findings.filter((f) => items().some((i) => i.finding === f.id));
  if (!picked) picked = new Set(state.brief?.findings || picks.map((f) => f.id));
  const words = (t) => t.replaceAll("_", " ");
  $("finding-picks").innerHTML = `<legend class="t-subhead secondary">Findings to restate</legend>` + picks.map((f) =>
    `<label class="pick"><input type="checkbox" value="${esc(f.id)}" ${picked.has(f.id) ? "checked" : ""}>
      <span><strong>${esc(f.id)}</strong> ${esc(words(f.type))}</span></label>`).join("");
  const b = state.brief;
  $("make-brief").innerHTML = `${icon("sparkle")}${b ? "Redraft talking points" : "Draft talking points"}`;
  $("make-brief").disabled = busy || playing || Boolean(state.finalized);
  $("prep-sub").textContent = b ? `${b.points.length} talking points drafted${b.replaced ? `, ${b.replaced} rewritten by a code check` : ""}. Review before calling.`
    : "Draft talking points in Spanish and English";
  if (!b) { $("brief").innerHTML = ""; return; }
  const label = (id) => items().find((i) => i.id === id)?.label || id;
  const li = (es, en, src) => `<li><p class="es" lang="es">${esc(es)}</p><p class="en">${esc(en)}</p>${src ? `<p class="src">${src}</p>` : ""}</li>`;
  $("brief").innerHTML = li(b.opening[0], b.opening[1]) +
    b.points.map((p) => li(p.es, p.en, `For: ${esc(label(p.item_id))} · ${p.source?.startsWith("model") ? "Assistant draft" :
      p.source === "fixed question" ? "Standard question" : "Standard script"}`)).join("") + li(b.closing[0], b.closing[1]) +
    `<li class="note t-footnote secondary">Draft. The Spanish needs a fluent speaker's review. ${b.stats ? `Drafted on-device in ${(b.stats.ms / 1000).toFixed(1)} s.` : "Drafted from templates."}</li>`;
}

function renderTranscript() {
  const quotesByTurn = {};
  for (const i of items()) if (i.covered) (quotesByTurn[i.covered.turn] ||= []).push(i.covered.quote);
  const statsByTurn = Object.fromEntries((state.turn_stats || []).map((x) => [x.turn, x]));
  const labels = state.script.speakers;
  const list = $("transcript");
  const nearBottom = list.getBoundingClientRect().bottom <= window.innerHeight + 200;
  list.innerHTML = state.transcript.map((t) => {
    const s = statsByTurn[t.n];
    const who = t.speaker === "nurse" ? "Nurse" : "Caregiver";
    const timing = s?.ms != null ? `checked in ${(s.ms / 1000).toFixed(1)} s` : s?.mode === "keyword fallback" ? "keyword fallback" : "";
    return `<li class="line ${esc(t.speaker)}"><p class="meta"><span class="who">${who}</span><span>${esc(labels[t.speaker].label.split(",")[0])}</span><span class="tabular">${timing}</span></p>
      <p class="bubble" lang="es">${highlight(t.text, quotesByTurn[t.n] || [])}</p>
      ${t.gloss_en ? `<p class="translation" lang="en"><span class="tag">EN</span>Machine translation, unreviewed: ${esc(t.gloss_en)}</p>` : ""}</li>`;
  }).join("");
  const empty = $("call-empty");
  empty.hidden = state.transcript.length > 0;
  empty.innerHTML = `${icon("phone")}<h3>No call yet</h3><p class="t-subhead">Start the scripted call below, or add lines yourself. Each line is checked on this machine as it's spoken.</p>`;
  if (nearBottom && state.transcript.length && playing) list.lastElementChild?.scrollIntoView({block: "nearest", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth"});
  $("mic").innerHTML = `${icon("mic")}${recognizer ? "Stop listening" : "Use microphone"}`;
  $("add-chev").innerHTML = icon("chevron-right");
  for (const el of [...$("typed").elements, $("mic"), ...document.querySelectorAll('[name="speaker"]')]) el.disabled = busy || playing || Boolean(state.finalized);
  if (recognizer) $("mic").disabled = false;
}

function renderChecklist() {
  const nx = nextItem();
  $("check-count").textContent = `${covered()} of ${items().length}`;
  $("items").innerHTML = items().map((i) => {
    let st = i.status;
    if (st === "not_yet" && nx && nx.id === i.id) st = "next";
    if (st === "not_yet" && state.transcript.length && !playing && !state.finalized) st = "not_yet";
    const meta = STATES[st];
    return `<li class="check-item" id="item-${esc(i.id)}" data-state="${st}">
      <span class="state-icon">${icon(meta.icon)}</span>
      <div><p class="label">${esc(i.label)}</p><p class="state">${esc(meta.word)}</p></div>
      ${i.covered ? `<p class="quote" lang="es">“${esc(i.covered.quote)}”</p>` : ""}</li>`;
  }).join("");
  const r = needsReview().length;
  $("check-foot").textContent = state.finalized ? "Saved. Items you marked not discussed stay open for follow-up."
    : r ? `${r} item${r === 1 ? "" : "s"} need${r === 1 ? "s" : ""} your review before saving.` : "Items fill in as they come up, in any order. Nothing is saved until you review.";
  const last = [...(state.turn_stats || [])].reverse().find((x) => x.ms != null) || {};
  const real = state.decisions.filter((d) => d.reason !== "Item already covered");
  const cell = (k, v) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`;
  $("hud").innerHTML = cell("Last check", last.ms != null ? `${(last.ms / 1000).toFixed(1)} s` : "–") +
    cell("Speed", last.tokens_per_s ? `${last.tokens_per_s} tok/s` : "–") +
    cell("Quotes verified", state.stats.verified) + cell("Rejected by rules", state.stats.rejected);
}

function renderActions() {
  const p = phase(), button = $("primary");
  const hints = {
    ready: "Draft the talking points, then start the call.",
    calling: "Talk naturally. Points fill in as they come up.",
    ended: needsReview().length ? `${needsReview().length} item(s) need your review before saving.` : "Review the suggestions, then save to the chart.",
    saved: "Saved. Open items stay with the clinician.",
  };
  $("hint").textContent = hints[p];
  const labels = {ready: [icon("play") + "Start scripted call", "button-default"], calling: [icon("stop") + "Stop", "button-secondary"],
    ended: [icon("doc") + "Review and save", "button-default"], saved: [icon("reset") + "Start a new call", "button-secondary"]};
  button.innerHTML = labels[p][0];
  button.className = `button ${labels[p][1]} button-pill button-lg`;
  button.disabled = !playing && (busy || pendingTurns > 0);
  $("reset-call").disabled = busy;
  $("reset-call").hidden = p === "saved" || (p === "ready" && !state.brief);
}

function renderResult() {
  const f = state.finalized, el = $("result");
  el.hidden = !f;
  if (!f) { el.innerHTML = ""; return; }
  const tb = f.diff.tier.before, ta = f.diff.tier.after;
  const li = (x) => `<li>${esc(x)}</li>`;
  el.innerHTML = `<div class="result-head">${icon("check-circle-fill")}<div><h2 id="result-h" class="t-title2">Saved to the demo chart</h2>
      <p class="t-subhead secondary">${esc(f.document.id)} · ${esc(f.approved_by)} · ${new Date(f.approved_at).toLocaleTimeString([], {hour: "numeric", minute: "2-digit"})} · ${esc(f.language_access)}</p></div></div>
    <div class="compare">
      <div><h3>Before the call</h3><ul>
        ${f.diff.resolved.map((r) => li(`${r.id} ${r.type.replaceAll("_", " ")} (${r.severity})`)).join("")}
        ${li(tb.blocked_by.length ? `Move to Tier ${tb.tier} blocked by ${tb.blocked_by.join(", ")}` : `Tier ${tb.tier}`)}
        ${tb.missing.map((m) => li(`Missing: ${m}`)).join("")}</ul></div>
      <div class="after"><h3>After the call</h3><ul>
        ${f.diff.resolved.map((r) => li(`${r.id} resolved`)).join("")}
        ${f.diff.changed.map((r) => li(`${r.id}: ${r.cleared_rule_ids.length ? `${r.cleared_rule_ids.length} concern(s) cleared. ` : ""}Still open: ${r.explanation}`)).join("")}
        ${!f.diff.resolved.length && !f.diff.changed.length ? li("No findings resolved") : ""}
        ${li(ta.blocked_by.length ? `Still blocked by ${ta.blocked_by.join(", ")}. Tier ${ta.allowed_tier} remains the allowed setting.` : "No remaining step-down blockers")}
        ${ta.missing.length ? ta.missing.map((m) => li(`Still missing: ${m}`)).join("") : li("Caregiver supervision confirmed by the nurse")}
        ${f.diff.added.map((r) => li(`New: ${r.id} ${r.type}`)).join("")}</ul></div>
    </div>
    <div class="still"><h3>${icon("alert")}Still needs a clinician before any tier change</h3><ul>${f.open_items.map(li).join("") || li("Nothing listed")}</ul></div>
    <p class="t-footnote secondary">${f.facts_added} quote(s) were verified against the call before saving to the demo chart. The original chart was not changed.</p>`;
}

function render() {
  renderHero(); renderChrome(); renderPrep(); renderTranscript(); renderChecklist(); renderActions(); renderResult();
  $("prep").open = !state.transcript.length;
}

function tick() {
  clearInterval(timer);
  const draw = () => { const c = $("clock"); if (!c || !callStartedAt) return;
    const s = Math.floor((Date.now() - callStartedAt) / 1000); c.textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };
  draw(); timer = setInterval(draw, 1000);
}

// ---------------------------------------------------------------- review sheet (approve and save)

function evidenceRow(i) {
  const c = i.covered, t = state.transcript.find((x) => x.n === c.turn);
  const st = i.status;
  const match = c.repaired ? "The model quoted another sentence; the rule used the sentence that names this point. Check it."
    : c.mode === "keyword fallback" ? "Found by keyword match while the model was offline. Check it." : "Exact quote from the call.";
  const acc = review.accepted.has(i.id), nd = review.notDiscussed.has(i.id);
  return `<div class="evidence" data-state="${st}">
    <div class="spread"><p class="t-headline">${esc(i.label)}</p>
      <span class="badge ${nd ? "" : st === "needs_review" && !acc ? "review" : "suggested"}">${icon(nd ? "dash" : st === "needs_review" && !acc ? "dot-fill" : "ring-dashed")}${
        nd ? "Not discussed" : st === "needs_review" && !acc ? "Needs your review" : acc ? "Accepted" : "Suggested"}</span></div>
    <p class="q" lang="es">“${esc(c.quote)}”</p>
    ${t?.gloss_en ? `<p class="tr" lang="en"><span class="tag">EN</span> Machine translation: ${esc(t.gloss_en)}</p>` : ""}
    <p class="src">${t?.speaker === "caregiver" ? "Caregiver" : "Nurse"} · line ${c.turn} · ${esc(match)}</p>
    <div class="actions">
      ${st === "needs_review" ? `<button type="button" class="button button-sm ${acc ? "button-default" : "button-outline"}" data-accept="${esc(i.id)}" aria-pressed="${acc}">${icon("check")}Accept</button>` : ""}
      <button type="button" class="button button-sm button-secondary" data-nd="${esc(i.id)}" aria-pressed="${nd}">${nd ? "Undo" : "Mark not discussed"}</button>
    </div></div>`;
}

function renderSheet(phaseOverride) {
  const d = $("review"), f = state.finalized;
  if (f) {
    d.innerHTML = `<div class="sheet-header"><span></span><h2 id="review-title">Saved</h2><button type="button" class="button button-ghost" data-close>Done</button></div>
      <div class="sheet-content"><div class="empty compact">${icon("check-circle-fill")}<h3 class="t-title2">Saved to the demo chart</h3>
      <p class="t-subhead">${f.facts_added} point(s) recorded as ${esc(f.document.id)}. ${f.open_items.length} item(s) still need a clinician.</p></div></div>
      <div class="sheet-footer"><button type="button" class="button button-default button-lg" data-close>Done</button></div>`;
    d.querySelector(".empty .icon").style.color = "var(--status-confirmed)";
    return;
  }
  const cov = items().filter((i) => i.covered);
  const nr = cov.filter((i) => i.status === "needs_review"), sug = cov.filter((i) => i.status === "suggested");
  const missing = items().filter((i) => !i.covered);
  const unresolved = nr.filter((i) => !review.accepted.has(i.id) && !review.notDiscussed.has(i.id));
  const lang = d.querySelector('input[name="lang-access"]:checked')?.value || "";
  const name = d.querySelector("#approver")?.value || "";
  const supChecked = d.querySelector("#sup-confirmed")?.checked || false;
  const supCovered = Boolean(items().find((i) => i.id === "supervision")?.covered) && !review.notDiscussed.has("supervision");
  const why = unresolved.length ? `Review ${unresolved.length} item${unresolved.length === 1 ? "" : "s"} marked Needs your review.`
    : !lang ? "Choose how language access was provided." : !name.trim() ? "Enter your name to sign." : "";
  const ready = !why;
  const opts = state.language_access_options || {};
  const cg = state.caregiver;
  const dur = state.transcript.length;
  d.innerHTML = `<div class="sheet-header"><button type="button" class="button button-ghost" data-close>Cancel</button>
      <h2 id="review-title">Review before saving</h2><span></span></div>
    <div class="sheet-content">
      <p class="sheet-summary">${esc(state.patient.name)} · ${esc(state.stage_label)} · call with ${esc(cg?.name || "caregiver")} · ${dur} lines</p>
      <div class="stats">
        <div class="stat"><span class="n">${sug.length + nr.filter((i) => review.accepted.has(i.id)).length}</span><span class="k">${icon("ring-dashed")}Ready to confirm</span></div>
        <div class="stat review"><span class="n">${unresolved.length}</span><span class="k">${icon("dot-fill")}Needs your review</span></div>
        <div class="stat"><span class="n">${missing.length + review.notDiscussed.size}</span><span class="k">${icon("dash")}Not discussed</span></div>
      </div>
      ${nr.length ? `<div><p class="group-header">Needs your review</p><div class="group">${nr.map(evidenceRow).join("")}</div></div>` : ""}
      ${sug.length ? `<div><p class="group-header">Suggested from the call, quote verified</p><div class="group">${sug.map(evidenceRow).join("")}</div></div>` : ""}
      ${missing.length ? `<div><p class="group-header">Not discussed</p><div class="group">${missing.map((i) =>
        `<div class="row">${icon("dash")}<div class="row-main"><p class="row-title">${esc(i.label)}</p><p class="row-sub">Stays open for follow-up</p></div></div>`).join("")}</div></div>` : ""}
      <div><p class="group-header">Language access</p>
        <fieldset class="radio-group full"><legend>Language access on this call</legend>
          ${Object.entries(opts).map(([k, v]) => `<label><input type="radio" name="lang-access" value="${esc(k)}" ${k === lang ? "checked" : ""}><span>${esc(v)}</span></label>`).join("")}
        </fieldset></div>
      ${supCovered ? `<div><p class="group-header">Caregiver supervision</p><div class="group"><div class="row">
          <label class="row-main" for="sup-confirmed"><span class="row-title">I confirmed the days and hours she'll stay</span>
          <span class="row-sub block">Leave off to record it as reported by the caregiver only.</span></label>
          <input type="checkbox" class="switch" id="sup-confirmed" ${supChecked ? "checked" : ""}></div></div></div>` : ""}
      <div class="field"><label for="approver">Your name</label><input id="approver" class="input" autocomplete="name" maxlength="80" value="${esc(name)}" placeholder="Ana Torres (synthetic)"></div>
      <p class="attest">You are the author of record. Suggestions aren't chart content until you save.</p>
    </div>
    <div class="sheet-footer">
      <button type="button" class="button button-default button-lg" id="save" ${ready && !busy ? "" : "disabled"}>${busy ? '<span class="spinner"></span>Saving…' : `${icon("doc")}Save to chart`}</button>
      <p class="why" role="status">${esc(why)}</p>
    </div>`;
}

function openSheet() {
  if (pendingTurns) return;
  review = {accepted: new Set(), notDiscussed: new Set()};
  renderSheet();
  $("review").showModal();
  $("review").querySelector("[data-close]")?.focus();
}

$("review").addEventListener("click", async (e) => {
  const t = e.target.closest("button");
  if (!t) return;
  if (t.hasAttribute("data-close")) { $("review").close(); return; }
  if (t.dataset.accept) { const id = t.dataset.accept; review.notDiscussed.delete(id); review.accepted.has(id) ? review.accepted.delete(id) : review.accepted.add(id); return rerenderSheet(t); }
  if (t.dataset.nd) { const id = t.dataset.nd; review.accepted.delete(id); review.notDiscussed.has(id) ? review.notDiscussed.delete(id) : review.notDiscussed.add(id); return rerenderSheet(t); }
  if (t.id === "save") await save();
});
$("review").addEventListener("input", (e) => { if (e.target.id === "approver") updateSaveOnly(); });
$("review").addEventListener("change", (e) => { if (e.target.name === "lang-access" || e.target.id === "sup-confirmed") rerenderSheet(e.target); });
$("review").addEventListener("cancel", (e) => { if (busy) e.preventDefault(); });
// No implicit submit: Enter in the name field never saves.
$("review").addEventListener("keydown", (e) => { if (e.key === "Enter" && e.target.id === "approver") e.preventDefault(); });

function rerenderSheet(focusEl) {
  const key = focusEl?.dataset?.accept ? `[data-accept="${focusEl.dataset.accept}"]` : focusEl?.dataset?.nd ? `[data-nd="${focusEl.dataset.nd}"]`
    : focusEl?.id ? `#${focusEl.id}` : focusEl?.name ? `input[name="${focusEl.name}"]:checked` : null;
  const scroll = $("review").querySelector(".sheet-content")?.scrollTop;
  renderSheet();
  if (scroll != null) $("review").querySelector(".sheet-content").scrollTop = scroll;
  if (key) $("review").querySelector(key)?.focus();
}
function updateSaveOnly() {
  const d = $("review");
  const name = d.querySelector("#approver").value.trim();
  const lang = d.querySelector('input[name="lang-access"]:checked');
  const unresolved = needsReview().filter((i) => !review.accepted.has(i.id) && !review.notDiscussed.has(i.id)).length;
  const why = unresolved ? `Review ${unresolved} item(s) marked Needs your review.` : !lang ? "Choose how language access was provided." : !name ? "Enter your name to sign." : "";
  d.querySelector("#save").disabled = Boolean(why) || busy;
  d.querySelector(".why").textContent = why;
}

async function save() {
  if (pendingTurns) return;
  const d = $("review");
  const body = {approved: true, approver: d.querySelector("#approver").value.trim(),
    language_access: d.querySelector('input[name="lang-access"]:checked')?.value,
    supervision_confirmed: d.querySelector("#sup-confirmed")?.checked || false,
    accepted: [...review.accepted], not_discussed: [...review.notDiscussed]};
  busy = true; renderSheet();
  const keep = {lang: body.language_access, name: body.approver, sup: body.supervision_confirmed};
  try {
    await api("/api/finalize", body);
    stopMic();
    state = await api("/api/state");
    busy = false; render(); renderSheet();
    d.querySelector("[data-close]")?.focus();
    toast("Saved to the demo chart. The rules engine reran on the updated record.");
  } catch (e) {
    busy = false; renderSheet();
    d.querySelector(`input[name="lang-access"][value="${keep.lang}"]`)?.click();
    d.querySelector("#approver").value = keep.name;
    if (d.querySelector("#sup-confirmed")) d.querySelector("#sup-confirmed").checked = keep.sup;
    updateSaveOnly();
    d.querySelector(".why").textContent = `Couldn't save: ${e.message}`;
  }
}

// ---------------------------------------------------------------- actions

async function act(work, loading) {
  if (busy) { toast("Wait for the current step to finish."); return; }
  const trigger = document.activeElement;
  busy = true; if (loading) say(loading); render();
  try { const msg = await work(); say(""); if (msg) toast(msg); }
  catch (e) { say(e.message, "critical"); }
  finally {
    busy = false; await load();
    if (trigger && document.contains(trigger) && !trigger.disabled) trigger.focus();
  }
}

async function sendTurn(who, text, input) {
  pendingTurns++;
  renderActions();
  try {
    return await checkTurn(who, text, input);
  } finally {
    pendingTurns--;
    renderActions();
  }
}

async function checkTurn(who, text, input) {
  const send = async () => {
    const result = await api("/api/turn", {speaker: who, text, input});
    return [result, await api("/api/state")];
  };
  const [res, current] = await (items().some((item) => item.status === "not_yet")
    ? withAgentThinking($("transcript"), $("turn-thinking"), send, {lock: false}) : send());
  if (current.session !== state.session || current.transcript.length < state.transcript.length) return res;
  state = current;
  render();
  const got = res.decisions.filter((d) => d.accepted).map((d) => items().find((i) => i.id === d.item_id)?.label);
  if (got.length) toast(`Covered: ${got.join("; ")}`);
  return res;
}

function loadVoices() { if ("speechSynthesis" in window) voiceList = speechSynthesis.getVoices().filter((v) => v.lang.toLowerCase().startsWith("es")); }
function pickVoice(who) {
  const local = voiceList.filter((v) => v.localService);
  const pool = local.length ? local : voiceList;
  return pool[who === "nurse" ? 0 : Math.min(1, pool.length - 1)];
}
function speak(text, who) {
  if (!$("voice").checked || !("speechSynthesis" in window)) return Promise.resolve();
  return new Promise((resolve) => {
    const u = new SpeechSynthesisUtterance(text);
    const v = pickVoice(who);
    if (v) { u.voice = v; u.lang = v.lang; } else u.lang = "es-MX";
    u.rate = 1.05; u.pitch = who === "nurse" ? 1 : 1.15;
    let done = false;
    const finish = () => { if (done) return; done = true; clearTimeout(t); resolve(); };
    const t = setTimeout(() => { speechSynthesis.cancel(); finish(); }, Math.max(4000, text.length * 85));
    u.onend = finish; u.onerror = finish;
    speechSynthesis.speak(u);
  });
}

async function playScript() {
  stopMic();
  playing = true; playStarted = Date.now(); callStartedAt = Date.now();
  say(""); render();
  try {
    for (const t of state.script.turns) {
      if (!playing) break;
      await Promise.all([speak(t.text, t.speaker), sendTurn(t.speaker, t.text, "scripted")]);
      await new Promise((r) => setTimeout(r, 300));
    }
    if (playing) toast("Call ended. Review the suggestions, then save.");
  } catch (e) { say(e.message, "critical"); }
  finally { playing = false; clearInterval(timer); speechSynthesis?.cancel(); render(); }
}

function stopPlayback() {
  if (Date.now() - playStarted < 800) return;
  playing = false; speechSynthesis?.cancel(); toast("Stopping after the current line."); render();
}

function speaker() { return document.querySelector('input[name="speaker"]:checked')?.value || "nurse"; }
function setSpeaker(who) { const r = document.querySelector(`input[name="speaker"][value="${who}"]`); if (r) r.checked = true; }

function stopMic() {
  if (!recognizer) return;
  const r = recognizer; recognizer = null;
  r.onend = null; r.stop();
  $("mic").setAttribute("aria-pressed", "false");
  if (state) render();
}

function toggleMic() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) { say("Speech recognition isn't available in this browser. Use Chrome, or type lines instead.", "review"); return; }
  if (recognizer) { stopMic(); toast("Microphone off."); return; }
  const r = new SR();
  recognizer = r;
  r.lang = $("lang").value; r.continuous = true; r.interimResults = false;
  r.onresult = (e) => {
    const res = e.results[e.results.length - 1];
    const text = res[0].transcript.trim();
    if (res.isFinal && text && !state.finalized && !$("review").open) sendTurn(speaker(), text, "mic").catch((err) => say(err.message, "critical"));
  };
  r.onerror = (e) => {
    say(`Microphone: ${e.error}. You can type lines instead.`, "review");
    if (["not-allowed", "service-not-allowed", "audio-capture"].includes(e.error)) stopMic();
  };
  r.onend = () => { if (recognizer === r) r.start(); };
  r.start();
  $("mic").setAttribute("aria-pressed", "true");
  callStartedAt ||= Date.now();
  toast("Listening. Press N or C to switch speaker.");
  render();
}

// ---------------------------------------------------------------- wiring

$("primary").addEventListener("click", (e) => {
  if (e.detail > 1) return;   // ignore the second click of a double click
  const p = phase();
  if (p === "ready") playScript();
  else if (p === "calling") stopPlayback();
  else if (p === "ended") openSheet();
  else if (p === "saved") resetCall();
});
$("reset-call").addEventListener("click", resetCall);
function resetCall() {
  act(async () => {
    stopMic(); playing = false; speechSynthesis?.cancel(); callStartedAt = null; picked = null;
    if ($("review").open) $("review").close();
    await api("/api/reset", {}); return "Ready for a new call.";
  });
}
$("make-brief").addEventListener("click", () => act(async () => {
  await withAgentThinking($("main"), $("brief-thinking"), () => api("/api/brief", {findings: [...picked]}));
  return "Talking points drafted. Review them before calling.";
}));
$("finding-picks").addEventListener("change", (e) => {
  if (e.target.type === "checkbox") e.target.checked ? picked.add(e.target.value) : picked.delete(e.target.value);
});
$("typed").addEventListener("submit", (e) => {
  e.preventDefault();
  const text = $("typed-text").value.trim();
  if (!text) { say("Type what was said, then check the line.", "review"); return; }
  act(async () => { callStartedAt ||= Date.now(); await sendTurn(speaker(), text, "typed"); $("typed-text").value = ""; }, "");
});
$("mic").addEventListener("click", toggleMic);
$("lang").addEventListener("change", () => { if (recognizer) { recognizer.lang = $("lang").value; recognizer.stop(); } });
document.addEventListener("keydown", (e) => {
  if (!recognizer || e.target.matches("input, select, textarea") || e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key === "n" || e.key === "N") setSpeaker("nurse");
  if (e.key === "c" || e.key === "C") setSpeaker("caregiver");
});
$("next").addEventListener("click", (e) => {
  const id = e.target.closest("[data-goto]")?.dataset.goto;
  if (id) $(`item-${id}`)?.scrollIntoView({block: "center", behavior: "smooth"});
});
$("model").addEventListener("change", (e) => act(async () => {
  await api("/api/model", {model: e.target.value}); return `Switched to ${e.target.value}. Warming up.`;
}, "Switching model."));

// Display preferences (per viewer convenience; safe if storage is unavailable).
const prefs = {contrast: ["pref-contrast", "data-contrast", "more"], transparency: ["pref-transparency", "data-transparency", "reduced"], motion: ["pref-motion", "data-motion", "reduced"]};
for (const [key, [id, attr, on]] of Object.entries(prefs)) {
  let saved = null;
  try { saved = localStorage.getItem(`pref-${key}`); } catch { /* storage unavailable */ }
  if (saved === "1") { $(id).checked = true; document.documentElement.setAttribute(attr, on); }
  $(id).addEventListener("change", (e) => {
    e.target.checked ? document.documentElement.setAttribute(attr, on) : document.documentElement.removeAttribute(attr);
    try { localStorage.setItem(`pref-${key}`, e.target.checked ? "1" : "0"); } catch { /* ignore */ }
  });
}
document.addEventListener("click", (e) => { if (!e.target.closest("#settings")) $("settings").open = false; });

$("mark").innerHTML = icon("phone");
$("settings-btn").innerHTML = icon("sliders");
$("cap-icon").innerHTML = icon("sparkle");
$("prep-chev").innerHTML = icon("chevron-right");
if ("speechSynthesis" in window) { loadVoices(); speechSynthesis.onvoiceschanged = loadVoices; }
load();
