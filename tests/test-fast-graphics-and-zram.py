#!/usr/bin/env python3
"""TitanOS fast-but-safe compositor/GPU and low-RAM policy regressions.

No real GPU modes, permissions, system memory, disk or Windows settings change.
All native-device paths and renderer probes are deterministic test fixtures.
"""
import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "config/includes.chroot/usr/local/share/titanos"
spec = importlib.util.spec_from_file_location("titanos_optimized_picom", APP / "picom-session.py")
picom = importlib.util.module_from_spec(spec)
spec.loader.exec_module(picom)

INTEL = """name of display: :0
    Accelerated: yes
OpenGL renderer string: Mesa Intel(R) Iris(R) Xe Graphics (TGL GT2)
"""
SOFT = """name of display: :0
    Accelerated: no
OpenGL renderer string: llvmpipe (LLVM 19.1.7)
"""
D3D = """name of display: :0
    Accelerated: yes
OpenGL renderer string: D3D12 (Intel(R) Iris(R) Xe Graphics)
"""


class HardwareSafeCompositor(unittest.TestCase):
    def test_only_physical_intel_hardware_renderer_passes(self):
        self.assertTrue(picom.valid_intel_glx(INTEL))
        for negative in (
            SOFT, D3D, INTEL.replace("Accelerated: yes", "Accelerated: no"),
            INTEL.replace("Intel(R) Iris(R) Xe", "llvmpipe (Intel)"),
            INTEL.replace("Intel(R) Iris(R) Xe", "virgl Intel"),
            "", "OpenGL renderer string: Mesa Intel(R) Graphics",
        ):
            with self.subTest(negative=negative):
                self.assertFalse(picom.valid_intel_glx(negative))

    def test_virtual_guest_and_wsl_rejected_before_glx_probe(self):
        with patch.dict(os.environ, {"DISPLAY":":0","WSL_INTEROP":"safe-test"}, clear=True):
            with patch.object(picom, "run") as run:
                self.assertFalse(picom.native_intel_gpu())
                run.assert_not_called()
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(picom.native_intel_gpu())

    def test_verified_native_device_required_for_hardware_glx(self):
        with tempfile.TemporaryDirectory(prefix="titan-glx-policy-") as tmp:
            base=Path(tmp)
            for name in ("osrelease","dev/dri/renderD128","sys/class/drm/renderD128/device/vendor"):
                p=base/name
                p.parent.mkdir(parents=True,exist_ok=True)
                p.touch()
            (base/"osrelease").write_text("6.12.0 Linux\n")
            vendor=base/"sys/class/drm/renderD128/device/vendor"
            vendor.write_text("0x8086\n")
            realpath=Path
            def fake_path(value):
                name=str(value)
                for prefix,suffix in (
                    ("/proc/sys/kernel/osrelease", "osrelease"),
                    ("/dev/dri", "dev/dri"),
                    ("/sys/class/drm", "sys/class/drm"),
                ):
                    if name.startswith(prefix):
                        return base/suffix/name[len(prefix):].lstrip("/")
                return realpath(value)
            class Virt:
                def __init__(self,returncode):
                    self.returncode=returncode

            with patch.dict(os.environ, {"DISPLAY":":0","XDG_SESSION_TYPE":"x11"}, clear=True):
                with patch.object(picom, "Path", side_effect=fake_path), \
                     patch.object(picom, "run", return_value=INTEL):
                    with patch.object(picom.subprocess, "run", return_value=Virt(1)):
                        self.assertTrue(picom.native_intel_gpu())
                    with patch.object(picom.subprocess, "run", return_value=Virt(0)):
                        self.assertFalse(picom.native_intel_gpu())
                    vendor.write_text("0x1af4\n")
                    with patch.object(picom.subprocess, "run", return_value=Virt(1)):
                        self.assertFalse(picom.native_intel_gpu())

    def test_backend_launch_preserves_full_effects_and_reduced_motion(self):
        with patch.object(picom.os,"execvp") as spawn, \
             patch.object(picom, "run",return_value="true"), \
             patch.object(picom,"native_intel_gpu",return_value=True):
            picom.launch()
            spawn.assert_called_once_with("picom",[
                "picom", "--config", str(APP/"picom-motion.conf"), "--backend", "glx"
            ])
        with patch.object(picom.os,"execvp") as spawn, \
             patch.object(picom, "run",return_value="false"), \
             patch.object(picom,"native_intel_gpu",return_value=True):
            picom.launch()
            spawn.assert_called_once_with("picom",[
                "picom", "--config", str(APP/"picom-intel-fast.conf"), "--backend", "glx"
            ])
        with patch.object(picom.os,"execvp") as spawn, \
             patch.object(picom, "run",return_value="false"), \
             patch.object(picom,"native_intel_gpu",return_value=False):
            picom.launch()
            spawn.assert_called_once_with("picom",[
                "picom", "--config", str(APP/"picom-software-fast.conf"), "--backend", "xrender"
            ])
        with patch.object(picom.os,"execvp") as spawn, \
             patch.object(picom, "run",return_value="true"), \
             patch.object(picom,"native_intel_gpu",return_value=False):
            picom.launch()
            spawn.assert_called_once_with("picom",[
                "picom", "--config", str(APP/"picom-software-motion.conf"), "--backend", "xrender"
            ])
        # The compositor still has a safe rollback, never a crash respawn loop.
        unit=(ROOT/"config/includes.chroot/usr/lib/systemd/user/titanos-picom.service").read_text()
        self.assertIn("ExecStopPost=",unit)
        self.assertIn("Restart=no",unit)
        self.assertNotIn("Restart=always",unit)
        for conf in ("picom-base.conf", "picom-motion.conf"):
            settings = (APP / conf).read_text()
            self.assertIn("use-damage = true;", settings)
            self.assertIn("unredir-if-possible = true;", settings)
            self.assertIn("vsync = true;", settings)
            self.assertIn("blur-background = true;", settings)
        self.assertIn('animations = (', (APP / 'picom-motion.conf').read_text())
        for name in ("picom-software-fast.conf", "picom-software-motion.conf"):
            conf=(APP / name).read_text()
            self.assertIn('backend = "xrender";', conf)
            self.assertIn('vsync = false;', conf)
            self.assertIn('use-damage = true;', conf)
            self.assertIn('unredir-if-possible = true;', conf)
            self.assertIn('blur-method = "none";', conf)
            self.assertIn('opacity = 1.0; blur-background = false;', conf)
            self.assertNotIn('blur-background = true;', conf)
        native_fast = (APP / 'picom-intel-fast.conf').read_text()
        for expected in ('backend = "glx";', 'vsync = true;',
                         'use-damage = true;', 'blur-method = "none";',
                         'opacity = 1.0; blur-background = false;'):
            self.assertIn(expected, native_fast)
        self.assertNotIn('animations =', native_fast)
        self.assertNotIn('blur-background = true;', native_fast)
        self.assertNotIn('animations =', (APP / "picom-software-fast.conf").read_text())
        self.assertIn('animations =', (APP / "picom-software-motion.conf").read_text())
        assert (ROOT / "config/includes.chroot/usr/share/applications").is_dir()

    def test_zram_only_inside_titanos_and_bounded_compression(self):
        file=ROOT/"config/includes.chroot/etc/systemd/zram-generator.conf"
        conf=file.read_text()
        packages=(ROOT/"config/package-lists/titan-desktop.list.chroot").read_text()
        self.assertIn("\nsystemd-zram-generator\n", packages)
        self.assertIn("[zram0]",conf)
        self.assertIn("zram-size = min(ram / 2, 2048)",conf)
        self.assertIn("compression-algorithm = lz4",conf)
        self.assertIn("swap-priority = 100",conf)
        for dangerous in ("ExecStart=", "/dev/sd", "/dev/nvme", "swapoff", "sysctl", "sudo"):
            self.assertNotIn(dangerous,conf)
        # Nothing is written to host /etc/systemd or modified until rebuilding
        # the *guest* live ISO in an isolated builder.


