"""One extraction call: facts with exact quotes, shared by the medication, monitoring and facility vectors.

AI extracts facts with citations; plain rules (engine/rules_*.py) make the calls.
Every quote is checked against its source document; facts whose quote is not found are rejected.

Usage: python -m engine.extract data/synthetic/patient_record.json [-o out/SYN-001/extraction.json]
"""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from engine import llm

PROMPT_VERSION = "extract-v8"

MED_ACTIONS = ["new", "continue", "hold", "stop", "resume", "change", "listed"]
FACTORS = {
    "mobility": ["dependent", "moderate_assist", "assisted", "supervised", "independent"],
    "stairs": ["assisted", "independent"],
    "cognition": ["impaired", "resolved_delirium", "intact"],
    "caregiver": ["none", "limited", "available"],
    "wound": ["complex", "needs_care", "healing", "none"],
    "vitals": ["unstable", "abnormal", "stable"],
    "readmission_risk": ["high", "moderate", "low"],
}
LEVELS = sorted({lvl for v in FACTORS.values() for lvl in v})
NEEDS = ["wound_care", "iv_therapy", "dialysis", "respiratory_therapy", "ventilator", "stroke_rehab", "bariatric", "memory_care", "cardiac_monitoring", "oxygen"]
CHANGE_CATEGORIES = ["new_medication", "medication_stopped", "vital_signs", "function", "discharge_readiness",
                     "discharge_plan", "fall", "fall_with_injury", "hypoglycemia", "condition", "other"]
MEASURES = ["systolic_bp", "spo2_rest", "spo2_exertion", "hospital_score", "four_at", "cam_positive",
            "vasopressor", "new_continuous_oxygen", "continuous_oxygen_discontinued"]
HANDOFF_ITEMS = ["medication_list_with_reasons", "hold_resume_criteria", "anticoagulant_stop_date",
                 "caregiver_contact", "pending_tasks"]

