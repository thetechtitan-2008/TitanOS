#!/bin/sh
# Post-authentication graphical session only, with a hard timeout.
STATE="${XDG_STATE_HOME:-$HOME/.local/state}/titanos"
if [ ! -e "$STATE/intro-disabled" ]; then
    /usr/bin/timeout --kill-after=2s 10s /usr/bin/python3 /usr/local/share/titanos/login-intro.py || true
fi
exec /usr/bin/python3 /usr/local/share/titanos/welcome.py --first-run
