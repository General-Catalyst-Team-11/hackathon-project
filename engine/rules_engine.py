"""Plain rules over extracted facts: monitoring tier, communication with patient/family, facility fit.

AI extracted the facts (engine/extract.py); these rules make every call. Thresholds live in engine/rules.json.
"""
import json
import re
from datetime import date
from pathlib import Path

from engine import facilities as fac
from med_engine.intent import quotes_stop, quotes_switch
from med_engine.normalize import same_drug_name

RULES = json.loads((Path(__file__).parent / "rules.json").read_text())
LEVEL_RANK = {"mobility": ["independent", "supervised", "assisted", "dependent"]}
NEED_TO_CAPABILITY = {
    "wound_care": "wound_care_program", "iv_therapy": "iv_therapy", "dialysis": "dialysis_on_site",
    "respiratory_therapy": "respiratory_therapy", "ventilator": "ventilator_unit", "stroke_rehab": "stroke_rehab_program",
    "bariatric": "bariatric_capable", "memory_care": "memory_care_unit",
}


def _ev(f):
    return {"source": f["document"], "quote": f["quote"]}


def _d(s):
    return date.fromisoformat(s[:10])


_GENERIC = {"new", "medication", "medications", "meds", "order", "started", "stopped", "change", "changes", "with", "from", "that", "this",
            "patient", "elevated", "increased", "decreased", "high", "worse", "improved",
            "daily", "twice", "hours", "needed", "dose", "tablet"}
_DOSE = re.compile(r"\d+(\.\d+)?(mg|mcg|g|ml|units?|meq|mmol|h|hrs?|hours?|d|days?|wks?|weeks?|min|mins|x)?")

_PHRASES = {"blood pressure": "bp", "heart rate": "hr", "oxygen": "o2", "physical therapy": "pt", "occupational therapy": "ot"}
_ABBREV = set(_PHRASES.values())


def _keywords(text):
    t = re.sub(r"(?<=[a-z0-9])-(?=[a-z0-9])", "", (text or "").lower())
    t = re.sub(r"\b(by|per) mouth\b", " ", t)
    for phrase, abbr in _PHRASES.items():
        t = re.sub(rf"\b{phrase}\b", f" {abbr} ", t)
    words = re.findall(r"[a-z0-9]+", t)
    return {w for w in words if w in _ABBREV or (len(w) >= 4 and not _DOSE.fullmatch(w) and w not in _GENERIC)}


def _mentions(comm, words):
    text = " ".join(comm.get("topics") or []) + " " + (comm.get("quote") or "")
    return bool(_keywords(text) & words)


