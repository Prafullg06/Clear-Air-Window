import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from dotenv import load_dotenv
from openaq_client import nearby
from recommendation import compare

load_dotenv()
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            grounds = json.loads(Path(__file__).with_name("grounds.json").read_text())
            readings = [r for g in grounds for r in nearby(g)]
            result, status = compare(grounds, readings), 200
        except Exception:
            result, status = {"error": "Unable to fetch station data. Check API key and availability."}, 502
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