class NativeIntelGraphicsPackages(unittest.TestCase):
    def test_supported_graphics_stack_is_explicitly_packaged(self):
        packages=(ROOT / 'config/package-lists/titan-desktop.list.chroot').read_text().splitlines()
        for package in ('firmware-intel-graphics', 'libgl1-mesa-dri',
                        'mesa-vulkan-drivers', 'intel-media-va-driver', 'mesa-utils'):
            with self.subTest(package=package):
                self.assertEqual(packages.count(package), 1)
        build=(ROOT / 'scripts/configure.sh').read_text()
        self.assertIn('non-free-firmware', build)
        release=(ROOT / 'scripts/release-check.sh').read_text()
        for package in ('firmware-intel-graphics', 'libgl1-mesa-dri',
                        'mesa-vulkan-drivers', 'intel-media-va-driver'):
            self.assertIn(package, release)
        self.assertNotIn('xserver-xorg-video-intel\n', packages)

    def test_release_manifest_accepts_exact_native_arch_names(self):
        # Reproduce the Debian 13 manifest spelling that the initial ISO
        # build rejected: unqualified firmware and multiarch Mesa packages.
        release = (ROOT / 'scripts/release-check.sh').read_text()
        self.assertIn('(:[a-z0-9]+)?[[:space:]]', release)
        samples = (('firmware-intel-graphics', 'firmware-intel-graphics'),
                   ('libgl1-mesa-dri', 'libgl1-mesa-dri:amd64'),
                   ('mesa-vulkan-drivers', 'mesa-vulkan-drivers:amd64'),
                   ('intel-media-va-driver', 'intel-media-va-driver:amd64'))
        for pkg, line in samples:
            regex = f'^{pkg}(:[a-z0-9]+)?[[:space:]]'
            line = line + chr(9) + '1' + chr(10)
            with self.subTest(pkg=pkg):
                self.assertEqual(subprocess.run(['grep','-Eq',regex],
                                                 input=line, text=True).returncode, 0)
                self.assertNotEqual(subprocess.run(['grep','-Eq',regex],
                        input='wrong-' + line, text=True).returncode, 0)


if __name__=="__main__":
    unittest.main()
