"""Start and exercise the exact Windows portable artifact without any provider."""
from contextlib import contextmanager
import argparse
import io
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import tempfile
import time
from urllib.error import URLError
from urllib.request import Request, build_opener, ProxyHandler
from zipfile import ZipFile

HTTP = build_opener(ProxyHandler({}))


def request(origin, path, verb="GET", payload=None):
    body = None if payload is None else json.dumps(payload).encode()
    with HTTP.open(Request(origin + path, body, method=verb,
                           headers={"Content-Type": "application/json"}), timeout=30) as result:
        return result.read()


def obj(origin, path, verb="GET", payload=None):
    return json.loads(request(origin, path, verb, payload))


def until(fn, timeout=90):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        answer = fn()
        if answer:
            return answer
        time.sleep(.2)
    raise AssertionError("Timed out waiting for expected workbench state")


def system_exe(name):
    return str(Path(os.environ["SystemRoot"]) / "System32" / name)


def clean_launch_env(data):
    env = {k: v for k, v in os.environ.items() if
           k.upper() not in ("PATH", "COMSPEC", "VIRTUAL_ENV") and not k.upper().startswith(
           ("OPENAI_", "DEEPSEEK_", "TAVILY_", "POLYMER_", "PAGENT_EMBEDDED_ANDROID", "PYTHON"))}
    sysroot = Path(os.environ["SystemRoot"])
    env.update(PATH=os.pathsep.join(str(p) for p in (sysroot/"System32", sysroot)),
               COMSPEC=system_exe("cmd.exe"),
               POLYMER_MECHANISM_CONNECTION=str(data/"private-test"/"config.json"))
    return env


@contextmanager
def launched(command, log, env):
    with log.open("wb") as console:
        process = subprocess.Popen(command, cwd=log.parent, env=env, stdin=subprocess.DEVNULL,
                                   stdout=console, stderr=console,
                                   creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        try:
            yield process
        except Exception:
            print(log.read_text(encoding="utf-8", errors="replace"))
            raise
        finally:
            if process.poll() is None:
                try:
                    process.send_signal(signal.CTRL_BREAK_EVENT)
                    process.wait(timeout=12)
                except (OSError, subprocess.TimeoutExpired):
                    subprocess.run([system_exe("taskkill.exe"), "/F", "/T", "/PID", str(process.pid)],
                                   check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    process.wait(timeout=12)


def find_origin(log, process):
    def probe():
        if process.poll() is not None:
            raise AssertionError(f"Portable launcher exited ({process.returncode})")
        hit = re.search(r"Ready: (http://127\.0\.0\.1:[0-9]+)",
                        log.read_text(encoding="utf-8", errors="replace"))
        if not hit:
            return None
        try:
            request(hit[1], "/")
        except URLError:
            return None
        return hit[1]
    return until(probe)


def run(archive):
    with tempfile.TemporaryDirectory(prefix="PAGenT win startup ") as tmp:
        temp = Path(tmp).resolve()
        installation = temp/"中文 发布安装目录"
        with ZipFile(archive) as z:
            for member in z.namelist():
                parts = member.casefold().split("/")
                if parts[1:2] == ["app"]:
                    assert not set(parts[2:]) & {"reports", "chat_history", ".env", "connection.json", "credentials", ".git", "frontend", "node_modules"}, member
                    assert not any(part.startswith("legacy_engine") for part in parts), member
                    assert parts[-1] != "requirements.txt", member
                    assert not parts[-1].endswith(".log") and not parts[-1].startswith(".env."), member
                    assert not parts[-1].endswith((".pem", ".keystore", ".jks", ".p12", ".dpapi")), member
            z.extractall(installation)
        (root,) = [p for p in installation.iterdir() if p.is_dir()]
        data = temp/"测试 研究工作区"
        log = temp/"startup.log"
        env = clean_launch_env(data)
        check = subprocess.run([system_exe("where.exe"), "python.exe"], cwd=temp, env=env,
                               capture_output=True, timeout=15)
        assert check.returncode == 1, check.stdout.decode(errors="replace")
        command = [system_exe("cmd.exe"), "/d", "/c", "call", str(root/"PAGenT.cmd"),
                   "--port", "0", "--no-browser", "--data", str(data)]
        with launched(command, log, env) as process:
            origin = find_origin(log, process)
            html = request(origin, "/").decode()
            assert "PAGenT" in html
            paths = re.findall(r'''(?:src|href)=["'](/assets/[^"']+)["']''', html)
            assert paths and all(len(request(origin, p)) > 100 for p in paths)
            assert obj(origin, "/api/settings")["key_saved"] is False
            assert "PMMA" in [e["id"] for e in obj(origin, "/api/examples")]
            duplicate = subprocess.run(command, cwd=temp, env=env, stdout=subprocess.PIPE,
                                       stderr=subprocess.STDOUT, timeout=25)
            assert duplicate.returncode and b"already running" in duplicate.stdout
            job = {"schema_version": "mechanism-job-v1", "mode": "network",
                   "reactants": ["[CH3:1]", "[CH3:2]"],
                   "conditions": {"allow_thermal": True, "enable_ionic": False, "max_photons": 0},
                   "search": {"depth": 3, "budget": 32, "stop_after_paths": 1, "time_budget_seconds": 10}}
            tid = obj(origin, "/api/import", "POST", job)["id"]
            base = f"/api/tasks/{tid}"
            overview = obj(origin, base)
            obj(origin, base+"/search", "POST", {"task_digest": overview["task_digest"], "language": "en"})
            def finished():
                state = obj(origin, base)
                if state.get("error"):
                    raise AssertionError(state["error"])
                return not state["live"] and state["has_result"]
            until(finished)
            result = obj(origin, base+"/result")
            assert result["network_counts"]["events"] >= 1
            assert result["verification"]["status"] == "passed", result["verification"]
            assert b"<svg" in request(origin, base+"/figure?kind=network&language=en")
            example = obj(origin, "/api/examples/PMMA", "POST", {})["id"]
            saved = f"/api/tasks/{example}"
            assert obj(origin, saved+"/result")["paths"]
            report = request(origin, saved+"/export", "POST", {"format": "html", "language": "both"})
            assert all(x in report for x in (b"<svg", b'lang="zh"', b'lang="en"'))
            bundle_bytes = request(origin, saved+"/export", "POST", {"format": "zip", "language": "both"})
            with ZipFile(io.BytesIO(bundle_bytes)) as bundle:
                assert {"report.zh.html", "report.en.html"}.issubset(bundle.namelist())
        with launched(command, log, env) as process:
            origin = find_origin(log, process)
            assert obj(origin, base+"/result")["verification"]["status"] == "passed"
        print("PASS: packaged Windows launcher, Chinese paths, isolated Python, assets/settings, "
              "singleton, native search, replay, exports, restart persistence")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("Run this release gate on Windows")
    run(args.archive)
