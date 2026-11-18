#!/usr/bin/env python3
"""TitanOS Installer Lab — human-confirmed alpha safety interstitial.

This GUI is non-privileged, does not modify disks, and only opens Calamares
after the user confirms a checked disposable virtual target. Independent
Calamares authentication and target confirmation are still mandatory.
"""
from __future__ import annotations

import subprocess
import sys

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib

from installer_probe import probe_guest


def show_message(title: str, explanation: str, kind=Gtk.MessageType.WARNING) -> None:
    window = Gtk.MessageDialog(
        message_type=kind, buttons=Gtk.ButtonsType.CLOSE,
        text=title, modal=True
    )
    window.format_secondary_text(explanation)
    window.run()
    window.destroy()


def main() -> int:
    allowed, details = probe_guest()
    if not allowed:
        show_message("Installer Lab is locked for your safety", details)
        return 2

    prompt = Gtk.MessageDialog(
        message_type=Gtk.MessageType.WARNING,
        buttons=Gtk.ButtonsType.NONE, text="TitanOS Installer Lab — EXPERIMENTAL",
        modal=True
    )
    prompt.format_secondary_markup(
        "<b>" + GLib.markup_escape_text(details) + "</b>\n\n"
        "The experimental installer can erase the destination's contents. "
        "Proceed only if you intentionally created an EMPTY project-local "
        "virtual disk specifically for TitanOS. Never attach Windows disks "
        "or somebody else's external SSD.\n\n"
        "Calamares requests authentication separately. The documented live "
        "session account uses the standard Debian Live credential. "
        "You must independently review the installer's target disk."
    )
    prompt.add_button("Cancel", Gtk.ResponseType.CANCEL)
    prompt.add_button("Open experimental installer", Gtk.ResponseType.OK)
    decision = prompt.run()
    prompt.destroy()
    if decision != Gtk.ResponseType.OK:
        return 0
    try:
        subprocess.Popen(
            ["/usr/bin/calamares-install-debian"], start_new_session=True
        )
        return 0
    except OSError as exc:
        show_message("Could not open the installer", str(exc),
                     Gtk.MessageType.ERROR)
        return 1


if __name__ == "__main__":
    sys.exit(main())
