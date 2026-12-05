"""Plain rules over extracted facts: monitoring tier, communication with patient/family, facility fit.

AI extracted the facts (engine/extract.py); these rules make every call. Thresholds live in engine/rules.json.
"""
import json
import re
from datetime import date, datetime, timezone
from pathlib import Path

from engine import facilities as fac
from med_engine.intent import quotes_stop, quotes_switch
from med_engine.normalize import same_drug_name

RULES = json.loads((Path(__file__).parent / "rules.json").read_text())
LEVEL_RANK = {"mobility": ["independent", "supervised", "assisted", "dependent"]}
SULFONYLUREAS = {"glipizide", "glyburide", "glibenclamide", "glimepiride", "gliclazide", "tolbutamide",
                "chlorpropamide", "tolazamide", "acetohexamide"}
NEED_TO_CAPABILITY = {
    "wound_care": "wound_care_program", "iv_therapy": "iv_therapy", "dialysis": "dialysis_on_site",
    "respiratory_therapy": "respiratory_therapy", "ventilator": "ventilator_unit", "stroke_rehab": "stroke_rehab_program",
    "bariatric": "bariatric_capable", "memory_care": "memory_care_unit",
}


def _ev(f):
    return {"source": f["document"], "quote": f["quote"]}


def _d(s):
    return date.fromisoformat(s[:10])


def _timestamp(value):
    if not value or not re.match(r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}", value):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _elapsed_hours(start, end):
    a, b = _timestamp(start), _timestamp(end)
    if a is None or b is None or (a.utcoffset() is None) != (b.utcoffset() is None):
        return None
    return (b - a).total_seconds() / 3600


def _recent(fact, as_of, hours):
    elapsed = _elapsed_hours(fact.get("event_time"), as_of)
    return (0 <= elapsed <= hours if elapsed is not None
            else 0 <= (_d(as_of) - _d(fact.get("event_time") or fact["date"])).days * 24 < hours)


_GENERIC = {"new", "medication", "medications", "meds", "order", "started", "stopped", "change", "changes", "with", "from", "that", "this",
            "patient", "elevated", "increased", "decreased", "high", "worse", "improved",
            "daily", "twice", "hours", "needed", "dose", "tablet"}
_DOSE = re.compile(r"\d+(\.\d+)?(mg|mcg|g|ml|units?|meq|mmol|h|hrs?|hours?|d|days?|wks?|weeks?|min|mins|x)?")

_PHRASES = {"blood pressure": "bp", "heart rate": "hr", "oxygen": "o2", "physical therapy": "pt", "occupational therapy": "ot",
            "low blood sugar": "hypoglycemia", "low blood glucose": "hypoglycemia", "low glucose": "hypoglycemia"}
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
        if set(re.findall(r"[a-z]+", drug)) & SULFONYLUREAS:
            return "sulfonylurea"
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
        return self.stage_ids


# ---------------------------------------------------------------- monitoring tier

