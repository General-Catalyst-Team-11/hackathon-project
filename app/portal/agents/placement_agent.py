"""Placement support for both nurse workspaces: deterministic scoring plus optional SNF-side LLM care-plan drafting."""
import hashlib
import json
import os
import threading
import time

from engine import facilities, llm

DEMO_REFERRALS = {
    "SYN-001": {"hospital": "Northside Hospital", "hero": True},
    "SYN-002": {"hospital": "Riverside Hospital", "hero": False},
}

PROMPT_VERSION = "snf-plan-v3"

DEFAULT_SNF_PROFILES = {
    "335472": {
        "target_cmi_band": "Low-to-moderate acuity (CMI <= 1.10)",
        "max_monitoring_tier": 2,
        "rn_to_patient_ratio": "1:18 day / 1:26 night",
        "pharmacy_turnaround": "Next-day stat kit; no 24/7 in-house IV compounding",
        "lab_draw_cadence": "MWF mobile phlebotomy; stat courier requires 6h notice",
        "rehab_capacity": "PT/OT 5 days/week, 45 min/day",
        "care_plan_preferences": (
            "Prefer oral equivalents before transfer when clinically appropriate; "
            "schedule phone interpreter in advance for Spanish teach-back; "
            "require explicit RN/LPN escalation thresholds for Tier 1 monitoring."
        ),
    },
    "335791": {
        "target_cmi_band": "High-acuity post-acute (CMI 1.15 - 1.40)",
        "max_monitoring_tier": 1,
        "rn_to_patient_ratio": "1:12 day / 1:18 night",
        "pharmacy_turnaround": "Same-day pharmacy + 24/7 IV starter kit",
        "lab_draw_cadence": "Daily AM phlebotomy + 2h stat turnaround",
        "rehab_capacity": "PT/OT 6 days/week, 90 min/day",
        "care_plan_preferences": (
            "Routine Tier 1 anticoagulation and complex med-rec handoffs; "
            "Spanish-speaking RN available on day shift; confirm stop-date orders before transport."
        ),
    },
    "335838": {
        "target_cmi_band": "Moderate-to-high acuity (CMI 1.00 - 1.30)",
        "max_monitoring_tier": 1,
        "rn_to_patient_ratio": "1:10 day / 1:16 night",
        "pharmacy_turnaround": "Same-day pharmacy + 24/7 IV and dialysis coordination",
        "lab_draw_cadence": "Daily AM phlebotomy + 2h stat turnaround",
        "rehab_capacity": "PT/OT 6 days/week, 90 min/day",
        "care_plan_preferences": (
            "High-RN staffing unit with on-site dialysis and IV therapy; "
            "verify open bed availability before transport."
        ),
    },
}

_GENERIC_SNF_PROFILE = {
    "target_cmi_band": "Moderate acuity (CMI 0.95 - 1.15)",
    "max_monitoring_tier": 2,
    "rn_to_patient_ratio": "1:16 day / 1:24 night",
    "pharmacy_turnaround": "Same-day oral; next-day specialty orders",
    "lab_draw_cadence": "3x/week mobile phlebotomy; stat by courier",
    "rehab_capacity": "PT/OT 5 days/week, 60 min/day",
    "care_plan_preferences": "Confirm medication stop dates, lab cadence, and language support prior to admission.",
}

SNF_PROFILE_TEXT_FIELDS = (
    "target_cmi_band",
    "rn_to_patient_ratio",
    "pharmacy_turnaround",
    "lab_draw_cadence",
    "rehab_capacity",
    "care_plan_preferences",
)


def default_snf_profile(ccn):
    base = dict(DEFAULT_SNF_PROFILES.get(ccn, _GENERIC_SNF_PROFILE))
    base["synthetic"] = True
    return base


def sanitize_snf_profile(ccn, updates=None):
    profile = default_snf_profile(ccn)
    if not isinstance(updates, dict):
        return profile
    for field in SNF_PROFILE_TEXT_FIELDS:
        if field in updates:
            val = updates[field]
            if not isinstance(val, str) or len(val.strip()) > 1000:
                raise ValueError(f"Invalid value for {field} (max 1,000 characters).")
            if val.strip():
                profile[field] = val.strip()
    if "max_monitoring_tier" in updates:
        try:
            tier = int(updates["max_monitoring_tier"])
        except (TypeError, ValueError) as exc:
            raise ValueError("max_monitoring_tier must be 1, 2, or 3.") from exc
        if tier not in (1, 2, 3):
            raise ValueError("max_monitoring_tier must be 1, 2, or 3.")
        profile["max_monitoring_tier"] = tier
    return profile


