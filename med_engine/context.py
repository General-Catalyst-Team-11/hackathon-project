"""Risk context: raise a finding's severity when a documented diagnosis makes it more dangerous.

Rules still decide whether something is a finding. This layer only adjusts severity and
explains why, quoting the document (or the patient's history list) that records the diagnosis.
A diagnosis that is not documented is never assumed.
"""
from .evidence import sentences
from .normalize import classes_of, ingredient
from .tables import RISK_CONTEXT, SEVERITY_UP


def _find_condition(rec, keywords):
    """First documented mention of any keyword: documents first (exact quote), then history lists."""
    for d in rec["documents"]:
        for s in sentences(d["text"]):
            low = s.lower()
            for kw in keywords:
                if kw in low:
                    return kw, {"source": d["id"], "quote": s}
    p = rec.get("patient", {})
    for field in ("history", "diagnoses", "comorbidities"):
        for entry in p.get(field, []) or []:
            for kw in keywords:
                if kw in entry.lower():
                    return kw, {"source": f"patient.{field}", "quote": entry}
    return None, None


def apply(rec, finding):
    classes = set().union(*(classes_of(ingredient(c)) for c in finding["concerns"]))
    factors = []
    for cls, types, keywords, reason in RISK_CONTEXT:
        if cls not in classes or finding["type"] not in types:
            continue
        kw, ev = _find_condition(rec, keywords)
        if kw:
            factors.append({"drug_class": cls, "condition": kw, "reason": reason.format(condition=kw), "evidence": ev})
    if factors:
        finding["severity_before_context"] = finding["severity"]
        finding["severity"] = SEVERITY_UP[finding["severity"]]
        finding["explanation"] += " " + " ".join(f["reason"] for f in factors)
        finding["risk_factors"] = factors
    return finding
