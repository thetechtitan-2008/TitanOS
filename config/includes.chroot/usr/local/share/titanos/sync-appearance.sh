#!/bin/sh
# TitanOS per-user XFCE login reconciliation. No privileged operations.
# Delay once for xfconf/XRandR; retry once if the first query races startup.
# Runs only via /etc/xdg/autostart/titanos-appearance-session.desktop.
sleep 3
python3 /usr/local/share/titanos/appearance.py --sync && exit 0
sleep 4
python3 /usr/local/share/titanos/appearance.py --sync
