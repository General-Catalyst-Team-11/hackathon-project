"""Deterministic placement support for both nurse workspaces."""

DEMO_REFERRALS = {
    "SYN-001": {"hospital": "Northside Hospital", "hero": True},
    "SYN-002": {"hospital": "Riverside Hospital", "hero": False},
}


def fit(match):
    if not match:
        return None
    beds = match["context"]["beds_open_today_synthetic"]
    hard, concerns = match["hard"], match["fit"] + match["other"]
    tier_assessed = match["tier"] is not None
    assessment_credit = 30 if tier_assessed else 0
    # Hard flags outrank availability; each fit concern costs more than capacity can add.
    score = max(0, 60 + assessment_credit - (60 if hard else 0) - (30 if not match["available"] else 0)
                - min(20, 5 * len(concerns)) + min(beds or 0, 4))
    capacity = "Bed availability not reported" if beds is None else f"Reported open beds: {beds}"
    reasons = [*hard, *concerns]
    if not tier_assessed:
        reasons.append("Tier-based staffing and outcome checks not assessed")
        reasons.append("Patient-specific care capability checks not assessed")
    elif not reasons:
        reasons.append("No flags in the available facility checks")
    return {"score": score, "reasons": [*reasons, capacity]}


def adapt(match):
    adjustments = []
    for gap in match["other"]:
        if gap.startswith("staff speak "):
            person, _, language = gap.rsplit(", and ", 1)[-1].removesuffix(
                " (synthetic capability data)").partition(" prefers ")
            evidence = [item for item in match["evidence"] if item["quote"].startswith("staff_languages:")
                        or item["quote"] == f"{person} preferred_language: {language}"]
            adjustments.append({"gap": gap, "evidence": evidence,
                                "proposal": "Ask the receiving nurse to confirm interpreter availability for the preferred language during care-plan review and teach-back. Keep the communication requirement in the plan."})
    return {"status": "draft", "adjustments": adjustments}
