import {periodLabel} from "/design/source-labels.js";
import {$, assessmentNotice, capturePatientSidebar, closePatientSidebar, cms, displayAnnotation, esc, evidence, heading, labels, list,
  patientLayout, patientName, pill, placementLog, placementTier, planCard, restorePatientSidebar, riskProfile,
  statusBoard, tierLabel, visibleRisks, words} from "./portal-ui.js";
import {evaluation, facilityScreen, marketLanding, rankMarket, settingsForm} from "./snf-market.js";
import {withAgentThinking} from "/design/agent-thinking.js";

const offerLabels = {accepted: "Accepted", provisional: "Hospital decision pending",
  plan_denied: "Plan denied by hospital", placed_elsewhere: "Placed elsewhere", withdrawn: "Withdrawn", rejected: "Rejected"};
const draftFields = {
  "reject-transfer": "rejection-note",
  "draft-call": "risk-synthesis",
  "amend-plan": "amendment-note",
  "draft-plan": "snf-draft-reason",
  "send-plan": "snf-draft-reason",
};
const receiptActions = ["reject-transfer", "draft-call", "finish-call", "amend-plan"];
const actionError = (action) => `<p class="receiving-error" id="${action}-error" role="alert"></p>`;
const receivingSections = [
  ["needs-review", "Needs review", "needs_review"],
  ["awaiting-approval", "Plan proposed · Awaiting hospital approval", "next"],
  ["admitted", "Admitted", "confirmed"],
  ["closed", "Declined/closed", "not_discussed"],
];
const receiptSection = ({receipt}) => ({
  pending: "needs-review", provisional: "awaiting-approval", accepted: "admitted",
})[receipt?.status] ?? "closed";

