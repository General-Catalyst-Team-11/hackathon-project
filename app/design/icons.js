// Clinical design language: icons. Original 24px stroke glyphs drawn for this project (not traced from any
// platform symbol set). 1.75 stroke, round caps. Usage: icon("check", "Covered") -> inline SVG string.
// Decorative icons get aria-hidden; pass a label only when the icon is the sole content of a control.

const P = {
  check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
  "check-circle": '<circle cx="12" cy="12" r="9"/><path d="M8 12.3l2.8 2.8L16.2 9.5"/>',
  "check-circle-fill": '<circle cx="12" cy="12" r="10" class="f"/><path d="M7.8 12.3l2.9 2.9 5.6-5.8" stroke="var(--icon-on, #fff)" stroke-width="2.2"/>',
  ring: '<circle cx="12" cy="12" r="9"/>',
  "ring-dashed": '<circle cx="12" cy="12" r="9" stroke-dasharray="3.2 2.6"/><path d="M8.3 12.3l2.6 2.6 4.9-5"/>',
  "dot-fill": '<circle cx="12" cy="12" r="10" class="f"/><path d="M12 7v6M12 16.6v.1" stroke="var(--icon-on, #fff)" stroke-width="2.4"/>',
  dash: '<circle cx="12" cy="12" r="9"/><path d="M8 12h8"/>',
  alert: '<path d="M12 3.8 21.3 19.5H2.7z"/><path d="M12 10v4.2M12 17v.1"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5.5M12 7.8v.1"/>',
  phone: '<path d="M6.6 3.5h2.7l1.5 4.1-2 1.4a12 12 0 0 0 6.2 6.2l1.4-2 4.1 1.5v2.7a2 2 0 0 1-2.1 2A16.6 16.6 0 0 1 4.6 5.6a2 2 0 0 1 2-2.1z"/>',
  play: '<path d="M8 5.5v13l10.5-6.5z"/>',
  stop: '<rect x="6.5" y="6.5" width="11" height="11" rx="2"/>',
  mic: '<rect x="9" y="3.5" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v2.5"/>',
  keyboard: '<rect x="3" y="6.5" width="18" height="11" rx="2"/><path d="M7 10h.1M10.5 10h.1M14 10h.1M17.5 10h.1M8 14h8"/>',
  reset: '<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3"/><path d="M4.5 4.5v4h4"/>',
  "chevron-right": '<path d="M9.5 6l6 6-6 6"/>',
  "chevron-down": '<path d="M6 9.5l6 6 6-6"/>',
  close: '<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>',
  sparkle: '<path d="M12 3.5c.6 4.2 2.3 6 6.5 6.5-4.2.6-5.9 2.3-6.5 6.5-.6-4.2-2.3-5.9-6.5-6.5 4.2-.5 5.9-2.3 6.5-6.5z"/><path d="M18.5 15.5v4M16.5 17.5h4"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.6 2.6 15.4 0 18M12 3c-2.6 2.6-2.6 15.4 0 18"/>',
  doc: '<path d="M7 3.5h7l4 4v13H7z"/><path d="M14 3.5v4h4M9.5 12h6M9.5 15.5h6"/>',
  person: '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20c.8-3.8 3.6-5.5 7-5.5s6.2 1.7 7 5.5"/>',
  sliders: '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',
  speaker: '<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/>',
  quote: '<path d="M6 17c-1.5-3.6 0-8 4-9.5M14 17c-1.5-3.6 0-8 4-9.5"/>',
  shield: '<path d="M12 3.5 19 6v5.5c0 4.4-2.9 7.7-7 9-4.1-1.3-7-4.6-7-9V6z"/><path d="M9 12.2l2.2 2.2 4-4.2"/>',
  arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7.5V12l3 2"/>',
};

export function icon(name, label = "") {
  const body = (P[name] || P.info).replaceAll('class="f"', 'fill="currentColor" stroke="none"');
  const a11y = label ? `role="img" aria-label="${label.replace(/"/g, "&quot;")}"` : 'aria-hidden="true"';
  return `<svg class="icon" viewBox="0 0 24 24" ${a11y}>${body}</svg>`;
}

export const iconNames = Object.keys(P);

// State vocabulary shared by every screen: icon + word + colour (never colour alone).
export const STATES = {
  not_yet: { icon: "ring", word: "Not yet discussed", badge: "" },
  next: { icon: "ring", word: "Next to discuss", badge: "suggested" },
  suggested: { icon: "ring-dashed", word: "Suggested by AI, quote verified", badge: "suggested" },
  needs_review: { icon: "dot-fill", word: "Needs your review", badge: "review" },
  confirmed: { icon: "check-circle-fill", word: "Confirmed by nurse", badge: "confirmed" },
  not_discussed: { icon: "dash", word: "Not discussed", badge: "" },
};
