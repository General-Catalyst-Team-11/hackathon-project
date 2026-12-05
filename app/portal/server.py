import argparse
import json
from copy import deepcopy
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

from . import flow, personas
from .agents import hospital_agent, placement_agent, snf_agent


ASSETS = {"/": ("index.html", "text/html"), "/portal.js": ("portal.js", "text/javascript"),
          "/portal.css": ("portal.css", "text/css"),
          "/exchange.js": ("exchange.js", "text/javascript"),
          "/exchange.css": ("exchange.css", "text/css"),
          "/portal-ui.js": ("portal-ui.js", "text/javascript"),
          "/hospital.js": ("hospital.js", "text/javascript"),
          "/hospital.css": ("hospital.css", "text/css"),
          "/snf.js": ("snf.js", "text/javascript"),
          "/snf.css": ("snf.css", "text/css"),
          "/design/tokens.css": ("../design/tokens.css", "text/css"),
          "/design/components.css": ("../design/components.css", "text/css"),
          "/design/icons.js": ("../design/icons.js", "text/javascript"),
          "/design/finding-pills.js": ("../design/finding-pills.js", "text/javascript"),
          **{f"/samples/{pid}-discharge-packet.json":
             (f"samples/{pid}-discharge-packet.json", "application/json")
             for pid in flow.DEMO_PATIENTS if pid not in flow.EXISTING_PACKETS}}

SEED_PLACEMENTS = {
    "SYN-003": "pending", "SYN-004": "provisional", "SYN-005": "accepted",
    "SYN-103": "pending", "SYN-104": "provisional", "SYN-105": "accepted",
    "SYN-106": "pending", "SYN-107": "provisional", "SYN-108": "accepted",
    "SYN-109": "pending", "SYN-110": "pending",
}


class StaleProfile(Exception):
    pass


