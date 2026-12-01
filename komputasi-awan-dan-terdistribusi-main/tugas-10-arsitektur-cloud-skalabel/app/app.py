"""Server HTTP sederhana: mengembalikan ID instance-nya sendiri."""
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

INSTANCE_ID = os.environ.get("INSTANCE_ID", "unknown")
PORT = int(os.environ.get("PORT", "5000"))
WORK_MS = int(os.environ.get("WORK_MS", "20"))


def burn_cpu(ms: int) -> None:
    end = time.perf_counter() + ms / 1000
    while time.perf_counter() < end:
        pass


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        burn_cpu(WORK_MS)
        body = json.dumps({"instance": INSTANCE_ID}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print(f"[{INSTANCE_ID}] listening on :{PORT}, WORK_MS={WORK_MS}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
