# Communication flags: design for three users

Design spec for rules C-1 to C-7 (`docs/clinical_rules.md`). It fits the existing app in `app/` (plain HTML, CSS and JavaScript, no build step, tokens on `:root`). Made with the ui-ux-pro-max guidance; the skill's design database was not installed on this machine, so the spec follows its built-in accessibility, interaction and layout rules, and the contrast ratios below were computed, not estimated.

## Principle

One flag, three views. The engine writes one finding. Each user sees only the part they can act on, in their own words:

| User | Device and setting | What they need from a flag | What they can do |
|---|---|---|---|
| **Discharging facility** (hospital care manager) | Desktop, during discharge planning | What the receiving facility and family still lack before the patient leaves | Approve or dismiss; mark the missing item sent; record the caregiver |
| **Receiving facility** (SNF nurse or unit manager) | Desktop or tablet at the nursing station, shift handoff | Which families need a call today, about what, in which language | Log the update (who, channel, topics, teach-back, interpreter); send SBAR back |
| **Patient and caregiver** | Phone, often Spanish, often away from the facility | What changed, what to watch for, who to call | Confirm they understood; ask for a call back |

**The patient and caregiver view shows only findings a clinician has approved,** restated in plain language. It never shows severity, rule ids, missing documentation or facility ratings.

## Which flags each user sees

| Flag | Discharging facility | Receiving facility | Patient and caregiver |
|---|---|---|---|
| C-1 handoff element missing | **Owner.** Shown before discharge, as a checklist of missing elements | Read-only: "Arrived without: anticoagulant stop date" | Not shown |
| C-2 caregiver not recorded or not notified | **Owner.** Blocks the "ready to discharge" state until resolved or dismissed with a reason | Read-only: caregiver contact, or "No caregiver on file" | Not shown |
| C-3 no teach-back on a high-alert drug | Owner at discharge | **Owner** at the SNF | After approval: "New medicine: what to watch for", with a confirm button |
| C-4 significant change, no update in 24 h | Read-only after transfer | **Owner.** Top of the shift list, with a countdown | After approval: "What changed today" |
| C-5 no caregiver contact in 72 h | Read-only | **Owner** (low) | Not shown |
| C-6 no qualified interpreter documented | Owner at discharge | **Owner** | The view itself is in the caregiver's preferred language |
| C-7 no SBAR back to hospital or PCP | **Recipient**: shows when the SBAR arrives | **Owner** (low) | Not shown |

## Severity tokens

Add to `:root` in `app/styles.css`. Color never carries meaning alone: every badge shows an icon and the word.

| Token | Text | Background | Edge (left border, icon) | Contrast text/bg | Edge on white | Label and icon |
|---|---|---|---|---|---|---|
| `--sev-high` | #8a1c1c | #fdecec | #b42318 | 8.1:1 | 6.6:1 | "High" + filled triangle |
| `--sev-medium` | #6b4300 | #fff4e0 | #b54708 | 7.9:1 | 5.4:1 | "Medium" + filled circle |
| `--sev-low` | #28466b | #eaf1f8 | #3e6a9e | 8.5:1 | 5.6:1 | "Low" + outline circle |
| `--sev-info` | #075a50 | #e6f4f1 | #0e7c6e | 7.2:1 | 5.1:1 | "Info" + outline square |

All pairs pass WCAG AA (4.5:1 text, 3:1 UI). Existing `--ink` on the page background is 14.1:1; `--muted` on white is 6.7:1.

## Layout by user

### Discharging facility: "Before discharge" panel (desktop, 1024 px and up)

Sits in the existing Monitoring and communication lane at the hospital discharge stage.

- **Header:** "Before discharge: 2 items" with a count by severity.
- **One card per flag,** worst first, then oldest. Card: severity badge, one-line title ("Caregiver not recorded"), the rule in plain words ("New York requires the hospital to record a caregiver before transfer"), evidence quote with its source, and **one primary action** ("Record caregiver" or "Mark stop date sent"). Approve and dismiss sit to the right as secondary buttons; dismiss asks for a reason.
- **C-1 as a checklist:** five rows (medication list with reasons, resume criteria, anticoagulant stop date, caregiver contact, pending tasks), each "Found in DOC-06" with the quote, or "Not found".
- **Ready state:** when nothing is open, the panel reads "Handoff complete. 5 of 5 elements found." with the source of each.

### Receiving facility: "Family updates due" list (tablet first, 768 px and up)

The SNF nurse's view. Built for a handoff glance and one-handed use.