def score_tier(ctx, stage):
    r = ctx.rules["tier_rules"]
    factors = {k: ctx.factor(stage, k) for k in ["mobility", "cognition", "caregiver", "wound", "vitals", "readmission_risk"]}
    hr = ctx.high_risk_meds(stage)
    no_caregiver = factors["caregiver"] is not None and factors["caregiver"]["level"] in ("none", "limited")
    missing = [f"{k.replace('_', ' ').capitalize()} not documented" for k in r["required_factors"] if factors.get(k) is None]
    now = ctx.stage_date(stage)
    measures = ctx.facts_through(stage, "measure")
    cutoffs = ctx.rules["pending_implementation"]["T1-c_thresholds"]

    def add(out, reason, fs):
        if fs:
            out.append(({"reason": reason}, fs))

    def hits(rule_list):
        out = []
        for rule in rule_list:
            if rule.get("requires_no_caregiver"):
                continue  # Caregiver availability gates placement, not the clinical tier.
            if rule["factor"] == "high_risk_medications":
                if len(hr) >= rule.get("min_count", 1):
                    out.append((rule, [f for _, _, f in hr]))
                continue
            f = factors.get(rule["factor"])
            if f and f["level"] in rule["levels"]:
                if rule["id"] == "vitals_unstable" and not _recent(f, now, cutoffs["vasopressor_within_hours"]):
                    continue
                out.append((rule, [f]))
        return out

    t1 = hits(r["tier1_any"])
    mobility, wound = factors["mobility"], factors["wound"]
    add(t1, "Transfers require moderate assistance", [mobility] if mobility and mobility["level"] == "moderate_assist" else [])
    add(t1, "Complex wound needs skilled treatment", [wound] if wound and wound["level"] == "complex" else [])
    cognition = factors["cognition"]
    active_delirium = [
        f for f in measures if _recent(f, now, 48)
        and ((f["metric"] == "four_at" and f["number"] >= 4) or (f["metric"] == "cam_positive" and f["number"] == 1))
        and not (cognition and cognition["level"] == "resolved_delirium" and ctx.facts.index(f) < ctx.facts.index(cognition))
    ]
    add(t1, "Positive delirium screen in the past 48 hours", active_delirium)
    vitals = factors["vitals"]
    timed = []
    latest_vitals = [f for f in measures if f["metric"] in {"systolic_bp", "spo2_rest", "spo2_exertion"}
                     and (not vitals or ctx.stage_index(f["stage"]) >= ctx.stage_index(vitals["stage"]))]
    for f in latest_vitals:
        metric, reading = f["metric"], f["number"]
        if ((metric == "systolic_bp" and (reading < cutoffs["systolic_bp_low"] or reading >= cutoffs["systolic_bp_high"]))
                or (metric == "spo2_rest" and reading < cutoffs["spo2_rest_below"])
                or (metric == "spo2_exertion" and reading <= cutoffs["spo2_exertion_at_or_below"])):
            timed.append(f)
    oxygen = None
    for f in measures:
        if f["number"] != 1:
            continue
        if f["metric"] == "vasopressor" and _recent(f, now, cutoffs["vasopressor_within_hours"]):
            timed.append(f)
        elif f["metric"] == "new_continuous_oxygen":
            oxygen = f
        elif f["metric"] == "continuous_oxygen_discontinued":
            oxygen = None
    if oxygen and cutoffs["new_continuous_oxygen"]:
        timed.append(oxygen)
    add(t1, "Vital sign, oxygen or vasopressor threshold met", timed)
    if t1:
        tier, triggered = 1, t1
    else:
        t2 = hits(r["tier2_any"])
        stairs = ctx.factor(stage, "stairs")
        add(t2, "Needs contact guard on stairs", [stairs] if stairs and stairs["level"] == "assisted" else [])
        resolved = [f for f in ctx.facts_through(stage, "monitoring") if f["factor"] == "cognition"
                    and (f["level"] == "resolved_delirium" or "delirium resolved" in f["quote"].lower())]
        add(t2, "Delirium during this admission has resolved", resolved[-1:])
        scores = [f for f in measures if f["metric"] == "hospital_score"]
        add(t2, "HOSPITAL score is at least 7", scores[-1:] if scores and scores[-1]["number"] >= 7 else [])
        if t2:
            tier, triggered = 2, t2
        elif vitals and vitals["level"] == "stable":
            tier, triggered = 3, [({"reason": "Stable vitals documented"}, [vitals])]
        else:
            tier, triggered = None, []
    sup = ctx.supervision(stage)
    if tier == 2 and r.get("tier2_requires_caregiver_supervision"):
        caregiver = factors["caregiver"]
        unknown = sup["status"] == "unknown" if sup else not caregiver or caregiver["level"] == "limited"
        if unknown:
            missing.append("Whether a caregiver can provide supervision after discharge" + (f" ({sup['quote']})" if sup else ""))
    return {"stage": stage, "tier": tier, "calculated_tier": tier, "triggered": triggered, "factors": factors, "high_risk": hr, "no_caregiver": no_caregiver,
            "supervision": sup, "missing": missing}