class Context:
    """Per-stage view of the extracted facts."""

    def __init__(self, record, extraction, rules=RULES):
        self.record, self.rules = record, rules
        self.stage_ids = [s["stage"] for s in record["episode"]["stages"]]
        self.stage_meta = {s["stage"]: s for s in record["episode"]["stages"]}
        self.facts = sorted(extraction["facts"], key=lambda f: (self.stage_ids.index(f["stage"]), f["date"], f["document"]))
        self.caregivers = record["patient"].get("caregivers", [])
        self.med_state = self._med_state()

    def stage_index(self, s):
        return self.stage_ids.index(s)

    def facts_at(self, stage, kind=None):
        return [f for f in self.facts if f["stage"] == stage and (kind is None or f["kind"] == kind)]

    def facts_through(self, stage, kind=None):
        i = self.stage_index(stage)
        return [f for f in self.facts if self.stage_index(f["stage"]) <= i and (kind is None or f["kind"] == kind)]

    def stage_label(self, s):
        return self.stage_meta[s].get("label", s)

    def stage_date(self, s):
        m = self.stage_meta[s]
        return m.get("date") or m.get("end") or m.get("start")

    def _med_state(self):
        """Carry-forward medication status per stage: {stage: {drug: {"status", "fact", "started_here"}}}."""
        documents = {doc["id"]: doc["text"] for doc in self.record.get("documents", [])}
        state, out = {}, {}
        for s in self.stage_ids:
            started = set()
            meds = self.facts_at(s, "medication")
            for f in meds:
                a = f.get("action", "listed")
                status = {"hold": "held", "stop": "stopped"}.get(a, "active")
                if a == "stop" and quotes_stop(f["quote"], f["drug"]):
                    for name in state:
                        if name == f["drug"] or not same_drug_name(name, f["drug"]):
                            continue
                        if quotes_switch(f["quote"], f["drug"], name, stop_quote=f["quote"]) or (
                            documents.get(f["document"], "").count(f["quote"]) == 1
                            and any(
                                order["document"] == f["document"] and order["drug"] == name
                                and order.get("action") in ("new", "continue", "resume", "change")
                                and quotes_switch(order["quote"], f["drug"], name, stop_quote=f["quote"])
                                for order in meds
                            )
                        ):
                            continue
                        state[name] = {"status": status, "fact": f}
                if a in ("new",) or (a in ("continue", "resume", "change") and f["drug"] not in state and s != self.stage_ids[0]):
                    if f["drug"] not in state or state[f["drug"]]["status"] == "stopped":
                        started.add(f["drug"])
                state[f["drug"]] = {"status": status, "fact": f}
            out[s] = {d: {**v, "started_here": d in started} for d, v in state.items()}
        return out

    def drug_class(self, drug):
        for cls, names in self.rules["high_risk_medication_classes"].items():
            if any(n in drug for n in names):
                return cls
        return None

    def high_risk_meds(self, stage):
        return [(d, self.drug_class(d), v["fact"]) for d, v in self.med_state[stage].items() if v["status"] == "active" and self.drug_class(d)]

    def factor(self, stage, name):
        """Latest documented value of a monitoring factor at or before this stage (never assumed)."""
        fs = [f for f in self.facts_through(stage, "monitoring") if f.get("factor") == name and f.get("level")]
        return fs[-1] if fs else None

    def supervision(self, stage):
        fs = self.facts_through(stage, "caregiver_supervision")
        return fs[-1] if fs else None

    def scored_stages(self):
        start = next((i for i, s in enumerate(self.stage_ids) if "discharge" in s), 1)
        return self.stage_ids[start:]


# ---------------------------------------------------------------- monitoring tier

def score_tier(ctx, stage):
    r = ctx.rules["tier_rules"]
    factors = {k: ctx.factor(stage, k) for k in ["mobility", "cognition", "caregiver", "wound", "vitals", "readmission_risk"]}
    hr = ctx.high_risk_meds(stage)
    no_caregiver = factors["caregiver"] is not None and factors["caregiver"]["level"] in ("none", "limited")
    missing = [f"{k.replace('_', ' ').capitalize()} not documented" for k in r["required_factors"] if factors.get(k) is None]

    def hits(rule_list):
        out = []
        for rule in rule_list:
            if rule["factor"] == "high_risk_medications":
                if len(hr) >= rule.get("min_count", 1):
                    out.append((rule, [f for _, _, f in hr]))
                continue
            f = factors.get(rule["factor"])
            if f and f["level"] in rule["levels"] and (not rule.get("requires_no_caregiver") or no_caregiver):
                out.append((rule, [f] + ([factors["caregiver"]] if rule.get("requires_no_caregiver") else [])))
        return out

    t1 = hits(r["tier1_any"])
    if t1:
        tier, triggered = 1, t1
    else:
        t2 = hits(r["tier2_any"])
        tier, triggered = (2, t2) if t2 else (3, [])
    sup = ctx.supervision(stage)
    if tier == 2 and r.get("tier2_requires_caregiver_supervision"):
        if sup is None or sup.get("status") != "confirmed":
            missing.append("Whether a caregiver can provide supervision after discharge" + (f" ({sup['quote']})" if sup else ""))
    return {"stage": stage, "tier": tier, "triggered": triggered, "factors": factors, "high_risk": hr, "no_caregiver": no_caregiver,
            "supervision": sup, "missing": missing}


