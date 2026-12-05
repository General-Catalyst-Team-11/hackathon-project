"""One extraction call: facts with exact quotes, shared by the medication, monitoring and facility vectors.

AI extracts facts with citations; plain rules (engine/rules_*.py) make the calls.
Every quote is checked against its source document; facts whose quote is not found are rejected.

Usage: python -m engine.extract data/synthetic/patient_record.json [-o out/SYN-001/extraction.json]
"""
import argparse
import difflib
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from engine import llm

PROMPT_VERSION = "extract-v3"

MED_ACTIONS = ["new", "continue", "hold", "stop", "resume", "change", "listed"]
FACTORS = {
    "mobility": ["dependent", "assisted", "supervised", "independent"],
    "cognition": ["impaired", "intact"],
    "caregiver": ["none", "limited", "available"],
    "wound": ["needs_care", "healing", "none"],
    "vitals": ["unstable", "abnormal", "stable"],
    "readmission_risk": ["high", "moderate", "low"],
}
LEVELS = sorted({lvl for v in FACTORS.values() for lvl in v})
NEEDS = ["wound_care", "iv_therapy", "dialysis", "respiratory_therapy", "ventilator", "stroke_rehab", "bariatric", "memory_care", "cardiac_monitoring", "oxygen"]
CHANGE_CATEGORIES = ["new_medication", "medication_stopped", "vital_signs", "function", "discharge_readiness", "condition", "other"]

SYSTEM = f"""You extract facts from synthetic clinical documents for a care transitions risk engine.
Rules decide risk later; your only job is faithful extraction with citations.

Hard rules:
- Every fact has "document" (the document id) and "quote": an EXACT, contiguous, verbatim span copied from that one document. No paraphrase, no ellipsis, no merging sentences. Keep quotes short (one clause or sentence).
- Extract only what the document states. Never infer missing facts. If something is explicitly documented as absent (e.g. "No family contact today"), extract that.
- Use null for fields that do not apply.

Fact kinds:
1. "medication": one fact per drug mention per document. Fields: drug (generic name, lowercase, include formulation such as "metoprolol tartrate"), dose, route, frequency, stop_date (YYYY-MM-DD if stated or computable from the document; otherwise null), reason (only if stated), action:
   new = started for the first time in this document; continue = continued/ordered as before; hold = held/paused; stop = discontinued (including when converted to another drug: the old drug is "stop", the new one "new"); resume = restarted after a hold; change = dose/frequency changed; listed = appears on a home/pharmacy list.
2. "monitoring": factor and level. Factors and allowed levels:
   mobility: dependent (assist of 2, unable to walk), assisted (hands-on help such as contact guard or min assist for walking/transfers), supervised (standby assist or supervision only), independent.
   cognition: impaired (current confusion, delirium, dementia), intact (oriented; delirium resolved).
   caregiver: none (lives alone with nobody able to help), limited (lives alone but a family member is nearby part time or availability unclear), available (caregiver confirmed able to help).
   wound: needs_care (incision with staples/sutures, dressing, or open wound), healing (healing, no drainage), none.
   vitals: unstable (needs vasopressors/ICU-level), abnormal (out of range but not unstable), stable.
   readmission_risk: high, moderate, low (only if a document states it).
   One monitoring fact per sentence; never merge sentences into one quote. Rate mobility on walking and transfers only; mention stairs in "value" but do not let stairs set the level.
   Also set "value": a short plain-language summary of the fact.
3. "communication": a documented update, teaching or conversation with the patient or family/caregiver, OR an explicit statement that no such contact happened (no_contact=true). Fields: with (list of "patient" and/or caregiver ids such as "CG-1"), topics (list of short strings; name drugs by the same generic name used in medication facts, e.g. "warfarin" not "Coumadin"; spell out abbreviations, e.g. "blood pressure" not "BP"), teach_back (true only if teach-back/return demonstration is documented), no_contact.
4. "change": a clinically significant change at the time of the document that the patient/family should hear about: new_medication, medication_stopped, vital_signs, function, discharge_readiness, condition, other. Field: description.
5. "care_need": a care capability the receiving facility must provide: {", ".join(NEEDS)}. Field: need.
6. "caregiver_supervision": whether a caregiver is confirmed able to provide supervision/help after discharge. status: confirmed, not_available, unknown (when a document says it is needed or undetermined). Field: value.

Also return "document_stages": map every document id to exactly one stage id from the episode stages, using dates and document type (e.g. SNF documents belong to SNF stages; the hospital discharge summary to the hospital discharge stage).
Return JSON only."""