export function createSnf(portal) {
  const {perform, mutate, refresh, switchTo, activeProfile, facilityName, sectionToggle} = portal;
  const snfGuides = new Set();
  const snfDrafts = new Map();
  let filter = "best", focusBeds = false;
  const draftKey = (profile) => `${portal.facility}:${profile.receipt.offer || profile.id}`;
  const draftValue = (profile, field, fallback = "") => snfDrafts.get(draftKey(profile))?.[field] ?? fallback;
  const transferSheet = $("transfer-sheet");
  const pause = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  function thinkingContext(profile) {
    const sp = portal.snfProfile;
    const fac = facilityName(portal.facility);
    const tierInfo = profile?.assessment?.tiers?.[profile.stage];
    const tier = tierInfo?.allowed_tier ?? tierInfo?.tier;
    const cmiText = sp?.cms_case_mix_ratio != null
      ? `CMS Case-Mix Ratio ${sp.cms_case_mix_ratio}`
      : "CMS Case-Mix profile";
    const targetText = sp?.target_cmi_band
      ? `${sp.target_cmi_band} (routine up to Tier ${sp.max_monitoring_tier})`
      : "SNF-managed capability profile";
    return {
      title: `Updating care plan for ${fac} using Case Mix Index inference…`,
      detail: `Running LLM inference to adapt ${patientName(profile)}'s ${tier ? `Tier ${tier} ` : ""}hospital discharge plan against ${fac}'s ${cmiText}, SNF-managed target (${targetText}), and staffing, pharmacy, and lab capabilities.`,
      doneTitle: `Case Mix Index inference complete`,
    };
  }

  function renderThinkingLive(box, elapsedMs, context, steps = [], visibleCount = 0) {
    const secs = (elapsedMs / 1000).toFixed(1);
    const status = $("message");
    if (status) {
      if (steps.length && visibleCount > 0) {
        status.textContent = `Case Mix Index agent (${Math.min(visibleCount, steps.length)}/${steps.length}): ${steps[Math.min(visibleCount, steps.length) - 1].step}`;
      } else if (elapsedMs === 0) {
        status.textContent = context.title;
      }
    }
    if (!box) return;
    box.hidden = false;
    const header = steps.length
      ? `<div class="thinking-header"><span class="thinking-dot" aria-hidden="true"></span><strong>${esc(context.doneTitle)} (${secs}s) — applying care-plan updates…</strong></div>`
      : `<div class="thinking-header"><span class="thinking-dot" aria-hidden="true"></span><strong>${esc(context.title)}</strong><span class="thinking-timer">${secs}s</span></div>`;
    const listHtml = steps.length
      ? `<ol class="thinking-steps">${steps.slice(0, visibleCount).map((item, i) => {
          const done = i < visibleCount - 1 || visibleCount >= steps.length;
          return `<li class="thinking-step" data-step="${done ? "done" : "active"}"><span class="thinking-mark" aria-hidden="true">${done ? "✓" : "●"}</span><span><strong>${esc(item.step)}:</strong> ${esc(item.detail)}</span></li>`;
        }).join("")}</ol>`
      : `<ol class="thinking-steps"><li class="thinking-step" data-step="active"><span class="thinking-mark" aria-hidden="true">●</span><span>${esc(context.detail)}</span></li></ol>`;
    box.innerHTML = header + listHtml;
  }

  async function runWithThinking(profile, work) {
    const box = $("snf-thinking");
    const context = thinkingContext(profile);
    const started = performance.now();
    renderThinkingLive(box, 0, context);
    const timer = setInterval(() => renderThinkingLive(box, performance.now() - started, context), 100);
    try {
      const result = await work();
      clearInterval(timer);
      const elapsed = performance.now() - started;
      const steps = result?.receipt?.draft_plan?.reasoning_steps ?? [];
      if (box && steps.length) {
        for (let i = 1; i <= steps.length; i += 1) {
          renderThinkingLive(box, elapsed, context, steps, i);
          await pause(320);
        }
      }
      return result;
    } catch (error) {
      clearInterval(timer);
      throw error;
    } finally {
      if (box) box.hidden = true;
    }
  }

  function snfReview(profile) {
    const {receipt, assessment} = profile;
    const expanded = snfGuides.has(receipt.offer || profile.id);
    const guidance = assessment.snf_guidance;
    const marketplace = Boolean(profile.marketplace_receipt);
    const market = !portal.legacy && Boolean(portal.snfMarket);
    const draft = receipt.draft_plan;
    const draftNote = draftValue(profile, "snf-draft-reason", receipt.draft_reason || "");
    const draftActions = `<div class="plan-decisions">
      <label for="snf-draft-reason">SNF note for hospital review (optional)</label>
      <textarea class="textarea" id="snf-draft-reason" maxlength="2000" rows="2">${esc(draftNote)}</textarea>
      <div class="agent-actions">
        <button class="button ${market ? "button-outline" : "button-default"}" type="button" data-action="send-plan">${market ? "Send offer with this plan" : "Accept updates &amp; send to hospital"}</button>
        <button class="button button-outline" type="button" data-action="draft-plan">Regenerate draft</button>
        <button class="button button-outline" type="button" data-action="discard-draft">Discard draft</button>
      </div>${market ? '<p class="muted">Sending holds 1 bed. Nothing is placed until the hospital approves.</p>' : ""}</div>`;
    return `<section class="panel card agent" aria-labelledby="snf-guide" id="snf-adapted-plan">
      <h3 id="snf-guide">${market && marketplace ? "Our adapted plan" : "Placement assistant · Receiving review"}</h3>
      <p class="agent-message"><strong>Assistant:</strong> Review this transfer's risks and staffing needs. ${marketplace ? "Generate an updated care plan tailored to this facility, review the draft, then decide whether to send it to the hospital or reject." : "You decide whether the facility can accept."}</p>
      <button class="button button-outline" type="button" data-action="snf-guide" data-key="${esc(receipt.offer || profile.id)}" aria-expanded="${expanded}">
        ${expanded ? "Hide review guidance" : "Help me review this transfer"}</button>
      ${expanded ? `<div class="agent-message" role="status"><strong>Assistant:</strong> ${esc(guidance.question)}
        ${guidance.risks.length ? list(guidance.risks.map(displayAnnotation)) : "<p>No risks were flagged in the available assessment.</p>"}
        ${guidance.limits.length ? list(guidance.limits) : ""}</div>` : ""}
      <div id="snf-thinking" class="snf-draft-thinking" aria-hidden="true" hidden></div>
      ${marketplace ? (draft ? planCard(draft, facilityName(portal.facility), draftActions, {snfDraft: true}) : `
        <label for="snf-draft-reason">Facility notes or staffing rationale (optional)</label>
        <textarea class="textarea" id="snf-draft-reason" maxlength="2000" rows="2">${esc(draftNote)}</textarea>
        <div class="agent-actions">
          <button class="button ${market ? "button-outline" : "button-default"}" type="button" data-action="draft-plan">Generate updated care plan</button>
          <button class="button button-outline" type="button" data-action="review-transfer">Review and accept transfer</button>
        </div>`) : `<div class="agent-actions"><button class="button ${market ? "button-outline" : "button-default"}" type="button" data-action="review-transfer">Review and accept transfer</button></div>`}
      <label for="rejection-note">Reason for rejection (required to reject)</label>
      <textarea class="textarea" id="rejection-note" maxlength="2000" rows="2">${esc(draftValue(profile, "rejection-note"))}</textarea>
      <button class="button ${market ? "button-secondary" : "button-outline"}" type="button" data-action="reject-transfer">${market ? "Decline with a reason" : "Reject transfer"}</button>
      ${actionError("send-plan")}${actionError("draft-plan")}
      ${actionError("reject-transfer")}
    </section>`;
  }

  function snfCarePlan(profile) {
    const {receipt} = profile;
    const market = !portal.legacy && portal.snfMarket;
    return `<section class="panel card agent" aria-labelledby="snf-plan">
      <h3 id="snf-plan">Review and amend the care plan</h3>
      <p class="agent-message"><strong>Assistant:</strong> Write your synthesis of the risks you want to discuss with the hospital nurse. I can draft a call script from your notes.</p>
      <label for="risk-synthesis">Your synthesis of the risks</label>
      <textarea class="textarea" id="risk-synthesis" maxlength="2000" rows="3">${esc(draftValue(profile, "risk-synthesis", receipt.synthesis))}</textarea>
      <button class="button ${receipt.script || market ? "button-outline" : "button-default"}" type="button" data-action="draft-call">Draft call script</button>
      ${actionError("draft-call")}
      ${receipt.script ? `<div class="agent-message"><strong>Assistant · Draft call script</strong><p>${esc(receipt.script)}</p></div>
        ${receipt.call_done ? pill("Call recorded as done", "confirmed", "check") :
          `<button class="button ${market ? "button-outline" : "button-default"}" type="button" data-action="finish-call">Mark call done</button>
          ${actionError("finish-call")}`}` : ""}
      ${receipt.call_done ? `<label for="amendment-note">Agreed care-plan amendment</label>
        <textarea class="textarea" id="amendment-note" maxlength="2000" rows="3">${esc(draftValue(profile, "amendment-note"))}</textarea>
        <button class="button ${market ? "button-outline" : "button-default"}" type="button" data-action="amend-plan">Record amendment</button>
        ${actionError("amend-plan")}` : ""}
      ${receipt.amendments?.length ? `<h4>Amendments shared with the hospital</h4>${list(receipt.amendments)}` : ""}
    </section>`;
  }

  function roster(items) {
    if (!items.length) return '<p class="empty">No transfers in this status.</p>';
    return `<div class="roster group">${items.map((item) => {
      const accepted = item.receipt?.status === "accepted";
      const status = item.receipt?.plan?.status === "approved" ? "Approved by hospital" :
        offerLabels[item.receipt?.status] || (item.seen ? "Awaiting decision" : "New");
      const fit = item.receiving_fit;
      const closed = receiptSection(item) === "closed";
      return `<button type="button" class="row profile-link inbox-referral" data-open="${esc(item.id)}" aria-controls="patient-sidebar"${portal.active === item.id ? ' aria-current="true"' : ""}>
        <span class="row-main"><strong class="row-title">${esc(patientName(item))}</strong><small class="row-sub">${esc(item.patient_id)} · ${esc(labels[item.stage])}
          ${item.referral ? ` · ${esc(item.referral.hospital)}` : ""}</small></span>
        ${pill(status, accepted ? "confirmed" : closed ? "critical" : "review", accepted ? "check" : closed ? "dash" : "clock")}
        ${fit ? `<span class="row-sub fit-reasons"><strong>Fit score: ${esc(fit.score)}</strong>${fit.reasons.length ? ` · ${esc(fit.reasons.map(displayAnnotation).join(" · "))}` : ""}</span>` : ""}
      </button>`;
    }).join("")}</div>`;
  }

  function snfProfileCard() {
    const sp = portal.snfProfile;
    if (!sp) return "";
    return `<details class="panel card" data-section-toggle="snf:facility-profile">
      <summary><strong>Facility profile &amp; Case Mix settings · ${esc(sp.facility_name)}</strong>
        (CMS Case-Mix Ratio: ${sp.cms_case_mix_ratio != null ? esc(sp.cms_case_mix_ratio) : "n/a"}, NYC metro median ${esc(sp.metro_cmi_median)})</summary>
      <p class="citation">${cms("4pq5-n9py")} · ${esc(periodLabel(sp.cms_period) || "Release date not provided")} · Adjusted RN hours/resident/day: ${esc(sp.adjusted_rn_hours ?? "n/a")}. Editable fields below are SNF-managed operational preferences used by the placement assistant to evaluate patient fit and care-plan alterations.</p>
      <div class="stack">
        <label class="field">Target Case Mix band
          <input class="input" id="snf-target-cmi" maxlength="1000" value="${esc(sp.target_cmi_band || "")}"></label>
        <label class="field">Routine monitoring tier capability (1 = highest acuity q12h, 2 = q24h, 3 = stable)
          <select class="select" id="snf-max-tier">
            <option value="1" ${Number(sp.max_monitoring_tier) === 1 ? "selected" : ""}>Tier 1 (q12h RN monitoring)</option>
            <option value="2" ${Number(sp.max_monitoring_tier) === 2 ? "selected" : ""}>Tier 2 (q24h RN monitoring)</option>
            <option value="3" ${Number(sp.max_monitoring_tier) === 3 ? "selected" : ""}>Tier 3 (stable post-acute)</option>
          </select></label>
        <label class="field">RN-to-patient ratio
          <input class="input" id="snf-rn-ratio" maxlength="1000" value="${esc(sp.rn_to_patient_ratio || "")}"></label>
        <label class="field">Pharmacy turnaround
          <input class="input" id="snf-pharmacy" maxlength="1000" value="${esc(sp.pharmacy_turnaround || "")}"></label>
        <label class="field">Lab draw cadence
          <input class="input" id="snf-lab-cadence" maxlength="1000" value="${esc(sp.lab_draw_cadence || "")}"></label>
        <label class="field">Rehab capacity
          <input class="input" id="snf-rehab" maxlength="1000" value="${esc(sp.rehab_capacity || "")}"></label>
        <label class="field">Care-plan &amp; treatment preferences
          <textarea class="textarea" id="snf-preferences" maxlength="1000" rows="2">${esc(sp.care_plan_preferences || "")}</textarea></label>
        <div class="agent-actions">
          <button class="button button-outline" type="button" data-action="save-snf-profile">Save facility profile</button>
        </div>
      </div>
    </details>`;
  }

  function snf(profile) {
    const {profiles, facility, facilities} = portal;
    const primaryInSidebar = profile && (["pending", "accepted"].includes(profile.receipt?.status)
      || (!portal.legacy && profile.receipt?.status === "provisional"));
    const ranked = [...profiles].sort((a, b) => (b.receiving_fit?.score ?? -1) - (a.receiving_fit?.score ?? -1)
      || a.patient_id.localeCompare(b.patient_id));
    if (!portal.legacy && location.hash === "#our-criteria" && portal.snfMarket) return facilityScreen(portal.snfMarket);
    const market = !portal.legacy && portal.snfMarket;
    const toolbar = `<section class="panel card">
        <div class="inbox-toolbar"><label class="label" for="facility">Receiving facility</label><select class="select" id="facility">
          <option value="">Choose facility</option>${facilities.map((item) => `<option value="${esc(item.ccn)}" ${facility === item.ccn ? "selected" : ""}>${esc(item.name)}</option>`).join("")}
          </select><button class="button ${market || primaryInSidebar ? "button-outline" : "button-default"}" type="button" data-action="refresh">${market ? "Refresh marketplace" : "Refresh inbox"}</button></div>
        ${facility ? "" : '<p class="empty">Choose a facility to see its assigned transfers.</p>'}
      </section>`;
    if (market) {
      const sections = statusBoard("receiving-board", receivingSections.slice(1), rankMarket(profiles),
        receiptSection, roster, sectionToggle);
      return `${toolbar}<div class="snf-market-layout">${patientLayout(
        marketLanding(market, profiles, portal.snfExcluded, profile?.id, filter, sectionToggle, sections),
        profile, "Evaluate a patient", snfProfile)}</div>`;
    }
    return `${heading("Receiving care team", "SNF transfer inbox", "Review incoming transfers, decide whether to accept, and coordinate the care plan.")}
      ${toolbar}
      ${facility ? snfProfileCard() : ""}
      ${facility ? patientLayout(statusBoard("receiving-board", receivingSections, ranked, receiptSection, roster,
        sectionToggle), profile, "Receiving actions", snfProfile) : ""}`;
  }

  function snfProfile(profile) {
    const {facility} = portal;
    const accepted = profile.receipt?.status === "accepted";
    const provisional = profile.receipt?.status === "provisional";
    const market = !portal.legacy && portal.snfMarket;
    const evalToggle = (section, title, expanded = false) => sectionToggle(section, title, expanded, true);
    const section = market ? evalToggle : sectionToggle;
    const wrap = (key, title, body) => market && body ?
      `${evalToggle(key, title)}<div class="collapsible-content">${body}</div></details>` : body;
    if (receiptSection(profile) === "closed") {
      return `<section id="profile" class="panel card" data-patient="${esc(profile.id)}" tabindex="-1">
        <h2>${esc(patientName(profile))}</h2>${pill(offerLabels[profile.receipt.status], "critical", "dash")}
        ${profile.receipt.reason ? `<p>${esc(displayAnnotation(profile.receipt.reason))}</p>` : ""}</section>`;
    }
    return `<section id="profile" data-patient="${esc(profile.id)}" tabindex="-1">
        <header class="section-title"><div><p class="eyebrow">${accepted ? "Approved transfer" : provisional ? "Hospital decision pending" : "Incoming transfer"}</p><h2>${market && !accepted && !provisional ? "Can we take " : ""}${esc(patientName(profile))}${market && !accepted && !provisional ? "?" : ""}</h2><p>${esc(facilityName(facility))}</p></div>
          ${portal.legacy ? "" : `<a class="button ${provisional && !market ? "button-default" : "button-ghost"}" href="#patient/${encodeURIComponent(profile.id)}">View placement profile</a>`}</header>
        ${market ? evaluation(profile, evalToggle) : ""}
        ${!market || profile.assessment.limits.length ? assessmentNotice(profile) : ""}
        ${market ? riskProfile(profile, accepted, section, true) : ""}
        ${section("placement", "SNF Placement")}${placementTier(profile, accepted, true)}</details>
        ${profile.receipt?.status === "pending" ? wrap("snf-offer-actions", "Review plan, send offer or decline", snfReview(profile)) : ""}
        ${profile.receipt?.plan ? wrap("snf-sent-plan", "Transfer plan", planCard(profile.receipt.plan, facilityName(facility))) : ""}
        ${wrap("snf-messages", "Placement agent messages", placementLog(profile, facilityName))}
        ${market ? "" : riskProfile(profile, accepted, section, true)}
        ${accepted ? wrap("snf-amend-plan", "Review and amend the care plan", snfCarePlan(profile)) : ""}
      </section>`;
  }

  function showTransferReview() {
    const profile = activeProfile();
    const {facility} = portal;
    const risks = visibleRisks(profile).filter((risk) => risk.vector !== "facility");
    const match = profile.assessment.recommendations.find((item) => item.ccn === facility);
    const facilityFlags = match ? [...match.hard, ...match.fit, ...match.other] : [];
    const tier = profile.assessment.tiers[profile.stage];
    const provisional = profile.marketplace_receipt;
    const prefillReason = $("snf-draft-reason")?.value ?? draftValue(profile, "snf-draft-reason", profile.receipt?.draft_reason || "");
    $("transfer-sheet-body").innerHTML = `<div class="card stack"><h3>${esc(patientName(profile))}</h3>
      <p>${esc(facilityName(facility))} · ${esc(labels[profile.stage])}</p>
      <p>${tierLabel(tier)}${tier?.blocked_by?.length ? `. Tier ${esc(tier.allowed_tier)} remains the allowed setting.` : ""}</p>
      <p>Confirm that your team can carry out the monitoring and mitigation plan. ${provisional ? "Provisional acceptance sends a draft for hospital review." : "Acceptance records your decision here."} It does not book a bed or change orders.</p></div>
      ${profile.assessment.limits.length ? assessmentNotice(profile) : ""}
      ${risks.length ? `<div class="group">${risks.map((risk) => `<div class="evidence" data-state="suggested">
        <strong>${esc(displayAnnotation(risk.title ?? (risk.concerns.join(", ") || words(risk.type))))}</strong><p>${esc(displayAnnotation(risk.explanation))}</p>
        ${evidence(risk.evidence)}</div>`).join("")}</div>` : '<p class="muted">No medication or monitoring risks flagged in the available assessment.</p>'}
      <div class="card stack"><h3>Receiving facility fit</h3>
        ${match ? (facilityFlags.length ? list(facilityFlags.map(displayAnnotation)) : "<p>No flags in the available facility checks.</p>") +
          evidence(match.evidence, match.periods) : '<p class="muted">Facility fit not assessed for this offer.</p>'}</div>
      <label class="field">Acceptance rationale (optional)
        <textarea id="acceptance-reason" class="textarea" maxlength="2000" rows="2">${esc(prefillReason)}</textarea></label>`;
    $("confirm-transfer").textContent = provisional ? "Accept provisionally" : "Accept transfer";
    $("transfer-sheet-message").textContent = "";
    transferSheet.showModal();
  }

  function mount() {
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
      $("transfer-sheet-message").textContent = "";
      try {
        const work = () => mutate("accept-transfer", {offer: receipt.offer, reason: $("acceptance-reason").value});
        if (activeProfile()?.marketplace_receipt) {
          await withAgentThinking($("transfer-sheet-body"), $("transfer-agent-thinking"), work);
        } else await work();
        const active = activeProfile();
        const drafts = active && snfDrafts.get(draftKey(active));
        if (drafts) delete drafts["snf-draft-reason"];
        transferSheet.close();
        await perform(async () => {
          await refresh();
          return activeProfile()?.receipt?.status === "provisional"
            ? "Draft sent for hospital review. Placement is not yet approved." : "Transfer accepted.";
        });
        $("profile")?.focus({preventScroll: true});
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
  }

  function click({target}) {
    const button = target.closest("button");
    if (!button) return;
    const {action, open, review, status} = button.dataset;
    if (open) {
      const profile = portal.profiles.find((item) => item.id === open);
      const market = !portal.legacy && portal.snfMarket && profile?.marketplace_receipt;
      perform(async () => {
        const receipt = profile?.receipt;
        if (["pending", "accepted"].includes(receipt?.status)) {
          await mutate("open", {id: open, offer: receipt.offer});
        }
        portal.active = open;
        if (market && receipt?.status === "pending" && !receipt.draft_plan) {
          await mutate("draft-plan", {id: open, offer: receipt.offer});
        }
        await refresh();
      }, "", undefined, Boolean(market)).then(() => $("profile")?.focus({preventScroll: true}));
    } else if (action === "update-beds") {
      focusBeds = true;
      location.hash = "#our-criteria";
    } else if (action === "save-market-settings") {
      if (!$("snf-market-settings").reportValidity()) return;
      perform(async () => {
        await mutate("save-snf-marketplace", settingsForm());
        await refresh();
        return "Facility criteria and capabilities saved.";
      });
    } else if (action === "close-sidebar") {
      closePatientSidebar(portal);
    } else if (review) {
      perform(async () => {
        await mutate("review", {key: review, status});
        await refresh();
        return "Review recorded.";
      });
    } else if (action === "review-transfer") {
      showTransferReview();
    } else if (action) {
      perform(async () => {
        if (action === "refresh") return refresh();
        if (action === "snf-guide") {
          const key = button.dataset.key;
          if (snfGuides.has(key)) snfGuides.delete(key);
          else snfGuides.add(key);
          return;
        }
        if (action === "save-snf-profile") {
          await mutate("save-snf-profile", {
            profile: {
              target_cmi_band: $("snf-target-cmi")?.value ?? "",
              max_monitoring_tier: Number($("snf-max-tier")?.value ?? 2),
              rn_to_patient_ratio: $("snf-rn-ratio")?.value ?? "",
              pharmacy_turnaround: $("snf-pharmacy")?.value ?? "",
              lab_draw_cadence: $("snf-lab-cadence")?.value ?? "",
              rehab_capacity: $("snf-rehab")?.value ?? "",
              care_plan_preferences: $("snf-preferences")?.value ?? "",
            },
          });
          await refresh();
          return "Facility profile saved. Regenerate any open draft plan to apply updated capabilities.";
        }
        if (action === "draft-plan" || action === "discard-draft" || action === "send-plan") {
          const profile = activeProfile();
          const receipt = profile?.receipt;
          if (!receipt) throw Error("Reopen the current transfer.");
          const reason = $("snf-draft-reason")?.value ?? "";
          if (action === "draft-plan") {
            const result = await runWithThinking(profile, () => mutate("draft-plan", {
              offer: receipt.offer,
              reason,
              regenerate: Boolean(receipt.draft_plan),
            }));
            await refresh();
            const src = result?.receipt?.draft_plan?.source === "llm"
              ? `model (${result.receipt.draft_plan.model || "LLM"})`
              : "deterministic fallback (LLM endpoint offline)";
            return `Updated care plan draft ready via ${src}. Not yet sent to the hospital.`;
          }
          if (action === "discard-draft") {
            await mutate("discard-draft", {offer: receipt.offer});
            const drafts = snfDrafts.get(draftKey(profile));
            if (drafts) delete drafts["snf-draft-reason"];
            await refresh();
            return "Draft discarded.";
          }
          await mutate("accept-transfer", {
            offer: receipt.offer,
            reason,
            use_draft: true,
            draft_id: receipt.draft_id,
          });
          const drafts = snfDrafts.get(draftKey(profile));
          if (drafts) delete drafts["snf-draft-reason"];
          await refresh();
          return "Updated care plan sent to the hospital for review and approval.";
        }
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
        await mutate(action, {stage: button.dataset.stage});
        await refresh();
        return "New documents assessed.";
      }, "", [...receiptActions, "send-plan", "draft-plan"].includes(action) ? `${action}-error` : undefined,
      ["send-plan", "draft-call"].includes(action) ||
      (action === "snf-guide" && !snfGuides.has(button.dataset.key))).then(() => {
        if (action === "snf-guide") document.querySelector("[data-action=snf-guide]")?.focus();
      });
    }
  }

  function input({target}) {
    const profile = activeProfile();
    if (!profile?.receipt || !Object.values(draftFields).includes(target.id)) return;
    const key = draftKey(profile);
    const drafts = snfDrafts.get(key) ?? {};
    drafts[target.id] = target.value;
    snfDrafts.set(key, drafts);
  }
  function change({target}) {
    if (target.name === "snf-filter") {
      filter = target.value;
      portal.render();
      document.querySelector('[name="snf-filter"]:checked')?.focus();
    } else if (target.id === "facility") {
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
  }

  return {
    render: snf,
    events: {click, input, change},
    mount,
    beforeRender: capturePatientSidebar,
    afterRender(profile, previous) {
      if ($("patient-sidebar")) restorePatientSidebar(profile, previous);
      if (focusBeds && $("snf-beds")) {
        focusBeds = false;
        requestAnimationFrame(() => $("snf-beds")?.focus());
      }
    },
    requestFields: (profile) => ({offer: profile?.receipt?.offer}),
    glance() {
      if (!portal.facility) return;
      const {profiles} = portal;
      const pending = profiles.filter((item) => item.receipt?.status === "pending").length;
      return `${profiles.length} transfers · ${pending} need review`;
    },
    reset() {
      snfGuides.clear();
      snfDrafts.clear();
      filter = "best";
      focusBeds = false;
    },
  };
}
