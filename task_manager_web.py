"""
Mini Task Manager - Web version (Windows only)
No pip install needed. Uses Python's built-in web server.

Put these 3 files in the SAME folder:
  mini_task_manager_offline.py   (your working backend logic)
  task_manager_web.py            (this file: the web server / API)
  index.html                     (the frontend page)

Run:   python task_manager_web.py
Open:  http://127.0.0.1:8000
"""

import json
import os
import secrets
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Reuse the functions you already built and tested
from mini_task_manager_offline import get_processes, ram_info, cpu_percent

PORT = 8000
HERE = os.path.dirname(os.path.abspath(__file__))
TOKEN = secrets.token_hex(16)  # secret key made fresh every time the server starts

# Never allow killing these (Windows would crash or log you out)
PROTECTED = {"system", "registry", "smss.exe", "csrss.exe", "wininit.exe",
             "winlogon.exe", "services.exe", "lsass.exe", "explorer.exe"}


class Handler(BaseHTTPRequestHandler):

    def send_json(self, data, code=200):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def host_ok(self):
        # Only accept requests that use localhost in the address
        return self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost")

    def do_GET(self):
        if not self.host_ok():
            return self.send_json({"error": "Bad host"}, 403)

        if self.path == "/":
            with open(os.path.join(HERE, "index.html"), encoding="utf-8") as f:
                page = f.read().replace("__TOKEN__", TOKEN).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)

        elif self.path == "/api/system":
            load, total, used = ram_info()
            self.send_json({
                "cpu": cpu_percent(),
                "ram_percent": load,
                "ram_used_gb": round(used / 1024 ** 3, 1),
                "ram_total_gb": round(total / 1024 ** 3, 1),
            })

        elif self.path == "/api/processes":
            procs = sorted(get_processes(), key=lambda p: p["memory"], reverse=True)
            self.send_json(procs)

        else:
            self.send_json({"error": "Not found"}, 404)

    def do_POST(self):
        if not self.host_ok():
            return self.send_json({"error": "Bad host"}, 403)
        if self.path != "/api/kill":
            return self.send_json({"error": "Not found"}, 404)

        # Only our own page knows the token, so other websites cannot call this
        if not secrets.compare_digest(self.headers.get("X-Token", ""), TOKEN):
            return self.send_json({"error": "Not allowed"}, 401)

        try:
            size = min(int(self.headers.get("Content-Length", 0)), 1000)
            pid = int(json.loads(self.rfile.read(size))["pid"])
        except (ValueError, KeyError, TypeError):
            return self.send_json({"error": "PID must be a number"}, 400)

        name = next((p["name"] for p in get_processes() if p["pid"] == pid), None)
        if name is None:
            return self.send_json({"error": "No process with that PID"}, 404)
        if name.lower() in PROTECTED or pid == os.getpid():
            return self.send_json({"error": "This is a protected process"}, 403)

        result = subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, text=True)
        if result.returncode == 0:
            self.send_json({"message": f"'{name}' was terminated."})
        else:
            self.send_json({"error": "Could not kill it (access denied)."}, 400)


if __name__ == "__main__":
    # 127.0.0.1 means: only THIS computer can open the website
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Running at http://127.0.0.1:{PORT}   (press Ctrl+C to stop)")
    server.serve_forever()
