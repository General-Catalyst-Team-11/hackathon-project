import argparse
import json
from copy import deepcopy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, urlsplit

from . import flow


ASSETS = {"/": ("index.html", "text/html"), "/portal.js": ("portal.js", "text/javascript"),
          "/portal.css": ("portal.css", "text/css"),
          "/design/tokens.css": ("../design/tokens.css", "text/css"),
          "/design/components.css": ("../design/components.css", "text/css"),
          "/design/icons.js": ("../design/icons.js", "text/javascript"),
          "/design/finding-pills.js": ("../design/finding-pills.js", "text/javascript"),
          **{f"/{filename}": (filename, "application/json") for filename in flow.SAMPLE_PACKETS.values()}}


class StaleProfile(Exception):
    pass


class Portal(ThreadingHTTPServer):
    def __init__(self, address, store):
        super().__init__(address, Handler)
        self.store = store
        self.lock = Lock()
        saved = flow.read(store) if store.exists() else {}
        self.profiles = {key: {**profile, "reviews": profile.get("reviews") or {},
                               "completed": profile.get("completed") or {}}
                         for key, profile in saved.items()}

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
        elif url.path == "/api/portal":
            params = parse_qs(url.query)
            role = params.get("role", ["hospital"])[0]
            ccn = params.get("facility", [""])[0]
            with self.server.lock:
                profiles = [flow.view(p) for p in reversed(list(self.server.profiles.values()))
                            if role == "hospital" or (role == "snf" and ccn and p["assigned"] == ccn)]
            options = [{"ccn": ccn, "name": flow.facilities.facility(ccn)["name"]}
                       for ccn in flow.facilities.DEMO_CCNS]
            self.reply(200, {"profiles": profiles, "facilities": options})
        else:
            self.reply(404, {"error": "Not found."})

    def do_POST(self):
        if self.path != "/api/portal":
            self.reply(404, {"error": "Not found."})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if self.headers.get_content_type() != "application/json" or not 0 < size <= 1_000_000:
                raise ValueError("Send a JSON request smaller than 1 MB.")
            request = json.loads(self.rfile.read(size))
            if not isinstance(request, dict):
                raise ValueError("Send a JSON object.")
            with self.server.lock:
                profile, already_exists = self.update(request)
                if not already_exists:
                    profiles = {**self.server.profiles, profile["id"]: profile}
                    self.server.save(profiles)
                    self.server.profiles = profiles
                result = flow.view(profile)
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
        if role == "hospital" and action == "assign":
            if profile["assigned"]:
                raise ValueError("A nurse has already recorded an SNF choice for this profile.")
            choices = profile["assessment"]["recommendations"]
            choice = next((item for item in choices if item["ccn"] == request.get("ccn")), None)
            if not choice or not choice["available"]:
                raise ValueError("Select a facility with a reported open bed.")
            profile["assigned"] = choice["ccn"]
            return profile, False
        if role != "snf" or not profile["assigned"] or profile["assigned"] != request.get("facility"):
            raise ValueError("This profile is not assigned to the selected SNF.")
        if action in ("advance", "complete") and request.get("stage") != profile["stage"]:
            raise StaleProfile("The transfer stage changed. Review the latest profile before trying again.")
        if action == "open":
            profile["seen"] = True
        elif action == "advance":
            flow.advance(profile)
        elif action == "review":
            item, status = request.get("key"), request.get("status")
            findings = {flow.risk_key(f): f for f in profile["assessment"]["findings"]["findings"]}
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