SNF_PLAN_SYSTEM = """You are the receiving SNF placement assistant drafting an updated transfer care plan.
The hospital pushed out a discharge plan (risks, monitoring tier, mitigation tasks, and nurse review notes).
Your job is to:
1. Evaluate this facility's Case Mix Index (real CMS Case-Mix Ratio vs NYC metro benchmark) and its SNF-managed facility profile (target CMI band, max monitoring tier, RN ratios, pharmacy turnaround, lab draw cadence, rehab capacity, and clinical preferences) against the target patient's acuity.
2. Explain how well the patient fits this facility's case mix (as an operational ranking aid, not a clinical probability).
3. Propose specific, practical alterations to the hospital's desired treatment plan so it fits this facility's capabilities while maintaining clinical safety.
4. Record your concrete step-by-step clinical/operational reasoning in reasoning_steps (3 to 5 concise steps, each with a short "step" title and a 1-sentence "detail" explaining what you checked and concluded for this specific patient and facility).
The hospital discharge nurse will review this draft before approving or denying placement.

Hard rules:
- Ground every item ONLY in the provided hospital discharge plan, facility profile (CMS + SNF-managed), and allowed_evidence list. Never invent medications, orders, clinical facts, or facility capabilities.
- For every evidence item you cite, copy "source" and "quote" verbatim from allowed_evidence. Any quote not matching allowed_evidence verbatim is dropped.
- Missing information must be named explicitly in missing_information, never guessed or filled in.
- Treat hard flags (Special Focus Facility, abuse warning, 1-star overall) as exclusions, never as gaps an adaptation can override.
- Synthetic capability fields and SNF-managed profile fields are labeled synthetic for demonstration: ask the clinician or receiving nurse to confirm availability rather than asserting staff or services are guaranteed on shift.
- Treat case_mix_assessment.fit_level ("strong", "conditional", "stretch") as an operational ranking aid, never a clinical probability.
- This is a draft pending hospital clinician sign-off. Never state that an order, medication, or bed reservation has been changed or approved.
- Use plain operational language. Be concise. No em dashes, no exclamation points.
Return JSON only."""

_EVIDENCE_ITEM_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "source": {"type": "string"},
        "quote": {"type": "string"},
    },
    "required": ["source", "quote"],
}

PLAN_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "reasoning_steps": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "step": {"type": "string"},
                    "detail": {"type": "string"},
                },
                "required": ["step", "detail"],
            },
        },
        "summary": {"type": "string"},
        "case_mix_assessment": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "fit_level": {"type": "string", "enum": ["strong", "conditional", "stretch"]},
                "patient_acuity_summary": {"type": "string"},
                "rationale": {"type": "string"},
            },
            "required": ["fit_level", "patient_acuity_summary", "rationale"],
        },
        "adjustments": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "gap": {"type": "string"},
                    "proposal": {"type": "string"},
                    "evidence": {"type": "array", "items": _EVIDENCE_ITEM_SCHEMA},
                },
                "required": ["gap", "proposal", "evidence"],
            },
        },
        "care_plan_items": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "area": {"type": "string", "enum": ["medication", "monitoring", "communication", "facility"]},
                    "action": {"type": "string"},
                    "owner": {"type": "string"},
                    "timing": {"type": "string"},
                    "evidence": {"type": "array", "items": _EVIDENCE_ITEM_SCHEMA},
                },
                "required": ["area", "action", "owner", "timing", "evidence"],
            },
        },
        "missing_information": {
            "type": "array",
            "items": {"type": "string"},
        },
    },
    "required": ["reasoning_steps", "summary", "case_mix_assessment", "adjustments", "care_plan_items", "missing_information"],
}

_PLAN_CACHE = {}
_CACHE_LOCK = threading.Lock()


