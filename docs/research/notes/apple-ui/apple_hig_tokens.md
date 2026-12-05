# Apple HIG as implementable web design tokens (current as of December 2026)

Method note: Apple's HIG pages are client-rendered, so plain page fetches return only titles. Primary HIG content below was extracted from Apple's own JSON data endpoints behind each HIG page (`https://developer.apple.com/tutorials/data/design/human-interface-guidelines/<page>.json`), fetched 2026-12-05. The human-readable URLs are cited. Color swatch values come from the alt text Apple attaches to each swatch in the HIG Color specification tables (for example "R-0,G-136,B-255"). Hex values were converted from those RGB triplets. Contrast ratios in Inferences were computed locally with the WCAG 2.x relative luminance formula.

HIG change logs relevant to "what changed in 2025/2026":
- Color: June 9, 2025 "Updated system color values, and added guidance for Liquid Glass"; December 16, 2025 "Updated guidance for Liquid Glass." — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)
- Materials: June 9, 2025 "Added guidance for Liquid Glass"; September 9, 2025 "Updated guidance for Liquid Glass." — [HIG Materials](https://developer.apple.com/design/human-interface-guidelines/materials)
- Typography: March 7, 2025 "Expanded guidance for Dynamic Type"; December 16, 2025 "Added emphasized weights to the Dynamic Type style specifications for each platform." — [HIG Typography](https://developer.apple.com/design/human-interface-guidelines/typography)
- Layout: June 9, 2025 "Added guidance for Liquid Glass"; September 9, 2026 "Updated guidance to reflect current best practices." — [HIG Layout](https://developer.apple.com/design/human-interface-guidelines/layout)
- Motion: September 9, 2025 "Added guidance for Liquid Glass." — [HIG Motion](https://developer.apple.com/design/human-interface-guidelines/motion)

## 1. Principles: hierarchy, harmony, consistency; Liquid Glass; when to avoid translucency

### Takeaway
The 2025 design system (iOS 26 / macOS 26) is framed around hierarchy, harmony and consistency: a translucent "Liquid Glass" functional layer for controls and navigation floats above an opaque content layer, and Apple explicitly says not to put Liquid Glass in the content layer. For a clinical web app, the implementable rule is: solid, high-contrast surfaces for all clinical content; translucency (if any) only on a small number of floating chrome elements, with a solid fallback for Reduce Transparency / Increase Contrast.

### Cited Findings
- WWDC25 session 356 "Get to know the new design system" states three principles. Hierarchy: "Instead of relying on decoration, hierarchy should be expressed through layout and grouping." Harmony: "It's important that your own visual design language and interface elements harmonize with Liquid Glass." Consistency: "Components should always support the same set of core interactions." — [WWDC25 #356](https://developer.apple.com/videos/play/wwdc2025/356)
- Secondary confirmation that Apple framed the redesign as "hierarchy, harmony, and consistency" (Billy Sorrentino at Platforms State of the Union). — [TechRepublic](https://www.techrepublic.com/article/news-apple-platforms-state-union-2025/)
- "Liquid Glass forms a distinct functional layer for controls and navigation elements — like tab bars and sidebars — that floats above the content layer." — [HIG Materials](https://developer.apple.com/design/human-interface-guidelines/materials)
- "Don't use Liquid Glass in the content layer ... including it in the content layer can result in unnecessary complexity and a confusing visual hierarchy. Instead, use standard materials for elements in the content layer, such as app backgrounds." Exception: transient controls like sliders and toggles take on a glass look only while being activated. — [HIG Materials](https://developer.apple.com/design/human-interface-guidelines/materials)
- "Use Liquid Glass effects sparingly ... Limit these effects to the most important functional elements in your app." — [HIG Materials](https://developer.apple.com/design/human-interface-guidelines/materials)
- Two variants: regular ("blurs and adjusts the luminosity of background content to maintain legibility"; use "when components have a significant amount of text, such as alerts, sidebars, or popovers") and clear ("highly translucent", only "for components that appear over visually rich backgrounds" like photos and video). With clear glass over bright content, "consider adding a dark dimming layer of 35% opacity." — [HIG Materials](https://developer.apple.com/design/human-interface-guidelines/materials)
- Standard (non-glass) materials remain for the content layer: iOS/iPadOS provide ultra-thin, thin, regular (default) and thick. "Thicker materials, which are more opaque, can provide better contrast for text and other elements with fine features." Avoid quaternary label on thin and ultraThin materials "because the contrast is too low." — [HIG Materials](https://developer.apple.com/design/human-interface-guidelines/materials)
- "Liquid Glass appears more opaque in larger elements like sidebars to preserve legibility over complex backgrounds." Symbols and text on small glass bars are monochrome by default and flip dark/light with underlying content. — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)
- "Apply color sparingly to the Liquid Glass material ... To emphasize primary actions, apply color to the background rather than to symbols or text ... Refrain from adding color to the background of multiple controls." — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)
- "Make sure ... its default or resting state — like the top of a screen of scrollable content — maintains clear legibility." — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)
- Layout: "Differentiate controls from content ... Instead of applying a solid or semi-opaque background color beneath controls, use a scroll edge effect to visually elevate controls above content." — [HIG Layout](https://developer.apple.com/design/human-interface-guidelines/layout)
- Scroll edge effects: "Soft is the default ... especially on iOS and iPadOS." "Hard is mostly used on macOS. It creates a stronger, more opaque boundary — ideal for interactive text, controls without backgrounds, or pinned table headers." "Apply one scroll edge effect per view." — [WWDC25 #356](https://developer.apple.com/videos/play/wwdc2025/356)
- Modal tasks: "when a task interrupts the main flow, pair Liquid Glass with a dimming layer"; dragged-up sheets become "more opaque." — [WWDC25 #356](https://developer.apple.com/videos/play/wwdc2025/356)
- Older framing (iOS 7 to iOS 18 era) of clarity, deference and depth is not present in the current HIG text I extracted; the current Materials page's opening line is the closest echo: materials "establish visual hierarchy to help people more easily retain a sense of place." — [HIG Materials](https://developer.apple.com/design/human-interface-guidelines/materials)
- Accessibility settings: Reduce Transparency makes the interface more opaque; Increase Contrast adds outlines/borders; using both "eliminates the bleedthrough of the background nearly everywhere, boosts the contrast, and adds borders." On macOS, enabling Increase Contrast forces Reduce Transparency on. — [Six Colors](https://sixcolors.com/post/2025/11/soaping-up-liquid-glass-less-transparency-more-contrast/); [MacRumors](https://www.macrumors.com/how-to/ios-reduce-transparency-liquid-glass-effect/)
- iOS 26.1 added a user-facing Liquid Glass "Clear / Tinted" choice; Tinted increases opacity. — [Engadget](https://www.engadget.com/mobile/smartphones/how-to-adjust-the-liquid-glass-effect-in-ios-261-203634681.html)
- HIG Color: "If you define a custom color, make sure to supply light and dark variants, and an increased contrast option for each variant." — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)

### Inferences
- Web mapping: content layer = opaque `--bg-*` surfaces (no `backdrop-filter`). Chrome layer (top bar, bottom action bar, floating toolbar) may use `backdrop-filter: blur(20px) saturate(180%)` over a semi-opaque tint (for example `rgb(255 255 255 / 0.72)` light, `rgb(28 28 30 / 0.72)` dark) [values are an inspired approximation, not Apple-published].
- Gate translucency: `@media (prefers-reduced-transparency: reduce)` and `@media (prefers-contrast: more)` should swap glass to a fully opaque surface plus a 1px `--separator-opaque` border. `@supports not (backdrop-filter: blur(1px))` should fall back to opaque.
- For a clinical app, put vitals, results, medication lists and alerts only on opaque surfaces; use one prominent (filled accent) action per view, consistent with the "color the background of one primary action" guidance.
- Prefer a "hard" edge (opaque bar plus hairline separator) for pinned table headers on dense desktop data views; a soft gradient-fade edge is acceptable on mobile.

### Gaps
- The exact blur radius, tint opacity and refraction parameters of Liquid Glass are not published; any CSS values are approximations.
- I did not find the HIG's current accessibility page explicitly naming Reduce Transparency in the extracted text; the behavior description relies on press sources ([Six Colors], [MacRumors]).
- I did not verify whether the HIG landing page itself still uses the words "hierarchy, harmony, consistency"; the citation is the WWDC25 session.

## 2. Typography: Dynamic Type sizes, macOS styles, tracking, web font stack, SF Pro licensing

### Takeaway
Use the iOS "Large (default)" Dynamic Type table as the web type scale (17/22 body), with negative tracking from Apple's SF Pro tracking table, delivered via the `-apple-system, system-ui` stack. Do not self-host SF Pro: its license restricts it to mock-ups for Apple-platform software and forbids embedding.

### Cited Findings
- iOS/iPadOS Dynamic Type, "Large (default)" (style | weight | size pt | leading pt | emphasized weight), unchanged in values from prior years; emphasized-weight column added December 16, 2025 — [HIG Typography](https://developer.apple.com/design/human-interface-guidelines/typography):

| Style | Weight | Size | Leading | Emphasized |
|---|---|---|---|---|
| Large Title | Regular | 34 | 41 | Bold |
| Title 1 | Regular | 28 | 34 | Bold |
| Title 2 | Regular | 22 | 28 | Bold |
| Title 3 | Regular | 20 | 25 | Semibold |
| Headline | Semibold | 17 | 22 | Semibold |
| Body | Regular | 17 | 22 | Semibold |
| Callout | Regular | 16 | 21 | Semibold |
| Subhead | Regular | 15 | 20 | Semibold |
| Footnote | Regular | 13 | 18 | Semibold |
| Caption 1 | Regular | 12 | 16 | Semibold |
| Caption 2 | Regular | 11 | 13 | Semibold |

- Other iOS steps for user scaling (Body size/leading): xSmall 14/19, Small 15/20, Medium 16/21, Large 17/22, xLarge 19/24, xxLarge 21/26, xxxLarge 23/29, AX1 28/34, AX2 33/40 (accessibility sizes continue to AX5). — [HIG Typography](https://developer.apple.com/design/human-interface-guidelines/typography)
- macOS built-in text styles (macOS has no Dynamic Type) — [HIG Typography](https://developer.apple.com/design/human-interface-guidelines/typography):

| Style | Weight | Size | Line height | Emphasized |
|---|---|---|---|---|
| Large Title | Regular | 26 | 32 | Bold |
| Title 1 | Regular | 22 | 26 | Bold |
| Title 2 | Regular | 17 | 22 | Bold |
| Title 3 | Regular | 15 | 20 | Semibold |
| Headline | Bold | 13 | 16 | Heavy |
| Body | Regular | 13 | 16 | Semibold |
| Callout | Regular | 12 | 15 | Semibold |
| Subheadline | Regular | 11 | 14 | Semibold |
| Footnote | Regular | 10 | 13 | Semibold |
| Caption 1 | Regular | 10 | 13 | Medium |
| Caption 2 | Medium | 10 | 13 | Semibold |

- Default / minimum text sizes: iOS/iPadOS 17 pt / 11 pt; macOS 13 pt / 10 pt. — [HIG Typography](https://developer.apple.com/design/human-interface-guidelines/typography)
- SF Pro tracking (iOS, iPadOS, visionOS; macOS table is identical in the rows checked), size → tracking in 1/1000 em (points): 11 → +6 (+0.06); 12 → 0; 13 → −6 (−0.08); 15 → −16 (−0.23); 16 → −20 (−0.31); 17 → −26 (−0.43); 20 → −23 (−0.45); 22 → −12 (−0.26); 24 → +3 (+0.07); 28 → +14 (+0.38); 34 → +12 (+0.40). "In a running app, the system font dynamically adjusts tracking at every point size." — [HIG Typography](https://developer.apple.com/design/human-interface-guidelines/typography)
- System fonts "support dynamic optical sizes, which merge discrete optical sizes (like Text and Display) and weights into a single, continuous design." — [HIG Typography](https://developer.apple.com/design/human-interface-guidelines/typography)
- "Typography has been refined to strengthen clarity and structure, now bolder and left-aligned to improve readability in key moments like alerts and onboarding." (2025) — [WWDC25 #356](https://developer.apple.com/videos/play/wwdc2025/356)
- Dynamic Type layout rules: stack horizontally adjacent items vertically at large sizes, let rows grow, minimize truncation, reduce columns. — [HIG Typography](https://developer.apple.com/design/human-interface-guidelines/typography); [HIG Layout](https://developer.apple.com/design/human-interface-guidelines/layout)
- SF font license: "THE APPLE SAN FRANCISCO FONT IS TO BE USED SOLELY FOR CREATING MOCK-UPS OF USER INTERFACES TO BE USED IN SOFTWARE PRODUCTS RUNNING ON APPLE'S iOS, OS X OR tvOS OPERATING SYSTEMS" and "You may not embed the Apple Font in any software programs or other products." — [Apple Fonts](https://developer.apple.com/fonts/)
- WebKit introduced `-apple-system` (and later the standard `system-ui` generic) so web content can request the platform system font without shipping it. — [WebKit blog](https://webkit.org/blog/3709/using-the-system-font-in-web-content/) [uncertain: page not re-fetched in this pass; URL from prior knowledge]

### Inferences
- Recommended stack: `font-family: -apple-system, BlinkMacSystemFont, system-ui, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif, "Apple Color Emoji", "Segoe UI Emoji";` On Apple devices this renders SF Pro legally (the OS supplies it); elsewhere it renders the native UI font. Do not use `@font-face` with SF Pro files.
- For a cross-platform look with consistent metrics, Inter is a common open-source substitute [inference; Inter not researched here]. Use `font-optical-sizing: auto` where the font supports it.
- Web tokens (1pt ≈ 1 CSS px at 1x): `--type-large-title: 700 34px/41px` (use emphasized Bold for page titles, matching the bolder 2025 direction), `--type-title1: 28/34`, `--type-title2: 22/28`, `--type-title3: 20/25`, `--type-headline: 600 17/22`, `--type-body: 400 17/22`, `--type-callout: 16/21`, `--type-subhead: 15/20`, `--type-footnote: 13/18`, `--type-caption1: 12/16`, `--type-caption2: 11/13`. Letter-spacing in em: body 17px → `-0.026em`, 15px → `-0.016em`, 13px → `-0.006em`, 22px → `-0.012em`, 28px → `+0.014em`, 34px → `+0.012em`. Note: tracking values are tuned for SF Pro; when the stack falls back to Segoe/Roboto, consider `letter-spacing: normal` via a class or accept slight tightness.
- For dense desktop clinical tables, the macOS scale (13/16 body) is a reasonable "compact density" mode; keep mobile at 17/22. Respect browser zoom by expressing sizes in `rem` (17px = 1.0625rem).
- Use `font-variant-numeric: tabular-nums` for vitals and lab values.

### Gaps
- No Apple-published web font stack exists in the HIG; the stack above is community convention.
- I did not confirm whether any 2025 change altered Large Title weight in navigation bars at the token level; WWDC says "bolder", the HIG table still lists Regular with Bold as the emphasized variant.

## 3. Color: system colors (light/dark/increased contrast), labels, separators, backgrounds, fills

### Takeaway
Apple changed the system accent hues in June 2025 (for example Blue went from #007AFF to #0088FF light). The HIG publishes all four variants (light, dark, increased-contrast light, increased-contrast dark) for 12 hues and 6 grays. Semantic label/background/fill values are not in the HIG; the best published table (iOS 13 era) is secondary and should be treated as approximately current.

### Cited Findings
- HIG warns: "Avoid hard-coding system color values in your app. Documented color values are for your reference during the app design process. The actual color values may fluctuate from release to release." — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)
- System colors (iOS 26 era, updated June 9, 2025). Columns: Default light | Default dark | Increased contrast light | Increased contrast dark — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color):

| Name | Light | Dark | IC light | IC dark |
|---|---|---|---|---|
| red | #FF383C | #FF4245 | #E9152D | #FF6165 |
| orange | #FF8D28 | #FF9230 | #C55300 | #FFA056 |
| yellow | #FFCC00 | #FFD600 | #A16A00 | #FEDF43 |
| green | #34C759 | #30D158 | #008932 | #4AD968 |
| mint | #00C8B3 | #00DAC3 | #008575 | #54DFCB |
| teal | #00C3D0 | #00D2E0 | #008198 | #3BDDEC |
| cyan | #00C0E8 | #3CD3FE | #007EAE | #6DD9FF |
| blue | #0088FF | #0091FF | #1E6EF4 | #5CB8FF |
| indigo | #6155F5 | #6D7CFF | #564ADE | #A7AAFF |
| purple | #CB30E0 | #DB34F2 | #B02FC2 | #EA8DFF |
| pink | #FF2D55 | #FF375F | #E7124D | #FF8AC4 |
| brown | #AC7F5E | #B78A66 | #956D51 | #DBA679 |

- iOS/iPadOS system grays (UIKit) — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color):

| Name | Light | Dark | IC light | IC dark |
|---|---|---|---|---|
| systemGray | #8E8E93 | #8E8E93 | #6C6C70 | #AEAEB2 |
| systemGray2 | #AEAEB2 | #636366 | #8E8E93 | #7C7C80 |
| systemGray3 | #C7C7CC | #48484A | #AEAEB2 | #545456 |
| systemGray4 | #D1D1D6 | #3A3A3C | #BCBCC0 | #444446 |
| systemGray5 | #E5E5EA | #2C2C2E | #D8D8DC | #363638 |
| systemGray6 | #F2F2F7 | #1C1C1E | #EBEBF0 | #242426 |

- Semantic colors (secondary source, captured iOS 13 / Xcode 11 GM; values not re-verified for iOS 26) — [Noah Gilmore](https://noahgilmore.com/blog/dark-mode-uicolor-compatibility):

| Name | Light | Dark |
|---|---|---|
| label | #000000 | #FFFFFF |
| secondaryLabel | rgba(60,60,67,0.60) | rgba(235,235,245,0.60) |
| tertiaryLabel | rgba(60,60,67,0.30) | rgba(235,235,245,0.30) |
| quaternaryLabel | rgba(60,60,67,0.18) | rgba(235,235,245,0.18) |
| placeholderText | rgba(60,60,67,0.30) | rgba(235,235,245,0.30) |
| separator | rgba(60,60,67,0.29) | rgba(84,84,88,0.60) |
| opaqueSeparator | #C6C6C8 | #38383A |
| link | #007AFF | #0984FF |
| systemFill | rgba(120,120,128,0.20) | rgba(120,120,128,0.36) |
| secondarySystemFill | rgba(120,120,128,0.16) | rgba(120,120,128,0.32) |
| tertiarySystemFill | rgba(118,118,128,0.12) | rgba(118,118,128,0.24) |
| quaternarySystemFill | rgba(116,116,128,0.08) | rgba(118,118,128,0.18) |
| systemBackground | #FFFFFF | #000000 |
| secondarySystemBackground | #F2F2F7 | #1C1C1E |
| tertiarySystemBackground | #FFFFFF | #2C2C2E |
| systemGroupedBackground | #F2F2F7 | #000000 |
| secondarySystemGroupedBackground | #FFFFFF | #1C1C1E |
| tertiarySystemGroupedBackground | #F2F2F7 | #2C2C2E |

- Usage rules: grouped backgrounds for grouped table views, otherwise system backgrounds; "Primary for the overall view; Secondary for grouping content or elements within the overall view; Tertiary for grouping content or elements within secondary elements." "Don't use the separator color as a text color, or secondaryLabel color as a background color." — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)
- "Avoid relying solely on color to differentiate between objects, indicate interactivity, or communicate essential information." Red can mean positive in some cultures (Stocks in Chinese uses red for rising). — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)
- Contrast minimums used by Accessibility Inspector (WCAG AA): up to 17 pt all weights 4.5:1; 18 pt 3:1; bold any size 3:1. "If your app doesn't provide this minimum contrast by default, ensure it at least provides a higher contrast color scheme when ... Increase Contrast is turned on." — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)

### Inferences
- Computed WCAG contrast on #FFFFFF (light) of the 2025 defaults: blue #0088FF 3.52:1, red #FF383C 3.57:1, green #34C759 2.22:1, orange #FF8D28 2.31:1, systemGray 3.26:1. On #F2F2F7 they drop further (blue 3.15:1). The increased-contrast light variants all land around 4.5:1 on white (blue #1E6EF4 4.57, red #E9152D 4.56, green #008932 4.54, orange #C55300 4.55, yellow #A16A00 4.59, gray #6C6C70 5.23). Dark defaults on #000000 pass (blue 6.49, red 6.12, green 10.39).
- Therefore for clinical text, links and status labels in light mode, use the increased-contrast light variants as the default text-on-white tokens (for example `--tint-text: #1E6EF4`, `--critical-text: #E9152D`, `--ok-text: #008932`, `--warn-text: #C55300`), and reserve the brighter default hues for fills, icons-with-labels, chart marks and the filled primary button background (white label on #0088FF is ~3.5:1, which only passes for 18px+ or bold text; use semibold 17px labels, or the IC blue for the button fill).
- Clinical status mapping suggestion: critical = red, warning = orange (not yellow; yellow text fails), normal = green, info = blue, neutral/unknown = systemGray. Always pair with an icon and a text label.
- Under `@media (prefers-contrast: more)`, swap every hue to its IC column and replace alpha separators with `opaqueSeparator`.
- `secondaryLabel` light is rgba(60,60,67,0.6), approximately #8A8A8E on white (~3.5:1) [computed estimate]; do not use it for essential clinical values below 18px. Prefer label or a solid #3C3C43-based secondary at higher alpha for metadata that matters.
- Avoid using the full-saturation brand blue as the only accent; Apple's own guidance for colorful content is monochrome controls.

### Gaps
- Apple does not publish label/fill/background values in the HIG; I could not verify whether iOS 26 changed them (for example link color presumably moved with systemBlue, but the iOS 13 table shows #007AFF). Treat the semantic table as [uncertain for iOS 26].
- Increased-contrast variants for label/separator/background were not found.

## 4. Layout and shape: margins, grid, corner radii, concentricity, squircles

### Takeaway
Apple's 2025 shape system has three shape types: fixed radius, capsule (radius = half height) and concentric (child radius = parent radius − padding). Hit targets are 44×44 pt (minimum 28×28). The HIG does not publish a numeric 8 pt grid, a 16/20 pt margin, or card radii; those are convention.

### Cited Findings
- "fixed shapes have a constant corner radius"; "Capsules use a radius that's half the height of the container"; "concentric shapes calculate their radius by subtracting padding from the parent's." Phone layouts: "use a capsule with extra margin to create space near the screen edge." iPad/Mac: "use a concentric shape that aligns with the window edge." Standalone-or-nested elements: "use a concentric shape with a fallback radius." — [WWDC25 #356](https://developer.apple.com/videos/play/wwdc2025/356)
- Capsules in dense desktop environments are "best used for standout actions"; macOS Mini, Small and Medium controls stay rounded rectangles; "Large controls will now use capsule shapes, alongside with the new X-Large size." — [WWDC25 #356](https://developer.apple.com/videos/play/wwdc2025/356)
- "By aligning radii and margins around a shared center, shapes can comfortably nest"; capsule geometry is echoed "in the rounded corners of grouped table views." — [WWDC25 #356](https://developer.apple.com/videos/play/wwdc2025/356)
- Toolbars: "standard buttons, text fields, headers, and footers have corner radii that are concentric with bar corners. If you need to create a custom component, ensure that its corner radius is also concentric with the bar's corners." — [HIG Toolbars](https://developer.apple.com/design/human-interface-guidelines/toolbars)
- Hit region: "a button needs a hit region of at least 44x44 pt." Accessibility table: iOS/iPadOS default control size 44×44 pt, minimum 28×28 pt. — [HIG Buttons](https://developer.apple.com/design/human-interface-guidelines/buttons); [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)
- Hierarchy via layout: "Group related items ... you might use negative space, container shapes, or separator lines"; "use indentation to convey hierarchy"; "Use progressive disclosure." — [HIG Layout](https://developer.apple.com/design/human-interface-guidelines/layout)
- CSS `corner-shape: squircle` (shorthand for `superellipse(2)`) ships in Chrome/Edge 139+ (August 2025); Firefox not supported; Safari status conflicting across sources. Recommended progressive enhancement via `@supports`. — [Squircle.js blog](https://squircle.js.org/blog/squircles-in-css); [Smashing Magazine](https://www.smashingmagazine.com/2026/03/beyond-border-radius-css-corner-shape-property-ui/); [caniuse](https://caniuse.com/mdn-css_properties_corner-shape_squircle); [web-features explorer](https://web-platform-dx.github.io/web-features-explorer/features/corner-shape)

### Inferences
- Spacing tokens (convention, not HIG-published): `--space-1: 4px; --space-2: 8px; --space-3: 12px; --space-4: 16px; --space-5: 20px; --space-6: 24px; --space-8: 32px`. Page gutter 16px on phones, 20px tablet and up [uncertain: UIKit's default readable/layout margins of 16/20 pt are widely cited but were not verified from Apple in this pass].
- Radius tokens: `--radius-control-sm: 8px` (inputs, small buttons, segmented thumb inner), `--radius-card: 16px` (summary cards), `--radius-group: 12px` legacy iOS inset-group look or `24–26px` iOS 26 look [uncertain], `--radius-sheet: 24–34px` top corners [uncertain], `--radius-capsule: 999px`. Derive nested radii with `calc(var(--parent-radius) - var(--parent-padding))` and clamp to a minimum (`max(4px, ...)`) as the "fallback radius."
- Squircle approximation: `border-radius: var(--r); @supports (corner-shape: squircle) { corner-shape: squircle; border-radius: calc(var(--r) * 1.6); }` because a superellipse at the same radius looks tighter [the 1.6 multiplier is an eyeballed approximation; verify visually]. Plain `border-radius` is an acceptable fallback; avoid SVG clip-paths on focusable elements because they clip focus rings.
- Use capsule shape for the single primary CTA on mobile and for status pills; use rounded-rect for dense desktop form controls (mirrors macOS sizing guidance).

### Gaps
- No Apple-published numeric values for grouped-list corner radius, sheet radius or card radius in iOS 26 were found in the HIG text; device-corner-matched values are runtime-derived.
- No explicit "8 pt grid" statement exists in the HIG pages extracted.

## 5. Components: lists, segmented controls, toggles, buttons, sheets, toolbars, progress, badges, summary cards

### Takeaway
The HIG gives behavioral rules (44 pt targets, one or two prominent buttons per view, segmented controls of at most about five segments on iPhone, switches only in list rows, sheets with medium/large detents and Cancel leading / Done trailing) rather than pixel specs. Pixel specs below are mostly inference and should be labeled as such.

### Cited Findings
- Buttons: "use a button that has a prominent visual style for the most likely action ... Keep the number of prominent buttons to one or two per view." "Use style — not size — to visually distinguish the preferred choice." "Always include a press state for a custom button." Roles: normal, primary (accent color), cancel, destructive (system red); "Don't assign the primary role to a button that performs a destructive action." iOS buttons can show an in-button activity indicator with an alternate label ("Checkout" → "Checking out…"). — [HIG Buttons](https://developer.apple.com/design/human-interface-guidelines/buttons)
- Segmented controls: equal-width segments; "no more than about five to seven segments in a wide interface and no more than about five segments on iPhone"; text or images, not mixed; noun labels; use for closely related subviews, use tab bars for separate sections. — [HIG Segmented controls](https://developer.apple.com/design/human-interface-guidelines/segmented-controls)
- Toggles: "Use the switch toggle style only in a list row"; default switch color is green, change it only if necessary; "Outside of a list, use a button that behaves like a toggle, not a switch"; do not rely solely on color for state. — [HIG Toggles](https://developer.apple.com/design/human-interface-guidelines/toggles)
- Lists: persistently highlight the selected row in hierarchical navigation; briefly highlight then show a checkmark for option lists; use a disclosure indicator for drill-in, info button only for more information; keep row text succinct. — [HIG Lists and tables](https://developer.apple.com/design/human-interface-guidelines/lists-and-tables)
- Sheets: two system detents, "large is the height of a fully expanded sheet and medium is about half"; include a grabber in resizable sheets; support swipe to dismiss, confirming if there are unsaved changes; single-view sheets put Cancel on the leading edge and Done on the trailing edge; always pair Done with Cancel or Back; never show Cancel, Done and Back together; one sheet at a time. — [HIG Sheets](https://developer.apple.com/design/human-interface-guidelines/sheets)
- Toolbars: up to three item groups; "keep the title under 15 characters"; don't title windows with your app name; large title collapses to standard title on scroll. — [HIG Toolbars](https://developer.apple.com/design/human-interface-guidelines/toolbars)
- Progress: prefer determinate; keep indicators moving; don't switch between spinner and bar; avoid vague labels like "loading"; allow cancel; switch indeterminate to determinate when duration becomes known. — [HIG Progress indicators](https://developer.apple.com/design/human-interface-guidelines/progress-indicators)

### Inferences
- List row: `min-height: 44px; padding: 11px 16px; font: var(--type-body)`; inset grouped section `margin: 0 16px; border-radius: var(--radius-group); background: var(--bg-grouped-secondary)`; separators are hairlines inset from the leading text edge (`margin-left: 16px`, or 16 + icon width + gap when rows have icons). Section header: footnote or subhead size, `--label-secondary`, 16px leading inset. Rows grow vertically at large text sizes rather than truncating.
- Buttons (iOS-like sizes, community-derived [uncertain]): small 28px tall (capsule), medium 34px, large 50px; variants: filled (accent bg, white label), tinted (accent at ~15% alpha bg, accent label), gray (`--fill-secondary` bg, accent label), plain (no bg, accent label). Ensure each has a 44px hit area via padding or a pseudo-element.
- Segmented control: track `--fill-tertiary`, thumb `--bg-elevated` with a small shadow, height 32px, radius capsule or 8px; implement as `role="radiogroup"` with arrow-key navigation.
- Switch: 51×31px track, green on (`--green`), `role="switch"` with `aria-checked`, only inside list rows; use a toggle-button with `aria-pressed` elsewhere.
- Sheet on web: bottom sheet on mobile with medium (≈50vh) and large (≈ full height minus top inset) snap points and a grabber (36×5px, `--fill-secondary`); centered modal dialog on desktop (macOS sheet behavior), dimmed backdrop, focus trapped, Escape closes; Cancel leading, primary action trailing.
- Badges: small capsule, caption1 semibold, tinted background with IC-variant text for contrast.
- Health "summary card" (Apple Health-inspired pattern [inference, no HIG spec found]): opaque card on grouped background, 16px padding, radius 16px; header row with category icon + label in category color (subhead semibold) and timestamp (footnote, secondary, trailing); large value in title1/large-title weight with unit in subhead secondary; one-line context; whole card is a 44px+ tap target with disclosure chevron. Always show provenance (source, time) for clinical values.

### Gaps
- Exact pixel dimensions of iOS 26 buttons, segmented controls, switches and list rows are not published in the HIG text extracted; the numbers above are conventions from earlier iOS versions and should be marked [uncertain].
- No HIG page for "summary cards" or badges was reviewed in this pass.

## 6. Motion: spring defaults, durations, Reduce Motion

### Takeaway
SwiftUI's modern default animation is a critically damped spring (response 0.55 s, damping fraction 1.0), and the presets smooth/snappy/bouncy default to a 0.5 s perceptual duration. Under Reduce Motion, replace movement with fades and remove automatic or repeating animation.

### Cited Findings
- `Animation.default` is `spring(response: 0.55, dampingFraction: 1.0, blendDuration: 0)` on iOS 17+/macOS 14+; earlier it was `easeInOut`. — [Apple docs: Animation.default](https://developer.apple.com/documentation/swiftui/animation/default)
- `spring(duration: 0.5, bounce: 0.0)`, `smooth(duration: 0.5, extraBounce: 0)` (no bounce), `snappy(duration: 0.5, extraBounce: 0)` ("small amount of bounce"), `bouncy(duration: 0.5, extraBounce: 0)` ("higher amount of bounce"). Bounce 0 is critically damped, positive up to 1.0 is bouncier, negative is overdamped. — [Apple docs: spring(duration:bounce:)](https://developer.apple.com/documentation/swiftui/animation/spring(duration:bounce:blendduration:)); [smooth](https://developer.apple.com/documentation/swiftui/animation/smooth(duration:extrabounce:)); [snappy](https://developer.apple.com/documentation/swiftui/animation/snappy(duration:extrabounce:)); [bouncy](https://developer.apple.com/documentation/swiftui/animation/bouncy(duration:extrabounce:)); [Spring init](https://developer.apple.com/documentation/swiftui/spring/init(duration:bounce:))
- Exact bounce amounts for snappy and bouncy presets are not stated in docs; a third-party claim of dampingFraction 0.825 for the legacy spring default conflicts with Apple's 1.0 for `.default`. — [Medium (secondary)](https://medium.com/@amosgyamfi/learning-swiftui-spring-animations-the-basics-and-beyond-4fb032212487)
- HIG: "Add motion purposefully"; "Make motion optional"; "generally avoid adding motion to UI interactions that occur frequently"; "Let people cancel motion"; Liquid Glass motion is more emphatic with touch and more subdued with trackpad. — [HIG Motion](https://developer.apple.com/design/human-interface-guidelines/motion)
- Reduce Motion: reduce "automatic and repetitive animations, including zooming, scaling, and peripheral motion", and replace x/y/z transitions with fades. — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)

### Inferences
- CSS: native springs are approximated with `linear()` easing. Tokens: `--dur-fast: 200ms` (press states, toggles), `--dur-base: 350ms` (sheet/expand), `--dur-slow: 500ms` (page-level). `--ease-smooth: cubic-bezier(0.25, 0.1, 0.25, 1)` as a no-bounce fallback; for snappy, a `linear()` curve generated from a spring with ~0.15 bounce [values are approximations].
- `@media (prefers-reduced-motion: reduce) { * { animation-duration: 0.01ms; transition-property: opacity, background-color, color; } }` and replace slide-in sheets with fade.
- No bouncy motion on clinical alerts; reserve motion for state change confirmation.

### Gaps
- Internal parameters of `.snappy` and `.bouncy` bounce values are unpublished.

## 7. Icons: SF Symbols licensing and open-source alternatives

### Takeaway
SF Symbols cannot be used as icons on a web app: Apple treats them as system-provided images under the Xcode/SDK license and prohibits trademark-like uses. The closest open-source match for SF Symbols "regular" weight at body size is Heroicons outline (1.5 stroke on 24 grid) or Phosphor "regular"/"light"; Lucide and Tabler default to a heavier 2px stroke but are adjustable.

### Cited Findings
- HIG: understand "the terms and conditions for using SF Symbols, including the prohibition against using symbols — or images that are confusingly similar — in app icons, logos, or any other trademarked use." — [HIG SF Symbols](https://developer.apple.com/design/human-interface-guidelines/sf-symbols)
- SF Symbols are "system-provided images as defined in the Xcode and Apple SDKs license agreements"; developer forum consensus is that web use is not permitted. — [Apple Developer Forums 650900](https://developer.apple.com/forums/thread/650900); [Forums 739742](https://developer.apple.com/forums/thread/739742); [Forums 757407](https://developer.apple.com/forums/thread/757407) (secondary; not the license text itself)
- SF Symbols: nine weights ultralight to black matching SF font weights; three scales (small, medium default, large) relative to SF cap height. — [HIG SF Symbols](https://developer.apple.com/design/human-interface-guidelines/sf-symbols)
- Verified SVG source defaults: Heroicons v2.2.0 outline 24px `stroke-width="1.5"`, round caps/joins; Tabler v3.24.0 outline 24px `stroke-width="2"`, round; Lucide v0.460.0 24px `stroke-width="2"`, round, ISC license. — [Heroicons heart.svg](https://unpkg.com/heroicons@2.2.0/24/outline/heart.svg); [Tabler heart.svg](https://unpkg.com/@tabler/icons@3.24.0/icons/outline/heart.svg); [Lucide heart.svg](https://unpkg.com/lucide-static@0.460.0/icons/heart.svg)
- Phosphor offers six weights: thin, light, regular, bold, fill, duotone. — [Phosphor web README](https://github.com/phosphor-icons/web)

### Inferences
- Best weight-matching: SF Symbols at regular weight with 17pt text has a stroke near 1.5px at 20–24px icon size [visual estimate]. Heroicons outline (1.5) matches out of the box; Lucide/Tabler match when set to `stroke-width: 1.5` (they scale strokes via CSS); Phosphor gives the most SF-like multi-weight system (light ≈ SF light, regular ≈ SF regular/medium, bold ≈ SF semibold, fill for selected tab states).
- Pick Lucide (stroke 1.5–1.75) for breadth of medical/health glyphs, or Phosphor for weight-matching to text weight (map `--type-headline` semibold rows to Phosphor bold). Size icons in `em` so they scale with text, mirroring Dynamic Type symbol scaling. Do not trace or recreate SF Symbols ("confusingly similar" prohibition).

### Gaps
- The full SF Symbols license text was not retrieved directly; rely on the HIG statement plus forum consensus.
- Medical glyph coverage of each library was not compared.

## 8. Trade dress: staying "inspired by" rather than imitating

### Takeaway
Avoid Apple marks, SF fonts/symbols as shipped assets, and pixel-exact reproductions of system chrome; borrow principles (hierarchy via grouping, semantic color, opaque content, one prominent action) and open-licensed substitutes instead.

### Cited Findings
- SF fonts may only be used for mock-ups of Apple-platform software and may not be embedded. — [Apple Fonts](https://developer.apple.com/fonts/)
- SF Symbols and "confusingly similar" images are barred from logos and trademarked uses. — [HIG SF Symbols](https://developer.apple.com/design/human-interface-guidelines/sf-symbols)
- HIG Color illustrates Apple's own branding cues (art tinted to the six-color Apple logo), which indicates the brand associations Apple controls. — [HIG Color](https://developer.apple.com/design/human-interface-guidelines/color)

### Inferences
- Do not use: the Apple logo or six-color stripes, product names (iPhone, Apple Health, Apple Watch, Liquid Glass, Health app activity ring visuals), SF Pro/SF Symbols files, the Health app's heart-on-white icon, exact iOS status bar/Dynamic Island/home indicator chrome in a web page, and screenshots of Apple UI.
- Do: use your own app name and mark, an independent accent color (avoid #0088FF/#007AFF as the sole brand hue; for example a deeper clinical teal or blue with its own IC variant), open-source icons, the system font via the CSS stack (OS-supplied, not shipped), and describe the design as "inspired by platform conventions" without Apple's name in product copy.
- Do not label translucent bars "Liquid Glass" in the UI or marketing.

### Gaps
- No legal review; I did not research Apple trademark guidelines (apple.com/legal/intellectual-property/guidelinesfor3rdparties.html) in this pass. Recommend checking that page before public demo materials.