def tier_findings(ctx, tiers):
    out, prev = [], None
    for s in ctx.scored_stages():
        t = tiers[s]
        if t["calculated_tier"] is None or (prev is not None
                and all(t[k] == prev[k] for k in ("calculated_tier", "allowed_tier", "blocked_by"))
                and s != "hospital_discharge"):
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
        if prev is not None and prev["tier"] is not None and t["tier"] > prev["tier"]:
            parts.insert(0, f"Re-scored from Tier {prev['tier']} to Tier {t['tier']}.")
        if t["blocked_by"]:
            parts.append(f"Step-down is blocked by {', '.join(t['blocked_by'])}; Tier {t['allowed_tier']} remains the allowed setting.")
        if t["supervision"] and t["tier"] == 2:
            evidence.append(_ev(t["supervision"]))
        out.append({
            "vector": "monitoring", "type": "tier", "concerns": [f"tier {t['tier']}"], "stages": [s],
            "severity": ctx.rules["severity"]["tier"], "explanation": " ".join(parts), "evidence": evidence,
            "missing_information": missing, "review_status": "pending",
            "tier": t["tier"], "calculated_tier": t["calculated_tier"], "allowed_tier": t["allowed_tier"], "blocked_by": t["blocked_by"],
        })
        prev = t
    return out


# ---------------------------------------------------------------- communication

def apply_gates(ctx, tiers, communications):
    prior = None
    open_flags = []
    for stage, t in tiers.items():
        open_flags.extend(f["id"] for f in communications if stage in f["stages"]
                          and f["severity"] in {"medium", "high"}
                          and f["review_status"] not in {"dismissed", "resolved"})
        tier = t["calculated_tier"]
        blocked = []
        if tier == 2:
            sup, caregiver = t["supervision"], t["factors"]["caregiver"]
            confirmed = sup["status"] == "confirmed" if sup else caregiver and caregiver["level"] == "available"
            if ctx.rules["tier_rules"]["tier2_requires_caregiver_supervision"] and not confirmed:
                blocked.append("G-1")
            if prior == 1 and ctx.rules["communication"]["blocks_tier_step_down"]:
                blocked.extend(open_flags)
        t["blocked_by"] = blocked
        t["allowed_tier"] = 1 if blocked else tier
        if t["allowed_tier"] is not None:
            prior = t["allowed_tier"]


_HANDOFF_ITEMS = {
    "medication_list_with_reasons": "medication list with change reasons",
    "hold_resume_criteria": "resume criteria for held medications",
    "anticoagulant_stop_date": "anticoagulant stop date",
    "caregiver_contact": "caregiver contact",
    "pending_tasks": "pending tasks",
}


def _handoff(ctx, stage):
    docs = [d for d in ctx.record["documents"] if "discharge summary" in d["type"].casefold()
            and _d(d["date"]) == _d(ctx.stage_date(stage))]
    sources = {d["id"] for d in docs}
    present = set()
    for f in ctx.facts_at(stage):
        if f["document"] not in sources:
            continue
        if f["kind"] == "handoff":
            present.add(f["handoff_item"])
        elif f["kind"] == "medication":
            if f["action"] == "hold" and re.search(r"\bresume\b.+\b(if|when|after|once)\b", f["quote"], re.I):
                present.add("hold_resume_criteria")
            if f.get("stop_date") and ctx.drug_class(f["drug"]) == "anticoagulant":
                present.add("anticoagulant_stop_date")
        elif f["kind"] == "monitoring" and re.search(r"\bremove\b.+\bday", f["quote"], re.I):
            present.add("pending_tasks")
    evidence = [{"source": d["id"], "quote": d["text"]} for d in docs if d["text"].strip()]
    if not evidence:
        evidence = [_ev(f) for f in ctx.facts_at(stage)[:1]]
    return [label for key, label in _HANDOFF_ITEMS.items() if key not in present], evidence


def _time(fact):
    return fact.get("event_time") or fact["date"]


def _readings(ctx, stages):
    for stage in stages:
        explicit = [f for f in ctx.facts_at(stage, "measure") if f["metric"] == "systolic_bp"]
        unique = {(f["document"], f["quote"], _time(f), f["number"]): f for f in explicit}
        yield from ((f["number"], f) for f in unique.values())
        measured = {f["document"] for f in explicit}
        for f in ctx.facts_at(stage, "monitoring"):
            if f["factor"] == "vitals" and f["document"] not in measured:
                yield from ((int(n), f) for n in re.findall(r"\b(\d{2,3})/\d{2,3}\b", f["quote"]))


