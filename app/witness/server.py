"""Handoff Witness local server. Loopback only, synthetic data only.

Run from the repository root: python3 -m app.witness.server [--port 8899] [--model qwen3-coder:30b]
"""
import argparse
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import witness

DESIGN = Path(__file__).resolve().parent.parent / "design"
ASSETS = {"/": ("index.html", "text/html"), "/witness.js": ("witness.js", "text/javascript"),
          "/enlace-icon.png": (DESIGN.parent / "portal" / "enlace-icon.png", "image/png"),
          "/witness.css": ("witness.css", "text/css"),
          "/design/tokens.css": (DESIGN / "tokens.css", "text/css"), "/design/components.css": (DESIGN / "components.css", "text/css"),
          "/design/icons.js": (DESIGN / "icons.js", "text/javascript"),
          "/design/components.js": (DESIGN / "components.js", "text/javascript"),
          "/design/agent-thinking.js": (DESIGN / "agent-thinking.js", "text/javascript"),
          "/design/": (DESIGN / "index.html", "text/html"), "/design/gallery.css": (DESIGN / "gallery.css", "text/css"),
          "/design/gallery.js": (DESIGN / "gallery.js", "text/javascript")}
ALLOWED_HOSTS = {"localhost", "127.0.0.1"}


class WitnessServer(ThreadingHTTPServer):
    def __init__(self, address, model=None, llm=witness.ollama_chat, warm=True):
        super().__init__(address, Handler)
        self.lock = threading.Lock()
        self.model, self.llm = model, llm
        self.session = witness.Session(model=model, llm=llm)
        if warm:
            self.warm_async()

    def warm_async(self):
        session = self.session
        session.model_status = "warming"
        threading.Thread(target=session.warm, daemon=True).start()


class Handler(BaseHTTPRequestHandler):
    timeout = 30  # seconds a client may take to send its request

    def log_message(self, fmt, *args):  # keep transcript text out of the console log
        pass

    def reply(self, status, payload, content_type="application/json"):
        if content_type == "application/json":
            payload = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type if content_type.startswith("image/") else content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self'; script-src 'self'; connect-src 'self'")
        self.end_headers()
        self.wfile.write(payload)

    def host_ok(self):
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]")
        if host not in ALLOWED_HOSTS:
            self.reply(403, {"error": "Open the witness at http://localhost or http://127.0.0.1."})
            return False
        return True

    def do_GET(self):
        if not self.host_ok():
            return
        path = self.path.split("?", 1)[0]
        if path in ASSETS:
            name, media = ASSETS[path]
            path_ = name if isinstance(name, Path) else Path(__file__).with_name(name)
            self.reply(200, path_.read_bytes(), media)
        elif path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
        elif path == "/api/state":
            with self.server.lock:
                state = self.server.session.state()
            self.reply(200, state)
        else:
            self.reply(404, {"error": "Not found."})

    def origin_ok(self):
        """Reject cross-origin posts, including from other pages on this machine."""
        port = self.server.server_port
        allowed = {f"http://localhost:{port}", f"http://127.0.0.1:{port}"}
        if self.headers.get("Origin") not in allowed:
            self.reply(403, {"error": "Requests must come from the witness page itself."})
            return False
        return True

    def do_POST(self):
        if not self.host_ok() or not self.origin_ok():
            return
        routes = {"/api/brief": self.brief, "/api/turn": self.turn, "/api/finalize": self.finalize,
                  "/api/reset": self.reset, "/api/model": self.model}
        handler = routes.get(self.path)
        if handler is None:
            self.reply(404, {"error": "Not found."})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if self.headers.get_content_type() != "application/json" or not 0 < size <= 100_000:
                raise ValueError("Send a JSON request smaller than 100 KB.")
            request = json.loads(self.rfile.read(size))
            if not isinstance(request, dict):
                raise ValueError("Send a JSON object.")
            with self.server.lock:
                if self.path != "/api/reset" and request.get("session") != self.server.session.id:
                    raise LookupError
                result = handler(request)
        except LookupError:
            self.reply(409, {"error": "This call was reset. Reload to continue with the new call."})
        except PermissionError as error:
            self.reply(403, {"error": str(error)})
        except json.JSONDecodeError:
            self.reply(400, {"error": "Invalid JSON request."})
        except (ValueError, TypeError) as error:
            self.reply(400, {"error": str(error)})
        except OSError:
            self.reply(500, {"error": "Could not save the call record. Try again."})
        else:
            self.reply(200, result)

    def brief(self, request):
        return self.server.session.make_brief(request.get("findings"))

    def turn(self, request):
        return self.server.session.add_turn(request.get("speaker"), request.get("text"), request.get("input", "typed"))

    def finalize(self, request):
        return self.server.session.finalize(request.get("approved"), request.get("approver"),
                                            request.get("language_access"), request.get("supervision_confirmed") is True,
                                            request.get("accepted") or [], request.get("not_discussed") or [])

    def reset(self, request):
        current = self.server.session
        self.server.session = witness.Session(model=current.model, llm=self.server.llm)
        if current.model_status in ("warming", "unknown"):
            self.server.warm_async()
        else:
            self.server.session.model_status = current.model_status
        witness.audit({"event": "reset"})
        return self.server.session.state()

    def model(self, request):
        self.server.session.set_model(request.get("model"))
        self.server.warm_async()
        return {"model": self.server.session.model, "model_status": self.server.session.model_status}


def main():
    parser = argparse.ArgumentParser(description="Handoff Witness (synthetic, local)")
    parser.add_argument("--port", type=int, default=8899)
    parser.add_argument("--model", default=witness.DEFAULT_MODEL)
    args = parser.parse_args()
    with WitnessServer(("127.0.0.1", args.port), model=args.model) as server:
        print(f"Handoff Witness (synthetic): http://localhost:{server.server_port}/  model: {args.model}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