class Portal(ThreadingHTTPServer):
    def __init__(self, address, store):
        self.store = store
        self.lock = Lock()
        super().__init__(address, Handler)
        try:
            self.profiles = self.load_profiles()
        except Exception:
            self.server_close()
            raise

    def load_profiles(self):
        saved = flow.read(self.store) if self.store.exists() else {}
        profiles = self.seed_profiles(saved)
        if profiles != saved:
            self.save(profiles)
        return profiles

    def seed_profiles(self, saved=None):
        profiles = {}
        by_patient = {}
        for profile in (saved or {}).values():
            by_patient.setdefault(profile["patient_id"], profile)
        for pid in flow.DEMO_PATIENTS:
            profile = by_patient.get(pid)
            if profile is None:
                profile = self.new_profile(pid)
                state = SEED_PLACEMENTS.get(pid)
                if state is not None:
                    Handler.update_marketplace(profile, "send-marketplace", {})
                    ccn, offer = next(iter(profile["marketplace"]["offers"].items()))
                    if state != "pending":
                        Handler.update_marketplace_offer(profile, ccn, offer, "accept-transfer", {
                            "reason": "Simulated receiving nurse review for the demo.",
                        })
                    if state == "accepted":
                        Handler.decide_plan(profile, "approve-plan", {"ccn": ccn, "offer": offer["offer"]})
            profile = {**profile, "reviews": profile.get("reviews") or {}, "completed": profile.get("completed") or {}}
            profiles[profile["id"]] = profile
        return profiles

    @staticmethod
    def new_profile(pid):
        source = "Simulated Epic import" if pid == flow.EPIC_PATIENT else "Bundled demo packet"
        return flow.create(pid, source)

    def save(self, profiles):
        self.store.parent.mkdir(parents=True, exist_ok=True)
        temp = self.store.with_suffix(".tmp")
        temp.write_text(json.dumps(profiles, indent=2))
        temp.replace(self.store)


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, payload, content_type="application/json"):
        if content_type == "application/json" and not isinstance(payload, bytes):
            payload = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path in ASSETS:
            filename, media = ASSETS[url.path]
            self.reply(200, (Path(__file__).parent / filename).read_bytes(), media)
        elif url.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
        elif url.path in ("/api/personas", "/api/personas/index"):
            self.get_personas(url)
        elif url.path == "/api/portal":
            params = parse_qs(url.query)
            role = params.get("role", ["hospital"])[0]
            ccn = params.get("facility", [""])[0]
            with self.server.lock:
                profiles = [flow.view(p, ccn if role == "snf" else None)
                            for p in reversed(list(self.server.profiles.values()))
                            if role == "hospital" or (role == "snf" and ccn and
                                                       (p["assigned"] == ccn or flow.marketplace_offer(p, ccn)))]
            options = [{"ccn": ccn, "name": flow.facilities.facility(ccn)["name"]}
                       for ccn in flow.facilities.DEMO_CCNS]
            if role == "snf":
                profiles.sort(key=lambda p: (
                    p["receipt"]["status"] != "pending", -(p.get("receiving_fit") or {}).get("score", 0),
                    p["patient_id"],
                ))
            self.reply(200, {"profiles": profiles, "facilities": options})
        else:
            self.reply(404, {"error": "Not found."})

    def get_personas(self, url):
        params = parse_qs(url.query)
        role = params.get("role", ["hospital"])[0]
        ccn = params.get("facility", [""])[0]
        pid = params.get("patient", ["SYN-001" if url.path.endswith("/index") and role == "hospital" else ""])[0]
        with self.server.lock:
            profile = next((item for item in self.server.profiles.values() if item["patient_id"] == pid), None)
            allowed = role == "hospital" or (role == "snf" and ccn and profile and
                      (profile["assigned"] == ccn or (flow.marketplace_offer(profile, ccn) or {}).get("status")
                       in ("pending", "provisional", "accepted")))
            data = flow.persona_view(profile, ccn if role == "snf" else None) if profile and allowed else None
        if data is None:
            self.reply(404, {"error": "Patient persona not found for this workspace."})
        else:
            self.reply(200, personas.index(data) if url.path.endswith("/index") else data)

    def do_POST(self):
        if self.headers.get_content_type() != "application/json":
            self.reply(415, {"error": "Send an application/json request."})
            return
        origin = self.headers.get("Origin")
        host = self.headers.get("Host")
        if origin is not None and (not host or origin.lower() not in (f"http://{host.lower()}", f"https://{host.lower()}")):
            self.reply(403, {"error": "Request origin does not match the portal host."})
            return
        if self.path == "/api/portal/epic-refresh":
            self.refresh_epic()
            return
        if self.path != "/api/portal":
            self.reply(404, {"error": "Not found."})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 1_000_000:
                raise ValueError("Send a JSON request smaller than 1 MB.")
            request = json.loads(self.rfile.read(size))
            if not isinstance(request, dict):
                raise ValueError("Send a JSON object.")
            with self.server.lock:
                if request.get("role") == "hospital" and request.get("action") == "reset-demo":
                    profiles = self.server.seed_profiles()
                    self.server.save(profiles)
                    self.server.profiles = profiles
                    self.reply(200, {"reset": True})
                    return
                profile, already_exists = self.update(request)
                if not already_exists:
                    profiles = {**self.server.profiles, profile["id"]: profile}
                    self.server.save(profiles)
                    self.server.profiles = profiles
                result = flow.view(profile, request.get("facility")
                                   if request.get("role") == "snf" and profile.get("marketplace") else None)
                if already_exists:
                    result["already_exists"] = True
        except StaleProfile as error:
            self.reply(409, {"error": str(error)})
        except (ValueError, TypeError) as error:
            self.reply(400, {"error": str(error) if not isinstance(error, (json.JSONDecodeError, TypeError)) else "Invalid JSON request."})
        except OSError:
            self.reply(500, {"error": "Could not save the transfer. Try again."})
        else:
            self.reply(200, result)

    def refresh_epic(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        def emit(event):
            self.wfile.write((json.dumps(event) + "\n").encode())
            self.wfile.flush()

        try:
            with self.server.lock:
                profile = deepcopy(next(p for p in self.server.profiles.values() if p["patient_id"] == flow.EPIC_PATIENT))
                profile["assessment"] = flow.assess(
                    flow.EPIC_PATIENT, profile["stage"], profile["assigned"],
                    lambda step, status: emit({"step": step, "status": status}),
                    reviews=profile.get("reviews"),
                )
                profile["epic_synced_at"] = datetime.now(timezone.utc).isoformat()
                profiles = {**self.server.profiles, profile["id"]: profile}
                self.server.save(profiles)
                self.server.profiles = profiles
            emit({"id": profile["id"]})
        except (BrokenPipeError, ConnectionResetError):
            return
        except (ValueError, OSError):
            emit({"error": "Could not refresh the profile. Try again."})

    def update(self, request):
        action, role = request.get("action"), request.get("role")
        if role == "hospital" and action in ("upload", "epic"):
            pid = flow.record_for(request.get("record")) if action == "upload" else flow.EPIC_PATIENT
            # Each patient ID has one accepted packet, and profiles do not expire.
            existing = next((p for p in self.server.profiles.values() if p["patient_id"] == pid), None)
            if existing is not None:
                return existing, True
            profile = flow.create(pid, "Synthetic upload" if action == "upload" else "Simulated Epic import")
            return profile, False
        key = request.get("id")
        profile = self.server.profiles.get(key) if isinstance(key, str) else None
        if not profile:
            raise ValueError("Transfer profile not found.")
        profile = deepcopy(profile)
        if role == "hospital" and action == "hospital-agent":
            risk = next((r for r in flow.portal_risks(profile) if r["key"] == request.get("key")), None)
            if risk is None:
                raise StaleProfile("The risk changed. Review the latest assessment.")
            decision = request.get("decision")
            note = request.get("note", "")
            if not isinstance(note, str) or len(note) > 2000 or (decision == "adjust" and not note.strip()):
                raise ValueError("Enter a mitigation note of up to 2,000 characters.")
            profile["hospital_reply"] = hospital_agent.respond(risk, decision, note.strip())
            if decision != "why":
                profile.setdefault("hospital_review", {})[risk["key"]] = {
                    "decision": decision, "note": note.strip(), "identity": flow.risk_identity(risk),
                }
            return profile, False
        if role == "hospital" and action in ("send-marketplace", "withdraw-marketplace"):
            self.update_marketplace(profile, action, request)
            return profile, False
        if role == "hospital" and action in ("approve-plan", "deny-plan"):
            self.decide_plan(profile, action, request)
            return profile, False
        if role == "hospital" and action in ("contact-facility", "update-plan"):
            self.update_exchange_plan(profile, action, request)
            return profile, False
        if role == "hospital" and action == "undo-assignment":
            receipt = flow.receipt_for(profile)
            if (not profile["assigned"] or profile["assigned"] != request.get("ccn")
                    or receipt["status"] != "pending" or request.get("offer", "") != receipt["offer"]):
                raise StaleProfile("The selection changed or the receiving nurse accepted it. Refresh the profile.")
            profile.update(assigned=None, seen=False, receipt=None, completed={}, reviews={})
            return profile, False
        if role == "hospital" and action == "assign":
            if profile.get("marketplace"):
                raise StaleProfile("Use the current marketplace view to send offers.")
            if profile["assigned"]:
                raise ValueError("A nurse has already recorded an SNF choice for this profile.")
            choices = flow.eligible_recommendations(profile)
            choice = next((item for item in choices if item["ccn"] == request.get("ccn")), None)
            if not choice or not choice["available"]:
                raise ValueError("Select a facility with a reported open bed.")
            profile.update(assigned=choice["ccn"], seen=False, receipt={"status": "pending", "offer": uuid4().hex})
            return profile, False
        ccn = request.get("facility")
        if role == "snf" and profile.get("marketplace"):
            if not isinstance(ccn, str):
                raise ValueError("Choose the receiving facility.")
            offer = flow.marketplace_offer(profile, ccn)
            if not offer or request.get("offer") != offer["offer"] or offer["status"] not in ("pending", "accepted"):
                raise StaleProfile("This offer is no longer open. Review the current inbox.")
            if offer["status"] == "pending":
                self.update_marketplace_offer(profile, ccn, offer, action, request)
                return profile, False
        if role != "snf" or not profile["assigned"] or profile["assigned"] != ccn:
            raise ValueError("This profile is not assigned to the selected SNF.")
        receipt = flow.receipt_for(profile)
        if action in ("accept-transfer", "reject-transfer", "draft-call", "finish-call", "amend-plan"):
            if request.get("offer") != receipt["offer"]:
                raise StaleProfile("The transfer offer changed. Review the current profile.")
            self.update_receipt(profile, receipt, action, request)
            return profile, False
        if action in ("advance", "complete") and receipt["status"] != "accepted":
            raise ValueError("Accept the transfer before acting on the care plan.")
        if action in ("advance", "complete") and request.get("stage") != profile["stage"]:
            raise StaleProfile("The transfer stage changed. Review the latest profile before trying again.")
        if action == "open":
            profile["seen"] = True
        elif action == "advance":
            flow.advance(profile)
        elif action == "review":
            item, status = request.get("key"), request.get("status")
            findings = {f["key"]: f for f in flow.portal_risks(profile)}
            if not isinstance(item, str) or item not in findings or status not in ("approved", "dismissed", "pending"):
                raise ValueError("Select a current risk and a review decision.")
            profile["reviews"][item] = status
            if findings[item]["type"] == "communication_gap":
                saved = profile["assessment"].get("_extraction")
                if saved is not None or profile["patient_id"] == "SYN-001":
                    profile["assessment"] = flow.assess(profile["patient_id"], profile["stage"], profile["assigned"],
                                                        reviews=profile["reviews"], saved_extraction=saved)
        elif action == "complete":
            item, done = request.get("key"), request.get("done")
            findings = profile["assessment"]["findings"]
            if not isinstance(item, str) or not isinstance(done, bool):
                raise ValueError("Select a current checklist item.")
            versions = {flow.task_key(t): flow.task_version(t) for t in findings["tasks"]}
            versions.update({key: key for key in flow.followup_keys(findings["findings"])})
            if item not in versions or request.get("version") != versions[item]:
                raise StaleProfile("The checklist item changed. Review the latest profile before trying again.")
            profile["completed"][item] = done
        else:
            raise ValueError("Unknown portal action.")
        return profile, False

    @staticmethod
    def placement_message(profile, ccn, author, message):
        profile.setdefault("placement_messages", []).append({
            "offer": profile.get("marketplace", {}).get("offer"), "ccn": ccn, "author": author,
            "message": message, "at": datetime.now(timezone.utc).isoformat(),
        })

    @staticmethod
    def update_exchange_plan(profile, action, request):
        if action == "contact-facility":
            suggestion = next((item for item in flow.view(profile)["next_actions"]
                               if item["kind"] == "contact_facility" and item["id"] == request.get("suggestion")), None)
            if not suggestion:
                raise StaleProfile("Review the current facility questions before logging a draft.")
            target = suggestion["target"]
            profile.setdefault("placement_messages", []).append({
                "offer": None, "ccn": target["ccn"], "author": "hospital", "kind": "draft",
                "message": target["draft"], "at": datetime.now(timezone.utc).isoformat(),
            })
            return
        if flow.discharge_status(profile) == "placed_in_snf":
            raise StaleProfile("This transfer has already been placed.")
        note = note_from(request, "Enter the agreed care-plan change.")
        if "ccn" in request:
            ccn, index = request["ccn"], request.get("adjustment")
            offer = flow.marketplace_offer(profile, ccn) if isinstance(ccn, str) else None
            if (not offer or offer["status"] != "provisional" or offer["offer"] != request.get("offer")
                    or offer.get("revision") != request.get("revision")
                    or type(index) is not int or not 0 <= index < len(offer["plan"]["adjustments"])):
                raise StaleProfile("This proposed adjustment is no longer open.")
            adjustment = offer["plan"]["adjustments"][index]
            if adjustment.get("hospital_note", adjustment["proposal"]) != request.get("previous"):
                raise StaleProfile("Another nurse changed this adjustment. Review the latest plan.")
            adjustment["hospital_note"] = note
            offer["revision"] = uuid4().hex
            Handler.placement_message(profile, ccn, "hospital", "A hospital nurse reviewed a proposed plan adjustment.")
        else:
            task = next((t for t in profile["assessment"]["findings"]["tasks"] if t["status"] == "open"
                         and t["evidence"] and flow.task_key(t) == request.get("key")
                         and flow.task_version(t) == request.get("version")), None)
            if task is None:
                raise StaleProfile("This mitigation task has changed.")
            notes = profile.setdefault("hospital_task_notes", {})
            if notes.get(request["key"], task["description"]) != request.get("previous"):
                raise StaleProfile("Another nurse changed this task note. Review the latest plan.")
            notes[request["key"]] = note

    @staticmethod
    def update_marketplace(profile, action, request):
        current = profile.get("marketplace", {})
        if request.get("offer") != current.get("offer"):
            raise StaleProfile("The marketplace offer changed. Review the current profile.")
        status = flow.discharge_status(profile)
        if action == "withdraw-marketplace":
            if not current or profile["assigned"] or status != "tasks_pending_from_snf_nurse":
                raise StaleProfile("The marketplace offer is no longer open for withdrawal.")
            for ccn, offer in current["offers"].items():
                if offer["status"] == "pending":
                    offer["status"] = "withdrawn"
                    Handler.placement_message(profile, ccn, "hospital", hospital_agent.placement_message("withdraw"))
            profile.update(completed={}, reviews={})
            return
        if status != "needs_new_discharge":
            raise StaleProfile("The transfer already has an open offer or placement.")
        candidates = flow.marketplace_candidates(profile)
        if not candidates:
            raise ValueError("No eligible recommended SNFs have a reported open bed.")
        version = uuid4().hex
        profile["marketplace"] = {"offer": version, "offers": {
            item["ccn"]: {"offer": version, "status": "pending", "seen": False} for item in candidates}}
        for ccn in profile["marketplace"]["offers"]:
            Handler.placement_message(profile, ccn, "hospital", hospital_agent.placement_message("offer"))

    @staticmethod
    def update_marketplace_offer(profile, ccn, offer, action, request):
        if action == "open":
            if not offer["seen"]:
                offer["seen"] = True
                question = snf_agent.placement_question(flow.portal_risks(profile))
                if question:
                    risk, message = question
                    Handler.placement_message(profile, ccn, "snf", message)
                    Handler.placement_message(profile, ccn, "hospital", hospital_agent.placement_message("reply", risk))
        elif action == "reject-transfer":
            reason = note_from(request, "Enter a reason for rejecting the transfer.")
            offer.update(status="rejected", reason=reason)
            profile.setdefault("rejections", []).append({"ccn": ccn, "reason": reason})
            Handler.placement_message(profile, ccn, "snf", snf_agent.placement_decision(False, reason))
        elif action == "accept-transfer":
            reason = request.get("reason", "")
            if not isinstance(reason, str) or len(reason) > 2000:
                raise ValueError("Enter an acceptance rationale of up to 2,000 characters.")
            match = next(item for item in flow.marketplace_candidates(profile) if item["ccn"] == ccn)
            plan = placement_agent.adapt(
                match,
                profile=profile,
                risks=flow.portal_risks(profile),
                tasks=profile["assessment"]["findings"]["tasks"],
                reason=reason.strip(),
            )
            offer.update(status="provisional", plan=plan)
            Handler.placement_message(profile, ccn, "snf", snf_agent.placement_decision(True, reason.strip()))
        else:
            raise ValueError("Accept the transfer before acting on the care plan.")

    @staticmethod
    def decide_plan(profile, action, request):
        ccn = request.get("ccn")
        offer = flow.marketplace_offer(profile, ccn) if isinstance(ccn, str) else None
        if (profile["assigned"] or not offer or offer["offer"] != request.get("offer")
                or offer.get("revision") != request.get("revision")
                or offer["status"] != "provisional"):
            raise StaleProfile("This draft is no longer awaiting approval. Review the current offers.")
        if action == "deny-plan":
            reason = note_from(request, "Enter a reason for denying the draft plan.")
            offer.update(status="plan_denied", reason=reason)
            profile.setdefault("rejections", []).append({"ccn": ccn, "reason": reason, "by_hospital": True})
            Handler.placement_message(profile, ccn, "hospital", f"Draft plan denied: {reason}")
            return
        match = next((item for item in profile["assessment"]["recommendations"] if item["ccn"] == ccn), None)
        if match and match["hard"]:
            raise StaleProfile("This facility is excluded by the current assessment.")
        if request.get("nurse") is not None:
            nurse = request["nurse"]
            if not isinstance(nurse, str) or not nurse.strip() or len(nurse) > 120:
                raise ValueError("Enter the approving nurse's name (up to 120 characters).")
            offer["approved_by"] = nurse.strip()
        offer.update(status="accepted", plan={**offer["plan"], "status": "approved"})
        profile.update(assigned=ccn, seen=True, receipt={
            "offer": offer["offer"], "status": "accepted", "plan": offer["plan"],
        })
        Handler.placement_message(profile, ccn, "hospital", "The hospital nurse approved the plan.")
        for other, competing in profile["marketplace"]["offers"].items():
            if other != ccn and competing["status"] in ("pending", "provisional"):
                competing.pop("plan", None)
                competing["status"] = "placed_elsewhere"
                Handler.placement_message(profile, other, "hospital", hospital_agent.placement_message("placed_elsewhere"))

    @staticmethod
    def update_receipt(profile, receipt, action, request):
        if action in ("accept-transfer", "reject-transfer"):
            if receipt["status"] != "pending":
                raise StaleProfile("The transfer decision has already been recorded.")
            if action == "reject-transfer":
                reason = note_from(request, "Enter a reason for rejecting the transfer.")
                profile.setdefault("rejections", []).append({"ccn": profile["assigned"], "reason": reason})
                profile.update(assigned=None, seen=False, receipt=None, reviews={}, completed={})
                return
            reason = request.get("reason", "")
            if not isinstance(reason, str) or len(reason) > 2000:
                raise ValueError("Enter an acceptance rationale of up to 2,000 characters.")
            receipt["status"] = "accepted"
            if reason.strip():
                receipt["reason"] = reason.strip()
        elif receipt["status"] != "accepted":
            raise ValueError("Accept the transfer before editing the care plan.")
        elif action == "draft-call":
            synthesis = note_from(request, "Enter your risk synthesis before drafting the call.")
            receipt.update(synthesis=synthesis, script=snf_agent.draft_call(synthesis), call_done=False)
        elif action == "finish-call":
            if not receipt.get("script"):
                raise ValueError("Draft the call script before marking the call done.")
            if request.get("script") != receipt["script"]:
                raise StaleProfile("The call script changed. Review it before marking the call done.")
            receipt["call_done"] = True
        elif action == "amend-plan":
            if not receipt.get("call_done"):
                raise ValueError("Mark the call done before recording amendments.")
            note = note_from(request, "Enter the agreed care-plan amendment.")
            receipt.setdefault("amendments", []).append(note)
        profile["receipt"] = receipt


def note_from(request, message):
    text = request.get("note")
    if not isinstance(text, str) or not text.strip() or len(text) > 2000:
        raise ValueError(message + " Use up to 2,000 characters.")
    return text.strip()


def main():
    parser = argparse.ArgumentParser(description="Synthetic local transfer portal")
    parser.add_argument("--port", type=int, default=8877)
    parser.add_argument("--store", type=Path, default=flow.ROOT / "out/portal/transfers.json")
    args = parser.parse_args()
    with Portal(("127.0.0.1", args.port), args.store) as server:
        print(f"Synthetic transfer portal: http://localhost:{server.server_port}/", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
