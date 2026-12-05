import functools
import http.server
import json
import shutil
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path

from app.portal import flow
from app.portal.server import Handler, Portal
from engine import extract, pipeline
from med_engine.run import run as run_medication


ROOT = Path(__file__).resolve().parents[1]
CHROME = shutil.which("google-chrome") or shutil.which("chromium")
SMOKE = """
<script>
const stage = document.querySelector("#stage");
document.documentElement.style.forcedColorAdjust = "none";
const assert = (condition, message) => { if (!condition) throw Error(message); };
const observer = new MutationObserver(() => {
  if (stage.hidden || !stage.textContent.trim()) return;
  observer.disconnect();
  try {
    assert(document.querySelector(".app-bar .synthetic-indicator").textContent === "Synthetic data", "header synthetic label");
    assert(!/synthetic/i.test(document.querySelector("main").textContent), "no repeated synthetic labels");
    assert(getComputedStyle(document.body).getPropertyValue("--bg-page").trim(), "shared design tokens");
    assert(matchMedia("(prefers-color-scheme: dark)").matches, "dark browser preference");
    assert(matchMedia("(prefers-contrast: more)").matches, "high contrast browser preference");
    const contrastProbe = document.createElement("span");
    contrastProbe.style.color = "var(--label-2)";
    document.body.append(contrastProbe);
    assert(getComputedStyle(contrastProbe).color === "rgb(60, 60, 67)", "light high-contrast palette");
    contrastProbe.remove();
    assert(getComputedStyle(document.body).backgroundColor === "rgb(242, 242, 247)", "light timeline");
    assert(stage.querySelectorAll(".lane").length === 3, "three risk lanes");
    assert(getComputedStyle(document.querySelector("#day4")).minHeight === "44px", "shared control target");
    assert(stage.querySelector(".finding .badge.critical").textContent === "High", "high severity keeps its clinical label");
    assert(stage.querySelector(".review-status.badge.review .icon"), "pending review uses shared icon");
    assert(stage.querySelector(".medication blockquote").textContent.startsWith("Atorvastatin"), "evidence quote");
    assert(stage.textContent.includes("10/01/2023 to 09/30/2025"), "CMS outcome period");
    assert(stage.textContent.includes("Public record (Mimilabs, real CMS data)"), "plain CMS label");
    assert(!/4pq5-n9py|fykj-qjee|, processed|\.csv/.test(stage.textContent), "no technical source labels");
    assert(stage.textContent.includes("Infections requiring hospitalization (info only)"), "HAI information label");
    assert(stage.querySelectorAll(".facility-card").length === 3, "planned facility and two alternatives");
    assert(stage.querySelector(".task").textContent.includes("Engine status: open"), "discharge task status");
    assert(!stage.querySelector(".task").textContent.includes("158"), "no day 4 evidence at discharge");
    assert(!stage.querySelector(".task").textContent.includes("Lisinopril on hold."), "no admission evidence at discharge");
    assert(stage.textContent.includes("2.9 miles from Astoria"), "planned facility distance");
    assert(stage.textContent.includes("1.7 miles from Astoria"), "Queens Boulevard distance");
    assert(stage.textContent.includes("0.6 miles from the patient's home"), "New York Center distance");
    const facilityA = stage.querySelector('[data-placement="335472"]');
    const facilityB = stage.querySelector('[data-placement="335791"]');
    assert(facilityA.getBoundingClientRect().height >= 44, `placement target: ${facilityA.getBoundingClientRect().height}px`);
    facilityA.click();
    facilityA.click();
    assert(facilityA.getAttribute("aria-pressed") === "false", "can clear placement choice");
    facilityA.click();
    facilityB.click();
    assert(facilityA.getAttribute("aria-pressed") === "false", "replaces prior placement choice");
    assert(facilityB.getAttribute("aria-pressed") === "true", "placement choice selected");
    assert(stage.querySelector("#placement-record").textContent.includes("Queens Boulevard"), "placement decision record");
    stage.querySelector('[aria-label="Approve M1"]').click();
    document.querySelector('[data-stage="inpatient"]').click();
    assert(stage.querySelector('[aria-label="Approve M1"]').getAttribute("aria-pressed") === "true", "shared stage review");
    stage.querySelector('[aria-label="Dismiss M1"]').click();
    assert(stage.querySelector(".review-status").textContent === "dismissed", "dismissed review");
    assert(stage.querySelector(".review-status .icon"), "dismissed review retains an icon");
    stage.querySelector('[aria-label="Dismiss M1"]').click();
    assert(stage.querySelector(".review-status.badge.review").textContent === "pending", "dismissal can be undone");
    document.querySelector("#day4").click();
    assert(stage.textContent.includes("Step-down blocked: G-1, COM-1, COM-2, COM-3, COM-4") &&
           stage.textContent.includes("Tier 1 remains the allowed setting"), "tier block");
    assert(stage.textContent.includes("Caregiver update missing"), "communication gap");
    assert(stage.textContent.includes("raise bleeding risk"), "medication alert");
    assert(stage.textContent.includes("Engine status: overdue"), "overdue task");
    assert(stage.querySelector(".task").textContent.includes("Lisinopril remains on hold."), "day 4 task evidence");
    stage.querySelector('[data-task="T1"]').click();
    document.querySelector('[data-stage="snf_admission"]').click();
    assert(stage.querySelector(".task").textContent.includes("Engine status: open"), "admission task status");
    assert(stage.querySelector(".task").textContent.includes("The SNF admission orders record the hold without the resume condition."), "admission handoff note");
    assert(stage.querySelector(".task").textContent.includes("Lisinopril on hold."), "admission task evidence");
    assert(!stage.querySelector(".task").textContent.includes("Lisinopril remains on hold."), "no day 4 evidence at admission");
    assert(stage.querySelector('[data-placement="335791"]').getAttribute("aria-pressed") === "true", "choice shared across stages");
    document.querySelector('[data-stage="snf_day4"]').click();
    assert(stage.querySelector('[data-task="T1"]').checked, "task completion recorded");
    assert(stage.textContent.includes("Unknown facility (CCN 999999)"), "unknown CCN remains visible");
    assert(stage.textContent.includes("Unscored: this CCN is not in the facility dataset."), "unknown CCN unscored");
    assert(stage.textContent.includes("Excluded: Special Focus Facility"), "SFF default exclusion");
    const override = stage.querySelector('[data-placement="335744"]');
    assert(override.getBoundingClientRect().height >= 44, "record override target");
    assert(stage.querySelector("[data-clear-override]").getBoundingClientRect().height === 0, "clear override hidden until selected");
    override.click();
    assert(override.getAttribute("aria-pressed") === "false", "cannot override without a reason");
    stage.querySelector("[data-override-reason]").value = "Patient choice";
    override.click();
    assert(override.getAttribute("aria-pressed") === "true", "can record documented override");
    assert(stage.querySelector("#placement-record").textContent.includes("Override reason: Patient choice"), "reason displayed");
    const review = JSON.parse(localStorage.getItem(Object.keys(localStorage)[0]));
    assert(review.overrideReason === "Patient choice", "override reason recorded locally");
    stage.querySelector("[data-override-reason]").value = "Corrected patient choice";
    override.click();
    assert(override.getAttribute("aria-pressed") === "true", "updating reason keeps override selected");
    assert(stage.querySelector("#placement-record").textContent.includes("Override reason: Corrected patient choice"), "corrected reason displayed");
    const updated = JSON.parse(localStorage.getItem(Object.keys(localStorage)[0]));
    assert(updated.placement === "335744" && updated.overrideReason === "Corrected patient choice", "corrected reason recorded locally");
    const clearOverride = stage.querySelector("[data-clear-override]");
    assert(clearOverride.getBoundingClientRect().height >= 44, "clear override target");
    clearOverride.click();
    const cleared = JSON.parse(localStorage.getItem(Object.keys(localStorage)[0]));
    assert(cleared.placement === null && cleared.overrideReason === "", "explicit clear removes override and reason");
    document.body.dataset.appSmoke = "passed";
  } catch (error) {
    document.body.dataset.appSmoke = error.message;
  }
});
observer.observe(stage, { childList: true, attributes: true });
</script>
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


@unittest.skipUnless(CHROME, "Chrome or Chromium is required for the app smoke test")
class AppTest(unittest.TestCase):
    def test_default_hospital_and_snf_evaluation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(ROOT / "app/design", root / "design")
            for asset in ("portal.js", "portal-ui.js", "hospital.js", "snf.js", "portal.css", "hospital.css", "snf.css",
                          "exchange.js", "exchange.css", "snf-market.js", "enlace-icon.png", "enlace-logo.png"):
                shutil.copy(ROOT / "app/portal" / asset, root)
            with Portal(("127.0.0.1", 0), root / "transfers.json") as seed:
                recipients = list(seed.profiles.values())
                ccn = "335791"
                market = seed.snf_market_view(ccn, recipients)
                record = next(p for p in recipients if p["patient_id"] == "SYN-003")
                profile = flow.view(record, ccn)
            profile.update(exchange_patient=flow.persona_view(record)["patient"],
                           receipt={"status": "pending", "offer": "fixture"}, marketplace_receipt=True,
                           can_support="yes", support_reason="Staffing reviewed",
                           criteria_fit="unknown", criteria_reason="No payer reported",
                           needs=[{"need": "Care", "offered": "Available", "verdict": "Fits",
                                   "source": "snf_capabilities_synthetic.csv",
                                   "evidence": [{"quote": "Original text", "source": "DOC-12"}]}],
                           snf_next_actions=[{"kind": "ask_hospital", "title": "Ask the hospital", "reason": "No payer",
                                              "evidence": []}])
            payload = {"profiles": [profile], "snf_market": market,
                       "facilities": [{"ccn": ccn, "name": market["name"]}]}
            hospital_payload = {"profiles": [flow.view(record)], "facilities": payload["facilities"]}
            script = """