def _risky_starts(ctx, stage, medication):
    anticoag = any(c == "anticoagulant" for _, c, _ in ctx.high_risk_meds(stage))
    interactions = {d.casefold() for f in medication if f["type"] == "interaction" and stage in f["stages"]
                    for d in f["concerns"]}
    return [(drug, v["fact"]) for drug, v in ctx.med_state[stage].items()
            if v["started_here"] and v["status"] == "active"
            and (ctx.drug_class(drug) or drug in interactions
                 or (anticoag and any(b in drug for b in ctx.rules["bleeding_risk_with_anticoagulant"])))]


def _snf_events(ctx, snf_stages, starts, tier_evidence):
    stage = snf_stages[-1]
    config = ctx.rules["pending_implementation"]["C-4_significant_change_triggers"]
    yield from ((drug, fact, "medium") for drug, fact in starts)
    changes = {"fall": "medium", "fall_with_injury": config["fall_with_injury_severity"],
               "discharge_plan": "medium", "discharge_readiness": "medium"}
    for f in ctx.facts_at(stage, "change"):
        if f["category"] == "hypoglycemia":
            yield "low blood sugar", f, "medium"
        elif f["category"] in changes:
            yield f["description"], f, changes[f["category"]]
    readings = sorted(_readings(ctx, snf_stages), key=lambda item: _time(item[1]))
    high = config["systolic_bp_high_two_readings"]
    previous_high = None
    for n, f in readings:
        if f["stage"] == stage and n < config["systolic_bp_low"]:
            yield "blood pressure", f, "medium"
        if n >= high:
            if previous_high and f["stage"] == stage:
                yield "blood pressure", {**f, "prior_reading": previous_high}, "medium"
            previous_high = f
    if tier_evidence:
        when = ctx.stage_date(stage)
        yield "monitoring tier", {**tier_evidence[0], "date": when, "event_time": when}, "medium"


def _addresses_event(comm, label, event):
    if not _mentions(comm, _keywords(label)):
        return False
    if event.get("category") == "hypoglycemia":
        episode = _timestamp(_time(event))
        notified = _timestamp(comm.get("notified_event_time"))
        if episode is None or notified is None or (episode.utcoffset() is None) != (notified.utcoffset() is None):
            return False
        if episode.utcoffset() is not None:
            episode, notified = episode.astimezone(timezone.utc), notified.astimezone(timezone.utc)
        return episode.replace(second=0, microsecond=0) == notified.replace(second=0, microsecond=0)
    return True


