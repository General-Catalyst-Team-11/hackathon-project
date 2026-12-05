"""python3 -m med_engine.run data/synthetic/patient_record.json [--out output/]"""
import argparse
import json
import os

from . import context
from .align import grid
from .evidence import verify
from .load import STAGES, load, prepare
from .rules import RULES, hold_tasks

def run(path):
    return _run(load(path))


def run_record(record, *, facts=None):
    """Use verified shared facts for intent when supplied, without a separate judge."""
    return _run(prepare(record), facts)


def _run(rec, facts=None):
    rec["_shared_facts"] = facts
    g = grid(rec)
    findings = [f for rule in RULES for f in rule(rec, g)]
    # No evidence, no finding: every document quote must be exact.
    for f in findings:
        f["evidence"] = [e for e in f["evidence"] if not e["source"].startswith("DOC-") or verify(rec, e)]
    findings = [f for f in findings if f["evidence"]]
    findings = [context.apply(rec, f) for f in findings]
    findings.sort(key=lambda f: STAGES.index(f["stages"][0]))
    for n, f in enumerate(findings, 1):
        f["id"] = f"M{n}"
    tasks = hold_tasks(rec, g)
    for n, t in enumerate(tasks, 1):
        t["id"] = f"T{n}"
    return {"patient_id": rec["patient"]["id"],
            "_synthetic": "Generated from SYNTHETIC patient data. Not clinical guidance.",
            "generated_by": ("med_engine (rules; shared extraction)" if facts is not None
                             else f"med_engine (rules; judge backend: {os.getenv('JUDGE', 'stub')})"),
            "findings": [{"id": f.pop("id"), **f} for f in findings],
            "tasks": [{"id": t.pop("id"), **t} for t in tasks]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("record")
    ap.add_argument("--out", default="output")
    a = ap.parse_args()
    res = run(a.record)
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"{res['patient_id']}.medication.json")
    json.dump(res, open(path, "w"), indent=2)
    for f in res["findings"]:
        print(f"{f['id']} {f['severity']:<6} {f['type']:<16} {', '.join(f['concerns']):<45} {f['stages']}")
    for t in res["tasks"]:
        print(f"{t['id']} task   {t['status']:<16} {', '.join(t['concerns'])}")
    print(f"-> {path}")


if __name__ == "__main__":
    main()
