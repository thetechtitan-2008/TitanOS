#!/usr/bin/env python3
"""Exercise Installer Lab's disk safety boundary using fake command responses."""
from __future__ import annotations
import importlib.util
import json
from pathlib import Path
import subprocess
from unittest.mock import patch

module_path = (Path(__file__).resolve().parents[1] /
               "config/includes.chroot/usr/local/share/titanos/installer_probe.py")
spec = importlib.util.spec_from_file_location("titanos_installer_probe", module_path)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def reply(code=0, stdout=""):
    return subprocess.CompletedProcess(args=[], returncode=code, stdout=stdout, stderr="")


def try_layout(virtual, disks, ok: bool):
    data = json.dumps({"blockdevices": disks})
    with patch.object(module.subprocess, "run", side_effect=[
        reply(0 if virtual != "none" else 1, virtual),
        reply(0, data),
    ] if virtual != "none" else [reply(1, "none")]):
        accepted, _details = module.probe_guest()
        assert accepted is ok, (virtual, disks, accepted)


good = {"name": "vda", "size": 24 * 1024 ** 3, "type": "disk", "model": ""}
try_layout("kvm", [good, {"name": "sr0", "size": 1200000000, "type": "rom"}], True)
try_layout("qemu", [good], True)
try_layout("none", [good], False)
try_layout("kvm", [{"name": "sda", "size": 24 * 1024 ** 3, "type": "disk"}], False)
try_layout("kvm", [good, {"name": "sda", "size": 100 * 1024 ** 3, "type": "disk"}], False)
try_layout("kvm", [], False)
try_layout("kvm", [{"name": "vda", "size": 512 * 1024 ** 3, "type": "disk"}], False)
try_layout("kvm", [{"name": "vda", "size": 2 * 1024 ** 3, "type": "disk"}], False)
try_layout("hyperv", [good], False)
with patch.object(module.subprocess, "run",
                  side_effect=[reply(0, "kvm"), reply(0, "not JSON")]):
    assert module.probe_guest()[0] is False
with patch.object(module.subprocess, "run",
                  side_effect=OSError("Read-only probe failed")):
    assert module.probe_guest()[0] is False
print("PASS: Installer Lab allows only one 16–128 GiB virtio test disk in QEMU/KVM.")
