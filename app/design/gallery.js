// Reference gallery: fills icons, swatches with live contrast ratios, type scale and state vocabulary.
import {icon, iconNames, STATES} from "./icons.js";
import {mountTabs, mountTooltip} from "./components.js";

const root = document.documentElement;
document.querySelectorAll(".tabs").forEach(mountTabs);
document.querySelectorAll(".tooltip").forEach(mountTooltip);
for (const el of document.querySelectorAll("[data-icon]")) el.innerHTML = icon(el.dataset.icon);
for (const el of document.querySelectorAll(".progress-indicator[data-value]")) el.style.setProperty("--value", el.dataset.value);

// ---- swatches: [token, role, surface token it must pass on, minimum ratio]
const SWATCHES = [
  ["--label", "Primary text", "--bg-page", 4.5],
  ["--label-2", "Metadata, translations", "--bg-surface", 4.5],
  ["--label-3", "Placeholders only", "--bg-surface", 4.5],
  ["--primary", "Links, tinted buttons, focus", "--bg-page", 4.5],
  ["--status-confirmed-ink", "Confirmed text on tint", "--bg-surface", 4.5],
  ["--status-review-ink", "Needs review text on tint", "--bg-surface", 4.5],
  ["--status-critical-ink", "High / error text on tint", "--bg-surface", 4.5],
  ["--status-confirmed", "Confirmed icon", "--bg-surface", 3],
  ["--status-review", "Needs review icon", "--bg-surface", 3],
  ["--status-critical", "High icon", "--bg-surface", 3],
  ["--border-control", "Control borders (non-text)", "--bg-surface", 3],
  ["--on-accent", "Text on filled button", "--accent-fill", 4.5],
];
const probe = document.createElement("span");
probe.hidden = true; document.body.append(probe);
function rgb(token, prop = "color") {
  probe.style[prop] = `var(${token})`;
  const v = getComputedStyle(probe)[prop];
  const m = v.match(/[\d.]+/g).map(Number);
  return m.slice(0, 3);
}
const lum = ([r, g, b]) => [r, g, b].map((c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; })
  .reduce((a, c, i) => a + c * [0.2126, 0.7152, 0.0722][i], 0);
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };

function drawSwatches() {
  const box = document.getElementById("swatches");
  box.innerHTML = SWATCHES.map(([t, role, bg, min]) => {
    const r = ratio(rgb(t), rgb(bg, "backgroundColor"));
    return `<div class="swatch"><div class="chip" data-fg="${t}" data-bg="${bg}">Aa</div><div class="info"><code>${t}</code>
      <span class="t-subhead">${role}</span><span class="ratio ${r < min ? "fail" : ""}">${r.toFixed(2)}:1 on <code>${bg}</code> · needs ${min}:1</span></div></div>`;
  }).join("");
  for (const c of box.querySelectorAll(".chip")) { c.style.color = `var(${c.dataset.fg})`; c.style.background = `var(${c.dataset.bg})`; }
}

// ---- type scale
const TYPE = [["--type-large-title", "Large title", "34 / 41"], ["--type-title1", "Title 1", "28 / 34"], ["--type-title2", "Title 2", "22 / 28"],
  ["--type-title3", "Title 3", "20 / 25"], ["--type-headline", "Headline", "17 / 22 semibold"], ["--type-body", "Body", "17 / 22"],
  ["--type-callout", "Callout", "16 / 21"], ["--type-subhead", "Subhead", "15 / 20"], ["--type-footnote", "Footnote", "13 / 18"],
  ["--type-caption", "Caption · pills only", "12 / 16 semibold"]];
document.getElementById("type-scale").innerHTML = TYPE.map(([t, name, size]) =>
  `<div class="type-row"><code>${t}<br>${size}</code><span data-font="${t}">${name}: Su presión arterial estuvo alta.</span></div>`).join("");
for (const s of document.querySelectorAll("[data-font]")) s.style.font = `var(${s.dataset.font})`;

// ---- state vocabulary
document.getElementById("states").innerHTML = Object.entries(STATES).map(([k, s]) =>
  `<div class="row"><span class="state-swatch" data-state="${k}">${icon(s.icon)}</span><span class="row-main"><span class="row-title block">${s.word}</span><span class="row-sub block"><code>${k}</code></span></span></div>`).join("");
const stateColor = {suggested: "--primary", next: "--primary", needs_review: "--status-review", confirmed: "--status-confirmed"};
for (const s of document.querySelectorAll(".state-swatch")) s.style.color = `var(${stateColor[s.dataset.state] || "--label-2"})`;

// ---- icons
document.getElementById("icons").innerHTML = iconNames.map((n) => `<div>${icon(n)}<span>${n}</span></div>`).join("");

// ---- appearance controls
document.getElementById("theme").addEventListener("change", (e) => {
  e.target.value ? root.setAttribute("data-theme", e.target.value) : root.removeAttribute("data-theme");
  requestAnimationFrame(drawSwatches);
});
for (const [id, attr, val] of [["g-contrast", "data-contrast", "more"], ["g-transparency", "data-transparency", "reduced"], ["g-motion", "data-motion", "reduced"]]) {
  document.getElementById(id).addEventListener("change", (e) => {
    e.target.checked ? root.setAttribute(attr, val) : root.removeAttribute(attr);
    requestAnimationFrame(drawSwatches);
  });
}
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => requestAnimationFrame(drawSwatches));

const sheet = document.getElementById("demo-sheet");
document.getElementById("open-dialog").addEventListener("click", () => document.getElementById("demo-dialog").showModal());
document.getElementById("open-sheet").addEventListener("click", () => sheet.showModal());
sheet.addEventListener("click", (e) => { if (e.target.closest("[data-close]")) sheet.close(); });

drawSwatches();
