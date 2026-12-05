const active = new WeakMap();

export async function withAgentThinking(region, status, work, {lock = true} = {}) {
  let state = active.get(status);
  if (!state) {
    state = {count: 0, inert: region.inert, busy: region.getAttribute("aria-busy")};
    active.set(status, state);
    const label = document.createElement("span");
    const progress = document.createElement("progress");
    progress.className = "progress";
    progress.setAttribute("aria-label", "Agent activity");
    status.replaceChildren(label, progress);
    status.hidden = false;
    requestAnimationFrame(() => requestAnimationFrame(() => {
      label.textContent = "Agent is thinking…";
    }));
    region.setAttribute("aria-busy", "true");
    if (lock) region.inert = true;
  }
  state.count++;
  const feedback = new Promise((resolve) => setTimeout(resolve, 1500));
  try {
    return await work();
  } finally {
    await feedback;
    if (--state.count === 0) {
      active.delete(status);
      status.hidden = true;
      status.replaceChildren();
      region.inert = state.inert;
      if (state.busy === null) region.removeAttribute("aria-busy");
      else region.setAttribute("aria-busy", state.busy);
    }
  }
}