<script>
const payload = %s;
const hospitalPayload = %s;
let requested;
let resets = 0;
window.fetch = async (url, options) => {
  if (url.startsWith("/api/portal?")) requested = new URL(url, location.href).searchParams;
  if (options?.body && JSON.parse(options.body).action === "reset-demo") resets++;
  return new Response(JSON.stringify(options?.method === "POST" ? {} :
    requested.get("role") === "hospital" ? hospitalPayload : payload));
};
const hospital = new MutationObserver(() => {
  if (!document.querySelector(".exchange-board")) return;
  hospital.disconnect();
  const reset = document.querySelector(".app-bar #reset-demo.button-outline");
  if (reset?.getClientRects().length && requested.get("role") === "hospital"
      && document.querySelector('[data-exchange-role][value=hospital]').checked) {
    document.body.dataset.hospitalDefault = "passed";
    setTimeout(() => document.querySelector('[data-exchange-role][value=snf]').click(), 0);
  }
});
hospital.observe(document.body, {childList: true, subtree: true});
const ready = new MutationObserver(() => {
  const match = document.querySelector(".snf-market-referral button");
  if (!match) return;
  ready.disconnect();
  document.body.dataset.snfDefault = "landing rendered";
  if (requested.get("role") !== "snf" || requested.get("facility") !== "335791"
      || document.querySelector("#facility").selectedOptions[0].textContent !== payload.snf_market.name
      || !document.querySelector('[data-exchange-role][value=snf]').checked) return;
  const evaluation = new MutationObserver(() => {
    const sections = [...document.querySelectorAll("#profile > details.collapsible")];
    if (!sections.length) return;
    evaluation.disconnect();
    document.body.dataset.snfDefault = "evaluation rendered";
    if (sections.length < 6 || !sections[0].classList.contains("snf-evaluation-needs")
        || sections.some((section, index) => section.open !== (index === 0)
        || section.querySelector("summary").getAttribute("aria-expanded") !== String(index === 0))
        || !document.querySelector(".snf-offer-actions [data-action=reject-transfer]")
        || document.querySelector("#profile").innerText.includes("Findings use verified source quotes.")
        || [...document.querySelectorAll("#workspace .button-default")].filter(el => el.getClientRects().length).length !== 1) {
      document.body.dataset.snfDefault = "invalid evaluation section defaults";
      return;
    }
    const quotes = sections[0].querySelector(".table-cell details");
    quotes.querySelector("summary").click();
    if (!quotes.querySelector("summary svg") && quotes.querySelector("blockquote").textContent === "Original text"
        && quotes.querySelector("figcaption").textContent.trim() === "Chart note"
        && sections[0].innerText.includes("Facility profile")) document.body.dataset.snfDefault = "passed";
    setTimeout(() => {
      const reset = document.querySelector(".app-bar #reset-demo.button-outline");
      if (!reset.getClientRects().length) return;
      window.confirm = () => false;
      reset.click();
      if (resets !== 0) return;
      window.confirm = () => true;
      const refreshed = new MutationObserver(() => {
        if (!document.querySelector("#message").textContent.startsWith("Demo reset.")) return;
        refreshed.disconnect();
        if (resets === 1 && requested.get("role") === "snf" && document.querySelector("#facility").value === "335791"
            && document.querySelector("#patient-sidebar[hidden]")) document.body.dataset.snfReset = "passed";
      });
      refreshed.observe(document.body, {childList: true, subtree: true});
      reset.click();
    }, 0);
  });
  evaluation.observe(document.body, {childList: true, subtree: true});
  setTimeout(() => match.click(), 0);
});
ready.observe(document.body, {childList: true, subtree: true});
</script>
""" % (json.dumps(payload).replace("<", "\\u003c"), json.dumps(hospital_payload).replace("<", "\\u003c"))
            html = (ROOT / "app/portal/index.html").read_text()
            (root / "index.html").write_text(html.replace("</body>", script + "</body>"))
            handler = functools.partial(QuietHandler, directory=root)
            with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                worker = threading.Thread(target=server.serve_forever)
                worker.start()
                try:
                    result = subprocess.run(
                        [CHROME, "--headless", "--no-sandbox", "--disable-dev-shm-usage", "--no-first-run",
                         f"--user-data-dir={root / 'profile'}", "--virtual-time-budget=4500", "--dump-dom",
                         f"http://127.0.0.1:{server.server_port}/"],
                        check=True, capture_output=True, text=True, timeout=30,
                    )
                finally:
                    server.shutdown()
                    worker.join()
        body_tag = next((line for line in result.stdout.splitlines() if line.startswith("<body")), "")
        self.assertIn('data-hospital-default="passed"', body_tag)
        self.assertIn('data-snf-default="passed"', body_tag)
        self.assertIn('data-snf-reset="passed"', body_tag)

    def test_transfer_review_sheet_shows_staffing_release(self):
        profile = flow.create("SYN-001", "Test fixture")
        ccn = "335472"
        profile.update(assigned=ccn, receipt={"status": "pending", "offer": "fixture"})
        task = next(item for item in profile["assessment"]["findings"]["tasks"] if item["status"] == "open" and item["evidence"])
        Handler.update_exchange_plan(profile, "update-plan", {
            "key": flow.task_key(task), "version": flow.task_version(task),
            "previous": task["description"], "note": "Confirm the monitoring owner at handoff.",
        })
        payload = {"profiles": [flow.view(profile, ccn)],
                   "facilities": [{"ccn": ccn, "name": "Central Queens Rehab & Nursing Center"}]}
        hospital_payload = {**payload, "profiles": [flow.view(profile)]}
        snf_profile, = payload["profiles"]
        payload["profiles"] = [{**snf_profile, "id": "low-fit", "marketplace_receipt": True,
                                "receiving_fit": {"score": 0, "reasons": []}},
                               snf_profile,
                               *[{**snf_profile, "id": status, "receipt": {"status": status, "plan": plan}}
                                 for status, plan in [("provisional", {"status": "draft"}),
                                                      ("accepted", {"status": "approved"}),
                                                      ("withdrawn", None)]]]
        match = next(item for item in profile["assessment"]["recommendations"] if item["ccn"] == ccn)
        self.assertTrue(any(item["source"].startswith("CMS 4pq5-n9py") for item in match["evidence"]))
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            shutil.copytree(ROOT / "app/design", root / "design")
            for file in ("portal.js", "portal-ui.js", "hospital.js", "snf.js", "portal.css", "hospital.css", "snf.css",
                         "exchange.js", "exchange.css", "snf-market.js"):
                shutil.copy(ROOT / "app/portal" / file, root)
            html = (ROOT / "app/portal/index.html").read_text()
            script = """
