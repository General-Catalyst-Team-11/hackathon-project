import {icon, STATES} from "/design/icons.js";
import {$, assessmentNotice, cms, esc, evidence, heading, labels, list, patientName, pill,
  placementLog, placementTier, planCard, riskProfile, visibleRisks, words} from "./portal-ui.js";

const dischargeStatuses = [
  ["needs_new_discharge", "Needs new discharge", "not_yet"],
  ["awaiting_snf_placement", "Awaiting SNF placement", "next"],
  ["tasks_pending_from_snf_nurse", "Tasks pending from SNF nurse", "needs_review"],
  ["placed_in_snf", "Placed in SNF", "confirmed"],
];
const reviewSteps = {extraction: "Extraction and quote verification", medication: "Medication reconciliation",
  interactions: "Interaction rules", monitoring: "Monitoring tier", facility: "Facility fit", ranking: "SNF ranking"};
const refreshDuration = 5000, reviewStepCount = Object.keys(reviewSteps).length;

export function createHospital(portal) {
  const {perform, mutate, refresh, render, switchTo, resetViews, sectionToggle} = portal;
  let refreshChecks = null;
  let hospitalChats = {};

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

  function roster(items) {
    if (!items.length) return '<p class="empty">No patients in this status.</p>';
    const {active, facilityName} = portal;
    return `<div class="roster group">${items.map((item) => {
      const accepted = item.receipt?.status === "accepted";
      const status = item.assigned ? facilityName(item.assigned) : "";
      return `<button type="button" class="row profile-link" data-open="${esc(item.id)}" aria-controls="patient-sidebar"${active === item.id ? ' aria-current="true"' : ""}>
        <span class="row-main"><strong class="row-title">${esc(patientName(item))}</strong><small class="row-sub">${esc(item.patient_id)} · ${esc(labels[item.stage])}</small></span>
        ${status ? pill(status, accepted ? "confirmed" : "review", accepted ? "check" : "clock") : ""}
        ${item.discharge_status === "awaiting_snf_placement" ? pill("Hospital review needed", "review", "clock") : ""}
        ${item.referral?.hero ? pill("Care-plan walkthrough", "suggested", "sparkle") : ""}
      </button>`;
    }).join("")}</div>`;
  }

  function hospital(profile) {
    const {profiles} = portal;
    const lastSynced = profiles.find((item) => item.patient_id === "SYN-001")?.epic_synced_at;
    const epic = `<section class="feed panel" aria-labelledby="epic-feed"><div><h2 id="epic-feed">Epic live feed · FHIR</h2>
        <p>Last synced: ${lastSynced ? `<time datetime="${esc(lastSynced)}">${esc(new Date(lastSynced).toLocaleString())}</time>` : "Not yet synced"}</p>
        </div><button class="button ${profile ? "button-outline" : "button-default"}" type="button" data-action="epic">${icon("reset")}Refresh</button></section>`;
    return `${heading("Hospital to skilled nursing", "Discharge workspace", "Track patient transfers from discharge review through SNF admission.")}
      <div class="landing-actions"><button class="button button-ghost" type="button" data-action="reset-demo">Reset demo</button></div>
      ${epic}
      <div class="hospital-layout${profile ? " has-sidebar" : ""}">
      <div class="discharge-board card">${dischargeStatuses.map(([key, label, state]) => {
        const items = profiles.filter((item) => item.discharge_status === key);
        return `${sectionToggle(`status-section ${key}`, `${label} ${pill(items.length, STATES[state].badge, STATES[state].icon)}`)}
          ${roster(items)}</details>`;
      }).join("")}</div>
      <aside id="patient-sidebar"${profile ? ' aria-labelledby="sidebar-title"' : " hidden"}>${profile ? `
        <div class="sidebar-bar"><strong id="sidebar-title">Patient actions</strong>
          <button class="button button-outline" type="button" data-action="close-sidebar">Close</button></div>
        ${hospitalProfile(profile)}` : ""}</aside></div>`;
  }

  function patientSummary(profile) {
    const {age, home_area, lives_with, languages, history} = profile.summary;
    return `${sectionToggle("patient-summary", "Patient summary", false)}
      <dl class="metrics">${[["Age", age], ["Home area", home_area], ["Lives with", lives_with],
        ["Languages", languages?.join(", ")], ["Medical history", history?.join(", ")]].map(([label, value]) =>
        `<div><dt>${label}</dt><dd>${esc(value || "Not reported")}</dd></div>`).join("")}</dl></details>`;
  }

  function hospitalProfile(profile) {
    const {facilityName} = portal;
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
      ${drafts.map(([ccn, offer], index) => planCard(offer.plan, facilityName(ccn), `<div class="plan-decisions">
        <label for="denial-${esc(ccn)}">Reason for denial (required to deny)</label>
        <textarea id="denial-${esc(ccn)}" class="textarea" maxlength="2000" rows="2"></textarea>
        <div class="agent-actions"><button class="button ${index ? "button-outline" : "button-default"}" type="button" data-action="approve-plan" data-ccn="${esc(ccn)}" data-offer="${esc(offer.offer)}">Approve plan</button>
        <button class="button button-outline" type="button" data-action="deny-plan" data-ccn="${esc(ccn)}" data-offer="${esc(offer.offer)}">Deny plan</button></div></div>`)).join("")}
      ${profile.receipt?.plan ? planCard(profile.receipt.plan, facilityName(profile.assigned)) : ""}
      ${placementLog(profile, facilityName)}
      ${riskProfile(profile, false, sectionToggle)}
      ${sectionToggle("placement", "SNF Placement")}
      ${placementTier(profile)}
      ${profile.assigned ? `<div class="notice card"><strong>Receiving facility: ${esc(facilityName(profile.assigned))}</strong><p>This profile is in the receiving SNF inbox. No real placement was changed.</p>
        ${profile.receipt?.status === "pending" ? `<button class="button button-outline" type="button" data-action="undo-assignment" data-ccn="${esc(profile.assigned)}" data-offer="${esc(profile.receipt.offer)}">Undo SNF selection</button>` : ""}
        <button class="button button-outline" type="button" data-action="receiving-inbox">Open receiving SNF inbox</button></div>` : pending.length || drafts.length ?
        `<section class="notice card"><h3>Marketplace offers</h3>${pending.length ? list(pending.map(([ccn]) => facilityName(ccn))) : "<p>No other offers are open.</p>"}
          ${drafts.length ? "" : '<button class="button button-outline" type="button" data-action="withdraw-marketplace">Withdraw marketplace offer</button>'}</section>` : `<section class="match">
        <h3>Eligible marketplace recipients</h3>
        ${candidates.length ? `<p>${candidates.length} eligible facilities will receive this offer. Placement is recorded only after the hospital approves a receiving facility’s plan.</p>` : "<p>No eligible recommended SNFs have a reported open bed.</p>"}
        ${assessment.recommendations.length ? `<div class="group">${assessment.recommendations.map(matchCard).join("")}</div>` : ""}
        <div class="action-bar chrome decision"><div class="container"><span class="hint">Offers do not reserve a bed or change orders.</span>
          <button class="button button-default" type="button" data-action="send-marketplace" ${candidates.length ? "" : "disabled"}>Send to SNF marketplace</button></div></div>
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
      <textarea class="textarea" id="hospital-note" maxlength="2000" rows="2">${esc(review?.note)}</textarea>
      <div class="agent-actions">
        ${[["accept", "Accept risk review"], ["why", "Ask why"], ["adjust", "Record adjustment"]].map(([decision, label]) =>
          `<button class="button button-outline" type="button" data-action="hospital-agent" data-decision="${decision}" data-key="${esc(risk.key)}">${label}</button>`).join("")}
        <button class="button button-outline" type="button" data-action="next-risk" data-key="${esc(risks[(index + 1) % risks.length].key)}">Next risk</button>
      </div>
    </section>`;
  }

  const completedChecks = () => Object.values(refreshChecks).filter((step) => step !== "running").length;

  function renderChecks() {
    $("refresh-checks").hidden = !refreshChecks;
    if (!refreshChecks) return;
    $("refresh-checks").innerHTML = `<h2>Assessment checks</h2>
      <progress class="progress" aria-label="Assessment checks" value="${completedChecks()}" max="${reviewStepCount}"></progress>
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
    portal.active = id;
    await refresh();
    return "Epic profile synced. Review risks before sending the marketplace offer.";
  }

  function click({target}) {
    const button = target.closest("button");
    if (!button) return;
    const {action, open} = button.dataset;
    if (open) {
      portal.active = open;
      render();
      $("profile")?.focus({preventScroll: true});
      return;
    }
    if (!action) return;
    if (action === "close-sidebar") {
      const previous = portal.active;
      portal.active = null;
      render();
      const row = $("workspace").querySelector(`[data-open="${CSS.escape(previous)}"]`);
      (row?.closest("details")?.open ? row : row?.closest("details")?.querySelector("summary"))?.focus();
      return;
    }
    if (action === "reset-demo" && !window.confirm("Restore the sample referrals and discard changes made during this demo?")) return;
    perform(async () => {
      const {active, activeProfile} = portal;
      if (action === "reset-demo") {
        await mutate(action);
        portal.active = null;
        resetViews();
        await refresh();
        return "Demo reset. Sample referrals restored.";
      }
      if (action === "approve-plan" || action === "deny-plan") {
        const {ccn, offer} = button.dataset;
        await mutate(action, {ccn, offer, note: action === "deny-plan" ? $(`denial-${ccn}`).value : undefined});
        await refresh();
        return action === "approve-plan" ? "Plan approved. Placement recorded." : "Plan denied. Other offers remain open.";
      }
      if (action === "receiving-inbox") return switchTo("snf", activeProfile()?.assigned);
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
      if (action === "reset-demo") document.querySelector(".page-title h1")?.focus();
      if (["epic", "send-marketplace", "withdraw-marketplace", "approve-plan", "deny-plan"].includes(action)) {
        $("profile")?.focus({preventScroll: true});
      }
    });
  }

  return {
    render: hospital,
    events: {click},
    beforeRender: () => ({patient: $("profile")?.dataset.patient, scroll: $("patient-sidebar")?.scrollTop}),
    afterRender(profile, {patient, scroll}) {
      if (profile?.id === patient && scroll) $("patient-sidebar").scrollTop = scroll;
      renderChecks();
    },
    leave() { $("refresh-checks").hidden = true; },
    reset() {
      refreshChecks = null;
      hospitalChats = {};
    },
  };
}
