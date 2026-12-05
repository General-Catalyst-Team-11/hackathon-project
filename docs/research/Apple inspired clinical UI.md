# Borrow Apple's discipline, not its glass

Handoff Witness should take from Apple the structural rules (hierarchy expressed through layout and grouping, opaque content under a thin layer of floating controls, one prominent action per view, a single sheet that owns approval, progress and result) and should not take its default colors, its translucency in content, or anything that looks like an Apple asset. Two findings drive the redesign. First, **Apple's own 2025 default accents fail WCAG AA as text on white** (blue #0088FF is 3.52:1, green #34C759 is 2.22:1), so a clinical library has to start from Apple's increased-contrast column or from team-chosen hues that clear 4.5:1 on every surface they touch. Second, the clinical evidence says nurse load comes from fragmented information and interruptions, and that automation bias rises with workload, so the live call should be a calm do-confirm surface that shows coverage passively while verification of AI-checked talking points waits for a single review sheet where every item shows its Spanish quote, speaker, time and match strength. The result is a reusable library with four provenance labels (Apple-published, web standard, convention, team choice), a color system whose every text pair is computed at or above 4.5:1 in light, dark and increased contrast, a 17px-body type scale in rem, and five witness screens (glance strip, call view, checklist, approve sheet, result) whose patterns carry directly into the care manager timeline and the transfer portal. The specification at the end is ready to implement in the plain HTML/CSS/JS app, with the caveat that several Apple values are unpublished or secondary and are marked as such.

## Apple's 2025 system puts hierarchy in layout and keeps glass out of content

Apple's current design language is framed around hierarchy, harmony and consistency, and its most transferable sentence is that "instead of relying on decoration, hierarchy should be expressed through layout and grouping" ([WWDC25 #356](https://developer.apple.com/videos/play/wwdc2025/356)). The translucent material introduced in 2025 is defined as "a distinct functional layer for controls and navigation elements" that floats above content, and the HIG is explicit: **"Don't use Liquid Glass in the content layer"** and "use Liquid Glass effects sparingly," limiting them to the most important functional elements ([HIG Materials](https://developer.apple.com/design/human-interface-guidelines/materials)). For text-heavy components Apple prescribes the more opaque "regular" variant, notes that thicker materials give better contrast for fine text, and says that when a task interrupts the main flow the material should be paired with a dimming layer ([HIG Materials](https://developer.apple.com/design/human-interface-guidelines/materials); [WWDC25 #356](https://developer.apple.com/videos/play/wwdc2025/356)). Color on that layer is reserved: "To emphasize primary actions, apply color to the background rather than to symbols or text ... Refrain from adding color to the background of multiple controls" ([HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)).

