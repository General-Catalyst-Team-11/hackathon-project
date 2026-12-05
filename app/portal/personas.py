"""Read-only inputs and provenance for the placement exchange."""
import json

from engine import facilities, rules_engine

HOSPITALS = facilities.ROOT / "data/synthetic/hospital_personas.json"
BUSINESS_CRITERIA = facilities.ROOT / "data/synthetic/snf_business_criteria.json"
SYNTHETIC = "Synthetic, for demonstration"
PROGRAMS = {"wound_care_program": "Wound care", "respiratory_therapy": "Respiratory therapy",
            "iv_therapy": "IV therapy", "dialysis_on_site": "Dialysis"}
SNF_PROGRAMS = {**PROGRAMS, "stroke_rehab_program": "Stroke rehab", "memory_care_unit": "Memory care"}


def parameter(key, label, value, source, effect, **details):
    return dict(key=key, label=label, value=value, source=source, effect=effect,
                **({"status": "missing"} if value is None else {})) | details


def hospital_persona(pid):
    hospitals = json.loads(HOSPITALS.read_text())["hospitals"]
    hospital = next((row for row in hospitals if pid in row["patients"]), None)
    items = []
    for row in (hospital or hospitals[0])["parameters"]:
        key = row["key"]
        details = {k: v for k, v in row.items() if k not in ("key", "label", "value", "source", "effect", "demo_check")}
        value, source = row["value"], row["source"]
        if key == "qualified_snf_rule":
            value = rules_engine.RULES["facility"].get("team_waiver")
            source = "engine/rules.json"
            if value is None:
                details["note"] = "Threshold pending clinician sign-off"
        elif hospital is None:
            value = None
            details = {}
        elif isinstance(value, dict):
            value = value.get(pid)
        if value is None:
            details["status"] = "missing"
        items.append(parameter(key, row["label"], value, source, row["effect"], **details))
    return {"persona": "hospital", "id": hospital["id"] if hospital else None,
            "name": hospital["name"] if hospital else None, "parameters": items}


def patient_facts(record, extraction, stage):
    context = rules_engine.Context(record, extraction)

    def chart(value, facts):
        return {"value": value, "evidence": [{"source": f["document"], "quote": f["quote"]} for f in facts]}

    mobility = context.factor(stage, "mobility")
    supervision = context.supervision(stage)
    meds = context.high_risk_meds(stage)
    needs = [fact for fact in context.facts_through(stage, "care_need")
             if rules_engine.NEED_TO_CAPABILITY.get(fact["need"]) in SNF_PROGRAMS]
    return {
        "mobility": chart(mobility["level"] if mobility else None, [mobility] if mobility else []),
        "caregiver_supervision": chart({"confirmed": True, "not_available": False}.get(
            (supervision or {}).get("status")), [supervision] if supervision else []),
        "high_alert_medications": chart(list(dict.fromkeys(drug for drug, _, _ in meds)) or None,
                                      [fact for _, _, fact in meds]),
        "needed_programs": chart(list(dict.fromkeys(SNF_PROGRAMS[rules_engine.NEED_TO_CAPABILITY[f["need"]]]
                                                    for f in needs)) or None, needs),
    }


def patient_persona(profile, record):
    patient = record["patient"]
    chart = patient_facts(record, profile["assessment"].get("_extraction", {"facts": []}), profile["stage"])
    findings = profile["assessment"]["findings"]
    stage = profile["stage"]
    tier_evidence = [item["source"] for item in next((i.get("evidence", []) for i in findings["findings"]
                     if i["type"] == "tier" and stage in i["stages"]), [])]
    caregivers = patient.get("caregivers", [])
    languages = list(dict.fromkeys(c["preferred_language"] for c in caregivers if c.get("preferred_language")))
    items = [parameter("tier", "Monitoring tier", findings["tiers"].get(stage, {}).get("tier"),
                       "rules_engine", "filter", evidence=list(dict.fromkeys(tier_evidence)))]
    for key, label, effect in (
        ("mobility", "Mobility", "fit_flag"), ("high_alert_medications", "High-alert medications", "fit_flag"),
        ("needed_programs", "Needed programs", "filter"),
        ("caregiver_supervision", "Caregiver can supervise at home", "gate"),
    ):
        data = chart.get(key, {})
        items.append(parameter(key, label, data.get("value"), "chart", effect, evidence=data.get("evidence", [])))
    items.extend([
        parameter("caregiver_language", "Caregiver language", languages[0] if len(languages) == 1 else languages or None,
                  "patient_profile", "fit_flag"),
        parameter("home_area", "Home area", patient.get("home_area"), "patient_profile", "rank"),
    ])
    return {"persona": "patient", "id": patient["id"], "parameters": items,
            "age": patient.get("age"), "reason": record.get("episode", {}).get("reason"),
            "sex": patient.get("sex"), "payer": patient.get("payer") or None,
            "caregiver": ", ".join(dict.fromkeys(c["relationship"] for c in caregivers if c.get("relationship"))) or None}


def snf_criteria(ccn, caps):
    defaults = json.loads(BUSINESS_CRITERIA.read_text()).get(ccn, {})
    if not defaults:
        return {}
    return {
        "payers_accepted": {
            "value": ["Medicare", *(payer for key, payer in (
                ("accepts_medicare_advantage", "Medicare Advantage"), ("accepts_medicaid", "Medicaid"))
                if caps.get(key) is True)],
            "source": "snf_capabilities_synthetic.csv",
        },
        **{key: {**item, "source": "snf_business_criteria.json"} for key, item in defaults.items()},
    }