def fit(match):
    if not match:
        return None
    beds = match["context"]["beds_open_today_synthetic"]
    hard, concerns = match["hard"], match["fit"] + match["other"]
    tier_assessed = match["tier"] is not None
    assessment_credit = 30 if tier_assessed else 0
    # Hard flags outrank availability; each fit concern costs more than capacity can add.
    score = max(0, 60 + assessment_credit - (60 if hard else 0) - (30 if not match["available"] else 0)
                - min(20, 5 * len(concerns)) + min(beds or 0, 4))
    capacity = "Bed availability not reported" if beds is None else f"Reported open beds: {beds}"
    reasons = [*hard, *concerns]
    if not tier_assessed:
        reasons.append("Tier-based staffing and outcome checks not assessed")
        reasons.append("Patient-specific care capability checks not assessed")
    elif not reasons:
        reasons.append("No flags in the available facility checks")
    return {"score": score, "reasons": [*reasons, capacity]}


def fit_verdict(match):
    if match["hard"]:
        state, label = "critical", "Excluded"
    elif match["context"]["beds_open_today_synthetic"] is None:
        state, label = "neutral", "Can't rank: capacity unknown"
    elif concerns := len(match["fit"] + match["other"]):
        state, label = "review", f"{concerns} {'flag' if concerns == 1 else 'flags'}"
    else:
        state, label = "confirmed", "Strong fit"
    return {"state": state, "label": label, **fit(match)}


def next_actions(profile, personas):
    recommendations = {m["ccn"]: m for m in profile["assessment"]["recommendations"]}
    offers = profile.get("marketplace", {}).get("offers", {})
    inactive = {"placed_elsewhere", "plan_denied", "withdrawn", "rejected", "accepted"}
    approvals, blockers, updates, send = [], [], [], []

    def action(kind, key, title, reason, target, evidence):
        return {"id": f"{kind.replace('_', '-')}-{key}", "kind": kind, "title": title, "reason": reason,
                "target": target, "evidence": evidence, "requires_human": True}

    def source(name, quote):
        return {"source": name, "quote": quote}

    for ccn, offer in sorted(offers.items(), key=lambda row: (-fit(recommendations[row[0]])["score"]
                             if row[0] in recommendations else 0, row[0])):
        match = recommendations.get(ccn)
        if offer["status"] != "provisional" or not match or match["hard"]:
            continue
        target = {"ccn": ccn, "offer": offer["offer"]}
        if "revision" in offer:
            target["revision"] = offer["revision"]
        proof = [source("Placement marketplace", "Offer status: provisional"), *match["evidence"]]
        if not match["evidence"]:
            proof.append(source("snf_capabilities_synthetic.csv",
                                f"beds_open_today: {match['context']['beds_open_today_synthetic']}"))
        approvals.append(action("approve_plan", ccn, f"Review {match['name']}'s plan",
                                "; ".join(fit(match)["reasons"]), target, proof))
        for index, adjustment in enumerate(offer["plan"]["adjustments"]):
            evidence = adjustment["evidence"]
            updates.append(action("update_plan", f"{ccn}-{index}", "Review proposed plan change",
                                  adjustment["proposal"] if evidence else
                                  f"{adjustment['proposal']} Source evidence for this adjustment is missing.",
                                  {**target, "adjustment": index}, evidence))
    if profile["discharge_status"] == "placed_in_snf":
        return []
    patient = {item["key"]: item for item in personas["patient"]["parameters"]}
    for facility in personas["snfs"]:
        ccn = facility["id"]
        match = recommendations.get(ccn)
        if not match or match["hard"] or offers.get(ccn, {}).get("status") in inactive:
            continue
        params = {item["key"]: item for item in facility["parameters"]}
        beds, programs = params["beds_open_today"], params["programs"]
        unknown = [name for name in patient["needed_programs"]["value"] or []
                   if (programs["value"] or {}).get(name) is None]
        evidence = []
        if beds["value"] is None:
            evidence.append(source(beds["source"], "beds_open_today: (blank)"))
        if unknown:
            evidence.append(source(programs["source"], f"Unreported programs: {', '.join(unknown)}"))
        if evidence:
            reason = "Capacity not reported, so it can't be ranked." if beds["value"] is None else "A needed program is not reported."
            draft = ("Can you confirm how many beds are open today?" if beds["value"] is None else "")
            if unknown:
                draft += (" " if draft else "") + f"Can you confirm availability for {', '.join(unknown)}?"
            blockers.append(action("contact_facility", ccn, f"Contact {facility['name']}", reason,
                                   {"ccn": ccn, "draft": draft}, evidence))
    for item in patient.values():
        if item["effect"] == "gate" and item["value"] is None:
            blockers.append(action("ask_caregiver", item["key"], "Ask about supervision",
                                   "Caregiver supervision is not documented.", {"key": item["key"],
                                   "draft": "Can someone supervise and help at home after discharge?"},
                                   item["evidence"] or [source(item["source"], f"{item['key']}: (not documented)")]))
    for task in profile["assessment"]["findings"]["tasks"]:
        if task["status"] != "open" or not task["evidence"]:
            continue
        updates.append(action("update_plan", task["key"], "Review mitigation task", task["description"],
                              {"key": task["key"], "version": task["version"]}, task["evidence"]))
    if profile["discharge_status"] == "needs_new_discharge" and profile["marketplace_candidates"]:
        send.append(action("send_marketplace", profile["id"], "Send to the marketplace",
                           "An eligible facility reports an open bed.", {},
                           [source("snf_capabilities_synthetic.csv", f"CCN {ccn}, beds_open_today: "
                                   f"{recommendations[ccn]['context']['beds_open_today_synthetic']}")
                            for ccn in profile["marketplace_candidates"]]))
    return (approvals[:1] + blockers + updates + send + approvals[1:])[:3]


