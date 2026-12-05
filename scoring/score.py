"""Score engine output against a planted answer key.

    python3 scoring/score.py data/synthetic/expected_findings.json output/SYN-001.medication.json [--vector medication]

Match rule: same vector, same type, same set of drug ingredients. Reports caught X of Y,
false flags on must-not-flag items, extras not in the key, and unverifiable quotes.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from med_engine.normalize import ingredient  # noqa: E402

ERROR_TYPES = {"omission", "dose", "duplication"}  # types that would call an intended change an error


def key(f):
    return (f.get("vector"), f.get("type"), frozenset(ingredient(c) for c in f.get("concerns", [])))


def score(expected, output, vector, record=None):
    exp = [f for f in expected["findings"] if f["vector"] == vector]
    out = [f for f in output.get("findings", []) if f["vector"] == vector]
    out_keys = {key(f): f for f in out}
    caught = [f for f in exp if key(f) in out_keys]
    missed = [f for f in exp if key(f) not in out_keys]
    exp_keys = {key(f) for f in exp}
    extras = [f for f in out if key(f) not in exp_keys]

    false_flags, task_checks = [], []
    for n in expected.get("not_findings", []):
        if n["vector"] != vector:
            continue
        ings = {ingredient(c) for c in n["concerns"]}
        n_stages = set(n.get("stages") or [])
        for f in out:
            if f["type"] not in ERROR_TYPES or not ings & {ingredient(c) for c in f["concerns"]}:
                continue
            # A must-not-flag item tied to stages only collides with findings at those stages,
            # so "the hospital's dose cut was intended" does not clash with "the SNF undid it".
            if n_stages and not n_stages & set(f.get("stages") or []):
                continue
            false_flags.append((n["id"], f["id"]))
        if "task" in n.get("expected_output", ""):
            t = next((t for t in output.get("tasks", []) if ings & {ingredient(c) for c in t["concerns"]}), None)
            want_overdue = "overdue" in n["expected_output"]
            ok = bool(t) and (t["status"] == "overdue") == want_overdue
            task_checks.append((n["id"], ok, t["status"] if t else "missing"))

    bad_quotes = []
    if record:
        docs = {d["id"]: d["text"] for d in record["documents"]}
        for f in out + output.get("tasks", []):
            for e in f.get("evidence", []):
                if e["source"].startswith("DOC-") and e["quote"] not in docs.get(e["source"], ""):
                    bad_quotes.append((f["id"], e["source"]))

    print(f"{expected['patient_id']} {vector}: caught {len(caught)} of {len(exp)}; "
          f"false flags {len(false_flags)}; extras {len(extras)}; unverifiable quotes {len(bad_quotes)}")
    for f in missed:
        print(f"  MISSED {f['id']} {f['type']} {f['concerns']}")
    for nid, fid in false_flags:
        print(f"  FALSE FLAG {fid} on must-not-flag {nid}")
    for nid, ok, status in task_checks:
        print(f"  TASK {nid}: {'ok' if ok else 'WRONG'} ({status})")
    for f in extras:
        print(f"  EXTRA {f['id']} {f['type']} {f['concerns']} (not in the answer key: real or false positive?)")
    for fid, src in bad_quotes:
        print(f"  BAD QUOTE {fid} {src}")
    return {"caught": len(caught), "total": len(exp), "false_flags": len(false_flags),
            "extras": len(extras), "bad_quotes": len(bad_quotes)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("expected")
    ap.add_argument("output")
    ap.add_argument("--vector", default="medication")
    ap.add_argument("--record", default="data/synthetic/patient_record.json")
    a = ap.parse_args()
    rec = json.load(open(a.record)) if a.record and os.path.exists(a.record) else None
    score(json.load(open(a.expected)), json.load(open(a.output)), a.vector, rec)


if __name__ == "__main__":
    main()