SYSTEM = f"""You extract facts from synthetic clinical documents for a care transitions risk engine.
Rules decide risk later; your only job is faithful extraction with citations.

Hard rules:
- Every fact has "document" (the document id) and "quote": an EXACT, contiguous, verbatim span copied from that one document. No paraphrase, no ellipsis, no merging sentences. Keep quotes short (one clause or sentence).
- Extract only what the document states. Never infer missing facts. If something is explicitly documented as absent (e.g. "No family contact today"), extract that.
- Use null for fields that do not apply.

Fact kinds:
1. "medication": one fact per drug mention per document. Fields: drug (generic name, lowercase, include formulation such as "metoprolol tartrate"), dose, route, frequency, stop_date (YYYY-MM-DD if stated or computable from the document; otherwise null), reason (only if stated), action:
   new = started for the first time in this document; continue = continued/ordered as before; hold = held/paused; stop = discontinued (including when converted to another drug: the old drug is "stop", the new one "new"); resume = restarted after a hold; change = dose/frequency changed; listed = appears on a home/pharmacy list.
   For holds, stops and switches, quote the explicit action and its stated reason when they appear together. Never mark a drug stopped just because it is absent from a list or temporarily held.
2. "monitoring": factor and level. Factors and allowed levels:
   mobility: dependent (assist of 2, unable to walk), moderate_assist (transfers with moderate assist), assisted (contact guard or minimal assist), supervised (standby assist), independent.
   stairs: assisted (contact guard or hands-on assistance), independent; report separately from walking.
   cognition: impaired (current confusion, delirium, dementia), resolved_delirium (explicitly resolved during this admission), intact (oriented).
   caregiver: none (lives alone with nobody able to help), limited (lives alone but a family member is nearby part time or availability unclear), available (caregiver confirmed able to help).
   wound: complex (aseptic dressing with prescription treatment, stage 3 or 4 pressure injury, or wound vac), needs_care (other wounds needing nursing), healing, none.
   vitals: unstable (needs vasopressors/ICU-level), abnormal (out of range but not unstable), stable.
   readmission_risk: high, moderate, low (only if a document states it).
   Never merge sentences into one quote. Rate mobility on walking and transfers only.
   Also set "value": a short plain-language summary of the fact.
3. "communication": a documented update, teaching or conversation with the patient or family/caregiver, OR an explicit statement that no such contact happened (no_contact=true). Fields: with (list of "patient" and/or caregiver ids such as "CG-1"), topics (list of short strings; name drugs by the same generic name used in medication facts, e.g. "warfarin" not "Coumadin"; spell out abbreviations, e.g. "blood pressure" not "BP"), teach_back (true only if teach-back/return demonstration is documented), no_contact.
   Also extract interpreter (qualified, in_person_staff, family, unqualified, none, unknown), and transfer_notification (true only if the caregiver was told of the transfer).
   For an update about a specific episode of hypoglycemia, set notified_event_time to that episode's time (not the time of the update) only if the quoted text identifies the episode and its date and clock time are documented or directly recoverable in context. Do not set it for general teaching or an update that does not identify the episode.
4. "change": a significant event; category is one of {", ".join(CHANGE_CATEGORIES)}. Field: description. For a fall, distinguish falls with documented injury. Use hypoglycemia for a documented episode of low blood sugar, not a history or risk of hypoglycemia. Separate episodes into separate facts with their documented event times.
5. "care_need": a care capability the receiving facility must provide: {", ".join(NEEDS)}. Field: need.
6. "caregiver_supervision": whether a caregiver is confirmed able to provide supervision/help after discharge. status: confirmed, not_available, unknown (when a document says it is needed or undetermined). Field: value.
7. "measure": metric is one of {", ".join(MEASURES)}. Use number for an observed numeric reading/score and 1 for an explicitly positive boolean event. Emit separate facts for separate measured readings; never infer a reading or a positive test.
   Use continuous_oxygen_discontinued only for an explicit stop of continuous oxygen (including a documented switch to intermittent use), not stable vitals or a single room-air measurement.
8. "handoff": an element explicitly present in the hospital discharge summary. Set handoff_item to one of {", ".join(HANDOFF_ITEMS)}. Do not use medication_list_with_reasons unless the list and reasons for the changes are documented. Do not use caregiver_contact for outreach without contact details.
9. "sbar": an SBAR note sent back to the hospital or primary care provider. Set recipient to hospital or pcp, and topics to the risks actually covered.

Use event_time on timed events, measurements, updates, medication orders and SBAR only when date and clock time are documented or directly recoverable in context. Use ISO 8601 (preserve the documented timezone if given); never invent a clock time.

Also return "document_stages": map every document id to exactly one stage id from the episode stages, using dates and document type (e.g. SNF documents belong to SNF stages; the hospital discharge summary to the hospital discharge stage).
Return JSON only."""


