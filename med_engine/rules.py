"""One function per finding type. Each returns candidate findings; code decides, judge() only on intent."""
import re

from .align import active
from .evidence import find_any, find_quote, item_quote
from .intent import judge, shared_intent
from .normalize import classes_of
from .tables import ALLERGY_KEYWORDS, DURATION_CLASSES, INTERACTIONS, SEVERITY

LABEL = {"home": "home list", "inpatient": "hospital stay", "hospital_discharge": "hospital discharge",
         "snf_admission": "SNF admission", "snf_day4": "SNF day 4"}
# Discrepancies in these classes are high severity (clinician rules table SEV-HIGH, Dec 4, 2026).
HIGH_RISK = {"anticoagulant", "insulin", "opioid", "diuretic"}


def _f(type_, concerns, stages, explanation, evidence, missing=None, severity=None):
    seen, ev = set(), []
    for e in evidence:
        if e and (e["source"], e["quote"]) not in seen:
            seen.add((e["source"], e["quote"]))
            ev.append(e)
    return {"vector": "medication", "type": type_, "concerns": concerns, "stages": stages,
            "severity": severity or SEVERITY[type_], "explanation": explanation, "evidence": ev,
            "missing_information": missing or [], "review_status": "pending"}


def duplication(rec, g):
    out = []
    for ing, by_stage in g.items():
        for stage in rec["_stages"]:
            act = active(by_stage.get(stage))
            names = list(dict.fromkeys(i["drug"] for i in act))
            if len(act) < 2:
                continue
            switch = find_any(rec, *names) if len(names) > 1 else None
            why = (f"The documents record a switch between {names[0]} and {names[1]}, so the patient should take only one."
                   if switch else "Both are the same medication, so the patient should take only one.")
            out.append(_f("duplication", names, [stage],
                          f"The {LABEL[stage]} orders include {' and '.join(names)}. {why}",
                          [switch] + [item_quote(rec, i) for i in act]))
            break  # report once, at the first stage it appears
    return out


def duration(rec, g):
    out, st = [], rec["_stages"]
    for ing, by_stage in g.items():
        if DURATION_CLASSES is not None and not (classes_of(ing) & DURATION_CLASSES):
            continue
        for s, t in zip(st, st[1:]):
            before = [i for i in active(by_stage.get(s)) if i.get("stop_date")]
            after = [i for i in active(by_stage.get(t)) if not i.get("stop_date")]
            if before and after:
                b = before[0]
                out.append(_f("duration", [b["drug"]], [s, t],
                              f"The {LABEL[s]} set {b['drug']} to stop on {b['stop_date']}. The {LABEL[t]} orders have no stop date.",
                              [item_quote(rec, b), item_quote(rec, after[0])],
                              severity="high" if classes_of(ing) & HIGH_RISK else None))
                break
    return out


def interaction(rec, g):
    out, flagged, st = [], set(), rec["_stages"]
    for k, stage in enumerate(st):
        now = {ing: active(by.get(stage)) for ing, by in g.items() if active(by.get(stage))}
        prev = {ing for ing, by in g.items() if k and active(by.get(st[k - 1]))}
        for ca, cb, sev, reason in INTERACTIONS:
            for a in now:
                for b in now:
                    pair = tuple(sorted((a, b)))
                    if a == b or pair in flagged or ca not in classes_of(a) or cb not in classes_of(b):
                        continue
                    if a in prev and b in prev:
                        continue  # not new at this stage
                    flagged.add(pair)
                    new, old = (a, b) if a not in prev else (b, a)
                    ia, ib = now[new][0], now[old][0]
                    out.append(_f("interaction", [ia["drug"], ib["drug"]], [stage],
                                  f"{ia['drug'].capitalize()} was started while the patient is on {ib['drug']}. {reason} Raised for clinician review.",
                                  [item_quote(rec, ia), item_quote(rec, ib)], severity=sev))
    return out


def allergy(rec, g):
    allergies = rec["patient"].get("allergies", [])
    ruled_out = {cls: a for a in allergies for kw, cls in ALLERGY_KEYWORDS.items() if kw in a.lower()}
    out = []
    for ing, by_stage in g.items():
        hit = (classes_of(ing) | {ing}) & set(ruled_out)
        if not hit:
            continue
        for stage in rec["_stages"]:
            act = active(by_stage.get(stage))
            if act:
                allergy_text = ruled_out[sorted(hit)[0]]
                out.append(_f("allergy_conflict", [act[0]["drug"]], [stage],
                              f"{act[0]['drug'].capitalize()} is ordered at {LABEL[stage]}, but the allergy list includes: {allergy_text}.",
                              [item_quote(rec, act[0]), {"source": "patient.allergies", "quote": allergy_text}]))
                break
    return out


