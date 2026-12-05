# Clinical design language

One visual and interaction system for every screen in this project: the caregiver call (`app/witness/`), the care manager timeline (`app/`) and the transfer portal (`app/portal/`). It borrows the discipline of platform design conventions (hierarchy, harmony, consistency, one primary action) without copying any platform's assets. Plain CSS and ES modules, no build step.

**See it live:** with the witness server running, open `http://localhost:8899/design/`. Or from the repository root run `python3 -m http.server 8765` and open `http://localhost:8765/app/design/`. The gallery has light, dark, increased contrast, reduced transparency and reduced motion switches, and computes every color pair's contrast ratio in the current appearance.

Evidence and sources behind each value: `docs/research/Apple inspired clinical UI.md`. Provenance tags used below: **A** platform-published guidance, **W** WCAG or web standard, **C** common convention, **T** team choice.

## Files

| File | What |
|---|---|
| `tokens.css` | Every color, type, space, radius, elevation and motion value as a CSS custom property, plus increased contrast, dark, reduced transparency and reduced motion variants |
| `components.css` | Base styles and components: app bar, glance strip, action bar, buttons, pills, cards, grouped lists, fields, segmented control, switch, progress, banners, toast, empty state, checklist, transcript, evidence row, stat tiles, sheet, disclosure, menu |
| `icons.js` | `icon(name, label)` returns an inline SVG string; `STATES` is the shared status vocabulary |
| `index.html`, `gallery.css`, `gallery.js` | The live reference gallery |

## Use it on a page

```html
<link rel="stylesheet" href="/design/tokens.css">
<link rel="stylesheet" href="/design/components.css">
<script type="module">
  import {icon, STATES} from "/design/icons.js";
</script>
```

Page CSS only lays things out. Never put a raw color, size or shadow in page CSS: use a token. Never use inline `style=""` attributes; the witness server sends a Content-Security-Policy that blocks them. Set dynamic values through the CSSOM (`el.style.setProperty("--value", 0.6)`).

## Principles

1. **One primary action per view.** At most one filled button, named for its consequence ("Save to chart", "Start scripted call"). (A)
2. **Content is solid; chrome may be translucent.** Only the app bar area's glance strip and the bottom action bar use the translucent `.chrome` material, never more than two per view. Clinical text always sits on an opaque surface. (A)
3. **Status is icon + word + color.** Never color alone. (A, W 1.4.1)
4. **AI suggests, a person confirms.** Model output uses the `suggested` state (dashed ring, accent color) and shows its source quote. Only a person's action produces `confirmed`. (T, from human-AI and automation-bias evidence)
5. **Calm during the task, thorough at the decision.** Live screens are passive (no modal alerts); verification happens in one review sheet before commit. (T, from alert-fatigue evidence)
6. **Show what was not done.** "Not discussed" and "Still needs a clinician" are always listed explicitly. (T)

## Color

