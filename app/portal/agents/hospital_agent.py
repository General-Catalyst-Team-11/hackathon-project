"""Scripted guide for human review of portal risks."""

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
