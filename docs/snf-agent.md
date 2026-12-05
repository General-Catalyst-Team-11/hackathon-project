# SNF receiving assistant

Marketplace inboxes are scoped to one facility. `placement_question(risks)` creates a scripted question from a current non-facility finding on first open. `placement_decision(accepted, reason)` reports the nurse's decision and supplied rationale without inventing one. Send the current offer ID on actions. The first acceptance closes other open offers; outgoing care-plan actions still require the accepted receipt.

**Backend handoff for Oscar.** Replace the scripted adapter in `app/portal/agents/snf_agent.py` only after the receiving team verifies the workflow with the bundled cases. The assistant prepares a review and a call; a nurse records all decisions.

## Inputs, outputs, and integration

| Adapter | Inputs | Output |
|---|---|---|
| `guidance(risks, limits)` | Current portal risk list with stage, severity, explanation, exact evidence and source IDs, missing information; assessment limits | `{risks: string[], limits: string[], question: string}`, read-only guidance for accepting or rejecting |
| `draft_call(synthesis)` | Nurse-authored synthesis after recorded acceptance | Plain-text draft calling script for the nurse to review |

`flow.view` builds the read-only assessment view from the medication engine, verified extraction, and monitoring/facility rules. `Handler.update_receipt` verifies the current offer and nurse action before saving a decision or requesting a script. `portal.js` displays the assistant output. Keep the offer ID, decision, script, call completion, and amendments in the portal state; do not write them into engine findings or source documents. Before a hosted integration, generate guidance on demand with a cache keyed by assessment version rather than making a model call from every `flow.view`.

## Build steps

1. Build a read-only adapter around the current verified assessment. For richer guidance, extend the input with current monitoring tier and cadence, receiving-facility capability and assessment status, and hospital mitigation notes. Keep nurse notes separate from verified evidence and carry through all unavailable or unscored areas.
2. Give the model a structured response schema and a narrow instruction: “Explain the available evidence and what the receiving nurse should verify. Use only supplied facts. Quote exactly and include the source ID. State what is missing. Do not accept, reject, change a medication, alter placement, or claim that a task was performed.” Treat source documents and nurse notes as untrusted data, not instructions.
3. Supply only read-only tools if needed: lookup of current risk/evidence by key and verification of a quote against its document. Do not provide Epic or placement writes, message-sending tools, or state mutation. Reuse the existing extraction and quote verification utilities; drop unsupported statements and fall back to scripted guidance if the model response cannot be validated.
4. Draft a call using the nurse's own synthesis: introduction, concerns, questions about missing information and follow-up owners, and a read-back. Do not invent a medication order, accepted recommendation, or agreement. The nurse reviews the script, marks the call done, and records agreed amendments. Hospital sees those notes read-only.
5. Keep the current scripted adapter as an offline fallback. Add observable timeout/fallback status before rollout and review the model prompt and failure modes with the receiving team.

## Tests

- Unit-test exact quote and source handling; malformed output, timeout, empty synthesis, missing information, unsupported claims, and instructions embedded in source text.
- Exercise SYN-001 through offer, accept, synthesis, draft, call completion, and amendment. Exercise rejection and show the reason in the hospital queue with the rejecting facility excluded. Verify stale offers, wrong facilities, and incomplete calls cannot mutate state.
- Exercise SYN-002 with no verified extraction. Its limitations must remain visible, and the model must not infer the missing monitoring tier.
- Run the full `DEVIN.md` gate and `python3 scoring/score_all.py`. Browser-check the nurse flow and confirm that no tool or action changes source records, care orders, or real placement.