<script>
const payload = %s;
const hospitalPayload = %s;
const release = %s;
const rejectError = "Enter a reason for rejecting the transfer. Use up to 2,000 characters.";
window.fetch = async (url, options) => {
  if (options?.body && JSON.parse(options.body).action === "reject-transfer") {
    return new Response(JSON.stringify({error: rejectError}), {status: 400});
  }
  if (options?.body && JSON.parse(options.body).action === "draft-plan") {
    await new Promise(resolve => setTimeout(resolve, 100));
    return new Response(JSON.stringify({receipt: {draft_plan: {reasoning_steps: [
      {step: "Review referral", detail: "Compare documented needs."},
      {step: "Review staffing", detail: "Check available staffing."}
    ]}}}));
  }
  if (url !== "/api/portal/epic-refresh") {
    return new Response(JSON.stringify(url.includes("role=snf") ? payload : hospitalPayload));
  }
  const checks = ["extraction", "medication", "interactions", "monitoring", "facility", "ranking"];
  const events = checks.flatMap(step => [{step, status: "running"}, {step, status: "done"}]);
  events.push({id: hospitalPayload.profiles[0].id});
  return new Response(events.map(event => JSON.stringify(event) + "\\n").join(""));
};
let step = 0;
document.documentElement.style.forcedColorAdjust = "none";
let refreshStart, refreshInProgress;
const observer = new MutationObserver(() => {
  if (step === 0 && document.querySelector("[data-open]")) {
    const feed = document.querySelector(".feed");
    const board = document.querySelector(".discharge-board");
    const contrastProbe = document.createElement("span");
    contrastProbe.style.color = "var(--label-2)";
    document.body.append(contrastProbe);
    const contrastColor = getComputedStyle(contrastProbe).color;
    contrastProbe.remove();
    if (matchMedia("(prefers-color-scheme: dark)").matches
        && matchMedia("(prefers-contrast: more)").matches && contrastColor === "rgb(60, 60, 67)"
        && getComputedStyle(document.body).backgroundColor === "rgb(242, 242, 247)"
        && getComputedStyle(board).backgroundColor === "rgb(255, 255, 255)"
        && feed?.querySelector("[data-action=epic]") && feed.nextElementSibling?.contains(board)
        && !document.querySelector("[data-action=transfer-profiles]")
        && document.querySelector("[data-role=snf]")) {
      document.body.dataset.landingSmoke = "passed";
    }
    const sections = [...board.querySelectorAll(":scope > details")];
    const statuses = ["needs_new_discharge", "awaiting_snf_placement", "tasks_pending_from_snf_nurse", "placed_in_snf"];
    if (sections.length === statuses.length && sections.every((section, i) => section.classList.contains(statuses[i]))) {
      sections[2].querySelector("summary").click();
      document.body.dataset.statusOrder = "passed";
    }
    step = -1;
    refreshStart = performance.now();
    const button = feed.querySelector("[data-action=epic]");
    button.click();
    setTimeout(() => {
      const bar = document.querySelector("#refresh-checks progress");
      refreshInProgress = button.disabled && bar?.value > 0 && bar.value < bar.max;
    }, 1500);
  } else if (step === -1 && document.querySelector("#profile")) {
    const bar = document.querySelector("#refresh-checks progress");
    if (refreshInProgress && bar && bar.value === bar.max && performance.now() - refreshStart >= 4900) {
      document.body.dataset.refreshSmoke = "passed";
    }
    const sidebar = document.querySelector("#patient-sidebar:not([hidden])");
    const board = document.querySelector(".discharge-board");
    const selected = board?.querySelector('[data-open][aria-current="true"]');
    if (sidebar?.contains(document.querySelector("#profile")) && selected
        && !board.querySelector(".tasks_pending_from_snf_nurse").open
        && sidebar.querySelector(".patient-summary > summary")) {
      document.body.dataset.sidebarSmoke = "passed";
    }
    step = -2;
    setTimeout(() => {
      document.querySelector("[data-action=close-sidebar]").click();
      if (document.querySelector("#patient-sidebar[hidden]") && !document.querySelector("[data-open][aria-current]")) {
        document.body.dataset.sidebarClose = "passed";
      }
      step = 1;
      document.querySelector("[data-role=snf]").click();
    }, 0);
  } else if (step === 1 && document.querySelector("#facility")) {
    step++;
    setTimeout(() => {
      const facility = document.querySelector("#facility");
      facility.value = payload.facilities[0].ccn;
      facility.dispatchEvent(new Event("change", {bubbles: true}));
    }, 0);
  } else if (step === 2 && !document.querySelector("#workspace").inert
      && document.querySelector("#facility").value === payload.facilities[0].ccn
      && document.querySelector("[data-open]")) {
    const board = document.querySelector(".receiving-board");
    const sections = [...board.querySelectorAll(":scope > details")];
    const keys = ["needs-review", "awaiting-approval", "admitted", "closed"];
    if (sections.length === keys.length && sections.every((section, i) => section.classList.contains(keys[i]))
        && getComputedStyle(board).backgroundColor === "rgb(255, 255, 255)"
        && sections[0].querySelector("[data-open]").dataset.open === hospitalPayload.profiles[0].id
        && sections[1].querySelector("[data-open=provisional]")
        && sections[2].querySelector("[data-open=accepted]")
        && sections[3].querySelector("[data-open=withdrawn]")) {
      document.body.dataset.snfBoard = "passed";
    }
    sections[3].querySelector("summary").click();
    step++;
    setTimeout(() => document.querySelector("[data-open]").click(), 0);
  } else if (step === 3 && document.querySelector("[data-action=review-transfer]")) {
    const board = document.querySelector(".receiving-board");
    const sidebar = document.querySelector("#patient-sidebar:not([hidden])");
    if (sidebar?.contains(document.querySelector("#profile"))
        && board.querySelector('[data-open][aria-current="true"]')?.getAttribute("aria-controls") === "patient-sidebar"
        && !board.querySelector(".closed").open
        && document.querySelectorAll("#workspace .button-default").length === 1) {
      document.body.dataset.snfSidebar = "passed";
    }
    const disclosure = document.querySelector(".app-bar .synthetic-indicator");
    const rect = disclosure.getBoundingClientRect();
    if (disclosure.textContent === "Synthetic data"
        && disclosure.contains(document.elementFromPoint(rect.x + rect.width / 2, rect.y + rect.height / 2))
        && !/synthetic/i.test(document.querySelector("main").textContent)) {
      document.body.dataset.snfDisclosure = "passed";
    }
    if ([...sidebar.querySelectorAll(".task-card p")].some(item => item.textContent === "Confirm the monitoring owner at handoff.")) {
      document.body.dataset.snfMitigationNote = "passed";
    }
    step = -3;
    setTimeout(() => {
      sidebar.querySelector("[data-action=close-sidebar]").click();
      if (document.querySelector("#patient-sidebar[hidden]") && document.activeElement.matches(".receiving-board [data-open]")) {
        document.body.dataset.snfClose = "passed";
      }
      step = 4;
      document.activeElement.click();
    }, 0);
  } else if (step === 4 && !document.querySelector("#workspace").inert
      && document.querySelector("[data-action=review-transfer]")) {
    step++;
    document.querySelector("[data-action=review-transfer]").click();
    const evidence = [...document.querySelectorAll("#transfer-sheet .src")].find(
      (item) => item.textContent.includes("Public record (Mimilabs, real CMS data)"));
    if (evidence?.textContent.includes(release) && !/Release date not provided|4pq5-n9py|processed/.test(evidence.textContent)) {
      document.body.dataset.staffingSmoke = "passed";
    }
    document.querySelector("#transfer-sheet").close();
    document.querySelector("[data-action=reject-transfer]").click();
  } else if (step === 5 && !document.querySelector("#workspace").inert
      && [document.querySelector("#message"), document.querySelector("#reject-transfer-error")]
        .some(node => node?.textContent === rejectError)) {
    const alert = document.querySelector("#patient-sidebar #reject-transfer-error[role=alert]");
    document.body.dataset.snfRejectError = alert?.textContent === rejectError ? "passed" : "outside sidebar";
    step++;
    document.querySelector("[data-open=low-fit]").click();
  } else if (step === 6 && !document.querySelector("#workspace").inert
      && document.querySelector("[data-action=draft-plan]")) {
    step++;
    document.querySelector("[data-action=draft-plan]").click();
  } else if (step === 7 && !document.querySelector("#snf-thinking").hidden) {
    const workspace = document.querySelector("#workspace");
    const thinking = document.querySelector("#snf-thinking");
    if (workspace.inert && workspace.getAttribute("aria-busy") === "true"
        && thinking.querySelector(".thinking-step[data-step=active]")
        && thinking.textContent.includes("Updating care plan for Central Queens Rehab & Nursing Center using Case Mix Index inference")
        && document.querySelector("#agent-thinking").hidden) {
      document.body.dataset.snfDraftProgress = "passed";
    }
    if (document.body.dataset.snfDraftProgress === "passed") step++;
  } else if (step === 8 && !document.querySelector("#workspace").inert) {
    observer.disconnect();
    if (document.querySelector("#snf-thinking").hidden && document.querySelector("#agent-thinking").hidden) {
      document.body.dataset.snfDraftResolved = "passed";
    }
  }
});
observer.observe(document.body, {childList: true, attributes: true, subtree: true});
</script>
""" % (json.dumps(payload).replace("<", "\\u003c"), json.dumps(hospital_payload).replace("<", "\\u003c"),
       json.dumps(match["periods"]["staffing"].rsplit(" ", 1)[-1]))
            (root / "index.html").write_text(html.replace("</body>", script + "</body>"))
            handler = functools.partial(QuietHandler, directory=root)
            with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                thread = threading.Thread(target=server.serve_forever)
                thread.start()
                try:
                    result = subprocess.run(
                        [CHROME, "--headless", "--no-sandbox", "--disable-dev-shm-usage", "--force-dark-mode", "--force-high-contrast",
                         "--no-first-run", "--window-size=375,900", f"--user-data-dir={root / 'profile'}",
                         "--virtual-time-budget=9000", "--dump-dom", f"http://127.0.0.1:{server.server_port}/?workspace"],
                        check=True, capture_output=True, text=True, timeout=30,
                    )
                finally:
                    server.shutdown()
                    thread.join()
        body_tag = next((line for line in result.stdout.splitlines() if line.startswith("<body")), "")
        self.assertIn('data-staffing-smoke="passed"', body_tag)
        self.assertIn('data-landing-smoke="passed"', body_tag)
        self.assertIn('data-refresh-smoke="passed"', body_tag)
        self.assertIn('data-status-order="passed"', body_tag)
        self.assertIn('data-sidebar-smoke="passed"', body_tag)
        self.assertIn('data-sidebar-close="passed"', body_tag)
        self.assertIn('data-snf-board="passed"', body_tag)
        self.assertIn('data-snf-sidebar="passed"', body_tag)
        self.assertIn('data-snf-close="passed"', body_tag)
        self.assertIn('data-snf-reject-error="passed"', body_tag)
        self.assertIn('data-snf-disclosure="passed"', body_tag)
        self.assertIn('data-snf-mitigation-note="passed"', body_tag)
        self.assertIn('data-snf-draft-progress="passed"', body_tag)
        self.assertIn('data-snf-draft-resolved="passed"', body_tag)

    def exchange_smoke(self, profiles, checks):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            shutil.copytree(ROOT / "app/design", root / "design")
            for file in ("portal.js", "portal-ui.js", "hospital.js", "snf.js", "portal.css", "hospital.css", "snf.css",
                         "exchange.js", "exchange.css", "snf-market.js"):
                shutil.copy(ROOT / "app/portal" / file, root)
            html = (ROOT / "app/portal/index.html").read_text()
            payload = {"profiles": [flow.view(profile) for profile in profiles], "facilities": []}
            personas = flow.persona_view(profiles[0])
            script = """
