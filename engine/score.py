"""Quick check of findings.json against an answer key (expected_findings.json format).

Usage: python -m engine.score out/SYN-001/findings.json data/synthetic/expected_findings.json [--vectors monitoring facility]
"""
import argparse
import json
import re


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("findings")
    ap.add_argument("key")
    ap.add_argument("--vectors", nargs="*")
    a = ap.parse_args()
    caught, fp, wrong = score(json.load(open(a.findings)), json.load(open(a.key)), a.vectors)
    n = sum(1 for _, m in caught if m)
    print(f"Caught {n} of {len(caught)} planted findings" + (f" ({', '.join(a.vectors)})" if a.vectors else ""))
    for e, m in caught:
        print(f"  {'OK  ' if m else 'MISS'} {e['id']:4} {e['vector']:10} {e['type']:18} {e['concerns']} -> {m['id'] if m else '-'}")
    print(f"Extra findings not in key: {len(fp)}" + "".join(f"\n  {g['id']} {g['type']} {g['concerns']} {g['stages']}" for g in fp))
    print(f"Must-not-flag items wrongly flagged: {len(wrong)}" + "".join(f"\n  {w['id']} {w['concerns']}" for w in wrong))


if __name__ == "__main__":
    main()
