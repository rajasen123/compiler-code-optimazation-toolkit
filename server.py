"""Local web server that connects the website to the existing Python TAC optimizer."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
import json
import os
import sys

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
sys.path.insert(0, str(ROOT))
from optimizer import optimize_tac

ALLOWED_PASSES = {
    "const-fold", "const-prop", "copy", "cse", "dce",
    "algebraic", "strength", "peephole"
}

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB), **kwargs)

    def do_GET(self):
        if urlparse(self.path).path == "/README.md":
            try:
                body = (ROOT / "README.md").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/markdown; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            except OSError:
                self.send_error(404, "README not found")
            return
        super().do_GET()

    def do_POST(self):
        if urlparse(self.path).path != "/api/optimize":
            self.send_error(404, "Not found")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 1_000_000:
                raise ValueError("Request must contain TAC text (maximum 1 MB).")
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            source = payload.get("source", "")
            passes = payload.get("passes", [])
            if not isinstance(source, str):
                raise ValueError("'source' must be a string.")
            if not isinstance(passes, list) or not all(isinstance(p, str) for p in passes):
                raise ValueError("'passes' must be a list of pass names.")
            unknown = set(passes) - ALLOWED_PASSES
            if unknown:
                raise ValueError("Unknown pass(es): " + ", ".join(sorted(unknown)))
            optimized, stats = optimize_tac(source, passes if passes else [])
            self.send_json(200, {"optimized": optimized, "stats": stats})
        except (ValueError, json.JSONDecodeError) as exc:
            self.send_json(400, {"error": str(exc)})
        except Exception as exc:
            self.send_json(500, {"error": str(exc)})

    def send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    os.chdir(ROOT)
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("TAC Optimizer is running at http://127.0.0.1:8000")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\\nServer stopped.")
    finally:
        server.server_close()
