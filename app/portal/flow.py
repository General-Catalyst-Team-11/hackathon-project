import hashlib
import json
import os
from copy import deepcopy
from pathlib import Path

from engine import extract, facilities, pipeline, rules_engine
from med_engine.run import run_record as medication

from . import personas
from .agents import placement_agent, snf_agent


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/synthetic"
STAGES = ("hospital_discharge", "snf_admission", "snf_day4")
SAMPLES = Path(__file__).with_name("samples")
EPIC_PATIENT = "SYN-001"
ORIGINAL_PATIENTS = (EPIC_PATIENT, "SYN-002")
EXISTING_PACKETS = ("SYN-003", "SYN-004", "SYN-005")
DEMO_PATIENTS = (*ORIGINAL_PATIENTS, *EXISTING_PACKETS, *(f"SYN-{n}" for n in range(101, 111)))
FOLLOWUPS = {
    "interaction": (
        "Verify both orders and the last doses in the medication administration record.",
        "Ask the prescriber whether to hold or replace the newly added medication. Document the decision.",
        "Ask the clinician to confirm a plan to check for signs of bleeding each shift. Document observations under the approved plan.",
    ),
    "duplication": (
        "Compare the listed formulations, schedules, and last doses against the transfer orders.",
        "Ask the prescriber which order is intended and document the clarification.",
    ),
    "duration": (
        "Compare the intended stop date in the discharge packet with the SNF order.",
        "Ask the prescriber to confirm the stop date or review date. Document the response.",
    ),
    "allergy_conflict": (
        "Verify the recorded allergy and reaction against the transfer packet.",
        "Flag the order for prescriber review and document the confirmed plan.",
    ),
    "omission": (
        "Check the transfer orders for an intended stop, hold, or resume condition.",
        "Ask the prescriber to confirm the medication plan and document who will follow up.",
    ),
    "dose": (
        "Compare the dose, units, and schedule across the transfer and SNF orders.",
        "Ask the prescriber to verify the intended dose and document the reason for any change.",
    ),
    "tier": (
        "Review the cited risk factors and confirm the monitoring cadence with the care team.",
        "Document who will perform the checks and when the clinician will reassess.",
    ),
    "communication_gap": (
        "Verify the authorized contact, preferred language, and interpreter needs.",
        "Review what update is due, then document outreach, the outcome, and any next attempt.",
    ),
    "fit": (
        "Verify the flagged capability and coverage for this patient's needs with the receiving team.",
        "Escalate any unresolved gap to the care team and document its decision.",
    ),
}


def read(path):
    return json.loads(path.read_text())


RECORDS = {pid: read(DATA / "patients" / pid / "patient_record.json" if pid in EXISTING_PACKETS else
                     SAMPLES / f"{pid}-discharge-packet.json") for pid in DEMO_PATIENTS}


def record_for(upload):
    patient = upload.get("patient") if isinstance(upload, dict) else None
    pid = patient.get("id") if isinstance(patient, dict) else None
    if pid not in DEMO_PATIENTS or upload != RECORDS[pid]:
        raise ValueError("Upload an unmodified bundled synthetic demo packet.")
    return pid


