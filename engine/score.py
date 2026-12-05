"""Quick check of findings.json against an answer key (expected_findings.json format).

Usage: python -m engine.score out/SYN-001/findings.json data/synthetic/expected_findings.json [--vectors monitoring facility]
Use --record when patient_record.json is not beside the key.
"""
import argparse
import json
import re
from pathlib import Path


def _norm(s):
    return re.sub(r"[^a-z0-9 ]", " ", s.lower())


def _concern_match(a, b):
    ccn = lambda s: re.findall(r"\b\d{6}\b", s)
    for x in a:
        for y in b:
            if ccn(x) and set(ccn(x)) & set(ccn(y)):
                return True
            nx, ny = _norm(x).split(), _norm(y).split()
            if nx and ny and (" ".join(nx) in " ".join(ny) or " ".join(ny) in " ".join(nx)):
                return True
    return False


def match(exp, got):
    return (exp["vector"] == got["vector"] and exp.get("subtype") == got.get("subtype") and exp["type"] == got["type"]
            and (not exp.get("stages") or set(exp["stages"]) & set(got.get("stages", [])))
            and _concern_match(exp["concerns"], got["concerns"]))


def score(findings, key, vectors=None):
    exp = [e for e in key["findings"] if not vectors or e["vector"] in vectors]
    got = [g for g in findings["findings"] if not vectors or g["vector"] in vectors]
    caught, used = [], set()
    for e in exp:
        m = next((g for g in got if g["id"] not in used and match(e, g)), None)
        if m:
            used.add(m["id"])
        caught.append((e, m))
    false_pos = [g for g in got if g["id"] not in used]
    wrongly_flagged = [n for n in key.get("not_findings", []) if (not vectors or n["vector"] in vectors)
                       and any(n["vector"] == g["vector"] and _concern_match(n["concerns"], g["concerns"]) and g["type"] not in ("task",) for g in got)]
    return caught, false_pos, wrongly_flagged


_EXTERNAL_SOURCE = re.compile(
    r"(?:CMS (?:4pq5-n9py|fykj-qjee)|SYNTHETIC snf_capabilities_synthetic\.csv), CCN \d{6}(?: \(.+\))?"
)


def check_evidence(output, record, vectors=None):
    docs = {doc["id"]: doc["text"] for doc in record["documents"]}
    patient = record["patient"]
    people = {"patient": patient, **{person["id"]: person for person in patient.get("caregivers", [])}}
    external, bad = 0, []
    items = [f for f in output["findings"] if not vectors or f["vector"] in vectors]
    items.extend(t for t in output.get("tasks", []) if not vectors or t.get("vector", "medication") in vectors)
    for item in items:
        evidence = [(item["id"], entry) for entry in item.get("evidence", [])]
        evidence.extend((item["id"], f["evidence"]) for f in item.get("risk_factors", []))
        evidence.extend((f"{item['id']} ({stage})", entry)
                        for stage, detail in item.get("stage_details", {}).items()
                        for entry in detail.get("evidence", []))
        for label, entry in evidence:
            source, quote = entry.get("source"), entry.get("quote")
            valid = False
            if isinstance(source, str) and isinstance(quote, str) and quote.strip():
                if source in docs:
                    valid = quote in docs[source]
                elif source.startswith("patient."):
                    values = patient.get(source.removeprefix("patient."), [])
                    valid = isinstance(values, list) and quote in values
                elif source.startswith("patient_record.json, "):
                    person_id = source.removeprefix("patient_record.json, ")
                    person = people.get(person_id, {})
                    languages = person.get("languages") or []
                    language = person.get("preferred_language") or (languages[0] if languages else None)
                    valid = bool(language) and quote == f"{person_id} preferred_language: {language}"
                elif item.get("vector") == "facility" and _EXTERNAL_SOURCE.fullmatch(source):
                    external += 1
                    continue
            if not valid:
                bad.append((label, source))
    return bad, external


def check_expectations(output, key, caught, vectors=None):
    ids = {expected["id"]: actual["id"] for expected, actual in caught if actual is not None}
    severity, gates = [], []

    def check_gates(label, expected, actual):
        for field in ("tier", "calculated_tier", "allowed_tier", "blocked_by"):
            if field not in expected:
                continue
            want, got = expected[field], actual.get(field)
            if field == "blocked_by":
                want = sorted({ids.get(blocker, blocker) for blocker in want})
                got = sorted(set(got)) if got is not None else None
            if field not in actual or want != got:
                gates.append((label, field, want, got))

    for expected, actual in caught:
        if actual is not None and "severity" in expected and actual.get("severity") != expected["severity"]:
            severity.append((expected["id"], expected["severity"], actual.get("severity")))
        check_gates(expected["id"], expected, actual or {})
    if not vectors or "monitoring" in vectors:
        for stage, expected in key.get("tiers", {}).items():
            check_gates(stage, expected, output.get("tiers", {}).get(stage, {}))
    return severity, gates


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("findings")
    ap.add_argument("key")
    ap.add_argument("--vectors", nargs="*")
    ap.add_argument("--record", type=Path)
    a = ap.parse_args()
    output = json.loads(Path(a.findings).read_text())
    key = json.loads(Path(a.key).read_text())
    record_path = a.record or Path(a.key).with_name("patient_record.json")
    record = json.loads(record_path.read_text()) if a.record or record_path.is_file() else None
    caught, fp, wrong = score(output, key, a.vectors)
    n = sum(1 for _, m in caught if m)
    print(f"Caught {n} of {len(caught)} planted findings" + (f" ({', '.join(a.vectors)})" if a.vectors else ""))
    for e, m in caught:
        print(f"  {'OK  ' if m else 'MISS'} {e['id']:4} {e['vector']:10} {e['type']:18} {e['concerns']} -> {m['id'] if m else '-'}")
    print(f"Extra findings not in key: {len(fp)}" + "".join(f"\n  {g['id']} {g['type']} {g['concerns']} {g['stages']}" for g in fp))
    print(f"Must-not-flag items wrongly flagged: {len(wrong)}" + "".join(f"\n  {w['id']} {w['concerns']}" for w in wrong))
    severity, gates = check_expectations(output, key, caught, a.vectors)
    print(f"Severity mismatches: {len(severity)}" + "".join(f"\n  {label}: expected {want}, got {got}" for label, want, got in severity))
    print(f"Tier/gate mismatches: {len(gates)}" + "".join(f"\n  {label} {field}: expected {want}, got {got}" for label, field, want, got in gates))
    if record is None:
        print("Unverifiable quotes: not checked (supply --record)")
    else:
        bad, external = check_evidence(output, record, a.vectors)
        print(f"Unverifiable quotes: {len(bad)}" + "".join(f"\n  {label}: {source}" for label, source in bad))
        if external:
            print(f"External facility citations outside patient-record quote check: {external}")


if __name__ == "__main__":
    main()
