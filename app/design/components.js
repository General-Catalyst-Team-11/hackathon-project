export function mountTabs(root) {
  const list = root.querySelector(".tabs-list");
  const tabs = [...list.querySelectorAll('[role="tab"]')];
  const panels = new Map([...root.querySelectorAll('[role="tabpanel"]')].map((panel) => [panel.id, panel]));

  function select(tab, focus = false) {
    for (const item of tabs) {
      const active = item === tab;
      item.setAttribute("aria-selected", active);
      item.tabIndex = active ? 0 : -1;
      panels.get(item.getAttribute("aria-controls")).hidden = !active;
    }
    if (focus) tab.focus();
  }

  for (const tab of tabs) tab.addEventListener("click", () => select(tab));
  list.addEventListener("keydown", (event) => {
    const i = tabs.indexOf(event.target);
    if (i < 0 || event.altKey || event.ctrlKey || event.metaKey) return;
    const rtl = getComputedStyle(list).direction === "rtl";
    const previous = rtl ? "ArrowRight" : "ArrowLeft";
    const next = rtl ? "ArrowLeft" : "ArrowRight";
    let target;
    if (event.key === previous) target = (i + tabs.length - 1) % tabs.length;
    if (event.key === next) target = (i + 1) % tabs.length;
    if (event.key === "Home") target = 0;
    if (event.key === "End") target = tabs.length - 1;
    if (target === undefined) return;
    event.preventDefault();
    select(tabs[target], true);
  });
  select(tabs.find((tab) => tab.getAttribute("aria-selected") === "true") ?? tabs[0]);
}

export function mountTooltip(root) {
  const trigger = root.querySelector(".tooltip-trigger");
  const content = root.querySelector('[role="tooltip"]');
  let hovered = false, focused = false, dismissed = false;
  function render() {
    if (!hovered && !focused) dismissed = false;
    content.hidden = dismissed || (!hovered && !focused);
  }
  root.addEventListener("pointerenter", (event) => {
    hovered = event.pointerType !== "touch";
    render();
  });
  root.addEventListener("pointerleave", () => { hovered = false; render(); });
  trigger.addEventListener("focus", () => { focused = true; render(); });
  trigger.addEventListener("blur", () => { focused = false; render(); });
  root.ownerDocument.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !content.hidden) { dismissed = true; render(); }
  });
}