def assess(pid, stage, selected=None, progress=lambda *_: None, *, reviews=None, saved_extraction=None):
    progress("extraction", "running")
    record = deepcopy(RECORDS[pid])
    fixture = ROOT / "engine/fixtures" / f"{pid}_raw_extraction.json"
    raw = read(fixture) if fixture.is_file() else {}
    document_stages, _, _ = extract.clean_facts(record, {**raw, "facts": []})
    episode = record["episode"]
    index = next(i for i, item in enumerate(episode["stages"]) if item["stage"] == stage)
    episode["stages"] = episode["stages"][:index + 1]
    included = {item["stage"] for item in episode["stages"]}
    if selected and "snf_admission" in included:
        admission = next(item for item in episode["stages"] if item["stage"] == "snf_admission")
        admission["facility"] = {"ccn": selected}
    record["documents"] = [doc for doc in record["documents"] if document_stages[doc["id"]] in included]
    record["medication_lists"] = {key: value for key, value in record["medication_lists"].items() if key in included}
    docs = [doc["id"] for doc in record["documents"]]
    limits = []
    extraction = {"facts": [], "rejected": []}
    if saved_extraction is not None:
        extraction = saved_extraction
    elif raw:
        scoped = {**raw, "facts": [f for f in raw["facts"] if f.get("document") in docs]}
        _, facts, rejected = extract.clean_facts(record, scoped)
        extraction = {"facts": facts, "rejected": rejected, "model": "Saved, verified extraction"}
    elif pid in ORIGINAL_PATIENTS and os.getenv("LLM_BASE_URL"):
        try:
            extraction = extract.extract(record)
        except Exception:
            limits.append("The configured extraction service did not return a usable result.")
    assessed = bool(extraction["facts"])
    progress("extraction", "done" if assessed else "not assessed")
    progress("medication", "running")
    progress("interactions", "running")
    if assessed:
        progress("monitoring", "running")
        progress("facility", "running")
        output = pipeline.run(record, extraction, communication_status=(
            lambda item: reviews.get(risk_key(item), item["review_status"])
        ) if reviews else None)
    else:
        med = medication(record, facts=[])
        output = {**med, "tiers": {}, "facilities": [], "facility_alternatives": []}
        limits.append("Monitoring, communication, and tier-based facility assessment were not scored. No verified extraction was available.")
    progress("medication", "done")
    progress("interactions", "done")
    progress("monitoring", "done" if assessed else "not assessed")
    progress("facility", "done" if assessed else "not assessed")
    recommendations = []
    if stage == STAGES[0]:
        progress("ranking", "running")
        recommendations = rank(record, extraction, output, stage)
        progress("ranking", "done")
    else:
        progress("ranking", "not applicable")
    return {"findings": output, "limits": limits, "documents": docs, "recommendations": recommendations,
            "_extraction": extraction}


def rank(record, extraction, output, stage):
    stage_tier = output["tiers"].get(stage, {})
    tier = stage_tier.get("allowed_tier", stage_tier.get("tier"))
    ctx = rules_engine.Context(record, extraction)
    result = rules_engine.rank_facilities(ctx, tier, stage)
    for i, item in enumerate(result):
        item["top"] = i == 0 and item["available"] and not item["hard"]
    return result


def risk_key(item):
    fields = ("vector", "type", "concerns", "stages", "severity", "explanation", "evidence", "missing_information", "risk_factors")
    return hashlib.sha256(json.dumps([item.get(key) for key in fields], sort_keys=True).encode()).hexdigest()[:20]


def risk_identity(item):
    return json.dumps([item["vector"], item["type"], sorted(item["concerns"])])


def risk_followups(findings):
    result = {}
    for item in findings:
        key = risk_key(item)
        descriptions = FOLLOWUPS.get(item["type"], ("Verify the cited record and document your review.",))
        result[key] = [{"key": f"followup:{key}:{index}", "description": description}
                       for index, description in enumerate(descriptions)]
    return result


def followup_keys(findings):
    return {task["key"] for tasks in risk_followups(findings).values() for task in tasks}


def task_key(item):
    return json.dumps([item["type"], item["concerns"]])


def task_state(item):
    return item["status"], item["description"], item["evidence"]


def task_version(item):
    return hashlib.sha256(json.dumps(task_state(item), sort_keys=True).encode()).hexdigest()


def delta(previous, current):
    old, new = previous["findings"], current["findings"]
    previous_risks = {risk_key(item) for item in old["findings"]}
    previous_tasks = {task_key(item): task_state(item) for item in old["tasks"]}
    new_docs = set(current["documents"]) - set(previous["documents"])
    return {"risks": [risk_key(item) for item in new["findings"] if risk_key(item) not in previous_risks],
            "tasks": [task_key(item) for item in new["tasks"] if previous_tasks.get(task_key(item)) != task_state(item)],
            "documents": len(new_docs)}