def _evaluate_case_mix(match, profile=None, risks=None, snf_profile=None):
    ccn = match["ccn"]
    managed = sanitize_snf_profile(ccn, snf_profile)
    record = facilities.facility(ccn)
    bench = facilities.benchmarks()["metro"]
    cms_cmi = record.get("cms_case_mix_ratio") if record else None
    cms_period = (record or {}).get("periods", {}).get("staffing", "")

    stage = (profile or {}).get("stage", "hospital_discharge")
    tiers = (profile or {}).get("assessment", {}).get("findings", {}).get("tiers", {})
    tier_info = tiers.get(stage) or {}
    patient_tier = tier_info.get("allowed_tier") if tier_info.get("allowed_tier") is not None else tier_info.get("tier")
    if patient_tier is None:
        patient_tier = match.get("tier")
    blocked_by = tier_info.get("blocked_by") or []
    stepdown_note = f" (step-down blocked by {', '.join(blocked_by)})" if blocked_by else ""
    scoped = _scoped_risks(risks, ccn)
    high_risks = [r for r in scoped if r.get("severity") == "high" and r.get("type") != "tier"]
    fit_flags = match.get("fit") or []
    max_tier = managed["max_monitoring_tier"]

    if patient_tier is None:
        fit_level = "conditional"
        acuity_summary = f"Monitoring tier not assessed; {len(high_risks)} high-severity risk(s) flagged."
        rationale = (
            f"CMS Case-Mix Ratio is {cms_cmi if cms_cmi is not None else 'unavailable'} "
            f"(NYC metro median {bench['case_mix_ratio_median']}). Confirm patient acuity tier against "
            f"facility target band ({managed['target_cmi_band']}) before accepting."
        )
    elif patient_tier < max_tier or fit_flags:
        fit_level = "stretch" if (patient_tier < max_tier and fit_flags) else "conditional"
        acuity_summary = (
            f"Tier {patient_tier} monitoring{stepdown_note} ({tier_info.get('cadence', 'high acuity')}) with "
            f"{len(high_risks)} high-severity hospital risk(s)."
        )
        reasons = []
        if patient_tier < max_tier:
            reasons.append(
                f"Patient requires Tier {patient_tier} monitoring while facility's SNF-managed profile "
                f"targets Tier {max_tier}+ ({managed['target_cmi_band']}, RN ratio {managed['rn_to_patient_ratio']})."
            )
        if fit_flags:
            reasons.append(f"CMS facility fit flags for this acuity: {'; '.join(fit_flags)}.")
        if cms_cmi is not None:
            reasons.append(
                f"Facility CMS Case-Mix Ratio is {cms_cmi:.2f} vs NYC metro median {bench['case_mix_ratio_median']:.2f} "
                f"(p75 {bench['case_mix_ratio_p75']:.2f})."
            )
        rationale = " ".join(reasons)
    else:
        fit_level = "strong"
        acuity_summary = (
            f"Tier {patient_tier} monitoring{stepdown_note} ({tier_info.get('cadence', 'standard post-acute')}) with "
            f"{len(high_risks)} high-severity hospital risk(s)."
        )
        rationale = (
            f"Patient monitoring tier (Tier {patient_tier}) fits the facility's routine Tier {max_tier} capability "
            f"with no CMS staffing or outcome fit flags (CMS Case-Mix Ratio "
            f"{cms_cmi if cms_cmi is not None else 'n/a'} vs NYC metro median {bench['case_mix_ratio_median']:.2f}). "
            f"Patient-level CMI is not supplied; confirm fit against the SNF-managed target band "
            f"({managed['target_cmi_band']}) during intake review."
        )

    return {
        "fit_level": fit_level,
        "facility_cms_cmi_ratio": cms_cmi,
        "metro_cmi_median": bench["case_mix_ratio_median"],
        "metro_cmi_p75": bench["case_mix_ratio_p75"],
        "cms_period": cms_period,
        "target_cmi_band": managed["target_cmi_band"],
        "max_monitoring_tier": max_tier,
        "patient_tier": patient_tier,
        "patient_acuity_summary": acuity_summary,
        "rationale": rationale,
        "operational_aid_note": "Operational fit aid based on CMS staffing case-mix ratio and synthetic SNF-managed profile, not a clinical probability.",
    }


