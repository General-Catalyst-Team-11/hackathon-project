# Implementing an Apple-inspired interface on the web (plain HTML/CSS/JS, no build), as of December 2026

Scope: tokens and components for a reusable CSS library that feels native in Safari and Chrome on macOS/iOS, supports light/dark, and meets WCAG 2.2 AA. Research date 2026-12-05. Items marked [uncertain] were not verified against a primary source in this session. Code under "Inferences" is synthesized guidance, not quoted from a source.

---

## 1. System font stack and typography (Dynamic Type analog)

### Takeaway
Use `system-ui, -apple-system, BlinkMacSystemFont, ...` and never self-host SF Pro (its license bars network distribution and non-Apple UI mockups). Size everything in `rem` so the user's browser font-size setting scales the UI; Safari does not map the iOS Dynamic Type setting to `rem`, so opt into `font: -apple-system-body` on touch devices only, behind `@supports`.

### Cited Findings
- On macOS, `system-ui` resolves to San Francisco; Chromium 83 exposed the system font's variable axes (including optical size) to the web — [web.dev, "More variable font options for the macOS system-ui font in Chromium 83"](https://web.dev/blog/more-variable-font-options-in-chromium-83?hl=en)
- Apple's SF font license does not permit using the font to mock up UIs for non-Apple systems or making it available over a network; Apple forum answers conclude SF cannot be served as a web font and point to `system-ui` instead — [Apple Developer Forums 733267](https://developer.apple.com/forums/thread/733267); [Apple Developer Forums 127350](https://developer.apple.com/forums/thread/127350). (Forum answers are informal, not legal advice.)
- WebKit documents system-font keywords for web content, including `-apple-system-body`, `-apple-system-headline`, `-apple-system-caption1` (text-style keywords that follow Dynamic Type) — [WebKit, "Using the System Font in Web Content"](https://webkit.org/?p=3709)
- Common pattern: `@supports (font: -apple-system-body) { html { font: -apple-system-body } }` to make web text follow iOS Dynamic Type — [Colin Gourlay, DEV](https://dev.to/colingourlay/how-to-support-apple-s-dynamic-text-in-your-web-content-with-css-40c0); a WKWebView using Apple system font keywords honors Dynamic Type — [Use Your Loaf](https://useyourloaf.com/blog/using-dynamic-type-with-web-views/)
- WebKit bug 260880: Safari ignores the OS text-size setting for `rem` (1rem stays 16px). Status NEW, unassigned, P2, last modified 2025-05-06. Reporter's workaround scopes the keyword to touch devices: `@supports (font: -apple-system-body) { @media (hover: none) { html { font: -apple-system-body; } } }`, and notes iOS's base size differs slightly so they adjust `body` font-size (1.15rem / 1.085rem) — [WebKit Bugzilla 260880](https://bugs.webkit.org/show_bug.cgi?id=260880)
- WebKit bug 230348: `-apple-system-body` defaults to 13px on macOS, which is why the keyword should not be applied on desktop — [WebKit Bugzilla 230348](https://bugs.webkit.org/show_bug.cgi?id=230348)
- Developers report the keyword occasionally behaves inconsistently — [Apple Developer Forums 97651](https://developer.apple.com/forums/thread/97651); summary of the state of Dynamic Type on the web (2024) — [Michael Tsai](https://mjtsai.com/blog/2024/07/05/dynamic-type-on-the-web)
- MDN guidance (via search summary): `system-ui` is meant for UI, and renders differently per OS; Inter (SIL OFL) is a common consistent alternative — [fontalternatives.com](https://fontalternatives.com/blog/sf-pro-font-license-free-alternatives/) [secondary source]

### Inferences
Recommended tokens (no build step):

```css
:root {
  --font-ui: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
             "Helvetica Neue", Arial, sans-serif, "Apple Color Emoji", "Segoe UI Emoji";
  --font-mono: ui-monospace, "SF Mono", SFMono-Regular, Menlo, Consolas, monospace;
  --font-rounded: ui-rounded, var(--font-ui); /* SF Pro Rounded on Apple, falls back elsewhere [uncertain: Chrome support of ui-rounded] */

  /* Type ramp in rem, modelled on iOS "Large" default text styles (17pt body) */
  --text-large-title: 2.125rem;  /* 34 */
  --text-title1: 1.75rem;        /* 28 */
  --text-title2: 1.375rem;       /* 22 */
  --text-title3: 1.25rem;        /* 20 */
  --text-headline: 1.0625rem;    /* 17 semibold */
  --text-body: 1.0625rem;        /* 17 */
  --text-callout: 1rem;          /* 16 */
  --text-subhead: 0.9375rem;     /* 15 */
  --text-footnote: 0.8125rem;    /* 13 */
  --text-caption: 0.75rem;       /* 12 */
}
html { font-family: var(--font-ui); -webkit-text-size-adjust: 100%; text-size-adjust: 100%; }
body { font-size: var(--text-body); line-height: 1.35; }

/* iOS only: follow Dynamic Type. Desktop Safari's keyword is 13px, so exclude it. */
@supports (font: -apple-system-body) {
  @media (hover: none) and (pointer: coarse) {
    html { font: -apple-system-body; font-family: var(--font-ui); }
  }
}

/* Tabular numerals for vitals, timestamps, tables */
.num, td.num, time { font-variant-numeric: tabular-nums; }      /* preferred over font-feature-settings:"tnum" */
/* Optical sizing: leave font-optical-sizing:auto (default) so system-ui picks Text vs Display cuts */
```

- iOS ramp point sizes (34/28/22/20/17/16/15/13/12) are from Apple's typography spec as I recall it [uncertain: not re-fetched this session; verify against HIG Typography].
- SF tracking: SF applies size-specific tracking automatically through optical sizing when the real system font is used, so do not add manual letter-spacing for `system-ui` on Apple devices. If an Inter fallback is used, approximate SF tracking with negative letter-spacing on large sizes (about -0.02em at 28px+) and slight positive or zero at 12-13px [uncertain: Apple's published tracking table not fetched].
- Prefer `font-variant-numeric: tabular-nums` over `font-feature-settings` because it does not clobber other features.

### Gaps
- No primary WebKit source found stating whether bug 260880 has been fixed in Safari 26/27; treat it as open.
- Did not re-fetch Apple's Dynamic Type size table or SF tracking table.

---

## 2. Materials: translucent bars, vibrancy, reduced transparency, contrast

### Takeaway
`backdrop-filter: saturate(180%) blur(20px)` over a semi-opaque surface fill is the standard web recipe, unprefixed since Safari 18 (ship the `-webkit-` prefix too). Apple now limits glass to the floating navigation/control layer and uses standard materials or solid fills in content; mirror that. `prefers-reduced-transparency` works only in Chromium (118/119+), not in Safari, so the solid fallback must also be reachable via `prefers-contrast: more` and a user toggle.

### Cited Findings
- Safari 18 release notes add unprefixed `backdrop-filter` — [Safari 18 release notes](https://developer.apple.com/documentation/safari-release-notes/safari-18-release-notes.md); support table — [caniuse backdrop-filter](https://caniuse.com/css-backdrop-filter); OS-style recipe article — [web.dev, "Create OS-style backgrounds with backdrop-filter"](https://web.dev/articles/backdrop-filter?hl=en)
- Regressions: unprefixed `backdrop-filter` reported broken in Safari 18.6 on macOS Sonoma — [WebKit bug 297620](https://bugs.webkit.org/show_bug.cgi?id=297620); `-webkit-backdrop-filter` with a custom-property value not applied since Safari 18.2 — [WebKit bug 289149](https://bugs.webkit.org/show_bug.cgi?id=289149). Implication: write literal values, not `var()`, inside backdrop-filter, and include both prefixed and unprefixed declarations.
- `prefers-reduced-transparency`: Chrome 118 per Chrome blog; web-features lists Chrome 119 (2023-10-31); Safari unsupported, vendor position unknown with privacy concerns; Firefox behind a flag — [Chrome for Developers](https://developer.chrome.com/blog/css-prefers-reduced-transparency); [web-features explorer](https://web-platform-dx.github.io/web-features-explorer/features/prefers-reduced-transparency); [caniuse](https://caniuse.com/wf-prefers-reduced-transparency)
- Apple HIG Materials (updated 2025-06-09 and 2025-09-09): "Don't use Liquid Glass in the content layer"; "Use Liquid Glass effects sparingly"; regular variant blurs and adjusts luminosity for legibility and is used by most system components; clear variant only over visually rich media, with a 35% dark dimming layer if the content is bright; standard materials are ultraThin, thin, regular, thick; thicker materials give better text contrast; avoid quaternary labels on thin/ultraThin — [HIG Materials](https://developer.apple.com/design/human-interface-guidelines/materials)
- HIG Color: Liquid Glass appears more opaque in larger elements like sidebars for legibility; apply color sparingly on glass and only to backgrounds of primary actions — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)
- No source found measuring backdrop-filter cost on mobile Safari (search returned none).

### Inferences
```css
:root {
  --material-bar: light-dark(rgb(249 249 249 / 0.78), rgb(29 29 31 / 0.72));
  --material-bar-solid: light-dark(#f9f9f9, #1d1d1f);
  --material-hairline: light-dark(rgb(0 0 0 / 0.15), rgb(255 255 255 / 0.15));
}
.toolbar {
  position: sticky; top: 0; z-index: 10;
  background: var(--material-bar-solid);            /* fallback first */
  border-bottom: 0.5px solid var(--material-hairline);
  padding-top: env(safe-area-inset-top);
}
@supports ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
  .toolbar {
    background: var(--material-bar);
    -webkit-backdrop-filter: saturate(180%) blur(20px); /* literal values: WebKit bug 289149 */
    backdrop-filter: saturate(180%) blur(20px);
  }
}
@media (prefers-reduced-transparency: reduce), (prefers-contrast: more) {
  .toolbar { background: var(--material-bar-solid); -webkit-backdrop-filter: none; backdrop-filter: none; }
}
:root[data-transparency="reduced"] .toolbar { /* user toggle, needed because Safari lacks the media query */
  background: var(--material-bar-solid); -webkit-backdrop-filter: none; backdrop-filter: none;
}
```
- Performance: limit blurred surfaces to one or two (top bar, tab bar, sheet), avoid blurring large scrolling regions or animating blur radius, and avoid stacking blurred elements. This is general compositing reasoning, not a measured result.
- Use solid surfaces for: content cards and grouped lists (HIG says no glass in content layer), dense text/tables, anything containing clinical values, and all states under reduced transparency or increased contrast.
- Text on glass: test contrast against worst-case content scrolled underneath (white and black), not against the tint alone; a ~0.72 to 0.8 opaque fill keeps 4.5:1 for label color in practice [uncertain: verify with real screenshots].
- `prefers-contrast: more` support in Safari and Chrome is from prior knowledge [uncertain: not fetched this session].

### Gaps
- No quantitative backdrop-filter performance data for iOS Safari found.
- Exact Apple blur radius/saturation of UIBlurEffect styles is not published; 20px/180% is a community convention.

---

## 3. Shapes: continuous corners (squircles)

### Takeaway
`corner-shape: squircle` (equivalent to `superellipse(2)`) ships in Chrome/Edge 139+, and as of late 2026 WebKit has implemented it (bug fixed July 2026) with caniuse listing Safari 27.3 and Technology Preview; iOS Safari stable is not listed as supported, and Firefox support is minimal. Use it as a progressive enhancement over plain `border-radius`; SVG clip-path squircles are not worth it for a hackathon library because they break borders, shadows, and focus rings.

### Cited Findings
- Chrome/Edge supported since 139 without a flag; Safari and Firefox not supported as of June 2026; Chromium-only, roughly 65% global reach, not Baseline — [squircle.js.org, "Squircles in CSS" (2026)](https://squircle.js.org/blog/squircles-in-css)
- Keyword mapping: `round` = `superellipse(1)`, `squircle` = `superellipse(2)`, `bevel` = `superellipse(0)`, `scoop` = `superellipse(-1)`, `notch` = `superellipse(-infinity)`, `square` = `superellipse(infinity)`; `corner-shape` needs a non-zero `border-radius` — [squircle.js.org](https://squircle.js.org/blog/squircles-in-css); [MDN corner-shape](https://developer.mozilla.org/docs/Web/CSS/Reference/Properties/corner-shape); [MDN superellipse()](https://developer.mozilla.org/en-US/docs/Web/CSS/superellipse)
- caniuse (fetched 2026-12-05): Chrome 139+, Edge 139+, Firefox only 164 marked supported, Safari "27.3 through TP" supported, Safari iOS no supported version listed — [caniuse corner-shape: squircle](https://caniuse.com/mdn-css_properties_corner-shape_squircle). [uncertain: Safari 27.3 may still be beta; a secondary source says it is in Safari TP 251 and 27.3 beta notes, not stable — [OpenReplay blog](https://blog.openreplay.com/squircles-bevels-css-corner-shape/)]
- WebKit bug 319759 "corner-shape: Implement superellipse case", filed 2026-07-18, RESOLVED FIXED, landed as 317560@main — [WebKit Bugzilla 319759](https://bugs.webkit.org/show_bug.cgi?id=319759)
- Blink implementation notes and edge cases (borders, shadows, outlines follow the shape) — [Chrome for Developers, "The corner cases of implementing CSS corner-shape in Blink"](https://developer.chrome.com/blog/implementing-corner-shape)
- Practical UI uses — [Smashing Magazine, Mar 2026](https://www.smashingmagazine.com/2026/03/beyond-border-radius-css-corner-shape-property-ui/)
- Cross-browser fallback in libraries is an SVG `clip-path` of the exact superellipse (e.g., `@squircle-js/react`) — [squircle.js.org](https://squircle.js.org/blog/squircles-in-css)

### Inferences
```css
:root { --radius-card: 12px; --radius-control: 10px; --radius-sheet: 16px; }
.card { border-radius: var(--radius-card); }
@supports (corner-shape: squircle) {
  /* squircle visually reads smaller than a circular arc of same radius; bump ~1.3-1.6x */
  .card    { border-radius: calc(var(--radius-card) * 1.5); corner-shape: squircle; }
  .control { border-radius: calc(var(--radius-control) * 1.5); corner-shape: squircle; }
}
```
- The 1.3 to 1.6x radius bump is a visual heuristic [uncertain: no source fetched]; tune by eye.
- Do not use clip-path squircles on focusable controls: clip-path clips `outline` focus rings and box-shadows, harming 2.4.7/2.4.11 focus visibility. Houdini Paint (`paint()`) is Chromium-only and not in Safari [uncertain: not re-verified], so it adds nothing over native `corner-shape` in Chrome.
- Pill shapes (capsule buttons, segmented controls) need no squircle: `border-radius: 999px` is already the Apple capsule.

### Gaps
- Could not confirm a stable (non-beta) Safari release shipping `corner-shape` as of 2026-12-05.

---

## 4. Light/dark: color-scheme, light-dark(), semantic tokens

### Takeaway
Set `color-scheme: light dark` and define semantic tokens with `light-dark()` (Baseline since May 2024: Chrome/Edge 123, Firefox 120, Safari 17.5). Layer tokens as raw palette, then semantic roles mirroring Apple's names (label, secondaryLabel, systemBackground, secondarySystemGroupedBackground, separator, tint), and override with `[data-theme]` for a manual toggle.

### Cited Findings
- `light-dark()` Baseline newly available 2024-05-13; Chrome 123, Firefox 120, Safari 17.5; requires `color-scheme: light dark` — [web.dev light-dark](https://web.dev/articles/light-dark.md.txt); [MDN light-dark()](https://developer.mozilla.org/docs/Web/CSS/color_value/light-dark); [web-features](https://web-platform-dx.github.io/web-features-explorer/features/light-dark)
- `light-dark()` image values are a separate sub-feature with uneven support — [caniuse light-dark image values](https://caniuse.com/mdn-css_types_color_light-dark_image_value)
- Apple's iOS semantic roles: system and grouped background sets (primary/secondary/tertiary), label/secondary/tertiary/quaternary label, placeholder, separator, opaque separator, link; HIG warns against hard-coding values and redefining semantic meanings, and asks for light, dark and increased-contrast variants of every custom color — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)
- HIG system gray values (iOS): systemGray light #8E8E93 / IC light #6C6C70; systemGray6 light #F2F2F7 / dark #1C1C1E; systemGray5 dark #2C2C2E — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)

### Inferences
```css
:root {
  color-scheme: light dark;
  /* palette (2025 HIG values; see section 9 for contrast) */
  --blue-default: light-dark(#0088FF, #0091FF);
  --blue-text:    light-dark(#1E6EF4, #5CB8FF); /* "increased contrast" values double as AA text tints */
  /* semantic */
  --bg:            light-dark(#FFFFFF, #000000);   /* systemBackground */
  --bg-grouped:    light-dark(#F2F2F7, #000000);   /* systemGroupedBackground */
  --bg-cell:       light-dark(#FFFFFF, #1C1C1E);   /* secondarySystemGroupedBackground */
  --label:         light-dark(#000000, #FFFFFF);
  --label-2:       light-dark(rgb(60 60 67 / 0.78), rgb(235 235 245 / 0.70)); /* tuned up from Apple's 0.6 for AA */
  --separator:     light-dark(rgb(60 60 67 / 0.29), rgb(84 84 88 / 0.65));
  --tint:          var(--blue-text);
}
:root[data-theme="light"] { color-scheme: light; }
:root[data-theme="dark"]  { color-scheme: dark; }
@media (prefers-contrast: more) { :root { --label-2: light-dark(#3C3C43, #EBEBF5); --separator: light-dark(#6C6C70, #8E8E93); } }
```
- Label/separator alpha values (60 60 67 / 0.6 etc.) are UIKit defaults from memory [uncertain]; I raised secondary-label alpha because Apple's default 0.6 on white is roughly 4.4:1, borderline for AA [uncertain: compute in your checker].
- Toggle via `data-theme` on `<html>` plus `<meta name="color-scheme" content="light dark">` to avoid a white flash.

### Gaps
- No fresh source on whether Safari honours `color-scheme` for form controls with `appearance:none` (it should not matter for custom controls).

---

## 5. Motion: spring easing, View Transitions, reduced motion

### Takeaway
Approximate iOS springs with `linear()` (Chrome/Edge 113, Firefox 112, Safari 17.2; Baseline 2023) generated from Jake Archibald and Adam Argyle's generator; same-document View Transitions are Baseline (Oct 2025, with Firefox 144), cross-document is Chromium and Safari with only partial Firefox. Always gate non-essential motion with `prefers-reduced-motion`.

### Cited Findings
- `linear()` support: Chrome/Edge 113, Firefox 112, Safari 17.2; Baseline 2023, projected widely available 2026-06-11 — [Chrome for Developers, linear() easing](https://developer.chrome.com/docs/css-ui/css-linear-easing-function); [web-features linear-easing](https://web-platform-dx.github.io/web-features-explorer/features/linear-easing); [MDN linear()](https://developer.mozilla.org/en-US/docs/Web/CSS/easing-function/linear)
- The Linear Easing Generator (linear-easing-generator.netlify.app) has Spring/Bounce presets and stop/precision sliders; "By merely doubling the number of stops, you already get a smooth result"; DevTools has a linear() editor — [Chrome for Developers](https://developer.chrome.com/docs/css-ui/css-linear-easing-function)
- Same-document View Transitions became Baseline Newly available Oct 16, 2025 with Firefox 144 (which lacks view transition types in its initial implementation) — [web.dev](https://web.dev/blog/same-document-view-transitions-are-now-baseline-newly-available.md.txt)
- Cross-document View Transitions: Firefox partial support from 144 per caniuse, scope unclear; sources disagree — [caniuse cross-document](https://caniuse.com/cross-document-view-transitions); [Mozilla bug 2001878](https://bugzilla.mozilla.org/show_bug.cgi?id=2001878)

### Inferences
```css
:root {
  --ease-standard: cubic-bezier(0.25, 0.1, 0.25, 1);
  --ease-spring: var(--ease-standard);
  --dur-fast: 200ms; --dur-sheet: 450ms;
}
@supports (transition-timing-function: linear(0, 1)) {
  :root {
    /* Paste a generated value: Spring preset, ~0.3 bounce, ~40 stops. Example shape only: */
    --ease-spring: linear(0, 0.009, 0.035 2.1%, 0.141 4.4%, 0.723 12.9%, 0.938 16.7%,
                          1.017 19.4%, 1.067, 1.077 23.8%, 1.051 27.4%, 0.993 33.1%, 0.991 36.3%, 1.002 43%, 1);
    /* [uncertain: illustrative values, regenerate with the tool rather than trusting these] */
  }
}
@media (prefers-reduced-motion: reduce) {
  :root { --dur-fast: 0.01ms; --dur-sheet: 0.01ms; }
  ::view-transition-group(*), ::view-transition-old(*), ::view-transition-new(*) { animation: none !important; }
}
```
```js
// Same-document view transition with graceful fallback
function swap(update) {
  if (!document.startViewTransition || matchMedia('(prefers-reduced-motion: reduce)').matches) return update();
  document.startViewTransition(update);
}
```
- Cross-document: `@view-transition { navigation: auto; }` works as a no-op where unsupported, so it is safe to include.
- Prefer opacity fade (crossfade) as the reduced-motion alternative instead of removing all feedback.

### Gaps
- No Apple-published mapping from SwiftUI spring (response/damping) to CSS; spring values must be tuned by eye.

---

## 6. Components in plain HTML

### Takeaway
Use native elements first: radio inputs for segmented controls, `<input type="checkbox" switch>` (native in Safari 17.4+, falls back to a checkbox elsewhere) for toggles, `<dialog>` with `showModal()` for sheets and alerts, a polite `role="status"` region for toasts, `<progress>` or SVG ring with `role="progressbar"`, and `<ul>` lists inside labelled sections for grouped inset lists.

### Cited Findings
- WebKit shipped `<input type="checkbox" switch>` in Safari 17.4 and STP 185; unsupported browsers fall back to a plain checkbox — [WebKit blog, "An HTML Switch Control"](https://webkit.org/blog/15054/an-html-switch-control/)
- With `switch`, Safari exposes the switch role and VoiceOver announces On/Off; switches have no indeterminate state — [Frontend Masters](https://frontendmasters.com/blog/?p=1118); [Open UI switch attribute explainer](https://open-ui.org/components/switch.attribute.explainer/)
- Styling requires `appearance: none` — [Smashing Magazine, May 2024](https://smashingmagazine.com/2024/05/switching-it-up-html-latest-control/)
- Known issue: the native switch lacked default focus styles — [WebKit bug 266773](https://bugs.webkit.org/show_bug.cgi?id=266773)
- The `switch` attribute is still a WHATWG proposal (PR #9546), not a finished standard — [Open UI explainer](https://open-ui.org/components/switch.attribute.explainer/)

### Inferences
Segmented control (radio group: arrow keys, single tab stop, and form submission come free):
```html
<fieldset class="segmented" role="radiogroup" aria-label="Time range">
  <input type="radio" name="range" id="r-day" value="day" checked><label for="r-day">Day</label>
  <input type="radio" name="range" id="r-week" value="week"><label for="r-week">Week</label>
  <input type="radio" name="range" id="r-month" value="month"><label for="r-month">Month</label>
</fieldset>
```
```css
.segmented{display:inline-grid;grid-auto-flow:column;grid-auto-columns:1fr;padding:2px;border:0;border-radius:9px;background:light-dark(rgb(118 118 128/.12),rgb(118 118 128/.24))}
.segmented input{position:absolute;opacity:0;pointer-events:none}
.segmented label{min-height:44px;display:grid;place-items:center;padding:0 12px;border-radius:7px;font-weight:500}
.segmented input:checked+label{background:light-dark(#fff,#636366);box-shadow:0 3px 8px rgb(0 0 0/.12),0 3px 1px rgb(0 0 0/.04);font-weight:600}
.segmented input:focus-visible+label{outline:3px solid var(--focus);outline-offset:1px}
```
(Selected state is shown by fill, shadow and weight, not color alone.)

Switch:
```html
<label class="row"><span>Notify care team</span><input type="checkbox" switch class="switch" name="notify"></label>
```
```css
.switch{appearance:none;-webkit-appearance:none;inline-size:51px;block-size:31px;border-radius:999px;background:light-dark(#E9E9EA,#39393D);position:relative;cursor:pointer;transition:background var(--dur-fast)}
.switch::before{content:"";position:absolute;inset:2px auto 2px 2px;inline-size:27px;border-radius:50%;background:#fff;box-shadow:0 3px 8px rgb(0 0 0/.15);transition:translate var(--dur-fast) var(--ease-spring)}
.switch:checked{background:light-dark(#008932,#30D158)}   /* IC green on light for 3:1 non-text contrast */
.switch:checked::before{translate:20px 0}
.switch:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
```
Where `switch` is unsupported the element is still a checkbox; add `role="switch"` explicitly so all browsers announce a switch [uncertain: verify that adding role="switch" doesn't double-announce in Safari].

Sheet/alert with `<dialog>` (native focus trap, Esc to close, `::backdrop`, inert background):
```html
<button type="button" commandfor="sheet" command="show-modal">Review order</button>
<dialog id="sheet" class="sheet" aria-labelledby="sheet-title">
  <form method="dialog">
    <h2 id="sheet-title">Review order</h2>
    …
    <button value="cancel">Cancel</button><button value="confirm" autofocus>Confirm</button>
  </form>
</dialog>
<script>
  // Fallback for browsers without Invoker Commands
  document.querySelectorAll('[command="show-modal"]').forEach(b =>
    b.addEventListener('click', () => document.getElementById(b.getAttribute('commandfor')).showModal()));
</script>
```
```css
.sheet{margin:auto auto 0;inline-size:min(100%,640px);border:0;border-radius:16px 16px 0 0;padding-bottom:env(safe-area-inset-bottom);background:var(--bg-cell);color:var(--label)}
.sheet::backdrop{background:rgb(0 0 0/.35)}
@media (min-width:768px){.sheet{margin:auto;border-radius:16px}}
```
Invoker Commands (`commandfor`/`command`) support status is [uncertain: not fetched]; the JS fallback keeps it working. `<dialog>` returns focus to the opener on close in current engines [uncertain: verify in Safari].

Toast/status:
```html
<div id="toast" role="status" aria-live="polite" aria-atomic="true" class="toast"></div>
<script>
function toast(msg){const t=document.getElementById('toast');t.textContent='';requestAnimationFrame(()=>{t.textContent=msg;});clearTimeout(t._h);t._h=setTimeout(()=>t.textContent='',6000);}
</script>
```
Keep the region in the DOM from page load (live regions injected later are often missed). Do not auto-dismiss toasts containing actions; WCAG 2.2.1 timing applies [uncertain: tie to SC wording]. Use `role="alert"` only for errors.

Progress ring (SVG):
```html
<div role="progressbar" aria-label="Intake completed" aria-valuemin="0" aria-valuemax="100" aria-valuenow="60" aria-valuetext="3 of 5 steps">
  <svg viewBox="0 0 36 36" width="44" height="44" aria-hidden="true">
    <circle cx="18" cy="18" r="16" fill="none" stroke="var(--separator)" stroke-width="4"/>
    <circle cx="18" cy="18" r="16" fill="none" stroke="var(--tint)" stroke-width="4" stroke-linecap="round"
            pathLength="100" stroke-dasharray="60 100" transform="rotate(-90 18 18)"/>
  </svg>
</div>
```

Grouped inset list:
```html
<section class="group" aria-labelledby="g-vitals">
  <h2 id="g-vitals" class="group-header">Vitals</h2>
  <ul class="inset-list">
    <li><a href="#hr" class="cell"><span>Heart rate</span><span class="num secondary">72 bpm</span><svg aria-hidden="true" class="chev">…</svg></a></li>
  </ul>
  <p class="group-footer">Synthetic data.</p>
</section>
```
```css
.group-header{font-size:var(--text-footnote);text-transform:uppercase;color:var(--label-2);margin:0 16px 6px;font-weight:400}
.inset-list{list-style:none;margin:0 16px;padding:0;background:var(--bg-cell);border-radius:10px;overflow:clip}
.cell{display:flex;align-items:center;gap:12px;min-height:44px;padding:11px 16px;color:inherit;text-decoration:none}
.inset-list li+li .cell{box-shadow:inset 0 0.5px 0 var(--separator)} /* hairline; inset 16px in real iOS */
.cell:focus-visible{outline:3px solid var(--focus);outline-offset:-3px}
```
Note: `list-style:none` removes list semantics in Safari/VoiceOver; add `role="list"` to the `<ul>` if the count matters [uncertain: long-standing WebKit behaviour, not re-verified].

Sticky translucent toolbar: see section 2 recipe; use `<header>` with a heading and `<nav aria-label>` for actions; reserve `env(safe-area-inset-top)` and add `viewport-fit=cover` to the viewport meta.

### Gaps
- Did not fetch current Invoker Commands or `closedby` attribute support.
- Did not fetch MDN `<dialog>` focus behaviour docs this session.

---

## 7. Open-source references (license and maintenance)

### Takeaway
Puppertino (MIT, v2.0 "Dachshund", plain CSS/JS, includes a "Liquid Glass" material) is the closest no-build reference. Framework7 v9 (MIT [uncertain on license, from memory]) ships iOS 26 styles but is a full framework. Konsta UI requires Tailwind (build step). Ionic 8.8 (Mar 2026) has no official Liquid Glass theme; a community theme exists. Use these for reading tokens and patterns, not for copying.

### Cited Findings
- Puppertino: MIT; ~1.2k stars, 49 forks; 167 commits; docs reference v2.0.0 "Puppertino Dachshund"; components include colors, typography, materials incl. "Liquid Glass", segmented controls, sheets, toolbars, lists, progress; mobile tab bars, action sheets, swipe lists; no release dates shown — [GitHub codedgar/Puppertino](https://github.com/codedgar/Puppertino); docs at codedgar.github.io/Puppertino; CDN [jsdelivr](https://cdn.jsdelivr.net/npm/puppertino)
- Konsta UI: MIT, ~4.3k stars, "Mobile UI components made with Tailwind CSS", iOS and Material themes; no Liquid Glass mention — [GitHub konstaui/konsta](https://github.com/konstaui/konsta)
- Framework7 v9 "brings all new iOS 26 styles across all components" — [Framework7 migration v8 to v9](https://cdn.framework7.io/docs/migration-from-v8-to-v9.html); 9.0.0 had a bottom-tabs PWA bug on iOS 26.1 — [Framework7 forum](https://forum.framework7.io/t/kitchen-sink-pwa-ios-26-1-bottom-tabs-issue/24786)
- Ionic 8.8 (2026-03-06) adds features to support community projects implementing Liquid Glass and Material 3 — [Ionic blog](https://ionic.io/blog/announcing-ionic-framework-8-8); community CSS theme `@rdlabo/ionic-theme-ios26` — [zenn.dev article](https://zenn.dev/rdlabo/articles/1cac6284b08db2); open feature request for official support — [Ionic feature request](https://outsystems.canny.io/ionic-feature-requests/p/support-for-ios-26-liquid-glass-ui-in-ionic-framework)
- Don't confuse Puppertino with PeppertinoCSS (separate Codeberg project) — [Codeberg](https://codeberg.org/debaditya/Peppertino)

### Inferences
- For a no-build library, read Puppertino's CSS for material/segmented/sheet patterns and Framework7's iOS theme CSS variables for spacing and sizes; implement your own tokens to avoid shipping a framework.
- Framework7 and Ionic are MIT licensed per prior knowledge [uncertain: not fetched].

### Gaps
- Last-commit dates for Puppertino and Konsta not visible on fetched pages.

---

## 8. Icons (SF Symbols alternatives, no-build sprite)

### Takeaway
SF Symbols cannot be used on the web (license limits them to Apple-platform apps [uncertain: license text not fetched]). Lucide (ISC) and Phosphor (MIT, six weights incl. regular/bold, closest to SF weight matching) and Tabler (MIT) are the best fits; all ship plain SVG, and Lucide and Tabler ship ready-made sprites usable via `<use href>` with no build.

### Cited Findings
- Lucide: ISC license, free for commercial use; `lucide-static` ships an SVG sprite, individual SVGs and an icon font — [lucide-static README](https://unpkg.com/lucide-static@1.84.0/README.md); [GitHub lucide-icons/lucide](https://github.com/lucide-icons/lucide)
- Tabler Icons: MIT; `@tabler/icons-sprite` package; reference via `<use href="…#tabler-name">` — [Tabler sprite README](https://cdn.jsdelivr.net/npm/@tabler/icons-sprite@3.44.0/README.md); [GitHub tabler/tabler-icons](https://github.com/tabler/tabler-icons)
- Phosphor: MIT, multiple weights; sprite availability not confirmed — [comparison, DEV](https://dev.to/svgicons/lucide-vs-tabler-vs-phosphor-which-free-icon-set-fits-your-ui-4ocl) [secondary]
- Icon counts vary by source and date; do not quote them — same DEV source vs [OpenReplay](https://blog.openreplay.com/svg-icon-libraries-web-apps/)
- "Sora" as an SF Symbols-like set: no reliable source found.

### Inferences
No-build sprite: copy only the needed SVGs into one `icons.svg` file of `<symbol id="i-heart" viewBox="0 0 24 24">…</symbol>` entries (keep the LICENSE file alongside), then:
```html
<svg class="icon" aria-hidden="true" focusable="false"><use href="/icons.svg#i-heart"/></svg>
<button class="icon-btn" aria-label="Favorite"><svg class="icon" aria-hidden="true"><use href="/icons.svg#i-heart"/></svg></button>
```
```css
.icon{inline-size:1.25em;block-size:1.25em;stroke:currentColor;fill:none;stroke-width:1.75;vertical-align:-0.2em}
```
Size icons in `em` so they scale with text, as SF Symbols do. External-file `<use>` requires same-origin serving (not `file://`) [uncertain]; inline the sprite at the top of `<body>` with `hidden` to avoid that.

### Gaps
- SF Symbols license text not fetched in this session.
- Phosphor sprite distribution not verified.

---

## 9. Accessibility specifics: targets, focus, contrast, color-not-only

### Takeaway
WCAG 2.2 AA needs 24x24 CSS px targets (2.5.8); design to Apple's 44 px, which also meets AAA 2.5.5. Classic systemBlue #007AFF on white is 4.02:1, failing AA for normal text; Apple's 2025 default blue #0088FF is worse at 3.52:1. Use Apple's own "increased contrast" blue #1E6EF4 (4.57:1 on white, but only 4.10:1 on #F2F2F7) or #0066CC (5.57:1 white, 4.99:1 on #F2F2F7) for text and links, and keep the bright blue for fills with white bold text only where 3:1 large-text rules apply.

### Cited Findings
- SC 2.5.8 Target Size (Minimum), AA: pointer targets at least 24 by 24 CSS px, with spacing, equivalent, inline, user-agent and essential exceptions; spacing exception uses a 24 px diameter circle centered on each undersized target; SC 2.5.5 uses 44 by 44 CSS px — [W3C Understanding 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
- Contrast ratio cannot be rounded up (4.47:1 fails 4.5:1) — [WebAIM contrast](https://webaim.org/articles/contrast/)
- Apple HIG system colors (updated 2025-06-09; Liquid Glass guidance 2025-12-16): Blue default light rgb(0,136,255)=#0088FF, dark rgb(0,145,255)=#0091FF, increased-contrast light rgb(30,110,244)=#1E6EF4, IC dark rgb(92,184,255)=#5CB8FF; Red light #FF383C, IC light #E9152D; Green light #34C759, IC light #008932; Orange light #FF8D28, IC light #C55300; systemGray IC light #6C6C70 — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)
- HIG: "Avoid relying solely on color to differentiate between objects, indicate interactivity, or communicate essential information" and provide increased-contrast variants of custom colors — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)
- Apple's App Store accessibility "sufficient contrast" criteria exist as a reference for nutrition-label claims — [App Store Connect Help](https://developer.apple.com/help/app-store-connect/manage-app-accessibility/sufficient-contrast-evaluation-criteria) [not fetched in detail]
- A vendor page claims #007AFF on white "typically maintains" above 4.5:1; this is wrong per the computation below — [digitalthriveai](https://www.digitalthriveai.com/en-us/resources/web-design/apple-messages-color-contrast/) (contradicted)
- Native switch lacked a default focus style in WebKit — [WebKit bug 266773](https://bugs.webkit.org/show_bug.cgi?id=266773)

Computed contrast (WCAG 2.x relative luminance formula, run locally with Python on 2026-12-05; verify with WebAIM's checker):

| Foreground | Background | Ratio | Normal text AA (4.5) | Large text / UI (3.0) |
|---|---|---|---|---|
| #007AFF (classic systemBlue) | #FFFFFF | 4.02 | Fail | Pass |
| #0088FF (2025 Blue light) | #FFFFFF | 3.52 | Fail | Pass |
| #0A84FF (classic dark blue) | #FFFFFF | 3.65 | Fail | Pass |
| #1E6EF4 (2025 Blue IC light) | #FFFFFF | 4.57 | Pass (barely) | Pass |
| #1E6EF4 | #F2F2F7 | 4.10 | Fail | Pass |
| #0071E3 | #FFFFFF | 4.70 | Pass | Pass |
| #0066CC | #FFFFFF | 5.57 | Pass | Pass |
| #0066CC | #F2F2F7 | 4.99 | Pass | Pass |
| #0040DD (classic IC blue) | #FFFFFF | 7.56 | Pass | Pass |
| #0091FF (2025 Blue dark) | #1C1C1E | 5.26 | Pass | Pass |
| #0A84FF | #1C1C1E | 4.66 | Pass | Pass |
| #0A84FF | #2C2C2E | 3.82 | Fail | Pass |
| #5CB8FF (IC dark) | #1C1C1E | 7.90 | Pass | Pass |
| #34C759 green | #FFFFFF | 2.22 | Fail | Fail |
| #008932 green IC | #FFFFFF | 4.54 | Pass (barely) | Pass |
| #FF383C red | #FFFFFF | 3.57 | Fail | Pass |
| #E9152D red IC | #FFFFFF | 4.56 | Pass (barely) | Pass |
| #FF9500 orange | #FFFFFF | 2.20 | Fail | Fail |
| #C55300 orange IC | #FFFFFF | 4.55 | Pass (barely) | Pass |
| #8E8E93 systemGray | #FFFFFF | 3.26 | Fail | Pass |
| #8E8E93 | #F2F2F7 | 2.92 | Fail | Fail |
| #6C6C70 gray IC | #FFFFFF | 5.23 | Pass | Pass |
| #6C6C70 | #F2F2F7 | 4.69 | Pass | Pass |
| #C6C6C8 hairline | #FFFFFF | 1.71 | n/a | Fail (fine for decorative separators only) |
| White | #007AFF (button fill) | 4.02 | Fail for 17px regular | Pass if ≥18.66px bold / 24px |

### Inferences
- Token rule: `--tint-text` (links, text buttons) uses #0066CC light / #5CB8FF or #0A84FF dark (only on #1C1C1E or darker); `--tint-fill` (filled buttons, switch on, selection) may use the brighter blue, but its white label should be ≥17px semibold and checked against 4.5:1 if under 18.66px bold; use #0066CC or #1E6EF4 fill if in doubt.
- Status colors (clinical alerts): never use #34C759 or #FF9500 for text or small icons on white; use the IC variants, and pair with an icon shape and a text word ("High", "Normal") so color is never the only signal (SC 1.4.1).
- Non-text contrast (SC 1.4.11, 3:1) applies to switch tracks, segmented control boundaries, input borders and the focus ring. iOS-style unselected switch track #E9E9EA on white is about 1.2:1 [uncertain: not computed]; add a 1px border of #8E8E93-equivalent or rely on the thumb shadow plus the On state reaching 3:1.
- Focus ring in Apple style (macOS uses a translucent accent halo):
```css
:root { --focus: light-dark(#0066CC, #5CB8FF); }
:focus-visible { outline: 3px solid var(--focus); outline-offset: 2px; border-radius: inherit; }
/* Optional Apple-like halo, in addition to (not instead of) the outline */
:focus-visible { box-shadow: 0 0 0 4px color-mix(in srgb, var(--focus) 35%, transparent); }
@media (forced-colors: active) { :focus-visible { outline-color: Highlight; } }
```
  A 3px solid outline meets WCAG 2.2 AA 2.4.7 and helps 2.4.13 (AAA, focus appearance); SC 2.4.11 (AA) requires focused items not be fully hidden by sticky toolbars, so add `scroll-padding-top` equal to the toolbar height.
- Targets: set `min-block-size: 44px; min-inline-size: 44px` on all controls including icon buttons; pad the hit area rather than enlarging the glyph.

### Gaps
- The "increased contrast" HIG values are designed for the Increase Contrast setting, not as WCAG-certified tokens; still verify each pair in context.
- Did not fetch WCAG Understanding docs for 1.4.11 and 2.4.11 this session.

---

## 10. Trade dress and IP pitfalls

### Takeaway
Build an "inspired by" system: system font via `system-ui` (never ship SF files), your own icon set (no SF Symbols glyphs), no Apple logos, product names, or pixel-exact replicas of iOS/macOS chrome (status bar, Dynamic Island, traffic-light window buttons, Liquid Glass refraction).

### Cited Findings
- SF font license prohibits network distribution and use for non-Apple UI mockups — [Apple Developer Forums 733267](https://developer.apple.com/forums/thread/733267)
- HIG states documented color values are references that may change, and recommends system APIs on Apple platforms — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)
- Apple's HIG pages are "Copyright 2026 Apple Inc. All rights reserved." with Apple Terms of Use — [HIG Materials](https://developer.apple.com/design/human-interface-guidelines/materials)

### Inferences
- Using a similar blue, rounded corners, grouped lists and translucency is common design vocabulary; risk rises when the whole UI is indistinguishable from an Apple app or uses Apple marks. Give the product its own name, wordmark, accent hue variation, and iconography.
- Do not render fake iOS status bars or device frames in demos that could be mistaken for a native Apple app; for clinical demos this also avoids implying Apple endorsement.
- Do not copy CSS from Apple.com wholesale; cite and reimplement.

### Gaps
- SF Symbols license text and Apple's trademark guidelines were not fetched in this session [uncertain]; check https://developer.apple.com/sf-symbols/ and Apple's trademark guidelines before shipping.