<script>
window.fetch = async (url) => new Response(JSON.stringify(url.startsWith("/api/personas") ? %s : %s));
let thinkingSince;
const observer = new MutationObserver(() => {
  const workspace = document.querySelector("#workspace");
  const feedback = document.querySelector("#agent-thinking");
  if (!feedback.hidden && workspace.inert && workspace.getAttribute("aria-busy") === "true"
      && feedback.textContent.includes("Agent is thinking…") && feedback.querySelector("progress")
      && !document.querySelector(".exchange-table")) thinkingSince ??= performance.now();
  if (!document.querySelector(".exchange-table")) return;
  observer.disconnect();
  try {
    const assert = (condition, message) => { if (!condition) throw Error(message); };
    assert(thinkingSince !== undefined && performance.now() - thinkingSince >= 1300, "Agent feedback did not precede results");
    assert(feedback.hidden && !workspace.inert && !workspace.hasAttribute("aria-busy"), "Agent feedback did not resolve");
    assert(document.querySelector('.app-bar a[href="/pitch"]'), "Pitch link missing from marketplace header");
    %s
    document.body.dataset.exchangeSmoke = "passed";
  } catch (error) {
    document.body.dataset.exchangeSmoke = error.message;
  }
});
observer.observe(document.body, {childList: true, subtree: true});
</script>
""" % (json.dumps(personas).replace("<", "\\u003c"), json.dumps(payload).replace("<", "\\u003c"), checks)
            (root / "index.html").write_text(html.replace("</body>", script + "</body>"))
            handler = functools.partial(QuietHandler, directory=root)
            with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                thread = threading.Thread(target=server.serve_forever)
                thread.start()
                try:
                    result = subprocess.run(
                        [CHROME, "--headless", "--no-sandbox", "--disable-dev-shm-usage", "--no-first-run",
                         f"--user-data-dir={root / 'profile'}", "--virtual-time-budget=4000", "--dump-dom",
                         f"http://127.0.0.1:{server.server_port}/#patient/SYN-001"],
                        check=True, capture_output=True, text=True, timeout=30,
                    )
                finally:
                    server.shutdown()
                    thread.join()
        body_tag = next((line for line in result.stdout.splitlines() if line.startswith("<body")), "")
        self.assertIn('data-exchange-smoke="passed"', body_tag)

    def test_non_suggested_offer_shows_fit_evidence_before_approval(self):
        profile = flow.create("SYN-001", "Test fixture")
        Handler.update_marketplace(profile, "send-marketplace", {})
        for offer in profile["marketplace"]["offers"].values():
            offer.update(status="provisional", plan={"status": "draft", "adjustments": []})
        self.exchange_smoke([profile], """
    const review = document.querySelector('[data-exchange=approve][data-ccn="335472"]');
    assert(review?.textContent === "Review plan", "expected non-suggested plan");
    const col = review.closest("td").cellIndex;
    const row = [...document.querySelectorAll(".exchange-table tbody tr")]
        .find(row => row.cells[0].textContent === "Fit verdict");
    const hasFit = cell => cell.textContent.includes("bottom quarter of NYC metro")
        && cell.querySelector("blockquote")?.textContent.includes("adjusted_rn_staffing_hours");
    assert(hasFit(row.cells[col]), "missing fit reason or quote in comparison");
    review.click();
    const fit = [...document.querySelectorAll("#exchange-sheet section")].find(section => section.querySelector("h3")?.textContent === "Facility fit");
    assert(fit && hasFit(fit), "missing fit reason or quote in approval sheet");