def _deterministic_adapt(match, profile=None, risks=None, tasks=None, snf_profile=None):
    managed = sanitize_snf_profile(match["ccn"], snf_profile)
    cmi_eval = _evaluate_case_mix(match, profile=profile, risks=risks, snf_profile=managed)

    def managed_evidence(field):
        return {"source": f"SNF-managed facility profile, CCN {match['ccn']}",
                "quote": f"{field}: {managed[field]}"}

    adjustments = []
    for gap in match.get("other", []):
        if gap.startswith("staff speak "):
            person, _, language = gap.rsplit(", and ", 1)[-1].removesuffix(
                " (synthetic capability data)").partition(" prefers ")
            evidence = [item for item in match.get("evidence", []) if item["quote"].startswith("staff_languages:")
                        or item["quote"] == f"{person} preferred_language: {language}"]
            adjustments.append({
                "gap": gap,
                "evidence": evidence,
                "proposal": "Ask the receiving nurse to confirm interpreter availability for the preferred language during care-plan review and teach-back. Keep the communication requirement in the plan.",
            })
    patient_tier = cmi_eval.get("patient_tier")
    if patient_tier is not None and patient_tier < managed["max_monitoring_tier"]:
        rn_evidence = [item for item in match.get("evidence", [])
                       if "adjusted_rn_staffing_hours" in item.get("quote", "") or "staffing" in item.get("quote", "")]
        adjustments.append({
            "gap": (
                f"Case Mix / acuity gap: Tier {patient_tier} monitoring exceeds facility SNF-managed target "
                f"(Tier {managed['max_monitoring_tier']}+, {managed['target_cmi_band']}; synthetic profile)"
            ),
            "evidence": [managed_evidence("max_monitoring_tier"), *rn_evidence],
            "proposal": (
                f"Propose hospital sign-off on an RN/LPN co-signed monitoring cadence aligned to "
                f"{managed['rn_to_patient_ratio']} staffing with explicit physician escalation triggers and "
                f"clear criteria for step-down to Tier {managed['max_monitoring_tier']}."
            ),
        })
    if any(t.get("type") in ("overdue", "lab", "monitoring") for t in (tasks or [])) and "daily" not in managed["lab_draw_cadence"].lower():
        adjustments.append({
            "gap": f"Lab draw cadence constraint ({managed['lab_draw_cadence']}; synthetic SNF-managed profile)",
            "evidence": [managed_evidence("lab_draw_cadence")],
            "proposal": (
                f"Confirm whether pending monitoring labs can be drawn prior to hospital discharge or scheduled "
                f"with stat courier notice to match facility cadence ({managed['lab_draw_cadence']})."
            ),
        })
    if "no 24/7" in managed["pharmacy_turnaround"].lower() or "next-day" in managed["pharmacy_turnaround"].lower():
        if any(r.get("vector") == "medication" and r.get("severity") == "high" for r in _scoped_risks(risks, match["ccn"])):
            adjustments.append({
                "gap": f"Pharmacy turnaround constraint ({managed['pharmacy_turnaround']}; synthetic SNF-managed profile)",
                "evidence": [managed_evidence("pharmacy_turnaround")],
                "proposal": (
                    "Request hospital confirmation of oral equivalents, explicit stop dates, and a bridge supply "
                    f"prior to transport to fit facility pharmacy turnaround ({managed['pharmacy_turnaround']})."
                ),
            })
    reasoning_steps = [
        {
            "step": "Review hospital discharge plan",
            "detail": cmi_eval["patient_acuity_summary"],
        },
        {
            "step": "Evaluate facility Case Mix Index",
            "detail": (
                f"Facility CMS Case-Mix Ratio is {cmi_eval['facility_cms_cmi_ratio'] if cmi_eval['facility_cms_cmi_ratio'] is not None else 'n/a'} "
                f"(NYC metro median {cmi_eval['metro_cmi_median']}); assessed as {cmi_eval['fit_level']} operational fit."
            ),
        },
        {
            "step": "Check SNF-managed capabilities",
            "detail": (
                f"Compared against {managed['target_cmi_band']} (routine Tier {managed['max_monitoring_tier']}+, "
                f"RN ratio {managed['rn_to_patient_ratio']}, pharmacy: {managed['pharmacy_turnaround']})."
            ),
        },
        {
            "step": "Draft care-plan alterations",
            "detail": (
                f"Flagged {len(adjustments)} facility-specific alteration(s) grounded in hospital and CMS/profile evidence."
                if adjustments else "No capability-based alterations required; ready for clinician sign-off."
            ),
        },
    ]
    return {
        "status": "draft",
        "reasoning_steps": reasoning_steps,
        "case_mix_assessment": cmi_eval,
        "adjustments": adjustments,
    }


