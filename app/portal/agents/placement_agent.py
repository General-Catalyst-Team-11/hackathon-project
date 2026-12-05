"""Placement support for both nurse workspaces: deterministic scoring plus optional SNF-side LLM care-plan drafting."""
import hashlib
import json
import os
import threading

from engine import facilities, llm

DEMO_REFERRALS = {
    "SYN-001": {"hospital": "Northside Hospital", "hero": True},
    "SYN-002": {"hospital": "Riverside Hospital", "hero": False},
}

PROMPT_VERSION = "snf-plan-v1"

SNF_PLAN_SYSTEM = """You are the receiving SNF placement assistant drafting an updated transfer care plan.
The hospital pushed out a discharge plan (risks, monitoring tier, mitigation tasks, and nurse review notes).
Your job is to adapt that discharge plan to THIS specific receiving SNF using its CMS staffing/outcome profile,
its synthetic capability attributes, and the receiving nurse's rationale. The hospital discharge nurse will review
this draft before approving or denying placement.

Hard rules:
- Ground every item ONLY in the provided hospital discharge plan, facility profile, and allowed_evidence list. Never invent medications, orders, clinical facts, or facility capabilities.
- For every evidence item you cite, copy "source" and "quote" verbatim from allowed_evidence. Any quote not matching allowed_evidence verbatim is dropped.
- Missing information must be named explicitly in missing_information, never guessed or filled in.
- Treat hard flags (Special Focus Facility, abuse warning, 1-star overall) as exclusions, never as gaps an adaptation can override.
- Synthetic capability fields (staff_languages, interpreter_access, specialty services, open beds) are labeled synthetic for demonstration: ask the clinician or receiving nurse to confirm availability rather than asserting staff or services are guaranteed on shift.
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
        "summary": {"type": "string"},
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
    "required": ["summary", "adjustments", "care_plan_items", "missing_information"],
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


def _deterministic_adapt(match):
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
    return {"status": "draft", "adjustments": adjustments}


def _facility_profile(match):
    record = facilities.facility(match["ccn"])
    if not record:
        return {
            "ccn": match["ccn"],
            "name": match["name"],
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
            "adjusted_rn_hours_per_resident_day": cms.get("adjusted_rn_staffing_hours_per_resident_per_day"),
            "adjusted_total_nurse_hours_per_resident_day": cms.get("adjusted_total_nurse_staffing_hours_per_resident_per_day"),
            "weekend_total_nurse_hours_per_resident_day": cms.get("adjusted_weekend_total_nurse_staffing_hours_per_resident_per_day"),
            "pt_hours_per_resident_day": cms.get("physical_therapist_staffing_hours_per_resident_per_day"),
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


def _collect_evidence(match, risks, tasks):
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


def _build_payload(match, profile, risks, tasks, reason, allowed_evidence):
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
        "receiving_facility": _facility_profile(match),
        "receiving_nurse_rationale": reason.strip() if isinstance(reason, str) else "",
        "hospital_discharge_risks": risk_items,
        "hospital_mitigation_tasks": task_items,
        "allowed_evidence": allowed_evidence,
    }


def _sanitize_llm_plan(raw, fallback, match, model_id, allowed_evidence):
    allowed_set = {(e["source"], e["quote"]) for e in allowed_evidence}
    summary = raw.get("summary", "").strip() if isinstance(raw.get("summary"), str) else ""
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
    if not summary and not adjustments and not care_plan_items:
        raise ValueError("Model returned an empty care plan.")
    return {
        "status": "draft",
        "source": "llm",
        "model": model_id,
        "facility_ccn": match["ccn"],
        "facility_name": match["name"],
        "summary": summary,
        "adjustments": adjustments,
        "care_plan_items": care_plan_items,
        "missing_information": missing,
    }


def adapt(match, profile=None, risks=None, tasks=None, reason="", use_llm=True, force_refresh=False):
    fallback = _deterministic_adapt(match)
    if not use_llm or not os.getenv("LLM_BASE_URL"):
        return {**fallback, "source": "deterministic"}
    allowed_evidence = _collect_evidence(match, risks, tasks)
    payload = _build_payload(match, profile, risks, tasks, reason, allowed_evidence)
    cache_key = hashlib.sha256(
        json.dumps([PROMPT_VERSION, os.getenv("LLM_MODEL", ""), payload], sort_keys=True).encode()
    ).hexdigest()
    if not force_refresh:
        with _CACHE_LOCK:
            cached = _PLAN_CACHE.get(cache_key)
        if cached is not None:
            return json.loads(json.dumps(cached))
    timeout = int(os.getenv("SNF_PLAN_TIMEOUT", "30"))
    try:
        raw, model_id = llm.chat_json(
            SNF_PLAN_SYSTEM,
            json.dumps(payload, indent=2),
            schema=PLAN_SCHEMA,
            max_tokens=2000,
            timeout=timeout,
        )
        plan = _sanitize_llm_plan(raw, fallback, match, model_id, allowed_evidence)
    except Exception:
        return {
            **fallback,
            "source": "deterministic",
            "fallback_reason": "Model unavailable; deterministic fallback plan used.",
        }
    with _CACHE_LOCK:
        _PLAN_CACHE[cache_key] = json.loads(json.dumps(plan))
    return plan