def _schema(stage_ids, doc_ids):
    nullable = lambda t, extra=None: {"type": [t, "null"], **({"enum": extra + [None]} if extra else {})}
    fact = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "kind": {"type": "string", "enum": list(_REQUIRED_FACT_FIELDS)},
            "document": {"type": "string", "enum": doc_ids},
            "quote": {"type": "string"},
            "drug": nullable("string"),
            "dose": nullable("string"),
            "route": nullable("string"),
            "frequency": nullable("string"),
            "action": nullable("string", MED_ACTIONS),
            "stop_date": nullable("string"),
            "reason": nullable("string"),
            "factor": nullable("string", list(FACTORS)),
            "level": nullable("string", LEVELS),
            "value": nullable("string"),
            "with": {"type": ["array", "null"], "items": {"type": "string"}},
            "topics": {"type": ["array", "null"], "items": {"type": "string"}},
            "teach_back": {"type": ["boolean", "null"]},
            "no_contact": {"type": ["boolean", "null"]},
            "category": nullable("string", CHANGE_CATEGORIES),
            "description": nullable("string"),
            "need": nullable("string", NEEDS),
            "status": nullable("string", ["confirmed", "not_available", "unknown"]),
            "event_time": nullable("string"),
            "notified_event_time": nullable("string"),
            "interpreter": nullable("string", ["qualified", "in_person_staff", "family", "unqualified", "none", "unknown"]),
            "transfer_notification": nullable("boolean"),
            "metric": nullable("string", MEASURES),
            "number": nullable("integer"),
            "handoff_item": nullable("string", HANDOFF_ITEMS),
            "recipient": nullable("string", ["hospital", "pcp"]),
        },
        "required": ["kind", "document", "quote", "drug", "dose", "route", "frequency", "action", "stop_date", "reason", "factor", "level",
                     "value", "with", "topics", "teach_back", "no_contact", "category", "description", "need", "status",
                     "event_time", "notified_event_time", "interpreter", "transfer_notification", "metric", "number", "handoff_item", "recipient"],
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "document_stages": {
                "type": "array",
                "items": {"type": "object", "additionalProperties": False,
                          "properties": {"document": {"type": "string", "enum": doc_ids}, "stage": {"type": "string", "enum": stage_ids}},
                          "required": ["document", "stage"]},
            },
            "facts": {"type": "array", "items": fact},
        },
        "required": ["document_stages", "facts"],
    }


def _user_prompt(record):
    p = record["patient"]
    profile = {k: p.get(k) for k in ["id", "age", "sex", "languages", "home_area", "lives_with", "caregivers", "history", "allergies"]}
    stages = [{k: s.get(k) for k in ["stage", "label", "date", "start", "end"] if s.get(k)} for s in record["episode"]["stages"]]
    docs = "\n\n".join(f"[{d['id']}] {d['type']} ({d['date']})\n{d['text']}" for d in record["documents"])
    return (f"Patient profile:\n{json.dumps(profile, indent=1)}\n\nEpisode stages (in order):\n{json.dumps(stages, indent=1)}\n\n"
            f"Documents:\n\n{docs}\n\nExtract all facts.")


def verify_quote(quote, doc_text):
    """Return (exact_span_from_document, method) or (None, reason)."""
    if not isinstance(quote, str) or not quote.strip():
        return None, "invalid quote"
    return (quote, "exact") if quote in doc_text else (None, "not_found")


_REQUIRED_FACT_FIELDS = {
    "medication": ("drug", "action"),
    "monitoring": ("factor", "level"),
    "communication": (),
    "change": ("category", "description"),
    "care_need": ("need",),
    "caregiver_supervision": ("status",),
    "measure": ("metric",),
    "handoff": ("handoff_item",),
    "sbar": ("recipient",),
}
_TYPES = {"string": str, "array": list, "boolean": bool, "integer": int}


def _fact_error(fact, properties):
    if not isinstance(fact, dict):
        return "fact must be an object"
    kind = fact.get("kind")
    if not isinstance(kind, str) or kind not in _REQUIRED_FACT_FIELDS:
        return "invalid kind"
    for key in ("document", "quote", *_REQUIRED_FACT_FIELDS[kind]):
        if not isinstance(fact.get(key), str) or not fact[key].strip():
            return f"invalid {key}"
    for key, spec in properties.items():
        value = fact.get(key)
        if value is None:
            continue
        field_type = spec["type"]
        expected = _TYPES[field_type[0] if isinstance(field_type, list) else field_type]
        if (type(value) is not expected
                or ("enum" in spec and value not in spec["enum"])
                or (expected is list and any(not isinstance(item, str) for item in value))):
            return f"invalid {key}"
    if kind == "monitoring" and fact["level"] not in FACTORS[fact["factor"]]:
        return "invalid level for factor"
    if kind == "measure" and fact.get("number") is None:
        return "missing number"
    for field in ("event_time", "notified_event_time"):
        if fact.get(field):
            try:
                datetime.fromisoformat(fact[field].replace("Z", "+00:00"))
            except ValueError:
                return f"invalid {field}"
    return None