""")

    def test_marketplace_profile_shows_recorded_snf_amendments(self):
        profile = flow.create("SYN-001", "Test fixture")
        profile.update(assigned="335472", receipt={"status": "accepted", "offer": "fixture", "call_done": True})
        Handler.update_receipt(profile, profile["receipt"], "amend-plan",
                               {"note": "Hospital and SNF will confirm the follow-up owner."})
        self.exchange_smoke([profile], """
    const amendments = [...document.querySelectorAll(".exchange-results .notice")]
      .find(section => section.querySelector("h3")?.textContent === "Care plan amended by SNF");
    assert(amendments?.querySelector("li").textContent === "Hospital and SNF will confirm the follow-up owner.",
      "recorded amendment is missing from placement profile");
""")

    def test_design_gallery_tabs_tooltip_and_dialog(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            shutil.copytree(ROOT / "app/design", root / "design")
            page = root / "design/index.html"
            smoke = """<script type="module">
const first = document.getElementById("tab-facility");
const second = document.getElementById("tab-fit");
first.focus();
first.dispatchEvent(new KeyboardEvent("keydown", {key: "ArrowRight", bubbles: true}));
const tabs = document.activeElement === second && second.getAttribute("aria-selected") === "true" &&
    first.tabIndex === -1 && !document.getElementById("panel-fit").hidden;
