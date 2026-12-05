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
    # Hard flags outrank availability; each fit concern costs more than capacity can add.
    score = max(0, 90 - (60 if hard else 0) - (30 if not match["available"] else 0)
                - min(20, 5 * len(concerns)) + min(beds or 0, 4))
    capacity = "Bed availability not reported" if beds is None else f"Reported open beds: {beds}"
    return {"score": score, "reasons": [*hard, *concerns, capacity] if hard or concerns
            else ["No capability or staffing flags in the available checks", capacity]}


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