def tier_findings(ctx, comm_by_stage):
    out, prev = [], None
    tiers = {}
    for s in ctx.scored_stages():
        t = score_tier(ctx, s)
        tiers[s] = t
        if prev is not None and t["tier"] == prev["tier"]:
            prev = t
            continue
        meta = ctx.rules["tiers"][str(t["tier"])]
        evidence, reasons, seen = [], [], set()
        for rule, fs in t["triggered"]:
            reasons.append(rule["reason"])
            for f in fs:
                if f["id"] not in seen:
                    seen.add(f["id"]); evidence.append(_ev(f))
        if t["tier"] == 1:  # supporting factors
            for _, _, f in t["high_risk"]:
                if f["id"] not in seen:
                    seen.add(f["id"]); evidence.append(_ev(f))
            cg = t["factors"]["caregiver"]
            if cg and t["no_caregiver"] and cg["id"] not in seen:
                seen.add(cg["id"]); evidence.append(_ev(cg))
        hr_txt = ", ".join(f"{d} ({c})" for d, c, _ in t["high_risk"])
        parts = [f"{meta['label']}: {meta['cadence'].lower()} ({meta['setting']})."]
        if reasons:
            parts.append("Triggered by: " + "; ".join(dict.fromkeys(reasons)) + ".")
        if hr_txt:
            parts.append(f"High-risk medications: {hr_txt}.")
        if t["no_caregiver"]:
            cg_txt = t['factors']['caregiver'].get('value') or t['factors']['caregiver']['level']
            profile = "; ".join(", ".join(x for x in [c.get("relationship"), c.get("distance"), c.get("availability")] if x) for c in ctx.caregivers)
            parts.append(f"Caregiver: {cg_txt}" + (f" ({profile}, per patient profile)" if profile else "") + ".")
        missing = list(t["missing"])
        if prev is not None and t["tier"] > prev["tier"]:
            parts.insert(0, f"Re-scored from Tier {prev['tier']} to Tier {t['tier']}.")
            gap = comm_by_stage.get(s)
            if gap and ctx.rules["communication"].get("blocks_tier_step_down"):
                parts.append(f"The move down to Tier {t['tier']} is blocked until the communication gap ({gap['id']}) is resolved.")
        if t["supervision"] and t["tier"] == 2:
            evidence.append(_ev(t["supervision"]))
        out.append({
            "vector": "monitoring", "type": "tier", "concerns": [f"tier {t['tier']}"], "stages": [s],
            "severity": ctx.rules["severity"]["tier"], "explanation": " ".join(parts), "evidence": evidence,
            "missing_information": missing, "review_status": "pending",
            "tier": t["tier"], "blocked_by": [comm_by_stage[s]["id"]] if prev is not None and t["tier"] > prev["tier"] and s in comm_by_stage else [],
        })
        prev = t
    return out, tiers


# ---------------------------------------------------------------- communication

