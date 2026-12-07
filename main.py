"""MicroDebug 8086 - Web Backend Server & Per-Session Runtime."""

import json
import mimetypes
import os
import re
import shutil
import subprocess
import tempfile
import threading
import webbrowser
from collections import OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from simulator import SimulatorSession


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UI_DIR = os.path.join(BASE_DIR, "ui")
WORKSPACE_DIR = os.path.join(BASE_DIR, "workspace")
SESSION_ROOT = os.path.join(tempfile.gettempdir(), "x86_ide_sessions")


class AppContext:
    MAX_SESSIONS = 200

    def __init__(self):
        self.lock = threading.RLock()
        self.sessions = OrderedDict()

    def get_session(self, session_id):
        sid = re.sub(r"[^A-Za-z0-9_-]", "", str(session_id or "default"))[:48] or "default"
        with self.lock:
            if sid in self.sessions:
                self.sessions.move_to_end(sid)
                return self.sessions[sid]
            ws_dir = WORKSPACE_DIR if sid == "default" else os.path.join(SESSION_ROOT, sid)
            sess = SimulatorSession(ws_dir)
            self.sessions[sid] = sess
            while len(self.sessions) > self.MAX_SESSIONS:
                old_sid, old_sess = self.sessions.popitem(last=False)
                if old_sid != "default" and os.path.isdir(old_sess.workspace_dir):
                    shutil.rmtree(old_sess.workspace_dir, ignore_errors=True)
            return sess


APP = AppContext()


class IDEHandler(BaseHTTPRequestHandler):
    """HTTP handler serving static IDE assets and JSON x86-64 / 8086 API."""

    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):
        return

    def _session(self):
        sid = self.headers.get("X-Session-Id", "default")
        return APP.get_session(sid)

    def _send_json(self, payload, status=200):
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _send_file(self, file_path):
        if not os.path.isfile(file_path):
            self.send_error(404, "Not Found")
            return
        mime, _ = mimetypes.guess_type(file_path)
        if not mime:
            mime = "application/octet-stream"
        with open(file_path, "rb") as fh:
            data = fh.read()
        self.send_response(200)
        self.send_header(
            "Content-Type",
            f"{mime}; charset=utf-8" if mime.startswith("text/") or mime == "application/javascript" else mime,
        )
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        try:
            if path == "/api/health":
                return self._send_json({"ok": True, "arch": ["x64", "8086"]})

            if path == "/api/payment/config":
                return self._send_json({
                    "price_inr": 49,
                    "razorpay_key_id": os.environ.get("RAZORPAY_KEY_ID", ""),
                    "upi_id": os.environ.get("UPI_ID", ""),
                })

            if path == "/api/state":
                mem_base = qs.get("mem_base", [None])[0]
                with APP.lock:
                    sess = self._session()
                    base_val = int(mem_base) if mem_base is not None else None
                    return self._send_json(sess.get_state(mem_base=base_val))

            if path == "/api/files":
                name = qs.get("name", [None])[0]
                with APP.lock:
                    sess = self._session()
                    if name:
                        return self._send_json(sess.read_file(name))
                    return self._send_json({"files": sess.list_files()})

            rel = "index.html" if path in ("/", "") else path.lstrip("/")
            safe_rel = os.path.normpath(rel).lstrip("\\/")
            target = os.path.abspath(os.path.join(UI_DIR, safe_rel))
            if not target.startswith(os.path.abspath(UI_DIR)):
                self.send_error(403, "Forbidden")
                return
            self._send_file(target)
        except Exception as err:
            self._send_json({"error": str(err)}, status=400)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            body = self._read_json_body()
            with APP.lock:
                sess = self._session()

                if path == "/api/analyze":
                    return self._send_json(sess.analyze_only(body.get("code", ""), arch=body.get("arch", "auto")))

                if path == "/api/load":
                    return self._send_json(sess.load_program(body.get("code", ""), arch=body.get("arch", "auto")))

                if path == "/api/step":
                    res = sess.step()
                    state = sess.get_state()
                    state["step_result"] = res
                    return self._send_json(state)

                if path == "/api/step_back":
                    res = sess.step_back()
                    state = sess.get_state()
                    state["step_result"] = res
                    return self._send_json(state)

                if path == "/api/goto_step":
                    return self._send_json(sess.goto_step(body.get("step", 0)))

                if path == "/api/run":
                    max_steps = int(body.get("max_steps", 100000))
                    return self._send_json(sess.run(max_steps=max_steps))

                if path == "/api/reset":
                    return self._send_json(sess.load_program(sess.source_code, arch=sess.requested_arch))

                if path == "/api/input":
                    return self._send_json(sess.provide_input(body.get("text", "")))

                if path == "/api/breakpoints":
                    bps = body.get("breakpoints", [])
                    sess.breakpoints = set(int(x) for x in bps)
                    return self._send_json(sess.get_state())

                if path == "/api/watches":
                    sess.watch_expressions = list(body.get("watches", []))
                    return self._send_json(sess.get_state())

                if path == "/api/edit_register":
                    return self._send_json(sess.edit_register(body["name"], str(body["value"])))

                if path == "/api/edit_memory":
                    return self._send_json(sess.edit_memory(body["addr"], body["value"]))

                if path == "/api/toggle_flag":
                    return self._send_json(sess.toggle_flag(body["flag"]))

                if path == "/api/ports/switches":
                    return self._send_json(sess.set_dip_switches(body.get("value", 0)))

                if path == "/api/terminal":
                    return self._send_json(sess.run_terminal_command(body.get("command", "")))

                if path == "/api/files/save":
                    return self._send_json(sess.save_file(body["name"], body.get("content", "")))

                if path == "/api/files/delete":
                    return self._send_json(sess.delete_file(body["name"]))

                if path == "/api/files/rename":
                    return self._send_json(sess.rename_file(body["old_name"], body["new_name"]))

                if path == "/api/shutdown":
                    self._send_json({"ok": True})
                    threading.Thread(target=self.server.shutdown, daemon=True).start()
                    return

            self._send_json({"error": f"Unknown endpoint: {path}"}, status=404)
        except Exception as err:
            self._send_json({"error": str(err)}, status=400)


def launch_app_window(url):
    """Open IDE in native-looking Edge/Chrome --app mode on Windows, or browser fallback."""
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        shutil.which("msedge"),
        shutil.which("chrome"),
    ]
    for exe in candidates:
        if exe and os.path.exists(exe):
            try:
                subprocess.Popen(
                    [exe, f"--app={url}", "--window-size=1480,900"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return True
            except Exception:
                pass
    webbrowser.open(url)
    return False


def main():
    port = int(os.environ.get("PORT", "10000"))

    server = ThreadingHTTPServer(("0.0.0.0", port), IDEHandler)

    print(f"x86-64 / 8086 Assembly IDE running on port {port}")
    print("Server is ready.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
