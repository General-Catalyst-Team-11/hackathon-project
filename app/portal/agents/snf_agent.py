"""Scripted receiving review. The nurse owns the decision and the care plan."""

def placement_question(risks):
    risk = next((item for item in risks if item["type"] != "tier" and item["vector"] != "facility"), None)
    if not risk:
        return None
    title = risk.get("title") or ", ".join(risk["concerns"]) or risk["type"].replace("_", " ")
    return title, f"Who will verify the plan for {title} at handoff?"


def placement_decision(accepted, reason=""):
    if not accepted:
        return f"The receiving nurse rejected this offer. Reason: {reason}"
    if reason:
        return f"The receiving nurse provisionally accepted. Rationale: {reason}"
    return "The receiving nurse provisionally accepted. No rationale was recorded."


def guidance(risks, limits, assigned_match):
    prompts = []
    for risk in risks:
        if risk["type"] == "tier" or risk["vector"] == "facility":
            continue
        title = risk.get("title") or ", ".join(risk["concerns"]) or risk["type"].replace("_", " ")
        sources = ", ".join(dict.fromkeys(e["source"] for e in risk["evidence"]))
        prompts.append(f"{title}: {risk['explanation']}" + (f" Sources: {sources}." if sources else ""))
    if assigned_match:
        flags = assigned_match["hard"] + assigned_match["fit"] + assigned_match["other"]
        sources = ", ".join(dict.fromkeys(item["source"] for item in assigned_match["evidence"]))
        summary = "; ".join(flags) if flags else "No flags in the available facility checks."
        prompts.append(f"{assigned_match['name']} (CCN {assigned_match['ccn']}): {summary}"
                       + (f" Sources: {sources}." if sources else ""))
    return {"risks": prompts, "limits": limits,
            "question": "Can your team carry out the monitoring and mitigation plan? Confirm what is missing before deciding."}


def draft_call(synthesis):
    return ("Hello, I’m calling to review the transfer care plan. Here is my assessment: "
            f"{synthesis}\n\n"
            "Can we confirm what needs follow-up, who owns each step, and when it is due? "
            "Please clarify any missing order or monitoring detail. I’ll read back the agreed plan "
            "and record any changes for both teams.")