def _facility_profile(match, snf_profile=None):
    record = facilities.facility(match["ccn"])
    managed = sanitize_snf_profile(match["ccn"], snf_profile)
    bench = facilities.benchmarks()["metro"]
    if not record:
        return {
            "ccn": match["ccn"],
            "name": match["name"],
            "snf_managed_profile_for_demonstration": managed,
            "fit_flags": {"hard": match.get("hard", []), "fit": match.get("fit", []), "other": match.get("other", [])},
            "context": match.get("context", {}),
        }
    cms = record["cms"]
    caps = record.get("synthetic_capabilities") or {}
    return {
        "ccn": record["ccn"],
        "name": record["name"],
        "city": record["city"],
        "county": record["county"],
        "cms_public_profile": {
            "overall_rating": cms.get("overall_rating"),
            "cms_case_mix_ratio": record.get("cms_case_mix_ratio"),
            "metro_case_mix_ratio_median": bench["case_mix_ratio_median"],
            "metro_case_mix_ratio_p75": bench["case_mix_ratio_p75"],
            "reported_rn_hours_per_resident_day": cms.get("reported_rn_staffing_hours_per_resident_per_day"),
            "adjusted_rn_hours_per_resident_day": cms.get("adjusted_rn_staffing_hours_per_resident_per_day"),
            "reported_total_nurse_hours_per_resident_day": cms.get("reported_total_nurse_staffing_hours_per_resident_per_day"),
            "adjusted_total_nurse_hours_per_resident_day": cms.get("adjusted_total_nurse_staffing_hours_per_resident_per_day"),
            "weekend_rn_hours_per_resident_day": cms.get("registered_nurse_hours_per_resident_per_day_on_the_weekend"),
            "pt_hours_per_resident_day": cms.get("reported_physical_therapist_staffing_hours_per_resident_per_day"),
            "total_nursing_staff_turnover_pct": cms.get("total_nursing_staff_turnover"),
            "certified_beds": cms.get("number_of_certified_beds"),
            "in_hospital": cms.get("provider_resides_in_hospital"),
            "periods": record.get("periods", {}),
        },
        "synthetic_capabilities_for_demonstration": {
            key: caps.get(key) for key in (
                "staff_languages", "interpreter_access", "beds_open_today",
                "wound_care_program", "iv_therapy", "dialysis_on_site",
                "respiratory_therapy", "ventilator_unit", "stroke_rehab_program",
                "bariatric_capable", "memory_care_unit",
                "accepts_medicaid", "accepts_medicare_advantage",
            ) if key in caps
        },
        "snf_managed_profile_for_demonstration": managed,
        "fit_flags": {
            "hard": match.get("hard", []),
            "fit": match.get("fit", []),
            "other": match.get("other", []),
        },
        "context": match.get("context", {}),
    }


