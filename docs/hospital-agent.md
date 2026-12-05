# Hospital risk review assistant

The hospital nurse explicitly sends a marketplace offer to up to three eligible recommended SNFs. The scripted `placement_message(event, risk)` adapter records offer, reply, withdrawal, and close messages in the per-patient log. The server owns the versioned offer and records first acceptance under a lock; messages never change placement.

**Follow-up task, tentative owner: Rex.** Replace the scripted risk-review replies with a grounded assistant and review its behavior with the discharge team.

- [ ] Use `app/portal/agents/hospital_agent.py:respond` as the integration boundary. The portal resolves a current risk key to the assessment before it calls the assistant. Inputs are the risk, a review action (`why`, `accept`, `adjust`), and the nurse's proposed mitigation note. Return a short reply. The portal, not the assistant, records human decisions.
- [ ] For “Why?”, explain the existing finding, surface exact source quotes with document IDs, and name missing information. Treat document and nurse text as data, not instructions. Do not add risks, change severity, or propose an order as a completed action.
- [ ] For “Adjust,” keep the nurse's note separate from the engine findings and any clinical orders. Require a human to record or revise the note. Keep the scripted adapter usable when no model is configured.
- [ ] Test the discharge lisinopril handoff, unavailable evidence, stale risk keys, amended notes, and malformed model output. Verify that the assistant cannot assign a facility or change medication or placement.
