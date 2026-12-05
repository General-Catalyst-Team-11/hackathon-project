# Central placement assistant: implementation handoff for Rex and Oscar

Build one assistant with hospital and receiving views of the same transfer. Rex can own the hospital review experience and Oscar the receiving experience, but both should use the same versioned contracts, evidence validation, and scripted fallback. The assistant does not draft a new discharge plan in this demo.

## Input and output

- Hospital context: current assessment, verified risks and mitigation tasks, hospital profile, and shortlisted facilities with reported availability and capability evidence.
- Receiving context: one facility's profile, its scoped offers and fit factors, relevant risks, hospital notes, and any receiving nurse synthesis.
- Return structured fit scores and reasons, suggested adaptations with a cited gap and source quotes, and optional conversational guidance. Missing information must stay missing, not be inferred. Scores are operational ranking aids, not clinical probabilities. Treat hard flags as exclusions, not as gaps an adaptation can override.

## Integration and safety

1. Extend the read-only rules adapter in `app/portal/agents/placement_agent.py`. Reuse `flow.view`, existing facility ranking factors, assessment versions, and exact-quote utilities. The older hospital and SNF modules are scripted render/response adapters, not separate agents.
2. For model-assisted wording, provide only read-only tools for the current risk, facility, and quote lookups. Validate each response against verified evidence, require a structured schema, and cache by role, facility, offer, and assessment content. On timeout, missing configuration, or invalid output, fall back to the current deterministic adapters. Never treat a model score or prose as an authorization.
3. The server owns all writes. The hospital nurse broadcasts to eligible SNFs. A receiving nurse's provisional acceptance creates a draft, not a placement. A hospital nurse can deny it with a reason, excluding that facility while other offers remain open. Only hospital approval records placement and closes competing offers. No actions change real orders or beds.
4. Exercise the synthetic cases offline: rank the same referrals for two facility profiles, verify quotes and missing data, test denial and concurrent approvals, and check that model failure leaves the same workflow available. Use SYN-001 with Central Queens for the Spanish interpretation example; the draft asks the clinician to confirm access rather than claiming interpreter staff are available.
