"""Local dashboard server. Only the compiled frontend is exposed over HTTP."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os

from backend.credentials import saved_key
from backend.places import point, search
from backend.nearby import find_nearby
from backend.openaq_client import ServiceError

ROOT = Path(__file__).resolve().parent
POST_ROUTES = ("/api/search", "/api/nearby")


def api_key():
    if os.getenv("OPENAQ_API_KEY"):
        return os.environ["OPENAQ_API_KEY"].strip()
    path = ROOT / ".env"
    if path.exists():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "OPENAQ_API_KEY":
                return value.strip().strip('"').strip("'")
    return saved_key()


def handle_post(path, data, key):
    if path == "/api/search":
        query = data["query"]
        if not isinstance(query, str) or not 2 <= len(query.strip()) <= 160:
            raise ValueError()
        return {"places": search(query.strip())}
    place = point(data)
    if path == "/api/nearby":
        radius = data.get("radius", 15)
        if type(radius) is not int or radius not in (5, 15, 25):
            raise ValueError()
        return find_nearby(place, radius, key)
    raise ValueError()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / "dist"), **kwargs)

    def do_POST(self):
        if self.path not in POST_ROUTES:
            return self.send_error(404)
        host = self.headers.get("Host")
        port = self.server.server_port
        if (host not in (f"127.0.0.1:{port}", f"localhost:{port}")
                or self.headers.get("Origin", "http://" + host) != "http://" + host
                or self.headers.get_content_type() != "application/json"):
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 2048:
                raise ValueError()
            data = json.loads(self.rfile.read(size))
            return self.respond(200, handle_post(self.path, data, api_key()))
        except (KeyError, ValueError, TypeError):
            return self.respond(400, {"error": "Check your place name or coordinates."})
        except ServiceError as exc:
            return self.respond(502, {"error": str(exc)})

    def respond(self, status, payload):
        body = json.dumps(payload, allow_nan=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser()
    cli.add_argument("--port", type=int, default=8765)
    args = cli.parse_args()
    # On Windows, address reuse can silently share the port with an older build.
    if os.name == "nt":
        ThreadingHTTPServer.allow_reuse_address = False
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"Clear Air Window at http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()