- **Sort:** overdue first, then by hours left in the 24 h window. Each row: patient (synthetic label), caregiver name and relationship, **preferred language with an interpreter chip** ("Spanish: in-person staff available" or "Spanish: phone line only"), what to cover ("New ibuprofen; BP 158/92; ready for home"), hours since the change in tabular figures, and a **"Log update"** button (48 px tall).
- **Log update sheet:** who was reached, channel, topics (pre-filled from the change, editable), teach-back yes or no, interpreter used (qualified interpreter, in-person bilingual staff, family member, none). Choosing "family member" shows inline: "Section 1557 limits using family as interpreters. Use a qualified interpreter if possible." Saving closes the flag only when the topics cover every listed change.
- **Tier step-down banner:** when G-2 blocks a move home, the banner names the flag that blocks it and links to it: "Move to Tier 2 blocked: day 4 changes not shared with Lucia Ruiz (synthetic)."
- **SBAR (C-7):** a secondary action on tier changes, "Send update to hospital", pre-filled in SBAR order.

### Patient and caregiver: "Updates about Elena" (phone, 375 px first)

- **Language first:** the page opens in the caregiver's preferred language with a visible language switch at the top. Spanish copy must be checked by a fluent speaker before the demo; the strings below are drafts.
- **One update per card,** newest first: what changed, what it means, what to watch for, who to call. 16 px minimum body text, 1.5 line height, no medical abbreviations ("blood pressure", not "BP").
- **Teach-back as a question, not a quiz:** "Can you tell us in your own words which bleeding signs mean you should call?" with buttons "I understand" and "Please call me". "Please call me" creates a task in the SNF list.
- **Call button** with the unit's phone number, 48 px tall, at the bottom inside the safe area.

Draft copy for the demo (F8, day 4):

| English | Spanish (draft, needs fluent review) |
|---|---|
| **What changed today.** Your mother started ibuprofen for pain. Her blood pressure was higher than usual. The team thinks she may be ready to go home soon. | **Qué cambió hoy.** Su madre empezó a tomar ibuprofeno para el dolor. Su presión arterial estuvo más alta de lo normal. El equipo cree que pronto podría estar lista para volver a casa. |
| **What to watch for.** Ibuprofen with her blood thinner can raise the chance of bleeding. Call if you see black stools, blood in urine, or new bruises. | **A qué estar atenta.** El ibuprofeno junto con su anticoagulante puede aumentar el riesgo de sangrado. Llame si ve heces negras, sangre en la orina o moretones nuevos. |

## States

| State | Discharging facility | Receiving facility | Patient and caregiver |
|---|---|---|---|
| Loading | Skeleton cards in the lane, same height as real cards (no layout shift) | Skeleton rows | "Loading updates" with a spinner after 300 ms |
| Empty | "Handoff complete" with the 5 found elements and sources | "No family updates due. Last update: Lucia Ruiz, Nov 6, 18:00." | "No new updates. We will message you when something changes." |
| Error | "Could not load findings. Retry." Keeps the last loaded results, marked stale with the time | Same, plus "Call the family if a change is pending; this list may be out of date" | "Could not load updates. Call the unit: [number]." |
| Missing data | "Caregiver language not documented" shown as missing information, never guessed | Language chip reads "Language not recorded" | Page opens in English with the switch visible |
| Resolved | Card collapses to one line with who resolved it and when; undo for 10 seconds | Row moves to "Done today" | Card shows "You confirmed this on Nov 9" |

## Accessibility and interaction checklist

- Severity = icon + word + color; never color alone.
- Visible focus ring on every control (existing 3 px `#087baf` outline).
- Touch targets at least 44 by 44 px, 8 px apart, on the tablet and phone views.
- Countdowns and counts use tabular figures; announce changes with `aria-live="polite"`, never steal focus.
- Each card has a heading so screen-reader users can jump between flags; tab order matches visual order.
- Dismiss always asks for a reason; resolve offers undo.
- Every screen carries the "Synthetic data" label; synthetic facility capabilities (languages, interpreter access) carry "Synthetic, for demonstration".
- Respect `prefers-reduced-motion`; transitions 150 to 250 ms, opacity and transform only.
- No horizontal scroll at 375 px.

## Demo path (fits the 3-minute script)

At 1:35 to 2:25 (SNF day 4): open the receiving facility list, show the overdue row for Lucia Ruiz with "Spanish: in-person staff available", show the blocked step-down banner, then flip to the phone view in Spanish for 5 seconds. That shows one flag carried to three users.
