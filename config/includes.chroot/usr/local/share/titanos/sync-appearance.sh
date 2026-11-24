#!/bin/sh
# TitanOS per-user XFCE login reconciliation. No privileged operations.
# Delay once for xfconf/XRandR; retry once if the first query races startup.
# Runs only via /etc/xdg/autostart/titanos-appearance-session.desktop.
sleep 3
# For a completely new 4K-only user session, pick 2× GTK once. Respect
# existing Xfce settings and explicit TitanOS 1×/2× selections forever.
python3 /usr/local/share/titanos/appearance.py --auto-scale || true
python3 /usr/local/share/titanos/appearance.py --sync && exit 0
sleep 4
python3 /usr/local/share/titanos/appearance.py --auto-scale || true
python3 /usr/local/share/titanos/appearance.py --sync