def communication_findings(ctx, tiers, medication):
    rules = ctx.rules
    window = rules["communication"]["significant_change_update_window_hours"]
    caregivers = {c["id"]: c for c in ctx.caregivers}
    family = {"patient", *caregivers}
    snf_stages, out, pending_events = [], [], []
    prior_tier = None
    for stage in ctx.scored_stages():
        flags, evidence, missing, rule_ids = [], [], [], []
        severity = "low"

        def flag(rule, level, text, ev=(), absent=()):
            nonlocal severity
            flags.append(text)
            evidence.extend(ev)
            missing.extend(absent)
            if rule not in rule_ids:
                rule_ids.append(rule)
            levels = ("low", "medium", "high")
            if levels.index(level) > levels.index(severity):
                severity = level

        current = [f for f in ctx.facts_at(stage, "communication")
                   if not f.get("no_contact") and family.intersection(f.get("with", []))]
        t = tiers[stage]
        tier = t["calculated_tier"]
        tier_changed = tier is not None and prior_tier is not None and tier != prior_tier
        if tier is not None:
            prior_tier = tier
        tier_evidence = [f for _, fs in t["triggered"] for f in fs] if tier_changed else []
        if stage.startswith("snf"):
            snf_stages.append(stage)
        at_snf = stage in snf_stages

        if stage == "hospital_discharge":
            absent, summary = _handoff(ctx, stage)
            if absent:
                flag("C-1", "medium", "Discharge summary lacks: " + "; ".join(absent) + ".", summary, absent)
            if not caregivers:
                flag("C-2", "medium", "No caregiver recorded or notified of transfer.", summary)
            for cg_id, person in caregivers.items():
                fields = [k for k in ("name", "relationship", "phone") if not person.get(k)]
                if not any(cg_id in f.get("with", []) and f.get("transfer_notification") for f in current):
                    fields.append("documented transfer notification")
                if fields:
                    flag("C-2", "medium", f"Caregiver {cg_id} lacks: " + "; ".join(fields) + ".",
                         [_ev(f) for f in current if cg_id in f.get("with", [])] or summary, fields)

        if stage != "home":
            starts = _risky_starts(ctx, stage, medication)
            for drug, fact in starts:
                if not any(f.get("teach_back") and _mentions(f, _keywords(drug)) for f in current):
                    flag("C-3", "medium", f"No teach-back documented for {drug}.", [_ev(fact)])
        for f in current:
            for cg_id in sorted(caregivers.keys() & set(f.get("with", []))):
                lang = caregivers[cg_id].get("preferred_language")
                if lang and lang.casefold() != "english" and f.get("interpreter") != "qualified":
                    flag("C-6", "medium", f"Qualified {lang} interpreter use not documented for {cg_id}.", [_ev(f)])

        if at_snf:
            events = [*pending_events, *_snf_events(ctx, snf_stages, starts, tier_evidence)]
            pending_events = []
            seen = set()
            for label, f, level in events:
                key = (label, f["document"], f["quote"], _time(f))
                if key in seen:
                    continue
                seen.add(key)
                updates = [c for c in current if _d(_time(c)) >= _d(_time(f)) and _addresses_event(c, label, f)]
                delays = [_elapsed_hours(_time(f), _time(c)) for c in updates]
                if any(h is not None and 0 <= h <= window for h in delays):
                    continue
                as_of = ctx.stage_date(stage)
                age = _elapsed_hours(_time(f), as_of)
                date_only_age = (_d(as_of) - _d(_time(f))).days * 24
                unverifiable = (_timestamp(_time(f)) is None or any(h is None for h in delays)
                                or (age is None and date_only_age <= window))
                if not unverifiable and age is not None and age <= window:
                    pending_events.append((label, f, level))
                    continue
                detail = "update timing unverifiable (date-only or missing comparable timestamps)" if unverifiable else f"no documented update within {window} hours"
                ev = [_ev(f), *map(_ev, updates)]
                if "prior_reading" in f:
                    ev.append(_ev(f["prior_reading"]))
                flag("C-4", level, f"{label.capitalize()}: {detail}.", ev,
                     ["Comparable event and update timestamps"] if unverifiable else [])

            contacts = [f for f in ctx.facts_through(stage, "communication")
                        if f["stage"] in snf_stages and not f.get("no_contact")
                        and caregivers.keys() & set(f.get("with", []))]
            last = max(contacts, key=_time, default=None)
            since = _time(last) if last else ctx.stage_date(snf_stages[0])
            now = ctx.stage_date(stage)
            elapsed = _elapsed_hours(since, now)
            if elapsed is None:
                elapsed = (_d(now) - _d(since)).days * 24
            if elapsed > rules["pending_implementation"]["C-5"]["hours"]:
                flag("C-5", "low", "No caregiver contact documented for more than 72 hours during the SNF stay.",
                     [_ev(last)] if last else [_ev(f) for f in ctx.facts_at(stage)[:1]])

            high = [f for f in medication if f["severity"] == "high" and stage in f["stages"]]
            if (tier_changed or high or severity == "high") and not ctx.facts_at(stage, "sbar"):
                ev = list(evidence) if severity == "high" else []
                ev.extend(map(_ev, tier_evidence))
                ev.extend(e for f in high for e in f["evidence"])
                flag("C-7", "low", "No SBAR note back to the hospital or primary care provider.", ev)

        if flags and evidence:
            out.append({
                "id": f"COM-{len(out) + 1}", "vector": "monitoring", "subtype": "communication",
                "type": "communication_gap", "concerns": sorted(caregivers) or ["patient"],
                "stages": [stage], "severity": severity, "explanation": " ".join(flags), "rule_ids": rule_ids,
                "evidence": _dedupe(evidence), "missing_information": list(dict.fromkeys(missing)), "review_status": "pending",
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
