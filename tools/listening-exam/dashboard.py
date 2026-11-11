"""Local teacher-only review workspace. Run with --open to open or reuse it."""
import argparse
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import threading
import wave
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = Path(os.environ.get("LISTENING_EXAM_DATA", HERE)).resolve()
if not DATA.is_relative_to(ROOT) or DATA == ROOT:
    raise ValueError("工作目录必须位于本项目内")
SOURCE = DATA / "听力原稿.txt"
SETTINGS = DATA / "播放设置.json"
LOCK = threading.RLock()
job = {"running": False, "error": ""}
VERSION = r"试听-\d{8}-\d{6}-\d{6}"
PLAYER = "全卷试听.mp3"


def sections(source):
    result = []
    for part in re.split(r"^# ", source.strip(), flags=re.M)[1:]:
        title, body = part.strip().split("\n", 1)
        result.append({"title": title, "items": re.split(r"\n\s*\n", body.strip())})
    return result


def revision():
    return hashlib.sha256(SOURCE.read_bytes() + b"\0" + SETTINGS.read_bytes()).hexdigest()


def versions():
    return sorted((p for p in DATA.glob("试听-*") if re.fullmatch(VERSION, p.name)
                   and not p.is_symlink() and (p / "本次设置.json").is_file()), reverse=True)


def timing(folder):
    with (folder / "题号时间表.csv").open(encoding="utf-8-sig") as f:
        return {r[0]: [float(r[1]), float(r[2])] for r in list(csv.reader(f))[1:]}


def reviewed(folder):
    path = folder / "教师审核.json"
    return json.loads(path.read_text()) if path.exists() else []


def save(path, value):
    tmp = path.with_suffix(path.suffix + ".saving")
    tmp.write_text(value, encoding="utf-8")
    tmp.replace(path)


def state():
    folders = versions()
    if not folders:
        raise ValueError("请先生成第一版试听音频。")
    latest = folders[0]
    return dict(parts=sections(SOURCE.read_text()), recorded=sections((latest / "本次原稿.txt").read_text()),
                settings=json.loads(SETTINGS.read_text()), recordedSettings=json.loads((latest / "本次设置.json").read_text()),
                rev=revision(), version=latest.name, reviewed=reviewed(latest), times=timing(latest),
                versions=[p.name for p in folders], job=job.copy())


def render():
    try:
        runtime = HERE / ".venv/bin/python"
        subprocess.run([runtime, HERE / "generate.py"], cwd=HERE, check=True, capture_output=True, text=True)
    except Exception as exc:
        with LOCK:
            job["error"] = (getattr(exc, "stderr", "") or str(exc)).strip().splitlines()[-1]
    finally:
        with LOCK:
            job["running"] = False


class Handler(BaseHTTPRequestHandler):
    def send_data(self, data, mime, status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def reply(self, value, status=200):
        self.send_data(json.dumps(value, ensure_ascii=False).encode(), "application/json", status)

    def do_GET(self):
        from urllib.parse import unquote
        path = unquote(urlsplit(self.path).path)
        assets = {"/": HERE / "dashboard.html", "/app.js": HERE / "dashboard.js",
                  "/base.css": ROOT / "classroom-tools/audio-dashboard/dashboard.css"}
        try:
            if path in assets:
                mime = {"/": "text/html; charset=utf-8", "/app.js": "text/javascript", "/base.css": "text/css"}
                return self.send_data(assets[path].read_bytes(), mime[path])
            if path == "/api/state":
                with LOCK:
                    return self.reply(state())
            if path == "/identity":
                return self.reply({"app": "vinh-listening-exam", "directory": str(DATA)})
            match = re.fullmatch(rf"/audio/({VERSION})/(full|P[1-4]-\d+)", path)
            if match and (folder := DATA / match[1]) in versions():
                if match[2] == "full":
                    return self.send_data((folder / PLAYER).read_bytes(), "audio/mpeg")
                start, end = timing(folder)[match[2]]
                with wave.open(str(folder / "全卷试听.wav"), "rb") as src:
                    rate = src.getframerate()
                    src.setpos(round(start * rate))
                    buf = io.BytesIO()
                    with wave.open(buf, "wb") as clip:
                        clip.setparams(src.getparams())
                        clip.writeframes(src.readframes(round(end * rate) - src.tell()))
                    return self.send_data(buf.getvalue(), "audio/wav")
            self.send_error(404)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except (ValueError, OSError, KeyError) as exc:
            self.reply({"error": str(exc)}, 400)

    def do_POST(self):
        origin = f"http://127.0.0.1:{self.server.server_port}"
        if self.headers.get("Origin") != origin or self.headers.get("Content-Type") != "application/json":
            return self.send_error(403)
        with LOCK:
            try:
                size = int(self.headers["Content-Length"])
                if not 0 < size < 1000000:
                    raise ValueError("请求过大")
                data = json.loads(self.rfile.read(size))
                s = state()
                if job["running"] or data["rev"] != s["rev"] or data["version"] != s["version"]:
                    return self.reply({"error": "稿件或录音版本已变化，请先刷新。"}, 409)
                if self.path in ("/save", "/review"):
                    p, n = data["p"], data["n"]
                    if not (type(p) is int and type(n) is int and 0 <= p < 4 and 0 <= n < len(s["parts"][p]["items"])):
                        raise ValueError("题号无效")
                    if self.path == "/save":
                        value = data["text"].strip()
                        if not value or re.search(r"^#|\n\s*\n", value, re.M):
                            raise ValueError("每题须有文字，题内请勿留空行。")
                        if p >= 2 and any(not re.fullmatch(r"[AB] \S.*", line) for line in value.splitlines()):
                            raise ValueError("每句对话请以 A 或 B 加空格开头。")
                        s["parts"][p]["items"][n] = value
                        save(SOURCE, "\n\n".join("# " + t["title"] + "\n" + "\n\n".join(t["items"]) for t in s["parts"]) + "\n")
                    else:
                        if s["parts"][p]["items"][n] != s["recorded"][p]["items"][n] or s["settings"] != s["recordedSettings"]:
                            raise ValueError("请先生成与原稿一致的录音。")
                        folder = DATA / s["version"]
                        marks = set(reviewed(folder))
                        key = f"P{p+1}-{n+1:02}"
                        if data["checked"]:
                            marks.add(key)
                        else:
                            marks.discard(key)
                        save(folder / "教师审核.json", json.dumps(sorted(marks)))
                elif self.path == "/generate":
                    job.update(running=True, error="")
                    threading.Thread(target=render, daemon=True).start()
                else:
                    return self.send_error(404)
                self.reply(state())
            except (IndexError, ValueError, KeyError, TypeError, OSError) as exc:
                self.reply({"error": str(exc)}, 400)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--open", action="store_true")
    parser.add_argument("--port", type=int, default=8894)
    opts = parser.parse_args()
    url = f"http://127.0.0.1:{opts.port}"
    try:
        server = ThreadingHTTPServer(("127.0.0.1", opts.port), Handler)
    except OSError:
        if opts.open and json.load(urlopen(url + "/identity", timeout=2)) == {"app":"vinh-listening-exam","directory":str(DATA)}:
            webbrowser.open(url)
            sys.exit()
        raise
    if opts.open:
        webbrowser.open(url)
    server.serve_forever()
