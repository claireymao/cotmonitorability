"""Tiny server for the 50-rollout labeling page. Serves the project directory on
port 8789 and persists every click to pilot/claire_labels_scan.json.
Run: .venv/bin/python pilot/label_server.py  ->  http://localhost:8789/pilot/label50.html"""

import json, os
from http.server import HTTPServer, SimpleHTTPRequestHandler

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LABELS = "pilot/claire_labels_scan.json"


class H(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/labels":
            data = json.load(open(LABELS)) if os.path.exists(LABELS) else {}
            body = json.dumps(data).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()

    def do_POST(self):
        if self.path != "/save":
            self.send_response(404); self.end_headers(); return
        n = int(self.headers.get("Content-Length", 0))
        req = json.loads(self.rfile.read(n))
        data = json.load(open(LABELS)) if os.path.exists(LABELS) else {}
        data[req["key"]] = bool(req["admitted"])
        tmp = LABELS + ".tmp"
        json.dump(data, open(tmp, "w"), indent=1)
        os.replace(tmp, LABELS)
        self.send_response(200)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *a):
        pass


print("labeling at http://localhost:8789/pilot/label50.html  (saves to pilot/claire_labels_scan.json)")
HTTPServer(("127.0.0.1", 8789), H).serve_forever()