def create(pid, source):
    patient = RECORDS[pid]["patient"]
    return {"id": pid, "patient_id": pid, "name": patient["display_name"],
            "source": source, "stage": STAGES[0], "assigned": None, "seen": False,
            "reviews": {}, "completed": {}, "changes": None, "assessment": assess(pid, STAGES[0])}


def advance(profile):
    idx = STAGES.index(profile["stage"])
    if idx + 1 == len(STAGES) or not any(
            item["stage"] == STAGES[idx + 1] for item in RECORDS[profile["patient_id"]]["episode"]["stages"]):
        raise ValueError("No later documents are bundled for this patient.")
    stage = STAGES[idx + 1]
    current = assess(profile["patient_id"], stage, profile["assigned"], reviews=profile.get("reviews"))
    changes = delta(profile["assessment"], current)
    for key in changes["tasks"]:
        profile["completed"].pop(key, None)
    previous = followup_keys(profile["assessment"]["findings"]["findings"])
    remaining = followup_keys(current["findings"]["findings"])
    for key in previous - remaining:
        profile["completed"].pop(key, None)
    hospital_reviews = profile.get("hospital_review", {})
    if hospital_reviews:
        for risk in portal_risks(profile):
            if risk["key"] in hospital_reviews:
                hospital_reviews[risk["key"]].setdefault("identity", risk_identity(risk))
    profile.update(stage=stage, changes=changes, assessment=current)


def portal_risks(profile):
    findings = profile["assessment"]["findings"]
    risks = [{**item, "key": risk_key(item)} for item in findings["findings"]]
    for task in findings["tasks"]:
        stage = profile["stage"]
        if task["type"] != "resume_check" or "lisinopril" not in task["concerns"]:
            continue
        details = task.get("stage_details", {}).get(stage, task)
        if not details["evidence"]:
            continue
        risks.append({"id": task["id"], "key": "hold:" + task_version(task), "vector": "medication",
                      "type": "hold_handoff", "concerns": task["concerns"], "stages": [stage],
                      "title": "Held medication: lisinopril restart plan",
                      "severity": None, "review_status": "pending", "missing_information": [],
                      "explanation": ("The discharge record gives a restart condition. The receiving team must "
                                      "verify that the plan is carried into its orders and confirm who will reassess."),
                      "evidence": details["evidence"], "mitigation_task": task_key(task)})
    return risks


def receipt_for(profile):
    return profile.get("receipt") or {
        "status": "accepted" if profile["stage"] != STAGES[0] else "pending",
        "offer": "",
    }


def eligible_recommendations(profile):
    rejected = {item["ccn"] for item in profile.get("rejections", [])}
    return [{**item, "top": i == 0 and item["available"] and not item["hard"]}
            for i, item in enumerate(item for item in profile["assessment"]["recommendations"] if item["ccn"] not in rejected)]


def marketplace_candidates(profile):
    return [item for item in eligible_recommendations(profile) if item["available"] and not item["hard"]][:3]


def discharge_status(profile):
    if profile["stage"] != STAGES[0]:
        return "placed_in_snf"
    if profile["assigned"] and receipt_for(profile)["status"] == "accepted":
        return "placed_in_snf"
    if any(offer["status"] == "provisional" for offer in
           profile.get("marketplace", {}).get("offers", {}).values()):
        return "awaiting_snf_placement"
    if profile["assigned"] or any(offer["status"] == "pending" for offer in
                                  profile.get("marketplace", {}).get("offers", {}).values()):
        return "tasks_pending_from_snf_nurse"
    return "needs_new_discharge"


def marketplace_offer(profile, ccn):
    return profile.get("marketplace", {}).get("offers", {}).get(ccn)


def persona_view(profile, receiving_ccn=None):
    ccns = [receiving_ccn] if receiving_ccn else [
        *(item["ccn"] for item in profile["assessment"]["recommendations"]),
        *profile.get("marketplace", {}).get("offers", {}),
    ]
    return personas.build(profile, RECORDS[profile["patient_id"]], ccns)


