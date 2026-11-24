#!/usr/bin/env python3
"""Regression checks for Picom opt-in and Xfwm4 rollback, no GUI/root needed."""
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "config/includes.chroot/usr/local/share/titanos"
spec = importlib.util.spec_from_file_location("titanos_picom_session", APP / "picom-session.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PicomSafety(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        state = Path(self.tmp.name)
        for key, value in (("STATE", state), ("CHOICE", state / "picom-enabled"),
                           ("BACKUP", state / "xfwm-before-picom")):
            setattr(module, key, value)

    def test_restores_previous_true_without_overriding_user_choice(self):
        module.BACKUP.write_text("true\n")
        calls = []
        with patch.object(module, "run", side_effect=lambda *a, **k: calls.append(a)):
            module.restore()
        self.assertEqual(calls, [tuple(module.XFWM + ["-s", "true"])])
        self.assertFalse(module.BACKUP.exists())

    def test_restores_originally_disabled_compositor(self):
        module.BACKUP.write_text("false\n")
        calls = []
        with patch.object(module, "run", side_effect=lambda *a, **k: calls.append(a)):
            module.restore()
        self.assertEqual(calls, [tuple(module.XFWM + ["-s", "false"])])

    def test_unexpected_picom_crash_disables_effects_and_restores_xfwm(self):
        module.CHOICE.touch()
        module.BACKUP.write_text("true\n")
        calls = []
        with patch.dict(module.os.environ, {"SERVICE_RESULT": "signal"}), \
             patch.object(module, "run", side_effect=lambda *a, **k: calls.append(a)):
            module.restore()
        self.assertFalse(module.CHOICE.exists())
        self.assertFalse(module.BACKUP.exists())
        self.assertEqual(calls, [tuple(module.XFWM + ["-s", "true"])])

    def test_clean_service_stop_leaves_optin_for_manager_to_handle(self):
        module.CHOICE.touch()
        module.BACKUP.write_text("false\n")
        with patch.dict(module.os.environ, {"SERVICE_RESULT": "success"}), \
             patch.object(module, "run"):
            module.restore()
        self.assertTrue(module.CHOICE.exists())
        self.assertFalse(module.BACKUP.exists())

    def test_abnormal_service_end_without_backup_clears_stale_optin(self):
        module.CHOICE.touch()
        with patch.dict(module.os.environ, {"SERVICE_RESULT": "exit-code"}):
            module.restore()
        self.assertFalse(module.CHOICE.exists())

    def test_refuses_tampered_rollback_value(self):
        module.BACKUP.write_text("anything")
        with self.assertRaises(ValueError):
            module.restore()
        self.assertTrue(module.BACKUP.exists())

    def test_failed_start_clears_opt_in_and_restores(self):
        module.CHOICE.touch()
        operations = []
        def service(action):
            operations.append(action)
            if action == "start":
                raise subprocess.CalledProcessError(1, "systemctl")
        with patch.object(module, "service", side_effect=service), \
             patch.object(module, "restore", side_effect=lambda: operations.append("restore")):
            with self.assertRaises(subprocess.CalledProcessError):
                module.start()
        self.assertEqual(operations, ["start", "stop", "restore"])
        self.assertFalse(module.CHOICE.exists())

    def test_start_success_saves_choice(self):
        with patch.object(module, "service") as service, \
             patch.object(module, "active", return_value=True), \
             patch.object(module.time, "sleep"):
            module.start()
        service.assert_called_once_with("start")
        self.assertTrue(module.CHOICE.exists())

    def test_no_silent_enable_at_login(self):
        with patch.object(module, "start") as start, \
             patch.object(module, "restore") as restore:
            module.main("login")
        start.assert_not_called()
        restore.assert_not_called()

    def test_stale_backup_restored_on_login(self):
        module.BACKUP.touch()
        with patch.object(module, "start") as start, \
             patch.object(module, "restore") as restore:
            module.main("login")
        start.assert_not_called()
        restore.assert_called_once()

    def test_restart_on_reduced_motion(self):
        module.CHOICE.touch()
        with patch.object(module, "start") as start:
            module.main("reload")
        start.assert_called_once_with(restart=True)

    def test_packaging_and_optional_controls(self):
        package = (ROOT / "config/package-lists/titan-desktop.list.chroot").read_text()
        self.assertIn("\npicom\n", package)
        service = (ROOT / "config/includes.chroot/usr/lib/systemd/user/titanos-picom.service").read_text()
        self.assertIn("Type=simple", service)
        self.assertIn("ExecStartPre=", service)
        self.assertIn("ExecStopPost=", service)
        self.assertIn("StartLimitIntervalSec=30", service)
        self.assertIn("StartLimitBurst=6", service)
        # The first enable plus two legitimate motion restarts must fit
        # within the bounded start limit; crashes must never auto-respawn.
        self.assertIn("Restart=no", service)
        self.assertNotIn("Restart=always", service)
        auto = (ROOT / "config/includes.chroot/etc/xdg/autostart/titanos-optional-effects.desktop").read_text()
        self.assertIn("picom-session.py login", auto)
        disabled_default = (ROOT / "config/includes.chroot/etc/xdg/autostart/picom.desktop").read_text()
        self.assertIn("Hidden=true", disabled_default)
        full = (APP / "picom-motion.conf").read_text()
        self.assertIn("hide", full)
        self.assertIn("show", full)
        self.assertIn("animations", full)
        safe = (APP / "picom-base.conf").read_text()
        self.assertIn('backend = "xrender"', safe)
        self.assertIn('blur-method = "kernel"', safe)
        self.assertNotIn("animations =", safe)

    def test_appearance_handoff_allows_bounded_slow_vm_startup(self):
        source = (APP / "appearance.py").read_text(encoding="utf-8")
        # The general Xfce command timeout remains short, but a real Picom
        # restart in a software-emulated desktop can require >8 seconds.
        self.assertIn("def run(argv, required=True, timeout=8):", source)
        self.assertIn('"reload"], timeout=35)', source)
        self.assertIn('action], timeout=35)', source)


if __name__ == "__main__":
    unittest.main()