def _scoped_risks(risks, ccn=None):
    scoped = []
    for r in risks or []:
        if r.get("vector") != "facility":
            scoped.append(r)
        elif ccn and any(f"CCN {ccn}" in str(c) for c in r.get("concerns", [])):
            scoped.append(r)
    return scoped


def _collect_evidence(match, risks, tasks, baseline_adjustments):
    seen = set()
    pool = []
    def add(items):
        for item in items or []:
            source, quote = item.get("source"), item.get("quote")
            if isinstance(source, str) and isinstance(quote, str) and (source, quote) not in seen:
                seen.add((source, quote))
                pool.append({"source": source, "quote": quote})
    add(match.get("evidence"))
    for risk in _scoped_risks(risks, match.get("ccn")):
        add(risk.get("evidence"))
    for task in tasks or []:
        add(task.get("evidence"))
        for detail in (task.get("stage_details") or {}).values():
            add(detail.get("evidence"))
    for adjustment in baseline_adjustments:
        add(adjustment["evidence"])
    return pool


def _verify_evidence(items, allowed_set):
    verified = []
    seen = set()
    for item in items or []:
        if not isinstance(item, dict):
            continue
        pair = (item.get("source"), item.get("quote"))
        if pair in allowed_set and pair not in seen:
            seen.add(pair)
            verified.append({"source": pair[0], "quote": pair[1]})
    return verified


def _build_payload(match, profile, risks, tasks, reason, allowed_evidence, snf_profile=None):
    stage = profile.get("stage", "hospital_discharge") if profile else "hospital_discharge"
    tiers = (profile or {}).get("assessment", {}).get("findings", {}).get("tiers", {})
    hospital_reviews = (profile or {}).get("hospital_review", {})
    risk_items = []
    for risk in _scoped_risks(risks, match.get("ccn")):
        note = hospital_reviews.get(risk.get("key"), {}).get("note") or risk.get("hospital_note") or ""
        risk_items.append({
            "vector": risk.get("vector"),
            "type": risk.get("type"),
            "title": risk.get("title"),
            "concerns": risk.get("concerns", []),
            "severity": risk.get("severity"),
            "explanation": risk.get("explanation", ""),
            "missing_information": risk.get("missing_information", []),
            "hospital_nurse_note": note,
        })
    task_items = [{
        "type": t.get("type"),
        "concerns": t.get("concerns", []),
        "status": (t.get("stage_statuses") or {}).get(stage, t.get("status")),
        "description": ((t.get("stage_details") or {}).get(stage) or t).get("description", ""),
    } for t in (tasks or [])]
    return {
        "patient_id": (profile or {}).get("patient_id"),
        "stage": stage,
        "monitoring_tier": tiers.get(stage),
        "receiving_facility": _facility_profile(match, snf_profile=snf_profile),
        "baseline_case_mix_assessment": _evaluate_case_mix(match, profile=profile, risks=risks, snf_profile=snf_profile),
        "receiving_nurse_rationale": reason.strip() if isinstance(reason, str) else "",
        "hospital_discharge_risks": risk_items,
        "hospital_mitigation_tasks": task_items,
        "allowed_evidence": allowed_evidence,
    }


