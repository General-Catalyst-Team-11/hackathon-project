# Apple Health and Live-Conversation Interface Patterns as Analogs for Handoff Witness (as of Dec 2026)

Scope: Apple patterns that map onto Handoff Witness (live Spanish caregiver call, AI talking-point checklist with verified quotes, bilingual live transcript, approve-and-save to chart, before/after result, care-manager timeline, facility transfer portal). Research date 2026-12-05. Note: several Apple Support "guide" pages returned only the table of contents through the fetch tool, so some details come from press. Apple HIG content was read via the HIG JSON endpoints (developer.apple.com/tutorials/data/design/human-interface-guidelines/*.json), which mirror the public pages at developer.apple.com/design/human-interface-guidelines/*.

## Health app: Summary structure, card anatomy, alerts, Medications, Health Records, and 2025-2026 changes

### Takeaway
The Summary tab (iOS 17/18/26 era) is a three-tier glance: "Pinned" (today, per category), "Highlights" (longer-term progress), and "Trends" (graph-backed changes). Medications pairs a simple schedule with binary Taken/Skipped logging and US-only interaction warnings graded Moderate / Serious / Critical. A redesigned, Apple Intelligence-driven Health app (Insights, For You, Longevity tabs) was officially announced in fall 2026 and is in the iOS 27.3 beta (Nov 3, 2026), rolling out "later this year"; the "Health+" AI coach subscription is unconfirmed and reportedly scaled back.

### Cited Findings
**Summary tab (pre-redesign, current shipping layout)**
- "Your Pinned list shows how you're doing in each health category that day, like Mindful Minutes or Steps." Tap a category for detail; edit via Summary > Edit next to Pinned > tap categories > Done. — [Apple Support 104997](https://support.apple.com/104997)
- "Highlights show your Health over time, so you can see how you're doing overall." Tap a highlight for more, or "Show All Highlights." — [Apple Support 104997](https://support.apple.com/104997)
- Trends: on Summary, scroll to Trends; each trend has a graph you can tap for more data, plus a "View Health Trends" option; you can opt into notifications for new trends. — [Apple Support 104997](https://support.apple.com/104997); [Apple Support HT203037](https://support.apple.com/en-ca/HT203037)
- Older iOS versions labeled the Pinned list "Favorites" (naming changed across versions). — [iPhone User Guide iOS 15, View your health data](https://support.apple.com/guide/iphone/view-your-health-data-iphe3d379c32/15.0)

**Charts guidance that Health exemplifies (HIG, Charts)**
- "Summarize the main message of your chart ... it's essential to summarize key information so that people can grasp it quickly." Weather's title/subtitle summarizing next-hour precipitation is the example. — [HIG: Charts](https://developer.apple.com/design/human-interface-guidelines/charts)
- Health heart rate: a zero-based Y axis "could obscure important differences between resting and active readings"; Health Steps uses a dynamic Y axis so the largest value is near the top. — [HIG: Charts](https://developer.apple.com/design/human-interface-guidelines/charts)
- "Avoid relying solely on color"; Health's blood-pressure chart uses two point shapes for systolic/diastolic in addition to color. — [HIG: Charts](https://developer.apple.com/design/human-interface-guidelines/charts)
- Health gives an accessibility label for each bar in the Steps chart; labels should use actual values, not subjective words like "rapidly," and spell out "June 6" rather than "6/6". — [HIG: Charts](https://developer.apple.com/design/human-interface-guidelines/charts)
- "Let people interact with the data when it makes sense, but don't require interaction to reveal critical information." — [HIG: Charts](https://developer.apple.com/design/human-interface-guidelines/charts)

**Alerts such as irregular rhythm**
- Irregular rhythm notifications run in the background, occasionally checking for a rhythm that may be AFib; the date, time, and beat-to-beat heart rate are recorded in the Health app. FDA-cleared for 22+ with no prior AFib diagnosis. Apple explicitly states it "cannot detect all instances of AFib." — [Apple Support 120276, Heart health notifications](https://support.apple.com/en-us/120276)
- AFib History shows an estimate as a percentage of time in AFib under Heart (lower is better); enabling it turns off irregular rhythm notifications. — [Apple Support 108375](https://support.apple.com/en-gw/108375)

**Medications (iOS 16 onward; updated iOS 18)**
- Add flow: search by name (US camera scan available), then type, strength, schedule ("Tap Change and select when you will take the medication": specific weekdays, time of day, or cycle), duration, shape, color, then a review screen with optional details. Health Records users see suggestions. — [Apple Support 105064](https://support.apple.com/en-al/105064)
- Logging: tap the plus next to a scheduled med, then "Tap Skipped or Taken, then tap Done." Watch: "Log as Taken" or Skipped, and notification options include "Remind Me in 10 Minutes." Follow-up reminders fire if not logged 30 minutes after the first notification. Time zone changes prompt the user to confirm the schedule. — [Apple Support 105064](https://support.apple.com/en-al/105064)
- Interaction checking (US only): severity levels Moderate, Serious, Critical; tap an interaction to read a summary; interaction factors (alcohol, tobacco, marijuana) can be toggled; unlisted medications are not checked. — [Apple Support 105064](https://support.apple.com/en-al/105064); [iPhone Life](https://iphonelife.com/content/how-to-check-medication-interactions)
- Example copy: "Gabapentin has a Serious Interaction with Alcohol." — [iPhone Life](https://iphonelife.com/content/how-to-check-medication-interactions)
- A user complaint (iOS 18 era) noted it does not flag interactions with items outside the Medications list (supplements, OTC NSAIDs). — [Michael Tsai blog, Nov 2024](https://mjtsai.com/blog/2024/11/07/ios-18-health-app-medications)
- Management: Export PDF of the medication list; Archive keeps history, Delete removes all data. — [Apple Support 105064](https://support.apple.com/en-al/105064)

**2025-2026 changes (redesigned Health app)**
- Announced Nov 3, 2026: redesigned Health app with Apple Intelligence "at its core"; Insights tab (timely summaries of heart, sleep, readiness, fitness, vitals, cycle tracking), For You (recommendations, e.g., adjusting a wind-down routine after interrupted sleep, plus clinician-expert videos and articles), Longevity tab (heart, sleep, mental wellbeing, movement, metabolic health, hearing, nutrition) with Health Age; lab results like A1c and LDL can be added. Available in iOS 27.3 developer beta, rolling out later in 2026; adds Spanish among other languages. — [Apple Newsroom, Nov 3 2026](https://apple.com/newsroom/2026/11/redesigned-health-app-expands-language-support/)
- MacRumors (Oct 6, 2026): Readiness score 0-10 with readouts "Recover, Pace Yourself, Ready, Go For It" (Series 12 / Ultra 4); Longevity tab shows how each metric is classified against current clinical guidance; Lab Results can be uploaded or synced, plus a $119 Quest bloodwork panel; movement evaluations processed on device. — [MacRumors iOS 27 Health guide](https://macrumors.com/guide/ios-27-health-app-new-features)
- Apple Intelligence health features press release (Sep 2026). — [Apple Newsroom, Sep 2026](https://apple.com/newsroom/2026/09/apple-advances-health-and-fitness-capabilities-using-apple-intelligence/) (found in search, not fetched)
- [uncertain] "Health+" AI coach subscription: Gurman reporting described it; MacRumors (Feb 5, 2026) reported Apple scaled the iOS 27 feature back. No official Apple confirmation of a "Health+" brand found. — [MacRumors, Feb 2026](https://www.macrumors.com/2026/02/05/apple-reportedly-scales-back-ios-27-feature/); [MacRumors, Nov 2025](https://www.macrumors.com/2025/11/10/ai-apple-health-service-still-coming/)

### Inferences
- Map Summary tiers onto Handoff Witness: "Pinned" = the required talking points for this call (today), "Highlights" = what changed since the last handoff, "Trends" = care-manager timeline across calls.
- Medications' Moderate/Serious/Critical three-tier wording plus "tap for summary" is a good model for flagged talking points or transfer-portal risks: short severity word + one-sentence explanation, detail on tap, never color alone (per Charts HIG).
- Irregular rhythm treatment is instructive: record the evidence (date, time, raw data) in the app and state limits plainly ("cannot detect all instances"). Handoff Witness should similarly say "AI may miss items; nurse confirms."
- The redesign's "Insights" summary at top plus "classified against current clinical guidance" mirrors a before/after result card: plain-language summary first, then source data.

### Gaps
- No Apple-published spec found for Summary card anatomy (category color, SF Symbol icon, title, timestamp at trailing edge, big value + small unit). This layout is widely observed on devices but I did not obtain a citable source in this session; treat as observation, not citation.
- Health Records (Allergies, Clinical Vitals, Conditions, Immunizations, Lab Results with reference-range indicators) page did not load via fetch; detail is unverified here.
- Exact visual layout of the redesigned 2026 Health app (card styling, colors) is not described in the Apple newsroom or MacRumors articles fetched.

## Live progress: Live Activities, Dynamic Island, Activity rings, Watch glanceability

### Takeaway
Apple's HIG frames Live Activities as glanceable progress for tasks with a defined start and end (best under 8 hours): compact leading/trailing views that "read as a single piece of information," a minimal view that shows live data rather than a logo, an expanded view that grows predictably, alerts only for essential updates, and immediate ending when the task ends. Activity rings are reserved by Apple for Move/Exercise/Stand only.

### Cited Findings
- Compact: two elements on either side of the TrueDepth camera, designed to "read as a single piece of information." — [HIG: Live Activities](https://developer.apple.com/design/human-interface-guidelines/live-activities)
- Minimal (multiple activities): "If possible, display updated information rather than just a logo" (Timer shows remaining time). — [HIG: Live Activities](https://developer.apple.com/design/human-interface-guidelines/live-activities)
- Expanded: "Ensure information and layouts expand predictably"; Lock Screen uses a similar layout; "Don't replicate notification layouts." — [HIG: Live Activities](https://developer.apple.com/design/human-interface-guidelines/live-activities)
- Content: "Focus on important information that people need to see at a glance"; "Avoid displaying sensitive information" (Lock Screen and Always-On visibility; show an innocuous summary or redact); use medium weight or heavier text. — [HIG: Live Activities](https://developer.apple.com/design/human-interface-guidelines/live-activities)
- Updates: "Update a Live Activity only when new content is available"; "Alert people only for essential updates that require their attention"; animations max 2 seconds; "Animate layout changes" by moving existing elements rather than removing/re-inserting; grow/shrink height as information arrives. — [HIG: Live Activities](https://developer.apple.com/design/human-interface-guidelines/live-activities)
- Lifecycle: for tasks with "a defined beginning and end," ideally under eight hours; "Always end a Live Activity immediately when the task or event ends"; custom dismissal of 15 to 30 minutes is usually adequate. — [HIG: Live Activities](https://developer.apple.com/design/human-interface-guidelines/live-activities)
- Interaction: tapping should deep-link to the right place; "Focus on simple, direct actions," reserving controls for essentials like live audio recording. — [HIG: Live Activities](https://developer.apple.com/design/human-interface-guidelines/live-activities)
- Dimensions: Lock Screen margin 14 pt; iPhone expanded/Lock Screen 371-408 pt wide x 84-160 pt tall; compact leading/trailing 52.33-62.33 x 36.67 pt. — [HIG: Live Activities](https://developer.apple.com/design/human-interface-guidelines/live-activities)
- Activity rings: "Use Activity rings for Move, Exercise, and Stand information only"; "Never show Move, Exercise, and Stand progress in another ring-like element"; never for multiple people; don't recolor; if other rings are used, separate with padding, lines, or labels. — [HIG: HealthKit](https://developer.apple.com/design/human-interface-guidelines/healthkit)
- watchOS charts: "prefer displaying useful information people can get at a glance"; Heart Rate on Watch shows the day, iPhone Health shows multiple periods. — [HIG: Charts](https://developer.apple.com/design/human-interface-guidelines/charts)

### Inferences
- A web "live call bar" for Handoff Witness can borrow the compact pattern: leading = call state + elapsed time, trailing = "4 of 6 points covered"; both read as one fact.
- "Don't display sensitive information" maps to keeping patient names/PHI out of any persistent, glanceable status strip.
- Use a progress ring or bar for checklist coverage, but not a three-ring Activity-style visual (Apple's own guidance reserves that metaphor, and it would read as imitation).
- "Animate layout changes" supports moving a talking point from "pending" to "covered" in place, rather than removing and re-adding rows.

### Gaps
- No source fetched on Activity "goals met" celebration animations (ring closure, awards); not cited.

## Live transcription and calls: Phone recording, Notes/Voice Memos transcripts, Live Translation, Translate conversation mode

### Takeaway
Apple's call-transcription pattern is: explicit start from the in-call More menu, an audible consent notice to both parties, a persistent but small status indicator, speaker-labeled lines after the call, tap-a-line-to-play-from-there, and an accuracy caveat. Live Translation (iOS 26) adds a "From/To" language picker, a bottom "Translating [Language]" chip that is also the stop control, and a live transcript. Translate's conversation mode separates speakers by bubble side and offers a face-to-face view.

### Cited Findings
**Phone call recording and transcription (iOS 18.1+)**
- Start: during a call tap More > Call Recording. "Both call participants hear an audio notice that the call is being recorded." Stop with the Stop button or hang up. — [iPhone User Guide: Record and transcribe a call](https://support.apple.com/guide/iphone/record-and-transcribe-a-call-iph57c6590e9/ios)
- Saved automatically to a "Call Recordings" folder in Notes; "View Saved Call" opens it. Transcript: each statement is labeled with its speaker; tap a line to play audio from that point; Find in Transcript, Copy/Add Transcript to Note, Share Audio, Delete; Hide Transcript shows the waveform. — [iPhone User Guide: Record and transcribe a call](https://support.apple.com/guide/iphone/record-and-transcribe-a-call-iph57c6590e9/ios)
- Explicit caveat: "Verify the accuracy of a transcription before relying on it." — [iPhone User Guide: Record and transcribe a call](https://support.apple.com/guide/iphone/record-and-transcribe-a-call-iph57c6590e9/ios)
- Summary: with Apple Intelligence, tap Summary; summaries supported in Spanish among other languages; recording unavailable in the EU, Saudi Arabia, South Africa. — [iPhone User Guide: Record and transcribe a call](https://support.apple.com/guide/iphone/record-and-transcribe-a-call-iph57c6590e9/ios); [Apple Support 121583 (es-us)](https://support.apple.com/es-us/121583)
- Speaker labeling is described by press as best-effort ("will also do its best to indicate who is talking"). — [Mac Observer](https://macobserver.com/ios/use-call-recording-ios)
- Transcription does not require Apple Intelligence; only the summary does. — [9to5Mac, Jul 2024](https://9to5mac.com/2024/07/09/ios-18-makes-it-easy-to-record-any-phone-call-and-get-a-transcript/)

**Notes and Voice Memos transcripts (iOS 18)**
- In Notes, text updates in real time while recording, and during playback in transcription mode the text is highlighted as the clip plays. — [Popular Science](https://www.popsci.com/diy/how-to-record-audio-make-transcripts-iphone)
- Voice Memos transcription is viewable during or after recording. — [Apple Support, iPad guide: View a Voice Memos transcription](https://support.apple.com/en-mide/guide/ipad/ipad282bee5e/ipados)

**Live Translation in Phone, FaceTime, Messages (iOS 26, announced WWDC June 2025, shipped Sept 2025)**
- Phone: More (three dots) > Live Translation (Beta label) > choose "From" and "To" languages > Start Translation; spoken translation both ways; a "Translating [Language]" notice at the bottom; tap it > Stop Translation, which returns to a normal call "without disconnecting." Language packs download on first use. Launch languages include Spanish (Spain). One-to-one calls only; iPhone 15 Pro or later. — [MacRumors how-to](https://www.macrumors.com/how-to/ios-26-translate-phone-calls-real-time/); [Tom's Guide](https://www.tomsguide.com/phones/iphones/how-to-use-live-translations-in-the-ios-26-phone-app)
- A live transcript of the call is shown during translation. — [Tom's Guide](https://www.tomsguide.com/phones/iphones/how-to-use-live-translations-in-the-ios-26-phone-app)
- FaceTime: translated live captions for what you hear, reached from the in-call three-dot menu. — [9to5Mac, Aug 2025](https://9to5mac.com/2025/08/21/facetime-in-ios-26-heres-everything-new/)
- Messages: translates your reply as you type and delivers it in the recipient's language; incoming replies translated back. — [Apple Newsroom, Sept 2025](https://www.apple.com/ca/newsroom/2025/09/new-apple-intelligence-features-are-available-today/); [MacRumors, Jun 2025](https://www.macrumors.com/2025/06/09/apple-live-translation-messages-facetime-phone/)
- Third-party VoIP apps can only toggle the system translation via CXSetTranslatingCallAction, with no in-app UI. — [Apple Developer Forums](https://developer.apple.com/forums/thread/795830)

**Translate app conversation mode**
- Translated text in chat bubbles "from both sides of the conversation"; Listen button or typing; Play button (hold for speed); options: Play Translations, Auto Translate ("iPhone automatically detects when you start speaking and when you stop"), Detect Language. Face to Face view: "each person can see the conversation from their own side." Works offline with downloaded languages. — [iPhone User Guide: Translate in-person conversations](https://support.apple.com/guide/iphone/translate-in-person-conversations-n4pjjxr31uel/ios)
- AirPods Live Translation (AirPods Pro 2/3, AirPods 4 ANC) translates nearby speech in real time and shows the dialogue on iPhone; not available in the EU. — [iPhone User Guide: Translate in-person conversations](https://support.apple.com/guide/iphone/translate-in-person-conversations-n4pjjxr31uel/ios)

### Inferences
- Handoff Witness transcript: speaker label per line (Nurse / Caregiver), original Spanish with English translation beneath, tap a line to jump to that audio moment, and a follow-along highlight on the current line (Notes pattern).
- The "Translating Spanish" chip that doubles as the stop control is a strong model for a single, always-visible call-state control.
- Recording consent should be explicit and announced, as Apple's audible notice does; show this as a step in the call start, not buried in settings.
- Each AI-checked talking point should link to its verifying quote line, matching "tap a line to play from that point," and carry Apple's caveat tone ("Verify before relying on it").

### Gaps
- Exact on-screen layout of the Phone Live Translation transcript (whether original and translated text are stacked, and whether speakers are colored) was not documented in the sources fetched.
- Live Captions (Accessibility) panel details were not researched in this session.
- Visual appearance of Messages translated bubbles not found.

## Checklists and confirmation: action styling, approval sheets, Apple Pay as "approve and save"

### Takeaway
Apple's confirmation model is: show only essential facts on one sheet, let people fix details in place, authorize with one deliberate act, show progress and results inside that same sheet (not with extra spinners), then a confirmation page. Destructive styling is for destructive actions the person did not deliberately choose; the primary button sits trailing (row) or top (stack); button titles are specific verbs.

### Cited Findings
- Payment sheet shows card, amount (with tax/fees), shipping, contact, "and other relevant details"; "Only present and request essential information." — [HIG: Apple Pay](https://developer.apple.com/design/human-interface-guidelines/apple-pay)
- "People make any necessary adjustments and then authorize payment"; authorization via Face ID, Touch ID, Optic ID, or Apple Watch double-click. — [HIG: Apple Pay](https://developer.apple.com/design/human-interface-guidelines/apple-pay)
- "Defer to the payment sheet for progress information ... Additional spinners or progress indicators can create confusion." "Report transaction results in the payment sheet"; then show a confirmation page with details and how to check status. — [HIG: Apple Pay](https://developer.apple.com/design/human-interface-guidelines/apple-pay)
- Errors: be specific ("Zip code doesn't match city" not "Address is invalid"), noun phrases, 128 characters or fewer; on cancel/timeout, cancel the in-progress action, and people restart via the same button. — [HIG: Apple Pay](https://developer.apple.com/design/human-interface-guidelines/apple-pay)
- Line items: keep to one line; use them for charges/pending items, not an itemized product list. — [HIG: Apple Pay](https://developer.apple.com/design/human-interface-guidelines/apple-pay)
- "Use the destructive style to identify a button that performs a destructive action people didn't deliberately choose"; include Cancel when destructive; never make Cancel the default; default button goes trailing in a row or top of a stack. — [HIG: Alerts](https://developer.apple.com/design/human-interface-guidelines/alerts)
- "Aim for a one- or two-word title that describes the result"; avoid "OK" except for informational alerts; avoid alerts for common undoable actions; do alert for uncommon irreversible ones. — [HIG: Alerts](https://developer.apple.com/design/human-interface-guidelines/alerts)
- To prevent reflexive dismissal: "avoid making any button the default button." — [HIG: Alerts](https://developer.apple.com/design/human-interface-guidelines/alerts)
- Medications logging is a two-state checklist interaction: Taken / Skipped, then Done; with "Remind Me in 10 Minutes" as a defer option. — [Apple Support 105064](https://support.apple.com/en-al/105064)

### Inferences
- "Approve and save to chart" sheet: header "Save to chart: [Patient MRN redacted], [Encounter]"; line items = each talking point with status and quote count; one specific primary button ("Save to Chart"), Cancel leading/bottom; progress and success/failure shown inside the sheet; then a confirmation view with what was written and where to verify.
- Consider no default button (no Enter-to-submit) for the chart write, per the HIG's "encourage people to read" guidance, since it is a consequential clinical action.
- Talking-point checklist items can use Taken/Skipped-style explicit states (Covered / Not covered / Nurse override) plus a defer, rather than a single checkbox.

### Gaps
- Reminders checklist and Fitness "goal met" celebration patterns were not researched with citations in this session.
- Sheets HIG (detents, modality) not fetched.

## Before/after and summaries: showing change over time

### Takeaway
Apple shows change through a summary sentence first and a chart second: Highlights ("how you're doing overall"), Trends with tappable graphs, Charts HIG's "summarize the main message," and the 2026 Insights tab's AI summaries of what's new (e.g., "new VO2 max peak").

### Cited Findings
- Highlights and Trends as described above. — [Apple Support 104997](https://support.apple.com/104997)
- Chart titles/subtitles should state the takeaway; data should be most prominent, axes secondary; line charts' slope shows magnitude of change; Stocks lets people pick a range and scrub. — [HIG: Charts](https://developer.apple.com/design/human-interface-guidelines/charts)
- Insights tab summarizes recent items such as latest sleep metrics or a new VO2 max peak; Longevity classifies each metric against current clinical guidance. — [MacRumors iOS 27 Health guide](https://macrumors.com/guide/ios-27-health-app-new-features)
- Call summaries in Notes are "a very shortened version of what happened in the call." — [AppleInsider](https://appleinsider.com/articles/24/07/30/how-to-use-call-recording-and-transcription-in-ios-181)

### Inferences
- Before/after result: headline sentence ("Chart updated: 3 fields added, 1 corrected"), then a two-column diff, then provenance links to transcript quotes.
- Care-manager timeline: Trends-like rows of events with a one-line summary each and a tap-to-expand graph or diff.

### Gaps
- Exact Apple wording such as "compared to last week" or Trends arrow/indicator styling was not captured from a citable source.

## Empty, loading, and error states

### Takeaway
Apple's documented pattern is to keep progress and errors inside the surface the user is already looking at, use specific error text, state limits honestly, and offer a clear restart path.

### Cited Findings
- Payment sheet owns loading and results; specific errors; restart via the original button after cancel/timeout. — [HIG: Apple Pay](https://developer.apple.com/design/human-interface-guidelines/apple-pay)
- Transcripts "may take a while to appear"; accuracy caveat. — [iPhone User Guide: Record and transcribe a call](https://support.apple.com/guide/iphone/record-and-transcribe-a-call-iph57c6590e9/ios)
- Medications: "Schedule Unavailable" state when a schedule requires a newer OS, with recovery by resetting the schedule; unlisted medications explicitly not checked. — [Apple Support 105064](https://support.apple.com/en-al/105064)
- Live Translation language packs download on first use (Wi-Fi recommended), and the menu item is labeled "Beta." — [MacRumors how-to](https://www.macrumors.com/how-to/ios-26-translate-phone-calls-real-time/)
- Live Activities: resize as information arrives; end immediately when done. — [HIG: Live Activities](https://developer.apple.com/design/human-interface-guidelines/live-activities)

### Inferences
- Handoff Witness states: "Preparing Spanish model" (download-like first run), "Transcript catching up" (delay), "Not verified" for points without a quote, and "Save failed: [specific reason]" inside the approval sheet with Retry.

### Gaps
- No Apple HIG pages on loading or empty states were fetched; dedicated empty-state screenshots for Health were not found.
