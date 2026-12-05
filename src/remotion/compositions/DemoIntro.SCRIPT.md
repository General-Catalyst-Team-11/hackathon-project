# DemoIntro: script (about 28 seconds)

Audience: Health Frontier NYC judges. Hard exclusions in narration, captions and UI: competitor names, superiority claims ("best", "first", "only"), claims of clinical validation or accuracy, real patient data, em-dashes. Wording follows the team README where possible.

| # | Scene | Narration (one ElevenLabs take, voice "Sarah") | On screen |
|---|---|---|---|
| 1 | Why | "A bed and a star rating don't answer the discharge nurse's question: can this team safely take over this patient's care?" | Central Queens card: 3 stars and 3 open beds, then RN hours 0.36 (bottom quarter) and discharge to community 30.9% (worse than national), CMS Nov 2026. Patient line "Elena Ruiz (synthetic), 74", then the question |
| 2 | What | "Hospitals send the referral once. Facilities that can deliver the care plan answer with an offer." | Northside Hospital (synthetic) referral; edges draw to three facilities; offers appear (plan as written, add an interpreter, no open bed reported) |
| 3 | How | "Agents read each profile, cite public CMS data, and flag the gaps. The nurse approves; the agent does not decide." | Compare offers table with CMS values; placement agent suggests Queens Boulevard with sources and next best actions; cursor clicks "Approve this plan"; competing offer shows "Placed elsewhere"; "Placement recorded only after the nurse approves the plan" |
| 4 | Close | "Safer placement, an agreed care plan, and a family that hears what changed." | Post-Acute Transitions; three outcome cards; "Team 11 · Health Frontier NYC · synthetic patients, simulated placement" |

Music: synthesized with ffmpeg (sine pad), ducked to 0.08.

Regenerate voice: `ELEVENLABS_ENV_FILE=<path to a .env with ELEVENLABS_API_KEY> npm run video:voiceover -- --force`. Render: `npm run video:render`.