def _stage_by_date(record, doc):
    stages = record["episode"]["stages"]
    d = doc["date"]
    is_snf = "snf" in doc["type"].lower()
    hits = []
    for s in stages:
        if s.get("date") == d or (s.get("start") and s["start"] <= d <= s.get("end", d)):
            hits.append(s["stage"])
    if not hits:
        prior = [s["stage"] for s in stages if (s.get("date") or s.get("start") or "") <= d]
        return prior[-1] if prior else stages[0]["stage"]
    snf_hits = [h for h in hits if "snf" in h]
    if is_snf and snf_hits:
        return snf_hits[0]
    non_snf = [h for h in hits if "snf" not in h]
    return (non_snf or hits)[-1]


def clean_facts(record, raw):
    if not isinstance(raw, dict) or not isinstance(raw.get("facts"), list):
        raise ValueError("Extraction must be an object with a facts array")
    docs = {d["id"]: d for d in record["documents"]}
    stage_ids = [s["stage"] for s in record["episode"]["stages"]]
    properties = _schema(stage_ids, list(docs))["properties"]["facts"]["items"]["properties"]
    ds = raw.get("document_stages") or []
    if isinstance(ds, dict):
        pairs = ds.items()
    elif isinstance(ds, list):
        pairs = ((x.get("document"), x.get("stage")) for x in ds if isinstance(x, dict))
    else:
        pairs = ()
    stages = {doc: st for doc, st in pairs if isinstance(doc, str) and doc in docs and st in stage_ids}
    for did, d in docs.items():
        stages.setdefault(did, _stage_by_date(record, d))
    facts, rejected = [], []
    for f in raw["facts"]:
        reason = _fact_error(f, properties)
        if reason:
            rejected.append({**(f if isinstance(f, dict) else {"fact": f}), "_reject": reason})
            continue
        d = docs[f["document"]]
        span, how = verify_quote(f.get("quote"), d["text"])
        if span is None:
            rejected.append({**f, "_reject": how})
            continue
        f = {k: v for k, v in f.items() if k in properties and v not in (None, [], "")}
        f.update(quote=span, quote_check=how, date=d["date"], stage=stages[d["id"]])
        if f.get("drug"):
            f["drug"] = f["drug"].lower().strip()
        facts.append(f)
    for i, f in enumerate(facts, 1):
        f["id"] = f"X{i:03d}"
    return stages, facts, rejected


def doc_hash(record):
    h = hashlib.sha256()
    h.update(PROMPT_VERSION.encode())
    h.update(_user_prompt(record).encode())
    return h.hexdigest()[:16]


def extract(record):
    doc_ids = [d["id"] for d in record["documents"]]
    stage_ids = [s["stage"] for s in record["episode"]["stages"]]
    raw, model = llm.chat_json(SYSTEM, _user_prompt(record), _schema(stage_ids, doc_ids))
    stages, facts, rejected = clean_facts(record, raw)
    return {
        "_note": "Facts extracted by an open-weight model; every quote verified against its source document.",
        "schema_version": "0.1",
        "patient_id": record["patient"]["id"],
        "prompt_version": PROMPT_VERSION,
        "documents_hash": doc_hash(record),
        "model": model,
        "extracted_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "document_stages": stages,
        "facts": facts,
        "rejected": rejected,
        "raw": raw,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("record")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    record = json.load(open(a.record))
    out = Path(a.out or f"out/{record['patient']['id']}/extraction.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    res = extract(record)
    out.write_text(json.dumps(res, indent=2))
    kinds = {}
    for f in res["facts"]:
        kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
    print(f"{out}: {len(res['facts'])} facts {kinds}, {len(res['rejected'])} rejected, model {res['model']}")


if __name__ == "__main__":
    main()
