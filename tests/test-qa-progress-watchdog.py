#!/usr/bin/env python3
"""Fast deterministic guard for the installed TitanOS two-boot progress watchdog.

Extracts only the pure wait_for function; importing qa-persistence-boot.py
would otherwise launch QEMU, which must never happen in a source QA test.
"""
import ast
import json
from pathlib import Path
import socket
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "scripts/qa-persistence-boot.py").read_text()
tree = ast.parse(src)
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "wait_for")

class Clock:
    def __init__(self):
        self.t = 0
    def monotonic(self):
        return self.t
    def sleep(self, n):
        self.t += n

class VM:
    def __init__(self, clock, stop_at=None):
        self.clock, self.stop_at = clock, stop_at
    def poll(self):
        return 0 if self.stop_at is not None and self.clock.t >= self.stop_at else None

def make_wait(clock):
    ns={"time": clock}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), "<wait_for>", "exec"), ns)
    return ns["wait_for"]

with tempfile.TemporaryDirectory(prefix="titan-progress-qa-") as temp:
    log=Path(temp)/"guest.log"
    log.write_text("QA_DESKTOP\n")
    # Progress at t=2 and t=5 keeps a 3-second idle window alive, even
    # though the full task takes seven seconds. Mirrors slow TCG theme paints.
    clock=Clock()
    wait=make_wait(clock)
    updated=set()
    def eventually_ready():
        if clock.t in (2,5) and clock.t not in updated:
            with log.open("a") as f:
                f.write(f"QA_THEME_APPLIED {clock.t}\n")
            updated.add(clock.t)
        return clock.t>=7
    wait(eventually_ready, 10, "QA_PERSISTED", VM(clock), progress_file=log, idle_limit=3)
    assert clock.t==7
    # Frozen serial output MUST fail despite a generous total budget.
    clock=Clock()
    try:
        make_wait(clock)(lambda:False, 30, "QA_PERSISTED", VM(clock), progress_file=log, idle_limit=3)
    except TimeoutError as e:
        assert "no new guest progress" in str(e)
    else:
        raise AssertionError("stalled VM silently passed")
    # Constantly changing serial log cannot bypass the TOTAL deadline.
    clock=Clock()
    def always_writing():
        with log.open("a") as f: f.write("still painting\n")
        return False
    try:
        make_wait(clock)(always_writing, 6, "QA_PERSISTED", VM(clock), progress_file=log, idle_limit=3)
    except TimeoutError as e:
        assert "total 6s budget exceeded" in str(e)
    else:
        raise AssertionError("unbounded serial progress")
    # A dead QEMU process aborts independently of any log activity.
    clock=Clock()
    try:
        make_wait(clock)(lambda:False, 10, "QA_PERSISTED", VM(clock,stop_at=2))
    except RuntimeError as e:
        assert "VM exited during" in str(e)
    else:
        raise AssertionError("dead guest was accepted")
    clock=Clock()
    make_wait(clock)(lambda:True, 1, "QA_PERSISTED", VM(clock))

# The exception path must open a fresh QMP connection: an earlier version
# tried reusing an already closed stream and lost the only failure screenshot.
shot_fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
               and n.name == "capture_failure_frame")
shot_ns = {"socket": socket, "json": json}
exec(compile(ast.Module(body=[shot_fn], type_ignores=[]),
             "<qmp_capture>", "exec"), shot_ns)
with tempfile.TemporaryDirectory(prefix="titan-qmp-qa-") as temp:
    sock_path=Path(temp)/"qmp.sock"
    image_path=Path(temp)/"failed-boot.png"
    server=socket.socket(socket.AF_UNIX)
    server.bind(str(sock_path))
    server.listen(1)
    received=[]
    errors=[]
    def fake_qmp():
        try:
            conn,_=server.accept()
            with conn, conn.makefile("rwb", buffering=0) as io:
                io.write(b'{"QMP":{"version":{}}}\n')
                for _ in range(2):
                    req=json.loads(io.readline())
                    received.append(req)
                    io.write(b'{"return":{}}\n')
        except Exception as error:
            errors.append(error)
        finally:
            server.close()
    worker=threading.Thread(target=fake_qmp, daemon=True)
    worker.start()
    shot_ns["capture_failure_frame"](sock_path, image_path)
    worker.join(3)
    assert not worker.is_alive() and not errors, errors
    assert [q["execute"] for q in received] == ["qmp_capabilities", "screendump"]
    assert received[1]["arguments"] == {"filename":str(image_path),"format":"png"}

assert "wait_for(lambda: seen(expected), 660, expected, vm," in src
assert "progress_file=log, idle_limit=240" in src
assert "QA_BOOT_DIAGNOSTIC" in src
assert "capture_failure_frame(sock," in src
assert '"qmp_capabilities"' in src and '"screendump"' in src
print("PASS: installed two-boot progress watchdog accepts slow theme switching, rejects stalled/dead guests and enforces total timeout")