def snf_public_record(facility):
    cms = facility["cms"]
    return [
        parameter(key, label, facilities._num(cms[key]), f"{source} · snf_nyc_metro.csv", "read_only",
                  period=facility["periods"][period], unit=unit,
                  **({"comparison": cms[comparison] or None} if comparison else {}))
        for key, label, period, source, unit, comparison in (
            ("overall_rating", "Overall rating", "staffing", facilities.CMS_SOURCE, " stars", None),
            ("staffing_rating", "Staffing rating", "staffing", facilities.CMS_SOURCE, " stars", None),
            ("shortstay_qm_rating", "Short-stay rating", "staffing", facilities.CMS_SOURCE, " stars", None),
            ("adjusted_rn_staffing_hours_per_resident_per_day", "Adjusted RN hours per resident day",
             "staffing", facilities.CMS_SOURCE, "", None),
            ("registered_nurse_hours_per_resident_per_day_on_the_weekend", "Weekend RN hours per resident day",
             "staffing", facilities.CMS_SOURCE, "", None),
            ("qrp_dtc_rs_rate_pct", "Discharge to community", "qrp_dtc", facilities.QRP_SOURCE, "%", "qrp_dtc_vs_national"),
            ("qrp_ppr_rsrr_pct", "Preventable readmissions", "qrp_ppr", facilities.QRP_SOURCE, "%", "qrp_ppr_vs_national"),
            ("total_nursing_staff_turnover", "Nursing staff turnover", "staffing", facilities.CMS_SOURCE, "%", None),
            ("number_of_certified_beds", "Certified beds", "staffing", facilities.CMS_SOURCE, "", None),
        )
    ]


def snf_persona(ccn):
    facility = facilities.facility(ccn)
    if not facility:
        return None
    cms, caps = facility["cms"], facility["synthetic_capabilities"] or {}
    rules = rules_engine.RULES["facility"]
    hard, fit = rules["hard_flags"], rules["tier1_fit_flags"]
    items = []
    for key, label, value, field, period, effect, rule in (
        ("adjusted_rn_hours", "Adjusted RN hours per resident day",
         facilities._num(cms["adjusted_rn_staffing_hours_per_resident_per_day"]),
         "adjusted_rn_staffing_hours_per_resident_per_day", "staffing", "fit_flag",
         {"tier_1_below_metro_percentile": fit["adjusted_rn_hours_below_metro_percentile"],
          "NYC_metro_hours": facilities.benchmarks()["metro"]["adjusted_rn_hours_p25"]}),
        ("discharge_to_community", "Discharge to community", facilities._num(cms["qrp_dtc_rs_rate_pct"]),
         "qrp_dtc_rs_rate_pct", "qrp_dtc", "fit_flag",
         {"tier_1_outcomes_worse_than_national": fit["short_stay_outcomes_worse_than_national"]}),
        ("special_focus_status", "Special focus status", cms["special_focus_status"] or None,
         "special_focus_status", "staffing", "filter", hard["special_focus_status"]),
        ("abuse_icon", "Abuse warning icon", cms["abuse_icon"] or None, "abuse_icon", "staffing", "filter", hard["abuse_icon"]),
        ("overall_rating", "Overall star rating", facilities._num(cms["overall_rating"]),
         "overall_rating", "staffing", "filter", {"at_or_below": hard["overall_rating_at_or_below"]}),
    ):
        details = {"field": field, "period": facility["periods"][period], "rule": rule}
        if key == "discharge_to_community":
            details["comparison"] = cms["qrp_dtc_vs_national"] or None
        items.append(parameter(key, label, value, "CMS fykj-qjee · snf_nyc_metro.csv" if period == "qrp_dtc"
                               else "CMS 4pq5-n9py · snf_nyc_metro.csv", effect, **details))
    programs = {label: caps.get(key) for key, label in PROGRAMS.items()}
    for key, label, value, effect, rule in (
        ("staff_languages", "Staff languages", caps.get("staff_languages") or None, "fit_flag", rules["language_mismatch_flag"]),
        ("interpreter_access", "Interpreter access", caps.get("interpreter_access") or None, "fit_flag", rules["language_mismatch_flag"]),
        ("programs", "Programs", programs if any(v is not None for v in programs.values()) else None,
         "filter", rules["unmet_capability_flag"]),
        ("beds_open_today", "Open beds", caps.get("beds_open_today"), "rank", None),
    ):
        items.append(parameter(key, label, value, "snf_capabilities_synthetic.csv", effect,
                               field=key, rule=rule, disclosure=SYNTHETIC))
    return {"persona": "snf", "id": ccn, "name": facility["name"], "parameters": items,
            "criteria": snf_criteria(ccn, caps),
            "public_record": snf_public_record(facility),
            "capabilities": {key: caps.get(key) for key in (*SNF_PROGRAMS, "beds_open_today",
                             "staff_languages", "interpreter_access", "synthetic_as_of")}}


def build(profile, record, ccns):
    return {"hospital": hospital_persona(profile["patient_id"]), "patient": patient_persona(profile, record),
            "snfs": [persona for ccn in dict.fromkeys(ccns) if (persona := snf_persona(ccn))]}


def index(data):
    return {"parameters": [
        {**item, "persona": persona["persona"], "rule": item.get("rule", item.get("note"))}
        for persona in [data["hospital"], data["patient"], *data["snfs"][:1]] for item in persona["parameters"]
    ]}