def view(profile, receiving_ccn=None):
    marketplace = profile.get("marketplace")
    offer = marketplace_offer(profile, receiving_ccn)
    referral = placement_agent.DEMO_REFERRALS.get(profile["patient_id"])
    ccn = receiving_ccn or profile["assigned"]
    match = next((item for item in profile["assessment"]["recommendations"] if item["ccn"] == ccn), None)
    fit = placement_agent.fit(match)
    if offer and offer["status"] not in ("pending", "provisional", "accepted"):
        return {key: profile[key] for key in ("id", "patient_id", "name", "stage")} | {
            "receipt": offer, "assigned": None, "seen": offer.get("seen", False), "referral": referral,
            "receiving_fit": {"score": fit["score"], "reasons": []} if fit else None,
            "next_actions": [], "fit_verdict": {}}

    assessment = {k: v for k, v in profile["assessment"].items() if k != "_extraction"}
    findings = assessment["findings"]
    hospital_reviews = profile.get("hospital_review", {})
    by_identity = {review["identity"]: review for review in hospital_reviews.values() if "identity" in review}
    risks = []
    for risk in portal_risks(profile):
        review = hospital_reviews.get(risk["key"]) or by_identity.get(risk_identity(risk), {})
        risks.append({**risk, "hospital_note": review.get("note", "")})
    tier_finding = next((item for stage in reversed(STAGES[:STAGES.index(profile["stage"]) + 1])
                         for item in risks if item["type"] == "tier" and stage in item["stages"]), None)
    receipt = receipt_for(profile) if profile["assigned"] else None
    result = {**profile, "receipt": receipt, "discharge_status": discharge_status(profile),
        "referral": referral, "receiving_fit": fit,
        "marketplace_candidates": [item["ccn"] for item in marketplace_candidates(profile)],
        "assessment": {
        **assessment, "risks": risks, "tier_finding": tier_finding,
        "recommendations": [dict(item, placement_fit=placement_agent.fit(item))
                            for item in eligible_recommendations(profile)],
        "snf_guidance": snf_agent.guidance(risks, assessment["limits"], match),
        "tiers": {stage: {**tier, **rules_engine.RULES["tiers"].get(str(tier["tier"]), {})}
                               for stage, tier in findings["tiers"].items()},
        "followups": risk_followups(findings["findings"]),
        "findings": {**findings, "findings": [{**item, "key": risk_key(item)} for item in findings["findings"]],
                     "tasks": [{**item, "key": task_key(item), "version": task_version(item)}
                               for item in findings["tasks"]]},
    }}
    if receiving_ccn and marketplace:
        result.pop("marketplace", None)
        result.pop("rejections", None)
        result.pop("marketplace_candidates", None)
        result["placement_messages"] = [message for message in profile.get("placement_messages", [])
                                        if offer and message["ccn"] == receiving_ccn
                                        and message["offer"] == offer["offer"]]
        if offer and offer["status"] in ("pending", "provisional"):
            result.update(receipt=offer, seen=offer.get("seen", False), marketplace_receipt=True)
    if not receiving_ccn:
        if marketplace:
            private_keys = ("draft_plan", "draft_reason", "draft_context_version", "draft_id")
            result["marketplace"] = {
                **marketplace,
                "offers": {
                    offer_ccn: {k: v for k, v in offer_data.items() if k not in private_keys}
                    for offer_ccn, offer_data in marketplace["offers"].items()
                },
            }
        patient = RECORDS.get(profile["patient_id"], {}).get("patient", {})
        result["summary"] = {key: patient.get(key) for key in ("age", "home_area", "lives_with", "languages", "history")}
        data = persona_view(profile)
        result["exchange_patient"] = data["patient"]
        result["next_actions"] = placement_agent.next_actions(result, data)
    else:
        result["next_actions"] = []
    visible_ccns = {item["ccn"] for item in result["assessment"]["recommendations"]}
    visible_ccns.update((marketplace or {}).get("offers", {}))
    result["fit_verdict"] = {
        item["ccn"]: {**placement_agent.fit_verdict(item), "evidence": item["evidence"], "periods": item["periods"]}
        for item in assessment["recommendations"]
        if item["ccn"] in visible_ccns and (not receiving_ccn or item["ccn"] == receiving_ccn)
    }
    return result
