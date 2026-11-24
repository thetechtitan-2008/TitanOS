#!/usr/bin/env python3
"""Regression: 4K wallpaper verifier cannot accept a stale Original frame.

Runs with system GdkPixbuf on a disposable CI runner. Never needs a VM,
privileged access, image generation, or modification of original assets.
"""
from importlib import util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = util.spec_from_file_location(
    "titanos_4k_wallpaper", ROOT / "tests/verify-live-4k-wallpaper.py")
module = util.module_from_spec(spec)
spec.loader.exec_module(module)


class ActualPixelRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = module.expected_background("original")
        cls.imperial = module.expected_background("imperial")

    def test_actual_source_backgrounds_accept(self):
        self.assertEqual(module.verify(self.original, self.original, "original"), 0)
        self.assertEqual(module.verify(self.imperial, self.imperial, "imperial"), 0)

    def test_stale_original_rejected_when_imperial_selected(self):
        with self.assertRaisesRegex(AssertionError, "did not repaint.*worst samples.*actual=.*expected="):
            module.verify(self.original, self.imperial, "imperial")

    def test_stale_imperial_rejected_when_original_restored(self):
        with self.assertRaisesRegex(AssertionError, "did not repaint"):
            module.verify(self.imperial, self.original, "original")

    def test_wrong_framebuffer_dimensions_rejected(self):
        from gi.repository import GdkPixbuf
        smaller = self.original.scale_simple(
            1920, 1080, GdkPixbuf.InterpType.BILINEAR)
        with self.assertRaisesRegex(AssertionError, "3840x2160"):
            module.verify(smaller, self.original, "original")


if __name__ == "__main__":
    unittest.main()
