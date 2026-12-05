import {icon} from "./icons.js";

const severities = new Map([
  ["high", ["critical", "alert", "High"]],
  ["medium", ["review", "dot-fill", "Medium"]],
  ["low", ["suggested", "ring", "Low"]],
  ["info", ["", "info", "Info"]],
]);
const reviews = new Map([
  ["pending", ["review", "clock"]],
  ["approved", ["confirmed", "check-circle"]],
  ["dismissed", ["", "dash"]],
]);

export function severityPill(severity) {
  const state = severities.get(severity);
  if (!state) return "";
  const [style, glyph, label] = state;
  return `<span class="badge ${style}">${icon(glyph)}${label}</span>`;
}

export function renderReviewStatus(pill, status) {
  const [style, glyph] = reviews.get(status) ?? ["", "info"];
  pill.className = `review-status badge ${style}`;
  pill.innerHTML = icon(glyph);
  pill.append(status ?? "");
}

export function reviewPill(status) {
  const pill = document.createElement("span");
  pill.setAttribute("aria-live", "polite");
  renderReviewStatus(pill, status);
  return pill.outerHTML;
}