def omission(rec, g):
    out, st = [], rec["_stages"]
    for ing, by_stage in g.items():
        for k in range(1, len(st)):
            prev, cur = by_stage.get(st[k - 1]), by_stage.get(st[k])
            if not prev or cur or any(i["status"] == "stopped" for i in prev):
                continue
            if any(by_stage.get(s) for s in st[k:]):
                continue  # reappears later: a gap, not an omission
            last = prev[0]
            drug = last["drug"]
            if rec.get("_shared_facts") is not None:
                verdict = shared_intent(rec, drug, st[k])
            else:
                verdict = judge(rec, f"Was stopping {drug} at {LABEL[st[k]]} intended?", drug)
            if verdict["answer"] == "intended":
                break
            history = [item_quote(rec, i) for s in st[:k] for i in by_stage.get(s, [])]
            if last["status"] == "held":
                why = f"{last['drug'].capitalize()} was held during the {LABEL[st[k - 1]]} and never resumed."
            else:
                why = f"{last['drug'].capitalize()} was on the {LABEL[st[k - 1]]} list and is missing from the {LABEL[st[k]]} list."
            sev = "high" if classes_of(ing) & HIGH_RISK else None
            out.append(_f("omission", [last["drug"]], st[k - 1:k + 2],
                          f"{why} {verdict['explanation']}", history + verdict["evidence"],
                          verdict.get("missing_information"), severity=sev))
            break
    return out


CHANGE_WORDS = re.compile(r"\b(reduc|decreas|increas|lower|rais|adjust|titrat|chang|convert|switch)\w*", re.I)


def _dose_explained(rec, item):
    """True if the document that ordered the new dose names the drug with a change word."""
    q = item_quote(rec, item)
    return bool(q and CHANGE_WORDS.search(q["quote"]))


def dose(rec, g):
    """Every adjacent stage pair, compared by ingredient; documented changes are not errors."""
    out, st = [], rec["_stages"]
    for ing, by_stage in g.items():
        for s, t in zip(st, st[1:]):
            a, b = active(by_stage.get(s)), active(by_stage.get(t))
            if len(a) != 1 or len(b) != 1 or not a[0].get("dose") or not b[0].get("dose"):
                continue
            if a[0]["dose"] == b[0]["dose"] or _dose_explained(rec, b[0]):
                continue
            sev = "high" if classes_of(ing) & HIGH_RISK else None
            out.append(_f("dose", [b[0]["drug"]], [s, t],
                          f"{b[0]['drug'].capitalize()} changed from {a[0]['dose']} at {LABEL[s]} to {b[0]['dose']} at {LABEL[t]}. No document explains the change.",
                          [item_quote(rec, a[0]), item_quote(rec, b[0])], severity=sev))
    return out


def _hold_status(rec, last_item, threshold):
    bp = find_quote(rec, last_item["source"], "BP")
    if threshold and bp:
        readings = [int(x) for x in re.findall(r"(\d{2,3})/\d{2,3}", bp["quote"])]
        if readings and all(r > int(threshold.group(1)) for r in readings):
            return "overdue", bp, readings
    return "open", None, []


def hold_tasks(rec, g):
    """Intentional holds with a resume condition become checklist tasks, never findings."""
    tasks, st = [], rec["_stages"]
    for ing, by_stage in g.items():
        documented = [s for s in st if by_stage.get(s)]
        if not documented or by_stage[documented[-1]][0]["status"] != "held":
            continue
        latest = documented[-1]
        last_not_held = max((st.index(s) for s in documented if by_stage[s][0]["status"] != "held"), default=-1)
        held = [(s, i) for s in st[last_not_held + 1:] for i in by_stage.get(s, [])
                if i["status"] == "held" and i.get("reason")
                and "resume" in i["reason"].lower()]
        if not held:
            continue
        s0, item = next(((s, i) for s, i in held if s == "hospital_discharge"), held[0])
        ev = [item_quote(rec, item)]
        notes = []
        threshold = re.search(r"above (\d+)", item["reason"])
        stage_statuses, stage_details = {}, {}
        instruction = f"Reassess {item['drug']}: {item['reason'][:1].lower() + item['reason'][1:]}. "
        for s in st[st.index(s0):]:
            items = by_stage.get(s, [])
            if s != s0:
                for i in items:
                    if i["status"] == "held":
                        ev.append(item_quote(rec, i))
                        if not i.get("reason"):
                            notes.append(f"The {LABEL[s]} orders record the hold without the resume condition.")
            if not items or items[0]["status"] != "held":
                continue
            status, bp, readings = _hold_status(rec, items[0], threshold)
            stage_statuses[s] = status
            stage_notes = notes
            stage_evidence = ev
            if bp:
                stage_notes = [*notes, f"Systolic BP {', '.join(map(str, readings))} is above {threshold.group(1)}, so the resume condition looks met."]
                stage_evidence = [*ev, bp]
            stage_details[s] = {
                "description": instruction + " ".join(dict.fromkeys(stage_notes)),
                "evidence": list({e["source"] + e["quote"]: e for e in stage_evidence if e}.values()),
            }
        tasks.append({"concerns": [item["drug"]], "type": "resume_check", "status": stage_statuses[latest],
                      "stage_statuses": stage_statuses, "stage_details": stage_details,
                      "due_stage": latest, "condition": item["reason"],
                      **stage_details[latest],
                      "review_status": "pending"})
    return tasks


RULES = [duplication, duration, interaction, allergy, omission, dose]