def communication_findings(ctx):
    rules = ctx.rules
    window = rules["communication"]["significant_change_update_window_hours"]
    bleeding = rules["bleeding_risk_with_anticoagulant"]
    family_ids = {"patient"} | {c["id"] for c in ctx.caregivers}
    out = []
    for s in ctx.scored_stages():
        flags, evidence, missing, concerns = [], [], [], set()
        stage_comms = [f for f in ctx.facts_at(s, "communication") if not f.get("no_contact") and set(f.get("with", [])) & family_ids]
        no_contact = [f for f in ctx.facts_at(s, "communication") if f.get("no_contact")]
        changes = list(ctx.facts_at(s, "change"))
        new_meds = [(d, v["fact"]) for d, v in ctx.med_state[s].items() if v["started_here"] and v["status"] == "active"]
        change_ids = {c["id"] for c in changes}
        for d, f in new_meds:
            if f["id"] not in change_ids and not any(d in (c.get("description") or "").lower() for c in changes):
                changes.append({**f, "kind": "change", "category": "new_medication", "description": f"New medication: {d}"})

        # 1. significant change with no update within the window
        uncovered = []
        for c in changes:
            words = _keywords(c.get("drug")) or _keywords(c.get("description")) or _keywords(c.get("category"))
            ok = any(0 <= (_d(m["date"]) - _d(c["date"])).days * 24 <= window and _mentions(m, words) for m in stage_comms)
            if not ok:
                uncovered.append(c)
        if uncovered:
            descs = [c.get("description") or c["quote"] for c in uncovered]
            flags.append(f"{len(uncovered)} change(s) with no documented update to the patient or caregiver within {window} hours: " + "; ".join(descs) + ".")
            evidence += [_ev(c) for c in uncovered]

        # 2. high-risk item with no teach-back
        active_anticoag = any(c == "anticoagulant" for _, c, _ in ctx.high_risk_meds(s))
        need_tb = [(d, f) for d, f in new_meds if ctx.drug_class(d) or (active_anticoag and any(b in d for b in bleeding))]
        teach = [m for m in stage_comms if m.get("teach_back")]
        need_tb = [(d, f) for d, f in need_tb
                   if not any(_mentions(m, _keywords(d) | ({"bleeding"} if active_anticoag and not ctx.drug_class(d) else set())) for m in teach)]
        if need_tb:
            flags.append("No teach-back documented for " + ", ".join(d for d, _ in need_tb) + (" (bleeding risk with anticoagulant)" if active_anticoag else "") + ".")
            for _, f in need_tb:
                if _ev(f) not in evidence:
                    evidence.append(_ev(f))

        # 3. caregiver contact on file / updated since admission
        for cg in ctx.caregivers:
            if not cg.get("contact_on_file", True):
                flags.append(f"No contact on file for caregiver {cg['id']}.")
                concerns.add(cg["id"])
        if flags:
            past = [f for f in ctx.facts_through(s, "communication") if not f.get("no_contact") and set(f.get("with", [])) & family_ids]
            if past:
                last = past[-1]
                flags.append(f"Last documented family update: {last['date']}" + (f" ({', '.join(last.get('topics', []))})" if last.get("topics") else "") + ".")
                evidence.insert(0, _ev(last))
                concerns |= set(last.get("with", [])) - {"patient"}
            for f in no_contact:
                evidence.append(_ev(f))
            for cg in ctx.caregivers:
                concerns.add(cg["id"])
                lang = cg.get("preferred_language")
                if lang and lang.lower() != "english":
                    missing.append(f"Whether updates to {cg['id']} ({cg.get('relationship', 'caregiver')}) are given in {lang}")
            out.append({
                "vector": "monitoring", "subtype": "communication", "type": "communication_gap", "concerns": sorted(concerns) or ["patient"],
                "stages": [s], "severity": rules["severity"]["communication_gap"], "explanation": " ".join(flags),
                "evidence": _dedupe(evidence), "missing_information": missing, "review_status": "pending",
            })
    return out


def _dedupe(ev):
    seen, out = set(), []
    for e in ev:
        k = (e["source"], e["quote"])
        if k not in seen:
            seen.add(k); out.append(e)
    return out


# ---------------------------------------------------------------- facility fit

def facility_stages(ctx):
    """[(stage, ccn, role)] for every facility named in the episode."""
    out = []
    for s in ctx.record["episode"]["stages"]:
        for key, role in (("planned_facility", "planned"), ("facility", "admitted")):
            v = s.get(key)
            if isinstance(v, dict) and v.get("ccn"):
                out.append((s["stage"], v["ccn"], role))
    return out


