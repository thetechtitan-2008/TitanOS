#!/usr/bin/env python3
"""Read X11 compositor-manager selection, without modifying any host settings."""
import ctypes
import sys

x11 = ctypes.CDLL("libX11.so.6")
x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
x11.XOpenDisplay.restype = ctypes.c_void_p
x11.XInternAtom.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
x11.XInternAtom.restype = ctypes.c_ulong
x11.XGetSelectionOwner.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
x11.XGetSelectionOwner.restype = ctypes.c_ulong
x11.XCloseDisplay.argtypes = [ctypes.c_void_p]

if len(sys.argv) != 2 or sys.argv[1] not in ("active", "inactive"):
    raise SystemExit("Usage: check-x11-compositor-owner.py active|inactive")
display = x11.XOpenDisplay(None)
if not display:
    raise SystemExit("FAIL: cannot connect to disposable X display")
try:
    atom = x11.XInternAtom(display, b"_NET_WM_CM_S0", False)
    owner = x11.XGetSelectionOwner(display, atom)
    actual = "active" if owner else "inactive"
    if actual != sys.argv[1]:
        raise SystemExit(f"FAIL: X11 compositor selection was {actual}, expected {sys.argv[1]}")
    print(f"PASS: X11 screen 0 compositing selection {actual} (owner={owner})")
finally:
    x11.XCloseDisplay(display)
