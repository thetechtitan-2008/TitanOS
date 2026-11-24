#!/usr/bin/env python3
"""Boot one private CI test disk twice and authenticate at each LightDM greeter."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

lab = Path(sys.argv[1]).resolve()
assert lab.parent == Path(os.environ["RUNNER_TEMP"]).resolve()
assert (lab / "root.ext4").is_file()
password = (lab / "password").read_text().strip()

def wait_for(check, seconds, message, vm, progress_file=None, idle_limit=None):
    # Installed-theme switching on QEMU TCG can make steady progress for over
    # six minutes. Distinguish a *slow* guest from an actual frozen guest:
    # allow a larger total budget only while the serial marker log advances.
    until = time.monotonic() + seconds
    last_advance = time.monotonic()
    last_size = progress_file.stat().st_size if progress_file and progress_file.exists() else 0
    while time.monotonic() < until:
        if vm.poll() is not None:
            raise RuntimeError(f"VM exited during {message}")
        if check():
            return
        if progress_file is not None:
            size = progress_file.stat().st_size if progress_file.exists() else 0
            if size != last_size:
                last_size = size
                last_advance = time.monotonic()
            elif idle_limit is not None and time.monotonic() - last_advance > idle_limit:
                raise TimeoutError(f"{message}: no new guest progress for {idle_limit}s")
        time.sleep(1)
    raise TimeoutError(f"{message}: total {seconds}s budget exceeded")

def capture_failure_frame(sock_path, output):
    # The original QMP stream has been closed by exception unwinding.
    # Establish a fresh connection instead of using that closed stream.
    with socket.socket(socket.AF_UNIX) as conn:
        conn.settimeout(10)
        conn.connect(str(sock_path))
        with conn.makefile("rwb", buffering=0) as stream:
            greeting = json.loads(stream.readline())
            if "QMP" not in greeting:
                raise RuntimeError("missing QMP greeting")
            for name, args in (
                ("qmp_capabilities", {}),
                ("screendump", {"filename": str(output), "format": "png"}),
            ):
                stream.write((json.dumps({"execute": name, "arguments": args}) + "\n").encode())
                while True:
                    answer = json.loads(stream.readline())
                    if "error" in answer:
                        raise RuntimeError(answer["error"])
                    if "return" in answer:
                        break


def boot(n, expected):
    log = lab / f"session-{n}.log"
    sock = lab / "qmp.sock"
    sock.unlink(missing_ok=True)
    with subprocess.Popen([
        "qemu-system-x86_64", "-machine", "q35,accel=tcg", "-m", "2048", "-smp", "2",
        "-display", "none", "-nic", "none", "-monitor", "none", "-no-reboot",
        "-serial", f"file:{lab}/kernel-{n}.log", "-serial", f"file:{log}",
        "-qmp", f"unix:{sock},server=on,wait=off",
        "-device", "virtio-vga,xres=1920,yres=1080",
        "-drive", f"file={lab}/root.ext4,if=virtio,format=raw",
        "-kernel", str(lab / "vmlinuz"), "-initrd", str(lab / "initrd.img"),
        "-append", "root=/dev/vda rw console=tty0 console=ttyS0,115200"
    ]) as vm:
        try:
            wait_for(sock.is_socket, 45, "QMP startup", vm)
            with socket.socket(socket.AF_UNIX) as conn:
                conn.settimeout(20)
                conn.connect(str(sock))
                with conn.makefile("rwb", buffering=0) as stream:
                    stream.readline()
                    def command(name, args=None):
                        stream.write((json.dumps({"execute":name,"arguments":args or {}})+"\n").encode())
                        while True:
                            result = json.loads(stream.readline())
                            if "error" in result:
                                raise RuntimeError(result["error"])
                            if "return" in result:
                                return
                    command("qmp_capabilities")
                    def seen(marker):
                        output = log.read_text(errors="replace")
                        if "QA_FAILURE" in output:
                            raise RuntimeError(output[-1500:])
                        return marker in output
                    def keys(chars):
                        for k in [*chars, "ret"]:
                            command("send-key", {"keys":[{"type":"qcode","data":k}],"hold-time":80})
                            time.sleep(.25)
                    wait_for(lambda: seen("QA_GREETER"), 360, "graphical greeter", vm)
                    frame = lab / f"greeter-{n}.png"
                    def painted_greeter():
                        command("screendump", {"filename":str(frame),"format":"png"})
                        result = subprocess.run(
                            ["/usr/bin/python3", "tests/verify-installed-uefi-greeter.py", str(frame), "--current-image"],
                            capture_output=True, text=True)
                        if result.returncode:
                            print(result.stderr.strip(), flush=True)
                            time.sleep(4)
                        return result.returncode == 0
                    wait_for(painted_greeter, 240, "painted LightDM login controls", vm)
                    keys("titanqa")
                    time.sleep(3)
                    keys(password)
                    wait_for(lambda: seen("QA_DESKTOP"), 240, "authenticated Xfce desktop", vm)
                    # Seven actual Xfce theme repaints plus Picom crash
                    # recovery exceeded the old fixed 360s budget in TCG,
                    # reaching QA_THEME_APPLIED cosmos before timeout. The
                    # watchdog still fails if the guest stops making serial
                    # progress for four minutes; it cannot mask a true stall.
                    wait_for(lambda: seen(expected), 660, expected, vm,
                             progress_file=log, idle_limit=240)
                    time.sleep(12)
                    command("screendump", {"filename":str(lab/f"desktop-{n}.png"),"format":"png"})
                    # QA_SEEDED follows a guest sync. A virtual power cycle
                    # also tests durability when a desktop intercepts ACPI.
                    # Only the newly provisioned test disk is attached.
                    command("quit")
                    vm.wait(timeout=30)
                    if vm.returncode != 0:
                        raise RuntimeError(f"unexpected emulator exit: {vm.returncode}")
        except Exception as exc:
            # A failed second boot must preserve evidence of *why* the guest
            # never got as far as LightDM. GitHub's artifact quota may block
            # uploaded files, so always print bounded serial diagnostics into
            # the workflow's live logs before shutting down the disposable VM.
            print(f"QA_BOOT_FAILURE boot={n} marker={expected} reason={type(exc).__name__}: {exc}", flush=True)
            for name in (f"kernel-{n}.log", f"session-{n}.log"):
                trace = lab / name
                if trace.is_file():
                    data = trace.read_text(errors="replace")
                    print(f"QA_BOOT_DIAGNOSTIC {name} bytes={len(data)}\n{data[-16000:]}", flush=True)
                else:
                    print(f"QA_BOOT_DIAGNOSTIC {name} MISSING", flush=True)
            if sock.is_socket() and vm.poll() is None:
                try:
                    capture_failure_frame(sock, lab / f"failed-boot-{n}.png")
                    print(f"QA_BOOT_SCREENSHOT failed-boot-{n}.png", flush=True)
                except Exception as screenshot_exc:
                    print(f"QA_BOOT_SCREENSHOT_FAILED {type(screenshot_exc).__name__}: {screenshot_exc}", flush=True)
            raise
        finally:
            if vm.poll() is None:
                vm.terminate()
                vm.wait(timeout=20)
    print(log.read_text(errors="replace"), flush=True)

boot(1, "QA_SEEDED")
boot(2, "QA_PERSISTED")