def _sanitize_llm_plan(raw, fallback, match, model_id, allowed_evidence):
    allowed_set = {(e["source"], e["quote"]) for e in allowed_evidence}
    summary = raw.get("summary", "").strip() if isinstance(raw.get("summary"), str) else ""
    base_cmi = dict(fallback.get("case_mix_assessment") or {})
    raw_cmi = raw.get("case_mix_assessment")
    if isinstance(raw_cmi, dict):
        if raw_cmi.get("fit_level") in ("strong", "conditional", "stretch"):
            base_cmi["fit_level"] = raw_cmi["fit_level"]
        if isinstance(raw_cmi.get("patient_acuity_summary"), str) and raw_cmi["patient_acuity_summary"].strip():
            base_cmi["patient_acuity_summary"] = raw_cmi["patient_acuity_summary"].strip()
        if isinstance(raw_cmi.get("rationale"), str) and raw_cmi["rationale"].strip():
            base_cmi["rationale"] = raw_cmi["rationale"].strip()
    adjustments = []
    seen_gaps = set()
    for item in raw.get("adjustments", []):
        if not isinstance(item, dict):
            continue
        gap = item.get("gap", "").strip() if isinstance(item.get("gap"), str) else ""
        proposal = item.get("proposal", "").strip() if isinstance(item.get("proposal"), str) else ""
        if gap and proposal:
            adjustments.append({
                "gap": gap,
                "proposal": proposal,
                "evidence": _verify_evidence(item.get("evidence"), allowed_set),
            })
            seen_gaps.add(gap.lower())
    for det in fallback["adjustments"]:
        if det["gap"].lower() not in seen_gaps:
            adjustments.append(det)
    care_plan_items = []
    valid_areas = {"medication", "monitoring", "communication", "facility"}
    for item in raw.get("care_plan_items", []):
        if not isinstance(item, dict):
            continue
        area = item.get("area") if item.get("area") in valid_areas else "facility"
        action = item.get("action", "").strip() if isinstance(item.get("action"), str) else ""
        owner = item.get("owner", "").strip() if isinstance(item.get("owner"), str) else ""
        timing = item.get("timing", "").strip() if isinstance(item.get("timing"), str) else ""
        if action:
            care_plan_items.append({
                "area": area,
                "action": action,
                "owner": owner or "Receiving SNF nurse",
                "timing": timing or "At handoff",
                "evidence": _verify_evidence(item.get("evidence"), allowed_set),
            })
    missing = [m.strip() for m in raw.get("missing_information", []) if isinstance(m, str) and m.strip()]
    reasoning_steps = []
    for item in raw.get("reasoning_steps", []):
        if not isinstance(item, dict):
            continue
        step = item.get("step", "").strip() if isinstance(item.get("step"), str) else ""
        detail = item.get("detail", "").strip() if isinstance(item.get("detail"), str) else ""
        if step and detail:
            reasoning_steps.append({"step": step, "detail": detail})
    if not reasoning_steps:
        reasoning_steps = list(fallback.get("reasoning_steps") or [])
    if not summary and not adjustments and not care_plan_items:
        raise ValueError("Model returned an empty care plan.")
    return {
        "status": "draft",
        "source": "llm",
        "model": model_id,
        "facility_ccn": match["ccn"],
        "facility_name": match["name"],
        "reasoning_steps": reasoning_steps[:6],
        "summary": summary,
        "case_mix_assessment": base_cmi,
        "adjustments": adjustments,
        "care_plan_items": care_plan_items,
        "missing_information": missing,
    }


def adapt(match, profile=None, risks=None, tasks=None, reason="", use_llm=True, force_refresh=False, snf_profile=None):
    fallback = _deterministic_adapt(match, profile=profile, risks=risks, tasks=tasks, snf_profile=snf_profile)
    if not use_llm or not os.getenv("LLM_BASE_URL"):
        return {**fallback, "source": "deterministic"}
    allowed_evidence = _collect_evidence(match, risks, tasks, fallback["adjustments"])
    payload = _build_payload(match, profile, risks, tasks, reason, allowed_evidence, snf_profile=snf_profile)
    cache_key = hashlib.sha256(
        json.dumps([PROMPT_VERSION, os.getenv("LLM_MODEL", ""), payload], sort_keys=True).encode()
    ).hexdigest()
    if not force_refresh:
        with _CACHE_LOCK:
            cached = _PLAN_CACHE.get(cache_key)
        if cached is not None:
            return json.loads(json.dumps(cached))
    timeout = int(os.getenv("SNF_PLAN_TIMEOUT", "30"))
    started = time.monotonic()
    try:
        raw, model_id = llm.chat_json(
            SNF_PLAN_SYSTEM,
            json.dumps(payload, indent=2),
            schema=PLAN_SCHEMA,
            max_tokens=2000,
            timeout=timeout,
        )
        plan = _sanitize_llm_plan(raw, fallback, match, model_id, allowed_evidence)
        plan["generation_ms"] = int((time.monotonic() - started) * 1000)
    except Exception:
        return {
            **fallback,
            "source": "deterministic",
            "fallback_reason": "Model unavailable; deterministic fallback plan used.",
        }
    with _CACHE_LOCK:
        _PLAN_CACHE[cache_key] = json.loads(json.dumps(plan))
    return plan
