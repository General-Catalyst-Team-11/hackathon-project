import {createHospital} from "./hospital.js";
import {createSnf} from "./snf.js";
import {createExchange} from "./exchange.js";
import {icon} from "/design/icons.js";
import {$} from "./portal-ui.js";
import {withAgentThinking} from "/design/agent-thinking.js";

const workspace = new URLSearchParams(location.search).get("workspace");
const defaultFacility = "335791";
const snfLink = workspace !== "" && workspace !== "legacy" && location.hash === "#our-criteria";
let role = snfLink ? "snf" : "hospital", facility = snfLink ? defaultFacility : "", active = null;
let profiles = [], facilities = [], snfProfile = null, snfMarket = null, snfExcluded = [], busy = false;
const activeProfile = () => profiles.find((item) => item.id === active);
const sectionStates = new Map();
const sectionToggle = (section, title, expanded = true, collapsible = false) => {
  const key = `${role}:${section}${collapsible ? `:${active}` : ""}`;
  const open = sectionStates.get(key) ?? expanded;
  return `<details class="${section}${collapsible ? " collapsible card" : ""}" data-section-toggle="${key}" ${open ? "open" : ""}>
    <summary${collapsible ? ` class="collapsible-trigger${section === "snf-offer-actions" ? " button button-default" : ""}" aria-expanded="${open}"` : ""}>${collapsible ? `<span class="chev">${icon("chevron-right")}</span>` : ""}<h2>${title}</h2></summary>`;
};

async function request(url, body) {
  const response = await fetch(url, body ? {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body),
  } : {});
  const result = await response.json();
  if (!response.ok) throw Object.assign(Error(result.error || "The request failed."), {status: response.status});
  return result;
}

async function refresh() {
  const data = await request(`/api/portal?${new URLSearchParams({role, facility})}`);
  ({profiles, facilities} = data);
  snfProfile = data.snf_profile ?? null;
  snfMarket = data.snf_market ?? null;
  snfExcluded = data.snf_excluded ?? [];
  if (active && !profiles.some((item) => item.id === active)) active = null;
  await exchange.load();
}

async function perform(work, loading = "", errorTarget = "", agent = false) {
  if (busy) return;
  busy = true;
  const trigger = document.activeElement?.closest?.("button");
  if (trigger) trigger.dataset.loading = "true";
  $("message").textContent = loading;
  $(errorTarget)?.replaceChildren();
  $("workspace").inert = true;
  $("workspace").setAttribute("aria-busy", "true");
  let failure;
  try {
    const message = await (agent ? withAgentThinking($("workspace"), $("agent-thinking"), work) : work());
    render();
    $("message").replaceChildren(message || "");
    return message;
  } catch (error) {
    failure = error.message;
    if (error.status === 409) {
      try {
        await refresh();
        render();
      } catch {
        failure += " The refresh failed. Refresh the inbox and reopen the profile.";
      }
    }
  } finally {
    if (trigger) delete trigger.dataset.loading;
    $("workspace").inert = false;
    $("workspace").removeAttribute("aria-busy");
    busy = false;
    if (failure) {
      const alert = $(errorTarget);
      (alert ?? $("message")).textContent = failure;
      alert?.scrollIntoView({block: "nearest"});
    }
  }
}

const mutate = (action, args = {}) => request("/api/portal", {action, role, facility, id: active,
  ...views[role].requestFields?.(activeProfile()), ...args});
const facilityName = (ccn) => facilities.find((item) => item.ccn === ccn)?.name ?? ccn;

function render() {
  const view = views[role];
  const previous = view.beforeRender?.();
  for (const section of $("workspace").querySelectorAll("[data-section-toggle]")) {
    sectionStates.set(section.dataset.sectionToggle, section.open);
  }
  const profile = activeProfile();
  for (const button of document.querySelectorAll("[data-role]")) {
    button.setAttribute("aria-pressed", String(button.dataset.role === role));
  }
  const useExchange = exchange.showing();
  $("workspace").innerHTML = useExchange ? exchange.render() : view.render(profile);
  const glance = view.glance?.() ?? "Role preview. No live login.";
  if ($("glance-status").textContent !== glance) $("glance-status").textContent = glance;
  exchange.chrome();
  if (!useExchange) view.afterRender?.(profile, previous);
  else $("refresh-checks").hidden = true;
}

async function switchTo(nextRole, nextFacility = facility || (nextRole === "snf" ? defaultFacility : "")) {
  const previous = {role, facility, active};
  role = nextRole;
  facility = nextFacility;
  active = null;
  try {
    await refresh();
    if (nextRole !== previous.role) views[previous.role].leave?.();
  } catch (error) {
    ({role, facility, active} = previous);
    throw error;
  }
}

const portal = {
  get role() { return role; },
  get legacy() { return exchange.legacy; },
  get active() { return active; },
  set active(id) { active = id; },
  get profiles() { return profiles; },
  get facilities() { return facilities; },
  get facility() { return facility; },
  get snfProfile() { return snfProfile; },
  get snfMarket() { return snfMarket; },
  get snfExcluded() { return snfExcluded; },
  activeProfile, facilityName, mutate, perform, refresh, render, request, sectionToggle, switchTo,
  performAgent: (work, errorTarget) => perform(work, "", errorTarget, true),
};
const views = {hospital: createHospital(portal), snf: createSnf(portal)};
const exchange = createExchange(portal);

$("reset-demo").onclick = () => {
  if (busy || !window.confirm("Reset all demo patients, offers, plans, and facility settings? This cannot be undone.")) return;
  perform(async () => {
    await request("/api/portal", {action: "reset-demo", role: "hospital"});
    active = null;
    exchange.reset();
    Object.values(views).forEach((view) => view.reset());
    await refresh();
    sectionStates.clear();
    $("workspace").replaceChildren();
    return "Demo reset. Sample referrals and facility settings restored.";
  });
};
$("roles").onclick = ({target}) => {
  const next = target.closest("[data-role]")?.dataset.role;
  if (next && next !== role) perform(() => switchTo(next));
};
$("exchange-roles").addEventListener("change", ({target}) => {
  if (target.checked && target.value !== role) perform(() => switchTo(target.value));
});
window.addEventListener("hashchange", async () => {
  if (exchange.legacy) return;
  await (exchange.agentView() ? portal.performAgent(() => exchange.load()) : perform(() => exchange.load()));
  window.scrollTo(0, 0);
  $("workspace").querySelector("h1")?.focus({preventScroll: true});
});
for (const type of ["click", "input", "change"]) {
  $("workspace").addEventListener(type, (event) => {
    if (type !== "click" || !busy) (exchange.showing() ? exchange : views[role]).events[type]?.(event);
  });
}
$("workspace").addEventListener("toggle", ({target}) => {
  if (target.matches("details.collapsible[data-section-toggle]")) {
    target.querySelector(":scope > summary").setAttribute("aria-expanded", String(target.open));
  }
}, true);
for (const view of Object.values(views)) view.mount?.();
exchange.mount();
if (exchange.agentView()) portal.performAgent(refresh);
else perform(refresh);