def _schema(stage_ids, doc_ids):
    nullable = lambda t, extra=None: {"type": [t, "null"], **({"enum": extra + [None]} if extra else {})}
    fact = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "kind": {"type": "string", "enum": ["medication", "monitoring", "communication", "change", "care_need", "caregiver_supervision"]},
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
        },
        "required": ["kind", "document", "quote", "drug", "dose", "route", "frequency", "action", "stop_date", "reason", "factor", "level",
                     "value", "with", "topics", "teach_back", "no_contact", "category", "description", "need", "status"],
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


_TRANS = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-"})


def _norm_with_map(text):
    """Lowercase, unify punctuation, collapse whitespace; return normalized text and index map to the original."""
    out, idx, prev_space = [], [], False
    for i, ch in enumerate(text.translate(_TRANS)):
        if ch.isspace():
            if prev_space:
                continue
            ch, prev_space = " ", True
        else:
            prev_space = False
        low = ch.lower()
        out.append(low)
        idx.extend([i] * len(low))
    return "".join(out), idx


def _numbers(text):
    return re.findall(r"\d+(?:\.\d+)?", text)


def verify_quote(quote, doc_text, fuzzy_threshold=0.9):
    """Return (exact_span_from_document, method) or (None, reason)."""
    q = (quote or "").strip().strip('"').strip()
    if not q:
        return None, "empty"
    if q in doc_text:
        return q, "exact"
    nt, idx = _norm_with_map(doc_text)
    nq, _ = _norm_with_map(q)
    nq = nq.strip().rstrip(".")
    pos = nt.find(nq)
    if pos >= 0:
        return doc_text[idx[pos]: idx[pos + len(nq) - 1] + 1], "normalized"
    # fuzzy: best window of the same length over the document
    best, best_pos = 0.0, -1
    n = len(nq)
    if n < 12:
        return None, "not_found"
    nums = _numbers(nq)
    for start in range(0, max(1, len(nt) - n + 1)):
        if _numbers(nt[start:start + n]) != nums:
            continue
        r = difflib.SequenceMatcher(None, nq, nt[start:start + n], autojunk=False).ratio()
        if r > best:
            best, best_pos = r, start
    if best >= fuzzy_threshold:
        return doc_text[idx[best_pos]: idx[min(best_pos + n, len(idx)) - 1] + 1], f"fuzzy:{best:.2f}"
    return None, f"not_found(best {best:.2f})"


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
    docs = {d["id"]: d for d in record["documents"]}
    stage_ids = [s["stage"] for s in record["episode"]["stages"]]
    ds = raw.get("document_stages") or []
    pairs = ds.items() if isinstance(ds, dict) else ((x.get("document"), x.get("stage")) for x in ds if isinstance(x, dict))
    stages = {doc: st for doc, st in pairs if doc in docs and st in stage_ids}
    for did, d in docs.items():
        stages.setdefault(did, _stage_by_date(record, d))
    facts, rejected = [], []
    for f in raw.get("facts", []):
        d = docs.get(f.get("document"))
        if d is None:
            rejected.append({**f, "_reject": "unknown document"})
            continue
        if f.get("kind") == "medication" and not (f.get("drug") or "").strip():
            rejected.append({**f, "_reject": "medication without drug name"})
            continue
        span, how = verify_quote(f.get("quote"), d["text"])
        if span is None:
            rejected.append({**f, "_reject": how})
            continue
        if f.get("kind") == "medication" and how.startswith("fuzzy") and f["drug"].lower().split()[0] not in span.lower():
            rejected.append({**f, "_reject": f"drug not in fuzzy-matched span ({how})"})
            continue
        f = {k: v for k, v in f.items() if v not in (None, [], "")}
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
    h.update(json.dumps(record["documents"], sort_keys=True).encode())
    h.update(json.dumps(record["episode"]["stages"], sort_keys=True).encode())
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
