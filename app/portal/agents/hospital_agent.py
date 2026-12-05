"""Scripted guide for human review of portal risks."""

def placement_message(event, risk=""):
    return {
        "offer": "Discharge offer sent. Please review the cited risks and monitoring plan.",
        "withdraw": "The hospital nurse withdrew this offer.",
        "placed_elsewhere": "The hospital nurse approved another facility's plan. This offer is closed.",
        "reply": f"Please verify the source evidence and confirm who will own follow-up for {risk}.",
    }[event]


def respond(risk, action, note=""):
    if action == "why":
        sources = [f'{item["source"]}: “{item["quote"]}”' for item in risk["evidence"]]
        missing = risk["missing_information"]
        return "\n".join([risk["explanation"], *sources,
                          *(["Missing: " + "; ".join(missing)] if missing else [])])
    if action == "accept":
        return "Risk review recorded. Mitigation still needs clinician sign-off."
    if action == "adjust":
        return "Your mitigation note was recorded for handoff. No order was changed."
    raise ValueError("Choose a risk review action.")