Default platform accent hues fail 4.5:1 as text on white, so the palette starts from increased-contrast values and uses a team accent (`#2F5BD3`), deliberately not a platform blue.

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg-page` / `--bg-surface` / `--bg-nested` | #F2F2F7 / #FFFFFF / #F2F2F7 | #000000 / #1C1C1E / #2C2C2E | Page, cards and groups, wells inside cards |
| `--label` / `--label-2` / `--label-3` | #000 / #636366 / #6C6C70 | #FFF / #AEAEB2 / #98989D | Text; `label-3` for placeholders only |
| `--accent` | #2F5BD3 | #7C9CFF | Links, tinted buttons, focus ring, AI suggested |
| `--status-confirmed` / `-ink` | #007A2C / #006B26 | #30D158 / #7EE09A | Confirmed icon / text on tint |
| `--status-review` / `-ink` | #B04A00 / #8F3B00 | #FF9230 / #FFB874 | Needs review |
| `--status-critical` / `-ink` | #D70015 / #A30017 | #FF6165 / #FF8A8D | High severity, errors |
| `--border-control` | #86868B | #7C7C80 | Control borders (3:1 non-text) |

Rules: pills sit only on `--bg-surface` (not nested surfaces); pill text uses the `-ink` token; every pair is checked live in the gallery. Increased contrast (system setting or `data-contrast="more"` on `<html>`) darkens secondary text, borders and status colors and replaces shadows with outlines.

## Type

`system-ui` stack; sizes in rem so browser text size and zoom scale everything; on touch Apple devices `-apple-system-body` lets the OS text size drive the base. Use `font: var(--type-…)` or the `.t-…` helpers.

| Token | Size / leading | Use |
|---|---|---|
| `--type-large-title` | 34 / 41 bold | Page title |
| `--type-title2` | 22 / 28 semibold | Sheet results, stat values |
| `--type-title3` | 20 / 25 semibold | Section titles |
| `--type-headline` | 17 / 22 semibold | Row titles, buttons |
| `--type-body` | 17 / 22 | Transcript, quotes |
| `--type-subhead` | 15 / 20 | Translations, secondary rows |
| `--type-footnote` | 13 / 18 | Speaker, time, provenance |
| `--type-caption` | 12 / 16 semibold | Status pills only |

Nothing below 12px. Anything a nurse must verify (quotes, values) is at least 15px. Numbers that change use `.tabular`.

## Space, shape, elevation, motion

- Spacing `--space-1…8` = 4, 8, 12, 16, 20, 24, 32, 48 px. Every control is at least `--hit` (44px). (A target, exceeds W 2.5.8)
- Radii: control 10, group 12, card 16, sheet 20, capsule for pills and the primary call button. Nested corners: parent radius minus padding. (A concept, T values)
- Elevation: level 1 hairline shadow for cards (none in dark mode, where surfaces lighten instead); sheets use `--elev-3` and a scrim. Increased contrast swaps shadows for outlines.
- Motion: 100 to 450ms, critically damped (no bounce on clinical status), opacity fades under reduced motion. The only continuous motion is the call timer and spinners. (A, T)

## Components and rules

| Component | Class / markup | Rules |
|---|---|---|
| App bar | `.app-bar > .container` | Sticky, solid, short title, synthetic badge always visible |
| Glance strip | `.glance.chrome` | One line of state: call chip, coverage progress, review count, next item. Updates only on change |
| Action bar | `.action-bar.chrome` | Bottom, holds the single primary action and a plain secondary (Reset/Cancel) |
| Button | `.btn` + `.btn-filled` / `-tinted` / `-gray` / `-plain` / `-critical`, sizes `-large` / `-small`, `.btn-capsule` | One filled per view; specific verbs; in-button progress (`.spinner` + "Saving…") |
| Pill | `.pill` + `.suggested` / `.review` / `.confirmed` / `.critical` / `.live` | Always icon + word |
| Grouped list | `.group > .row` (`.row-main`, `.row-title`, `.row-sub`, `.row-trail`), `.group-header`, `.group-footer` | Rows at least 44px, inset separators |
| Segmented control | `fieldset.segmented > label > input[type=radio] + span` | Up to five noun labels; stacks vertically under 560px |
| Switch | `input[type=checkbox].switch` | Only inside list rows |
| Checklist | `ul.group.checklist > li.check-item[data-state]` | States from `STATES`: `not_yet`, `next`, `suggested`, `needs_review`, `confirmed`, `not_discussed` |
| Transcript | `ol.transcript > li.line.nurse|caregiver` with `.meta`, `.bubble[lang]`, `.translation` | Original language first; translation labelled "Machine translation, unreviewed"; verified quotes as `<mark>` |
| Evidence row | `.group > .evidence[data-state]` with `.q`, `.tr`, `.src`, `.actions` | Quote, translation, speaker and line, match explanation, Accept / Mark not discussed |
| Sheet | `dialog.sheet > .sheet-bar + .sheet-body + .sheet-foot` | `showModal()`; Cancel leading; no default button; progress, errors and success stay inside; bottom sheet under 768px |
| Banner | `.banner.info|review|critical` | Inline, non-modal, persists until resolved |
| Toast | `.toast-region > .toast` | Polite, auto-clears after 3.5s, never the only place an error appears |
| Empty state | `.empty` with icon, `h3`, sentence, one action | Says what will appear and how to start |
| Stat tiles | `.stats > .stat(.review|.confirmed)` | Counts before a decision |

## Applying it to the rest of the app

- **Care manager timeline (`app/`)**: replace lane cards with `.group` lists of `.row.timeline-row` (severity pill, title, stage · vector · source, date). Findings use the same state vocabulary: pending model findings are `suggested`, approved are `confirmed`. The day 4 alert becomes a `.banner.critical` above the lanes, not a modal.
- **Transfer portal (`app/portal/`)**: each transfer is a `.card` with a `.stats` row; facility choice uses a `.group` of rows with a radio per facility and CMS context in `.row-sub`; the SNF inbox uses the glance strip for "3 transfers · 1 needs review"; approving a transfer uses the review sheet pattern.

## Trade dress and licensing

Use `system-ui`, never ship platform font files or symbol fonts, and never draw fake device chrome, status bars or activity rings. No platform logos or product names in UI or demo copy; describe the style as "inspired by platform conventions." The icons in `icons.js` are original drawings for this project.

## Accessibility checklist

- Text at least 4.5:1 and non-text at least 3:1 in light, dark and increased contrast (check in the gallery).
- 44 × 44 targets; visible 3px focus ring; full keyboard path; dialogs return focus.
- `lang="es"` on Spanish text and `lang="en"` on translations.
- Live regions polite and only on state changes.
- Respect reduced motion, increased contrast and reduced transparency, plus in-app toggles because Safari lacks the transparency query.