def evaluate_facility(ctx, ccn, tier, stage):
    rules = ctx.rules["facility"]
    f = fac.facility(ccn)
    if f is None:
        return {"ccn": ccn, "name": "Unknown facility", "city": "", "hard": [], "fit": [], "other": [],
                "evidence": [], "context": {"assessment_status": "unscored"}, "periods": {}}
    cms, caps, bm = f["cms"], f["synthetic_capabilities"] or {}, fac.benchmarks()
    src, qsrc = f"{fac.CMS_SOURCE}, CCN {ccn}", f"{fac.QRP_SOURCE}, CCN {ccn}"
    hard, fit, other, evidence, context = [], [], [], [], []

    hf = rules["hard_flags"]
    if cms["special_focus_status"] in hf["special_focus_status"]:
        hard.append(f"CMS special focus status: {cms['special_focus_status']}")
        evidence.append({"source": src, "quote": f"special_focus_status: {cms['special_focus_status']}"})
    if cms["abuse_icon"] in hf["abuse_icon"]:
        hard.append("CMS abuse warning icon")
        evidence.append({"source": src, "quote": "abuse_icon: Y"})
    ov = fac._num(cms["overall_rating"])
    if ov is not None and ov <= hf["overall_rating_at_or_below"]:
        hard.append(f"{int(ov)}-star overall rating")
        evidence.append({"source": src, "quote": f"overall_rating: {int(ov)}"})

    rn = fac._num(cms["adjusted_rn_staffing_hours_per_resident_per_day"])
    p25, med = bm["metro"]["adjusted_rn_hours_p25"], bm["metro"]["adjusted_rn_hours_median"]
    if tier == 1:
        if rn is not None and rn < p25:
            fit.append(f"adjusted RN hours {rn:.2f} per resident day, bottom quarter of NYC metro (below {p25:.2f}; median {med:.2f})")
            evidence.append({"source": src, "quote": f"adjusted_rn_staffing_hours_per_resident_per_day: {rn:.2f} (NYC metro bottom quarter is below {p25:.2f}; median {med:.2f})"})
        names = {"qrp_dtc_vs_national": ("Discharge to community", "qrp_dtc_rs_rate_pct", "qrp_dtc"),
                 "qrp_ppr_vs_national": ("Potentially preventable readmissions", "qrp_ppr_rsrr_pct", "qrp_ppr")}
        for k in rules["tier1_fit_flags"]["short_stay_outcomes_worse_than_national"]:
            if cms.get(k, "").startswith("Worse"):
                label, valk, per = names[k]
                flags = hard if k == "qrp_ppr_vs_national" else fit
                flags.append(f"{label.lower()} {cms[valk]}%, worse than the national rate")
                evidence.append({"source": qsrc, "quote": f"{label}, risk-standardized: {cms[valk]}%; {cms[k]} ({f['periods'][per]})"})

    p = ctx.record["patient"]
    if rules.get("language_mismatch_flag") and caps:
        staff = [l.lower() for l in caps.get("staff_languages", [])]
        people = [("patient", p.get("preferred_language") or (p.get("languages") or [None])[0])] + [(c["id"], c.get("preferred_language")) for c in ctx.caregivers]
        for who, lang in people:
            if lang and lang.lower() not in staff and caps.get("interpreter_access") != "in-person staff":
                other.append(f"staff speak {', '.join(caps['staff_languages'])} only ({caps.get('interpreter_access')}), and {who} prefers {lang} (synthetic capability data)")
                evidence.append({"source": f"SYNTHETIC snf_capabilities_synthetic.csv, CCN {ccn}", "quote": f"staff_languages: {'; '.join(caps['staff_languages'])}; interpreter_access: {caps.get('interpreter_access')}"})
                evidence.append({"source": "patient_record.json, " + who, "quote": f"{who} preferred_language: {lang}"})
    if rules.get("unmet_capability_flag") and caps:
        needs = {f["need"]: f for f in ctx.facts_through(stage, "care_need") if f.get("need")}
        for need, nf in needs.items():
            capk = NEED_TO_CAPABILITY.get(need)
            if capk and caps.get(capk) is False:
                hard.append(f"no {need.replace('_', ' ')} (synthetic capability data), which the patient needs")
                evidence.append({"source": f"SYNTHETIC snf_capabilities_synthetic.csv, CCN {ccn}", "quote": f"{capk}: N"})
                evidence.append(_ev(nf))
    context = {
        "assessment_status": "excluded" if cms["special_focus_status"] == "SFF" else "scored",
        "overall_rating": cms["overall_rating"], "staffing_rating": cms["staffing_rating"],
        "adjusted_rn_hours": rn, "discharge_to_community_pct": cms["qrp_dtc_rs_rate_pct"], "discharge_to_community_vs_national": cms["qrp_dtc_vs_national"],
        "hai_pct": cms["qrp_hai_rs_rate_pct"], "hai_vs_national": cms["qrp_hai_vs_national"],
        "total_nursing_staff_turnover": cms["total_nursing_staff_turnover"], "number_of_fines": cms["number_of_fines"],
        "beds_open_today_synthetic": caps.get("beds_open_today"), "staff_languages_synthetic": caps.get("staff_languages"),
    }
    return {"ccn": ccn, "name": f["name"], "city": f["city"], "hard": hard, "fit": fit, "other": other, "evidence": _dedupe(evidence),
            "context": context, "periods": f["periods"]}


