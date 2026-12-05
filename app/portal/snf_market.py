import re
from datetime import datetime
from zoneinfo import ZoneInfo

from engine import rules_engine

from . import personas

CAPABILITIES = "snf_capabilities_synthetic.csv"
REFERRAL = "Patient referral"


def today():
    return datetime.now(ZoneInfo("America/New_York")).date().isoformat()


def settings(request, stored):
    caps, criteria = request.get("capabilities"), request.get("criteria")
    if not isinstance(caps, dict) or not isinstance(criteria, dict):
        raise ValueError("Enter facility capabilities and criteria.")
    updates = {}
    if "beds_open_today" in caps:
        beds = caps["beds_open_today"]
        if beds is not None and (type(beds) is not int or not 0 <= beds <= 9999):
            raise ValueError("Enter an open bed count between 0 and 9,999.")
        updates.update(beds_open_today=beds, synthetic_as_of=today() if beds is not None else None)
    if "staff_languages" in caps:
        languages = caps["staff_languages"]
        if not isinstance(languages, list) or len(languages) > 30 or any(
                not isinstance(lang, str) or not 0 < len(lang.strip()) <= 60 for lang in languages):
            raise ValueError("Enter up to 30 staff languages.")
        updates["staff_languages"] = list(dict.fromkeys(lang.strip() for lang in languages)) or None
    if "interpreter_access" in caps:
        access = caps["interpreter_access"]
        if not isinstance(access, str) or len(access) > 120:
            raise ValueError("Enter an interpreter access description under 120 characters.")
        updates["interpreter_access"] = access.strip() or None
    for key in personas.SNF_PROGRAMS:
        if key in caps:
            if caps[key] is not None and type(caps[key]) is not bool:
                raise ValueError("Choose a reported program capability.")
            updates[key] = caps[key]
    options = {}
    if "programs_to_fill" in criteria:
        programs = criteria["programs_to_fill"]
        if not isinstance(programs, list) or any(item not in personas.SNF_PROGRAMS.values() for item in programs):
            raise ValueError("Choose facility programs from the list.")
        options["programs_to_fill"] = list(dict.fromkeys(programs))
    if "tier_1_admissions_per_day" in criteria:
        limit = criteria["tier_1_admissions_per_day"]
        if limit is not None and (type(limit) is not int or not 0 <= limit <= 9999):
            raise ValueError("Enter a Tier 1 target between 0 and 9,999.")
        options["tier_1_admissions_per_day"] = limit
    if "bed_hold" in criteria:
        end = criteria["bed_hold"]
        if end is not None and (not isinstance(end, str) or not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", end)):
            raise ValueError("Enter a valid local bed hold time.")
        options["bed_hold"] = end
    return {"capabilities": {**stored.get("capabilities", {}), **updates},
            "criteria": {**stored.get("criteria", {}), **options}}


def assessment(profile, record, match, facility, admissions_today):
    patient = personas.patient_persona(profile, record)
    params = {item["key"]: item for item in patient["parameters"]}
    caps, criteria = facility["capabilities"], facility["criteria"]
    chart = rules_engine.Context(record, profile["assessment"].get("_extraction", {"facts": []}))
    cognition = chart.factor(profile["stage"], "cognition")
    tier = params["tier"]["value"]
    staffing = next(item for item in facility["public_record"] if item["key"] ==
                    "adjusted_rn_staffing_hours_per_resident_per_day")
    needs = []

    def row(need, offered, source, verdict, proof=None):
        needs.append({"need": need, "offered": offered, "source": source, "verdict": verdict,
                      "evidence": proof or []})

    hard = list(match["hard"]) if match else []
    gaps = list(match["fit"]) if match else ["Facility checks were not assessed."]
    care_programs = params["needed_programs"]["value"] or []
    for key, label in personas.SNF_PROGRAMS.items():
        if label in care_programs:
            have = caps[key]
            row(label, label if have else "Not offered" if have is False else "Not reported",
                CAPABILITIES, "Fits" if have else "Not offered" if have is False else "Unknown",
                params["needed_programs"]["evidence"])
            if have is False:
                hard.append(f"{label} is needed and is not offered.")
            elif have is None:
                gaps.append(f"{label} capability not reported.")
    cadence = profile["assessment"]["findings"]["tiers"].get(profile["stage"], {}).get("cadence")
    rn_hours = staffing["value"]
    row(f"Tier {tier} · {cadence}" if tier is not None else "Monitoring tier not assessed",
        f"Adjusted RN {rn_hours:g} h per resident day" if rn_hours is not None else "Not reported",
        f"{staffing['source']} · {staffing['period']}",
        "Unknown" if tier is None or rn_hours is None else "Your call" if gaps else "Fits")
    if tier is None or rn_hours is None:
        gaps.append("Monitoring or staffing information is missing.")
    language = params["caregiver_language"]["value"]
    languages = [language] if isinstance(language, str) else language or []
    language_match = bool(languages) and all(lang.casefold() in {
        item.casefold() for item in caps["staff_languages"] or []
    } for lang in languages)
    interpreter = caps["interpreter_access"]
    with_plan = bool(languages and not language_match and interpreter and interpreter.casefold() != "none")
    row("Family updates" + (f" in {', '.join(languages)}" if languages else ""),
        ", ".join(caps["staff_languages"] or []) + (f" · {interpreter}" if interpreter else ""),
        CAPABILITIES, "Fits" if language_match else "Your call" if languages else "Unknown")
    if languages and not language_match and not with_plan:
        gaps.append("Interpreter availability needs confirmation.")
    beds = caps["beds_open_today"]
    row("Open bed", f"{beds} reported {caps['synthetic_as_of'] or '(date not reported)'}" if beds is not None
        else "Not reported", CAPABILITIES, "Unknown" if beds is None else "Fits" if beds else "Not offered")
    if beds == 0:
        hard.append("No open beds reported.")
    elif beds is None:
        gaps.append("Open beds not reported.")
    judgment = []
    dementia = [item for item in record["patient"].get("history", []) if "dementia" in item.casefold()]
    if dementia and caps["memory_care_unit"] is not True:
        proof = ([{"source": cognition["document"], "quote": cognition["quote"]}] if cognition else
                 [{"source": REFERRAL, "quote": item} for item in dementia])
        row("Memory care", "No memory care unit" if caps["memory_care_unit"] is False else "Not reported",
            CAPABILITIES, "Your call", proof)
        judgment.append(("Decide on memory care", "Confirm whether this patient needs a dedicated unit.", proof))
        if cognition and cognition.get("level") == "impaired":
            gaps.append("Documented cognitive impairment: confirm support without a memory care unit.")
    programs = set(criteria["programs_to_fill"]["value"] or []) & set(care_programs)
    if programs:
        row("Program we want to fill", ", ".join(sorted(programs)), "snf_business_criteria.json", "Fits")
    payer = patient["payer"]
    accepted = criteria["payers_accepted"]["value"]
    payer_fit = payer is not None and payer.casefold() in {item.casefold() for item in accepted}
    row("Payer for the stay", ", ".join(accepted), REFERRAL,
        "Unknown" if payer is None else "Fits" if payer_fit else "Your call")
    factors = [
        {"source": REFERRAL, "quote": item} for item in record["patient"].get("history", [])
        if "heart failure" in item.casefold()
    ]
    living = record["patient"].get("lives_with") or ""
    if living.casefold().startswith(("alone", "lives alone")):
        factors.append({"source": REFERRAL, "quote": living})
    limit = criteria["tier_1_admissions_per_day"]["value"]
    admissions_left = max(limit - admissions_today, 0) if limit is not None else None
    watch = [item["quote"] for item in factors]
    if tier == 1 and admissions_left == 0:
        watch.append("Placeholder Tier 1 admissions target reached today.")
    criteria_fit = ("unknown" if payer is None else "no" if not payer_fit else "watch" if watch else "yes")
    criteria_reason = ("Payer not in referral" if payer is None else f"{payer} is not on our accepted payer list"
                       if not payer_fit else "; ".join(watch) if watch else f"{payer} is accepted")
    if programs:
        criteria_reason = f"{', '.join(sorted(programs))} on our programs-to-fill list · {criteria_reason}"
    support = "no" if hard else "gap" if gaps else "with_plan" if with_plan else "yes"
    matched = [item["need"] for item in needs if item["verdict"] == "Fits" and item["source"] == CAPABILITIES]
    if judgment and support == "yes":
        matched.append("memory care is your call")
    reason = "; ".join(hard or gaps or (["Confirm interpreter availability in the plan"] if with_plan else
                                       matched or ["No gaps in documented needs and reported capabilities"]))
    return {
        "exchange_patient": patient, "can_support": support, "support_reason": reason, "support_gaps": len(gaps),
        "criteria_fit": criteria_fit, "criteria_reason": criteria_reason, "program_fit": bool(programs),
        "criteria_watch": watch, "needs": needs,
        "snf_next_actions": next_actions(profile, facility, support, reason, needs, payer, judgment),
    }


def next_actions(profile, facility, support, support_reason, needs, payer, judgment):
    caps = facility["capabilities"]
    target = {"ccn": facility["id"], "patient": profile["id"]}
    items = []

    def add(kind, title, reason, evidence):
        items.append({"id": f"{kind.replace('_', '-')}-{profile['id']}", "kind": kind, "title": title,
                      "reason": reason, "target": target, "evidence": evidence, "requires_human": True})

    if payer is None:
        add("ask_hospital", "Ask the hospital for the payer", "Payer is missing from the referral.",
            [{"source": REFERRAL, "quote": "payer: (not documented)"}])
    for title, reason, proof in judgment:
        add("decide", title, reason, proof)
    if caps["beds_open_today"] is None or caps["synthetic_as_of"] != today():
        add("update_beds", "Update our beds for today", "Today's bed count is unreported.",
            [{"source": CAPABILITIES, "quote": f"Last reported: {caps['synthetic_as_of'] or '(missing)'}"}])
    if support in ("yes", "with_plan"):
        add("send_offer", "Review and send an offer", support_reason,
            [item for row in needs for item in row["evidence"]] or
            [{"source": CAPABILITIES, "quote": f"beds_open_today: {caps['beds_open_today']}"}])
    return items
