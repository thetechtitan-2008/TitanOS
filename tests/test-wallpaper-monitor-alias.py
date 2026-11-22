#!/usr/bin/env python3
"""Regression for XRandR monitor names differing from Xfdesktop's saved slot."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "config/includes.chroot/usr/local/share/titanos/appearance.py"
spec = importlib.util.spec_from_file_location("titanos_appearance_alias", APP)
appearance = importlib.util.module_from_spec(spec)
spec.loader.exec_module(appearance)

class WallpaperAliases(unittest.TestCase):
    def setUp(self):
        self.theme = appearance.THEME_BY_ID["obsidian"]
        self.wallpaper = str(appearance.asset_locations(self.theme)[0])

    def changes(self, outputs, aliases):
        with patch.object(appearance, "display_outputs", return_value=("0", outputs)), \
             patch.object(appearance, "workspace_indices", return_value=range(2)), \
             patch.object(appearance, "xfget",
                 side_effect=lambda channel, key: "/original.png" if key in aliases else None):
            return appearance.theme_property_changes(self.theme)

    def test_existing_original_virtual_slot_gets_updated_when_vga_name_differs(self):
        saved = "/backdrop/screen0/monitorVirtual-1/workspace0/last-image"
        changes = self.changes(["VGA-1"], {saved})
        for monitor in ("VGA-1", "Virtual-1"):
            for n in (0, 1):
                self.assertIn(("xfce4-desktop",
                    f"/backdrop/screen0/monitor{monitor}/workspace{n}/last-image",
                    "string", self.wallpaper), changes)
        self.assertEqual(len(set(changes)), len(changes))

    def test_no_unnecessary_alias_on_regular_machine(self):
        changes = self.changes(["HDMI-1"], set())
        self.assertFalse(any("monitorVirtual-1" in key for _ch, key, _kind, _value in changes))

    def test_no_duplicate_when_xrandr_already_names_virtual_output(self):
        changes = self.changes(["Virtual-1"],
            {"/backdrop/screen0/monitorVirtual-1/workspace0/last-image"})
        matches = [v for v in changes if
            v[1] == "/backdrop/screen0/monitorVirtual-1/workspace0/last-image"]
        self.assertEqual(len(matches), 1)

if __name__ == "__main__":
    unittest.main()