That maps cleanly onto a clinical web app. Transcript lines, quotes, checklist items and chart fields live on opaque surfaces with no `backdrop-filter`. At most two floating chrome elements (the sticky glance strip and the bottom action bar) may use a blurred translucent fill, and both need a solid fallback, because **`prefers-reduced-transparency` works only in Chromium (118/119+) and not in Safari** ([web-features explorer](https://web-platform-dx.github.io/web-features-explorer/features/prefers-reduced-transparency); [Chrome for Developers](https://developer.chrome.com/blog/css-prefers-reduced-transparency)). The fallback therefore has to trigger on `prefers-contrast: more` and on an in-app toggle as well. WebKit has also shipped regressions where `-webkit-backdrop-filter` ignores a custom-property value, so the blur must be written with literal values in both prefixed and unprefixed form ([WebKit bug 289149](https://bugs.webkit.org/show_bug.cgi?id=289149); [WebKit bug 297620](https://bugs.webkit.org/show_bug.cgi?id=297620)). The exact blur radius and tint of Apple's material are not published; the common `saturate(180%) blur(20px)` recipe is community convention ([web.dev](https://web.dev/articles/backdrop-filter?hl=en)).

The clinical literature supports this restraint but sets a limit on it. Nurses describe EHR information as "scattered and fragmented," and the difficulty lies in synthesizing it rather than in raw volume ([PubMed 30939418](https://pubmed.ncbi.nlm.nih.gov/30939418/)); inpatient providers preferred seeing context over having data filtered out ([ACI 2020](https://pubmed.ncbi.nlm.nih.gov/33086396/)). Minimalism in this app therefore means removing noise, not hiding decision-relevant facts. The UTHealth usability guideline puts it as presenting only "information that is needed by users" while treating density as a separate tuning problem ([UTHealth SBMI](https://sbmi.uth.edu/nccd/ehrusability/design/guidelines/Principles/minimal.htm)). Phansalkar's alert principles add that safety-relevant areas must be distinguishable by background, border, highlight or bold ([PMC4173170](https://pmc.ncbi.nlm.nih.gov/articles/PMC4173170)), which rules out the uniform, borderless, light-gray-on-white look common in consumer apps. No peer-reviewed critique of "Apple-style" minimalism in EHRs was found, so this boundary is a synthesis from adjacent evidence rather than a tested result.

## Apple's default accents fail AA on white, so the palette starts from the increased-contrast column

Apple updated its system colors on June 9, 2025, and publishes four variants (light, dark, increased-contrast light, increased-contrast dark) for twelve hues and six grays ([HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)). Computed with the WCAG 2.x luminance formula, **the light defaults are unsafe for text**: blue #0088FF reaches 3.52:1 on white, red #FF383C 3.57:1, orange #FF8D28 2.31:1, green #34C759 2.22:1, and systemGray 3.26:1. Apple's increased-contrast light variants land just above the line on white (blue #1E6EF4 4.57, red #E9152D 4.56, green #008932 4.54, orange #C55300 4.55) but **drop below 4.5:1 on the grouped background #F2F2F7** (blue #1E6EF4 is 4.10 there), and WCAG forbids rounding a 4.47 up to 4.5 ([WebAIM](https://webaim.org/articles/contrast/)). Apple's own accessibility page states the same AA thresholds (4.5:1 up to 17pt, 3:1 at 18pt or bold) and says an app that misses them must at least offer a higher-contrast scheme under Increase Contrast ([HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)). A clinical app should not make legibility depend on a setting, so this library meets AA in the default scheme and uses increased contrast to go further.

Apple's semantic label and fill colors are not in the HIG; the best available table dates from iOS 13 and is secondary ([Noah Gilmore](https://noahgilmore.com/blog/dark-mode-uicolor-compatibility)). Its `secondaryLabel` (rgba 60,60,67 at 0.6) composites to roughly 3.5:1 on white, too faint for clinical metadata, so the library replaces alpha labels with solid grays that are computed to pass on every surface. The HIG also instructs that any custom color ship "light and dark variants, and an increased contrast option for each variant," that values should not be hard-coded because they "may fluctuate from release to release," and that color must never be the only carrier of meaning ([HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)). To keep clear of trade dress, the brand accent should not be Apple's blue, so the team accent is a deeper indigo-blue (#2F5BD3 light, #7C9CFF dark) that clears 5.29:1 on #F2F2F7 and 5.35:1 on #2C2C2E. It is not Apple-derived. Status colors follow the clinical tiering evidence: green for nurse-confirmed, orange for needs review, red only for a true red flag, gray for not discussed, and the accent with a dashed outline for "AI suggested, awaiting nurse." Each status is always paired with an icon shape and a word, because Phansalkar's evaluation instrument asks for prioritization that does not rely on red and green alone and treats a severity signal word as its own component ([PMC4173170](https://pmc.ncbi.nlm.nih.gov/articles/PMC4173170)).

The library uses light-dark tokens through CSS `light-dark()`, which has been Baseline since May 2024 (Chrome 123, Firefox 120, Safari 17.5) and requires `color-scheme: light dark` ([web.dev](https://web.dev/articles/light-dark.md.txt)), with `prefers-contrast: more` and a `data-contrast="more"` attribute swapping in the increased-contrast column.

## The live call is a do-confirm task, so the screen informs and the review sheet verifies

Aviation checklist research distinguishes running a flow and then confirming it from reading and doing step by step, and finds that item ordering, wording and level of detail affect compliance ([Bolton 2012, citing Degani and Wiener](https://fhsl.eng.buffalo.edu/publications/Bolton2012IJAP.pdf); [NASA NTRS](https://ntrs.nasa.gov/citations/19910017830)). A nurse's call with a caregiver is a flow: she talks naturally and the checklist confirms coverage afterward. The WHO surgical checklist shows the value of short, staged, spoken confirmations, with complications falling by more than a third in the eight-hospital study ([HMS](https://hms.harvard.edu/news/simple-surgical-checklist-cuts-deaths-40-percent)). The UI must therefore let talking points fill in any order, show what is still uncovered, and never force sequencing.

Interruption is the main hazard. Conventional interruptive drug alerts are overridden at very high rates (73.3% inpatient in one JAMIA study) ([JAMIA 25(5):476](https://academic.oup.com/jamia/article/25/5/476/4569609)), while tiering so that only the most severe alerts interrupt raised acceptance of those alerts to 100% versus 34% at a non-tiered site ([Paterno et al., JAMIA 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2605599)). NN/g warns that routine confirmations teach people to stop reading them ([NN/g](https://www.nngroup.com/articles/confirmation-dialog/)). Automation-bias research adds that bias rises with workload and time pressure, and that emphasizing user accountability and attaching confidence to output mitigate it ([Goddard et al., JAMIA 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3240751)). The design consequence is a **three-tier status model**: passive inline status for suggested items, a persistent count for items needing review, and an interruptive treatment (a non-modal red banner, never a modal) only for a caregiver red-flag statement, if the product supports red flags at all. Verification of AI suggestions is explicitly deferred to the review sheet.

Apple's Live Activities guidance supplies the glance strip. Compact views should "read as a single piece of information," show live data rather than a logo, update "only when new content is available," keep animations under two seconds, animate layout changes by moving existing elements rather than removing and reinserting them, and "avoid displaying sensitive information" in persistent glanceable surfaces ([HIG Live Activities](https://developer.apple.com/design/human-interface-guidelines/live-activities)). For Handoff Witness, the strip reads as one fact ("Call 12:41 · 5 of 8 covered · 2 need review · Next: Medication changes"), a talking point moves in place from pending to suggested, and the strip carries initials and room rather than a full name. Apple reserves ring visuals for Move, Exercise and Stand and forbids showing that progress "in another ring-like element" ([HIG HealthKit](https://developer.apple.com/design/human-interface-guidelines/healthkit)), so coverage is a single linear bar or a single ring, never three concentric rings.

The transcript borrows Apple's call-recording and translation patterns. Apple's call transcripts label each statement by speaker, let a tap on a line play audio from that point, and carry the caveat **"Verify the accuracy of a transcription before relying on it"** ([iPhone User Guide](https://support.apple.com/guide/iphone/record-and-transcribe-a-call-iph57c6590e9/ios)); both parties hear an audio notice when recording starts. Live Translation shows a "Translating [Language]" chip at the bottom that is also the stop control ([MacRumors](https://www.macrumors.com/how-to/ios-26-translate-phone-calls-real-time/)). Notes highlights the current line during playback ([Popular Science](https://www.popsci.com/diy/how-to-record-audio-make-transcripts-iphone)). The bilingual evidence is thin but consistent: making language preference visible in the record increased interpreter use ([PubMed 42015280](https://pubmed.ncbi.nlm.nih.gov/42015280/)), and EHR changes that hid language preference disrupted practice ([eScholarship](https://escholarship.org/content/qt96g8b1qm/qt96g8b1qm.pdf)). So the call header shows "Caregiver speaks Spanish" prominently, each line shows the Spanish original as primary text with the English beneath in secondary text labeled "Machine translation," and the app never presents itself as an interpreter. Interlinear versus side-by-side layout has no published clinical evidence and should be a usability-test item.

## Approval works like a payment sheet: one surface, one verb, nothing hidden

Apple's payment sheet is the closest analog to "approve and save to chart." It shows "only ... essential information," lets people adjust details in place, authorizes with one deliberate act, **keeps progress and results inside the same sheet** ("Additional spinners or progress indicators can create confusion"), uses specific error text, and lets people restart from the same button after a cancel or timeout ([HIG Apple Pay](https://developer.apple.com/design/human-interface-guidelines/apple-pay)). Alerts guidance adds that button titles should describe the result, that "OK" is for informational alerts only, and that to "encourage people to read" a consequential prompt the app should avoid making any button the default ([HIG Alerts](https://developer.apple.com/design/human-interface-guidelines/alerts)). Sheets put Cancel on the leading edge and the confirming action on the trailing edge, and only one sheet shows at a time ([HIG Sheets](https://developer.apple.com/design/human-interface-guidelines/sheets)).

The human-AI guidance fills in what the sheet must show. Amershi's guidelines ask systems to make clear why they did what they did, to support efficient correction and dismissal, and to convey the consequences of user actions ([Microsoft Research](https://www.microsoft.com/research/project/guidelines-for-human-ai-interaction/)); PAIR argues for calibrated trust and against giving "what" without "why" in high-stakes settings ([PAIR](https://pair.withgoogle.com/chapter/explainability-trust/)); ONC's HTI-1 decision-support rule requires source attributes be available "via direct display, drill down, or link out" for certified health IT ([ONC DSI Resource Guide](https://www.healthit.gov/sites/default/files/page/2024-05/DSI-Criterion-Resource-Guide_508.pdf)), and whether 2025-2026 amendments changed that was not checked. In practice every AI-suggested talking point shows its verbatim Spanish quote, the English translation, speaker, timestamp and a categorical match strength ("Exact quote" or "Paraphrase, check"), with categorical labels preferred over percentages. Items with no supporting quote stay "Not discussed," and the sheet lists them explicitly so the nurse sees what the AI did not find. The save button names its consequence ("Save to chart"), stays disabled with a visible reason ("Resolve 2 items to save") until a deterministic app check confirms no item is in "Needs review," and sits under one attestation sentence stating that the nurse is the author of record. Per-item resolution already provides the deliberate act, so a separate "I attest" checkbox would add friction without evidence of benefit; no study comparing attestation designs for AI-drafted documentation was found.

The result screen follows Apple's summary-first habit. Charts guidance says to "summarize the main message" up front ([HIG Charts](https://developer.apple.com/design/human-interface-guidelines/charts)), and the Health app's Highlights and Trends lead with a sentence before the graph ([Apple Support 104997](https://support.apple.com/104997)). The result opens with a headline sentence ("Saved to demo chart: 6 talking points confirmed, 2 marked not discussed"), then a before/after diff of chart fields, then links back to the quotes that support each field, plus an audit line recording who approved, when, and which items were edited. Because the hackathon chart integration is a mock, the result must say "demo chart" and not imply a real EHR write. The same "AI suggested, awaiting human approval" state, evidence rows and approve sheet then become first-class components for the care manager timeline (Trends-like rows with a one-line summary and expandable diff) and the transfer portal (Medications-style Moderate/Serious/Critical wording with a one-sentence explanation and detail on tap, per [Apple Support 105064](https://support.apple.com/en-al/105064)).

## Conclusion

The useful lesson from Apple is that its polish comes from a small number of rules applied without exception, and that its published color defaults were tuned for consumer glanceability rather than for 4.5:1 text on gray. A clinical team that copies Apple's appearance inherits a contrast problem and a trade-dress problem; a team that copies Apple's rules (opaque content, one colored primary action, a sheet that owns its own progress, a glance strip that reads as one fact, explicit caveats about machine transcription) gets the calm feel and keeps safety signals strong. The more novel implication is that "AI suggested, awaiting nurse" should be treated as a design-system primitive with its own token, shape and wording, not as a feature of one screen. Once it is, the witness flow, the care manager timeline and the transfer portal all share one answer to the question that matters most for automation bias: what did the machine propose, on what evidence, and has a human signed it yet.

What remains uncertain is worth testing before the demo: whether Safari applies SF's size-specific tracking automatically to `system-ui` text (the notes disagree, so the library ships `letter-spacing: normal` and lets the OS decide), whether interlinear Spanish/English reads faster than side-by-side for nurses, and whether the glance strip actually reduces glances away from the caregiver. A five-user think-aloud with NASA-TLX, as NIST's usability protocol recommends ([NISTIR 7804](https://nvlpubs.nist.gov/nistpubs/ir/2012/NIST.IR.7804.pdf)), would settle more than further desk research.

## Implementable specification

Provenance labels used throughout: **A** = Apple-published (HIG, WWDC, Apple docs); **W** = W3C/WCAG or browser standard; **C** = community or industry convention, including iOS values from secondary sources; **T** = team choice for Handoff Witness. Contrast ratios are computed with the WCAG 2.x formula against the named surfaces and should be re-checked in context. Tokens belong in one shared stylesheet (for example `app/styles.css`) imported by `app/witness/`, `app/portal/` and the timeline.

### Color tokens

Surfaces referenced in the ratio column: light page #F2F2F7, light surface #FFFFFF, dark surface #1C1C1E, dark nested #2C2C2E.

| Token | Light | Dark | IC light | IC dark | Min ratio (default / IC) | Provenance |
|---|---|---|---|---|---|---|
| `--bg-page` | #F2F2F7 | #000000 | #F2F2F7 | #000000 | n/a | C (systemGroupedBackground, iOS 13 table) |
| `--bg-surface` | #FFFFFF | #1C1C1E | #FFFFFF | #1C1C1E | n/a; IC adds 1px `--border-control` | C values, T IC border |
| `--bg-nested` | #F2F2F7 | #2C2C2E | #EBEBF0 | #363638 | n/a | A grays (systemGray6/5), T mapping |
| `--label` | #000000 | #FFFFFF | #000000 | #FFFFFF | 18.8 on #F2F2F7 / 13.9 on #2C2C2E | C |
| `--label-2` (metadata, translations) | #636366 | #AEAEB2 | #3C3C43 | #D1D1D6 | 5.37 / 6.30; IC 9.80 / 9.16 | T (replaces alpha secondaryLabel) |
| `--label-3` (placeholder, non-essential only) | #6C6C70 | #98989D | #545458 | #AEAEB2 | 4.69 / 4.85 | A gray IC light value, T use |
| `--separator` (decorative hairline) | rgb(60 60 67 / .29) | rgb(84 84 88 / .6) | #86868B | #7C7C80 | decorative only | C, T IC |
| `--border-control` (3:1 non-text) | #86868B | #7C7C80 | #5C5C61 | #AEAEB2 | 3.25 / 3.35; IC 5.96 / 6.30 | T, W SC 1.4.11 |
| `--fill-control` (tracks, gray buttons) | rgb(120 120 128 / .2) | rgb(120 120 128 / .36) | same + border | same + border | n/a | C |
| `--accent` (links, text buttons, focus) | #2F5BD3 | #7C9CFF | #1D47B0 | #A9BEFF | 5.29 / 5.35; IC 7.29 / 7.63 | T |
| `--accent-fill` + `--on-accent` | #2F5BD3 + #FFFFFF | #7C9CFF + #000000 | #1D47B0 + #FFFFFF | #A9BEFF + #000000 | 5.90 / 8.06; IC 8.14 / 11.50 | T |
| `--status-confirmed` (green) | #007A2C | #30D158 | #006B26 | #7EE09A | 4.93 / 6.89; IC 6.01 / 8.64 | T light, A dark default, T IC |
| `--status-review` (orange) | #B04A00 | #FF9230 | #8F3B00 | #FFB874 | 4.92 / 6.24; IC 6.74 / 8.20 | T light, A dark default, T IC |
| `--status-critical` (red) | #D70015 | #FF6165 | #A30017 | #FF8A8D | 4.83 / 4.74; IC 7.32 / 6.15 | T light, A (IC dark red) as dark default, T IC |
| `--status-neutral` (not discussed) | = `--label-2` | = `--label-2` | = `--label-2` | = `--label-2` | as label-2 | T |
| `--status-suggested` (AI, awaiting nurse) | = `--accent`, dashed 1.5px outline | same | same | same | as accent | T |
| `--focus` | = `--accent` | = `--accent` | = `--accent` | = `--accent` | 5.29 / 8.06 vs #000 | T, W SC 2.4.7 |
| Pill tint background | status default at 12% over surface | status default at 18% over #1C1C1E | same | same | pill text uses the IC variant: min 5.64 (light) / 5.83 (dark) | T |

Rules: no Apple default light hue (#0088FF, #34C759, #FF8D28, #FF383C) is used for text or small icons (A values, computed 2.2 to 3.6:1). Pills sit only on `--bg-surface`; red dark text on an 18% tint over #2C2C2E falls to 3.68:1, which is why pills are not placed on nested surfaces. The translucent chrome fill is `rgb(249 249 249 / .78)` light and `rgb(29 29 31 / .72)` dark with `saturate(180%) blur(20px)` (C), and its solid fallback is `--bg-surface`.

### Type scale

Root font size stays at the browser default (16px) so user zoom and text-size settings scale everything (W). On touch Apple devices only, `@supports (font: -apple-system-body) { @media (hover: none) and (pointer: coarse) { html { font: -apple-system-body; font-family: var(--font-ui); } } }` lets iOS Dynamic Type drive the base size, because Safari ignores the OS text size for `rem` ([WebKit bug 260880](https://bugs.webkit.org/show_bug.cgi?id=260880)) and the keyword is 13px on macOS ([WebKit bug 230348](https://bugs.webkit.org/show_bug.cgi?id=230348)) (C). Font stack: `system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif` (C); numbers use `font-variant-numeric: tabular-nums` (W).

| Token | Size (rem / px) | Line height (rem) | Weight | Witness use | Provenance |
|---|---|---|---|---|---|
| `--type-large-title` | 2.125 / 34 | 2.5625 | 700 | Result headline on desktop | A size/leading (iOS Large), T weight (emphasized) |
| `--type-title1` | 1.75 / 28 | 2.125 | 700 | Screen titles | A, T weight |
| `--type-title2` | 1.375 / 22 | 1.75 | 600 | Glance strip figures, sheet title | A size, T weight |
| `--type-title3` | 1.25 / 20 | 1.5625 | 600 | Current/next talking point | A |
| `--type-headline` | 1.0625 / 17 | 1.375 | 600 | Row titles, button labels | A |
| `--type-body` | 1.0625 / 17 | 1.375 | 400 | Spanish quote and transcript original | A |
| `--type-callout` | 1 / 16 | 1.3125 | 400 | Checklist explanation text | A |
| `--type-subhead` | 0.9375 / 15 | 1.25 | 400 | English machine translation, compact timeline rows | A |
| `--type-footnote` | 0.8125 / 13 | 1.125 | 400 | Speaker, timestamp, provenance | A |
| `--type-caption` | 0.75 / 12 | 1 | 600 | Status pill text only | A size, T weight |

Team rules (T): no text below 12px, and caption size only for semibold pill labels; quotes, values and anything a nurse must verify are at least 15px; compact density for the timeline and portal uses subhead 15px rows rather than Apple's 13px macOS body. Apple's minimum of 11pt and its macOS 13pt body are acknowledged and deliberately not adopted ([HIG Typography](https://developer.apple.com/design/human-interface-guidelines/typography)). Letter-spacing stays `normal` because Apple's tracking table (for example −0.43pt at 17pt) is tuned for SF Pro and the notes disagree on whether Safari applies it automatically to `system-ui` (A table, uncertain application). Layout reflows at large text: horizontally adjacent items stack and rows grow instead of truncating (A).

### Spacing, layout, radii

| Token | Value | Provenance |
|---|---|---|
| `--space-1` to `--space-8` | 4, 8, 12, 16, 20, 24, 32, 48 px (0.25 to 3 rem) | C (Apple publishes no grid) |
| Page gutter | 16px under 768px, 20px at 768px and up | C, uncertain against UIKit margins |
| Row min height / hit target | 44px; icon buttons padded to 44 x 44 | A (44 x 44 pt), exceeds W SC 2.5.8 (24px) |
| Witness breakpoints | single column under 1024px; transcript 3fr and checklist 2fr at 1024px and up | T |
| `--radius-control` | 10px (inputs, segmented track, small buttons) | T |
| `--radius-group` | 12px (inset grouped lists) | T |
| `--radius-card` | 16px (summary and evidence cards) | T |
| `--radius-sheet` | 20px top corners on mobile, 16px all corners as desktop dialog | T |
| `--radius-capsule` | 999px (primary CTA on mobile, pills, call chip) | A concept (radius = half height) |
| Nested radius | `max(4px, calc(var(--parent-radius) - var(--parent-padding)))` | A concentric rule, T clamp |
| Squircle enhancement | `@supports (corner-shape: squircle)` with radius x 1.5 | W (Chrome 139+, Safari stable unconfirmed), C multiplier |

### Elevation

Apple publishes no shadow values; it expresses depth through background tiers and materials (A). Dark mode raises elevation by lightening the surface rather than by shadow (C).

| Level | Light | Dark | Use | Provenance |
|---|---|---|---|---|
| `--elev-0` | none; surface vs page contrast | none | Transcript, checklist rows | A principle |
| `--elev-1` | `0 1px 2px rgb(0 0 0 / .06)` plus hairline | none; #1C1C1E on #000 | Cards, inset groups | T |
| `--elev-2` | translucent chrome fill plus bottom hairline | same | Glance strip, bottom action bar (max two per view) | A principle, C recipe |
| `--elev-3` | `0 12px 40px rgb(0 0 0 / .20)`; backdrop `rgb(0 0 0 / .35)` | surface #2C2C2E; backdrop `rgb(0 0 0 / .5)` | Approve sheet, dialogs | T (35% echoes Apple's dimming guidance) |
| IC / reduced transparency | all shadows replaced by 1px `--border-control`; chrome becomes solid | same | Everything | A behavior (Increase Contrast adds borders), T values |

### Motion

| Token | Value | Use | Provenance |
|---|---|---|---|
| `--dur-press` | 100ms | Button press state | T |
| `--dur-fast` | 200ms | Toggles, pill state change | C |
| `--dur-base` | 300ms | Checklist item moving pending to suggested in place | T |
| `--dur-sheet` | 450ms | Sheet present and dismiss | C |
| Ceiling | 2s for any animation | All | A (Live Activities) |
| `--ease-standard` | `cubic-bezier(0.25, 0.1, 0.25, 1)` | Default | C |
| `--ease-spring` | generated `linear()` spring, zero bounce, falling back to `--ease-standard` | Sheets | A reference (SwiftUI default spring is critically damped, response 0.55s), C implementation |
| Reduced motion | movement replaced by 150ms opacity fades; transcript auto-scroll becomes a jump | All | A (replace x/y/z motion with fades), W media query |

Team rules (T): no bounce, pulse or repeating animation on any clinical status; the only continuous motion is the call timer and the live transcript.

### Components and behavior rules

| Component | Behavior rules | Provenance |
|---|---|---|
| App bar | Sticky, solid by default, title under 15 characters, no app name as title, `scroll-padding-top` equal to its height so focused items are never hidden | A title rule, W SC 2.4.11 |
| Glance strip | One line that reads as one fact: call state and timer, "5 of 8 covered", "2 need review", "Next: [item]"; initials and room only, no full name; updates only on change; `role="status"` with polite announcements throttled to state changes | A Live Activities, T |
| Call chip | Capsule showing "Recording · Spanish"; it is also the stop control; start requires a consent step that states the caregiver is told the call is recorded | A Phone/Live Translation pattern, T |
| Transcript line | Speaker label (Nurse or Caregiver), timestamp, Spanish original in body, English below in subhead `--label-2` tagged "Machine translation", ES/EN language tags; tap to jump audio; current line highlighted | A Notes/Phone pattern, T |
| Jump to live | Appears only when the nurse scrolls back; the app never moves her scroll position on its own | T |
| Checklist item | Five states, each with icon, word and color: Not yet discussed (empty ring, neutral), Suggested (dashed ring with check, accent), Needs review (filled dot, orange), Confirmed (filled check, green), Not discussed (dash, neutral); items fill in any order; AI never marks Confirmed | T, grounded in tiering and automation-bias evidence |
| Evidence row | Quote in both languages, speaker, time, match strength as words ("Exact quote" or "Paraphrase, check"), link to transcript line; actions Accept, Edit, Mark not discussed, each 44px | T, Amershi G9/G11, HTI-1 drill-down |
| Status pill | Capsule, caption semibold, IC-variant text on 12%/18% tint, always icon plus word | T |
| Button | Variants filled, tinted, gray, plain; at most one filled per view; specific verb labels; destructive styling only for destructive actions, never for Save; in-button progress with changed label ("Saving…") | A |
| Segmented control | Radio inputs in a `fieldset`, at most five segments on phones, noun labels, selected state by fill, shadow and weight | A, W |
| Switch | Only inside list rows; `input type="checkbox" switch` plus `role="switch"`; off track gets a 3:1 border | A, W, T |
| Sheet | `<dialog>` with `showModal()`; bottom sheet under 768px, centered at 768px and up; Cancel leading, primary trailing; no default button and no Enter-to-submit; owns its progress, error and success; swipe or Escape dismiss asks to confirm if items were edited | A Sheets/Alerts/Apple Pay, W |
| Red-flag banner | Non-modal, inline above the checklist, red with icon and signal word, persists until acknowledged; never a modal during the call | T, tiering evidence |
| Toast | Persistent `role="status"` region present from page load; no auto-dismiss if it holds an action; `role="alert"` only for errors | W, C |
| Coverage progress | One linear bar or one ring with `role="progressbar"` and `aria-valuetext="5 of 8 covered"`; never three concentric rings | A HealthKit restriction, W |
| Summary card / timeline row | Opaque card, category label and trailing timestamp, one-line summary first, detail on tap, provenance always visible | C (observed Health pattern), A Charts |
| Empty, loading, error | Specific text ("Preparing Spanish model", "Transcript catching up", "Save failed: chart service did not respond"), recovery from the same control, error inside the surface the user is looking at | A Apple Pay, T |

### Witness flow screen structure

| Screen | Structure | Primary action | States |
|---|---|---|---|
| Glance strip (persistent) | Sticky under the app bar on call and review screens; elevation 2; content as in the component table; collapses to call chip plus "2 need review" under 375px | none (tapping "Next" scrolls to that item) | Pre-call shows "Ready · Spanish"; post-call shows "Call ended 14:02 · 2 need review" |
| Call view | Header with caregiver role, "Speaks Spanish", interpreter status, and the plain capability statement ("Suggests talking points only from quotes in this call. It does not diagnose. You confirm everything."); transcript column with Jump to live; bottom action bar | "End call and review" (filled, bottom bar) | Consent step before start; model loading; transcript delay; microphone error with retry; lost audio banner |
| Checklist | Right column at 1024px and up; on phones a medium-detent sheet opened from the glance strip, so transcript and progress never share a scroll; grouped into stages if more than 8 items (T cap); the next uncovered item at title3 | none during call (passive); suggestions need no taps | Empty ("No talking points loaded"), all suggested, red flag |
| Approve sheet | Title "Review before saving"; patient initials, room, date, duration, caller; counts row Confirmed / Needs review / Not discussed; evidence rows with Needs review first, then Suggested, then Not discussed listed explicitly; attestation sentence "You are the author of record. Suggestions are not chart content until you save."; Cancel leading | "Save to chart", disabled with reason until no item needs review | In-sheet progress; specific error with Retry using the same idempotency key; unsaved-edit confirm on dismiss |
| Result | Headline sentence labeled demo chart; before/after field diff with each field linked to its quote; audit line (who, when, edited items); Amend path | "Done" | Partial save explained field by field; failure returns to the sheet, not a new page |

### Trade-dress constraints

| Constraint | Provenance |
|---|---|
| Never ship SF Pro or SF Symbols files; use `system-ui` and an open-licensed icon set (Lucide at stroke 1.5 to 1.75, or Phosphor regular/bold), sized in em; do not trace SF glyphs | A license and HIG ([Apple Fonts](https://developer.apple.com/fonts/); [HIG SF Symbols](https://developer.apple.com/design/human-interface-guidelines/sf-symbols)) |
| No Apple logo, product names (Apple Health, Liquid Glass, Dynamic Island) or Apple screenshots in UI, copy or demo; describe the style as "inspired by platform conventions" | T, from HIG IP cues |
| No fake iOS status bar, Dynamic Island, home indicator, device frame, or Activity-style triple rings | A HealthKit, T |
| Own name, wordmark and accent (#2F5BD3 family, not #0088FF or #007AFF); do not copy CSS from apple.com | T |
| Check Apple's third-party trademark guidelines before public demo materials (not reviewed in this research) | T |

### Accessibility constraints

| Constraint | Provenance |
|---|---|
| All text tokens at or above 4.5:1 on every surface they appear on, in default, dark and increased contrast; non-text UI and focus at or above 3:1 | W SC 1.4.3 / 1.4.11, A Accessibility |
| Status never by color alone: icon shape plus word plus color, in charts too | A Color/Charts, W SC 1.4.1 |
| 44 x 44px targets for every control, including evidence-row actions | A, exceeds W SC 2.5.8 |
| Visible 3px `--focus` outline with 2px offset on every interactive element; `forced-colors` maps it to Highlight; no clip-path on focusable elements | W SC 2.4.7 / 2.4.11, C |
| Full keyboard path: start call, navigate checklist, open sheet, resolve items, save, all without a pointer; dialog traps focus and returns it to the opener | W |
| Respect `prefers-reduced-motion`, `prefers-contrast: more`, `prefers-reduced-transparency`, plus in-app toggles because Safari lacks the transparency query | A, W |
| Sizes in rem so zoom to 200% reflows without horizontal scroll at 320px width | W SC 1.4.4 / 1.4.10 |
| Live regions polite and throttled; screen-reader users hear coverage changes, not every transcript token | W, T |
| Spanish text carries `lang="es"` and English `lang="en"` so screen readers switch voices | W |