const tip = document.getElementById("g-tip");
document.querySelector(".tooltip-trigger").focus();
const opened = !tip.hidden;
document.dispatchEvent(new KeyboardEvent("keydown", {key: "Escape", bubbles: true}));
const tooltip = opened && tip.hidden;
const dialog = document.getElementById("demo-dialog");
const opener = document.getElementById("open-dialog");
opener.focus();
opener.click();
const modal = dialog.matches(":modal") && document.activeElement.textContent === "Close";
dialog.close();
if (tabs && tooltip && modal && document.activeElement === opener) document.body.dataset.gallerySmoke = "passed";
</script>"""
            page.write_text(page.read_text().replace("</body>", smoke + "</body>"))
            handler = functools.partial(QuietHandler, directory=root)
            with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                thread = threading.Thread(target=server.serve_forever)
                thread.start()
                try:
                    result = subprocess.run(
                        [CHROME, "--headless", "--no-sandbox", "--disable-dev-shm-usage",
                         "--no-first-run", f"--user-data-dir={root / 'profile'}", "--virtual-time-budget=3000",
                         "--dump-dom", f"http://127.0.0.1:{server.server_port}/design/"],
                        check=True, capture_output=True, text=True, timeout=30,
                    )
                finally:
                    server.shutdown()
                    thread.join()
        body_tag = next((line for line in result.stdout.splitlines() if line.startswith("<body")), "")
        self.assertIn('data-gallery-smoke="passed"', body_tag)

    def test_review_and_day4_alert(self):
        record = json.loads((ROOT / "data/synthetic/patient_record.json").read_text())
        raw = json.loads((ROOT / "engine/fixtures/SYN-001_raw_extraction.json").read_text())
        day4 = next(stage for stage in record["episode"]["stages"] if stage["stage"] == "snf_day4")
        day4.update(planned_facility={"ccn": "335744"}, facility={"ccn": "999999"})
        _, facts, rejected = extract.clean_facts(record, raw)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            medications = root / "medication.json"
            medications.write_text(json.dumps(run_medication(ROOT / "data/synthetic/patient_record.json")))
            findings = pipeline.run(record, {"facts": facts, "rejected": rejected}, medications)
            shutil.copytree(ROOT / "app", root / "app")
            (root / "engine").mkdir()
            shutil.copy(ROOT / "engine/rules.json", root / "engine")
            (root / "data/synthetic").mkdir(parents=True)
            shutil.copy(ROOT / "data/synthetic/facility_profiles_synthetic.json", root / "data/synthetic")
            out = root / "out/SYN-001"
            out.mkdir(parents=True)
            (out / "findings.json").write_text(json.dumps(findings))
            page = root / "app/index.html"
            page.write_text(page.read_text().replace("</body>", SMOKE + "</body>"))
            handler = functools.partial(QuietHandler, directory=root)
            with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                thread = threading.Thread(target=server.serve_forever)
                thread.start()
                try:
                    result = subprocess.run(
                        [CHROME, "--headless", "--no-sandbox", "--disable-dev-shm-usage", "--force-dark-mode", "--force-high-contrast",
                         "--no-first-run", f"--user-data-dir={root / 'profile'}",
                         "--virtual-time-budget=3000", "--dump-dom",
                         f"http://127.0.0.1:{server.server_port}/app/"],
                        check=True, capture_output=True, text=True, timeout=30,
                    )
                finally:
                    server.shutdown()
                    thread.join()
        body_tag = next((line for line in result.stdout.splitlines() if line.startswith("<body")), "")
        self.assertIn('data-app-smoke="passed"', body_tag)
