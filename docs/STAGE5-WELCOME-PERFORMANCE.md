# TitanOS Stage 5 — measured native Welcome construction latency

Date: 22 November 2026. Scope: existing `~/my-os` TitanOS GTK3 Welcome app,
run directly under the development laptop's Windows WSLg X11 display (not a
QEMU guest, installed OS or GPU performance certification).

## Results

| Code | Native GTK window-constructor median | Highest of six samples |
|---|---:|---:|
| Prior code at `3656978` | **1721.53 ms** | 1924.94 ms |
| Stage 5 lazy-app code at `fa969bd` | **520.37 ms** | 542.01 ms |

This is approximately **69.8% less Gtk.Window object construction time** for
the tested Welcome application path, on this one host and this workload.
Six constructions per version were executed with fresh transient theme-state
paths. Both versions used the same checked-in theme/icon data and GTK3 runtime.
Neither benchmark painted a real user desktop or included Python process startup.

### Why the improvement is real

The earlier constructor created a GUI card for every visible installed Gio
desktop application before the user entered Applications. The new constructor
builds the 14 featured app cards but postpones the full native app catalogue
until that page is selected. A user returning to Applications reuses the
catalogue; an AppInfoMonitor signal refreshes it after package changes, without
periodic polling. Search skips GTK Grid removal/reattachment when results
haven't changed.

Actual GTK integration regression now asserts no full native scan before
Applications selection, one scan on first opening, no redundant scan on
repeat opening, and reload on an app-catalog change. WSLg GTK 1× and 2×
validation plus full source QA **PASS**.

### How to reproduce

Run `bash tools/measure-welcome-construction-wsl.sh` in the project Debian
WSL session with WSLg available. The wrapper uses the project build-root GTK
libraries, and the benchmark reads the baseline from Git rather than changing
or resetting the current branch.

**Important boundary:** These numbers are not initial Xfce desktop boot time,
real installed-app launch latency, compositor frame pacing, full-window
animation FPS, native 4K monitor performance or stable hardware acceleration.
The cloud-built new ISO and an authenticated installed-system reboot still
require independent acceptance. The original Titan Original wallpaper and
all five additional themes remain preserved.

**Independent repeat using the checked-in benchmark script:** baseline median **1768.9 ms**, current median **554.3 ms**, a **68.7%** reduction (six samples per version, both on WSLg; process-exit code 0). The two trials are separate microbenchmarks and should not be misrepresented as a full-system FPS result.