def facility_findings(ctx, tiers):
    out, evaluated = [], []
    sev = ctx.rules["severity"]
    for stage, ccn, role in facility_stages(ctx):
        t = tiers.get(stage) or (tiers[ctx.scored_stages()[0]] if tiers else None)
        tier = t["tier"] if t else None
        ev = evaluate_facility(ctx, ccn, tier, stage)
        evaluated.append({**ev, "stage": stage, "role": role, "tier": tier})
        ordinary_count = len(ev["fit"]) + len(ev["other"])
        if not (ev["hard"] or ordinary_count):
            continue
        name = f"{ev['name']} (CCN {ccn})"
        bits = []
        if ev["hard"]:
            bits.append("Hard flags: " + "; ".join(ev["hard"]) + ".")
        if ev["fit"]:
            bits.append(f"A Tier {tier} patient is going to a facility with " + " and ".join(ev["fit"]) + f" (CMS). Overall rating {ev['context']['overall_rating']} stars, so star ratings alone would not raise this.")
        if ev["other"]:
            bits.append("Also: " + "; ".join(ev["other"]) + ".")
        out.append({
            "vector": "facility", "type": "fit", "concerns": [name], "stages": [stage],
            "severity": sev["hard_flag"] if ev["hard"] else sev["fit"] if ordinary_count >= 2 else sev["single_fit"],
            "explanation": " ".join(bits), "evidence": ev["evidence"], "missing_information": [], "review_status": "pending",
            "facility_role": role,
        })
    return out, evaluated


def rank_facilities(ctx, tier, stage, exclude=(), ccns=None):
    """Rank scored, non-SFF candidates by hard flags, availability, fit and distance."""
    distances = fac.demo_distances(ctx.record["patient"]["id"])
    candidates = []
    for ccn in (fac.DEMO_CCNS if ccns is None else ccns):
        if ccn in exclude:
            continue
        item = evaluate_facility(ctx, ccn, tier, stage)
        if item["context"]["assessment_status"] != "scored":
            continue
        beds = item["context"]["beds_open_today_synthetic"]
        distance, basis = distances.get(ccn, (float("inf"), None))
        item.update(tier=tier, available=beds is not None and beds > 0, distance=basis)
        key = (bool(item["hard"]), not item["available"], len(item["fit"]) + len(item["other"]), distance, -(beds or 0), ccn)
        candidates.append((key, item))
    return [item for _, item in sorted(candidates, key=lambda pair: pair[0])]


def facility_alternatives(ctx, tier, stage, exclude, ccns=None):
    """Return flag-free CLI alternatives in the shared candidate order."""
    return [item for item in rank_facilities(ctx, tier, stage, exclude, ccns)
            if not (item["hard"] or item["fit"] or item["other"])]
