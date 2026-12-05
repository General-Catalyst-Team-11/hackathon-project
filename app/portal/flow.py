import hashlib
import json
import os
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from engine import extract, facilities, pipeline, rules_engine
from med_engine.run import run as medication


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/synthetic"
STAGES = ("hospital_discharge", "snf_admission", "snf_day4")
RECORDS = {"SYN-001": DATA / "patient_record.json", **{
    path.parent.name: path for path in DATA.glob("patients/*/patient_record.json")
}}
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


def record_for(upload):
    patient = upload.get("patient") if isinstance(upload, dict) else None
    pid = patient.get("id") if isinstance(patient, dict) else None
    path = RECORDS.get(pid) if isinstance(pid, str) else None
    if not path or upload != read(path):
        raise ValueError("Upload an unmodified synthetic patient_record.json from this repository.")
    return pid


def assess(pid, stage, selected=None):
    record = read(RECORDS[pid])
    raw = read(ROOT / "engine/fixtures/SYN-001_raw_extraction.json") if pid == "SYN-001" else {}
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
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "record.json"
        path.write_text(json.dumps(record))
        med = medication(path)
        path.write_text(json.dumps(med))
        extraction = {"facts": [], "rejected": []}
        if raw:
            scoped = {**raw, "facts": [f for f in raw["facts"] if f.get("document") in docs]}
            _, facts, rejected = extract.clean_facts(record, scoped)
            extraction = {"facts": facts, "rejected": rejected, "model": "Saved, verified extraction"}
        elif os.getenv("LLM_BASE_URL"):
            try:
                extraction = extract.extract(record)
            except Exception:
                limits.append("The configured extraction service did not return a usable result.")
        if extraction["facts"]:
            output = pipeline.run(record, extraction, path)
        else:
            output = {**med, "tiers": {}, "facilities": [], "facility_alternatives": []}
            limits.append("Monitoring, communication, and tier-based facility assessment were not scored. No verified extraction was available.")
    return {"findings": output, "limits": limits, "documents": docs,
            "recommendations": rank(record, extraction, output, stage) if stage == STAGES[0] else []}


def rank(record, extraction, output, stage):
    tier = output["tiers"].get(stage, {}).get("tier")
    ctx = rules_engine.Context(record, extraction)
    distances = {}
    if record["patient"]["id"] == "SYN-001":
        for item in read(DATA / "facility_profiles_synthetic.json")["facilities"]:
            note = item["location_note"].partition("; ")[2]
            match = re.search(r"(\d+(?:\.\d+)?) miles", note)
            if match:
                distances[item["ccn"]] = (float(match[1]), note)
    candidates = []
    for ccn in facilities.DEMO_CCNS:
        item = rules_engine.evaluate_facility(ctx, ccn, tier, stage)
        if item is None:
            continue
        beds = item["context"]["beds_open_today_synthetic"]
        distance, basis = distances.get(ccn, (float("inf"), None))
        item.update(tier=tier, available=beds is not None and beds > 0, distance=basis)
        key = (bool(item["hard"]), not item["available"], len(item["fit"]) + len(item["other"]), distance, -(beds or 0), ccn)
        candidates.append((key, item))
    result = [item for _, item in sorted(candidates, key=lambda pair: pair[0])]
    for i, item in enumerate(result):
        item["top"] = i == 0 and item["available"] and not item["hard"]
    return result


def risk_key(item):
    fields = ("vector", "type", "concerns", "stages", "severity", "explanation", "evidence", "missing_information", "risk_factors")
    return hashlib.sha256(json.dumps([item.get(key) for key in fields], sort_keys=True).encode()).hexdigest()[:20]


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
    patient = read(RECORDS[pid])["patient"]
    return {"id": uuid4().hex, "patient_id": pid, "name": patient["display_name"],
            "source": source, "stage": STAGES[0], "assigned": None, "seen": False,
            "reviews": {}, "completed": {}, "changes": None, "assessment": assess(pid, STAGES[0])}


def advance(profile):
    idx = STAGES.index(profile["stage"])
    if idx + 1 == len(STAGES):
        raise ValueError("No later documents are bundled for this patient.")
    stage = STAGES[idx + 1]
    current = assess(profile["patient_id"], stage, profile["assigned"])
    changes = delta(profile["assessment"], current)
    for key in changes["tasks"]:
        profile["completed"].pop(key, None)
    previous = followup_keys(profile["assessment"]["findings"]["findings"])
    remaining = followup_keys(current["findings"]["findings"])
    for key in previous - remaining:
        profile["completed"].pop(key, None)
    profile.update(stage=stage, changes=changes, assessment=current)


def view(profile):
    assessment = profile["assessment"]
    findings = assessment["findings"]
    return {**profile, "assessment": {
        **assessment, "tiers": {stage: {**tier, **rules_engine.RULES["tiers"].get(str(tier["tier"]), {})}
                               for stage, tier in findings["tiers"].items()},
        "followups": risk_followups(findings["findings"]),
        "findings": {**findings, "findings": [{**item, "key": risk_key(item)} for item in findings["findings"]],
                     "tasks": [{**item, "key": task_key(item), "version": task_version(item)}
                               for item in findings["tasks"]]},
    }}
