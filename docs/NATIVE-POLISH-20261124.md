# TitanOS native desktop feedback — development candidate

Based on the first physical HP Iris Xe live session (native 1080p/60.02 Hz GPU qualification passed; GTK p95 16.67 ms). This branch preserves the existing verified Stage 5 ISO and all six themes.

Source changes:
- Explicit PipeWire Bluetooth codec and PulseAudio compatibility packages; new-session event-driven BlueZ playback routing selects newly available wireless sinks and moves active playback. Manual output selections remain until another Bluetooth sink appears. Quick Settings exposes opt-out and Sound settings. Actual earbuds/A2DP playback needs physical testing.
- Libinput tap-to-click on supported touchpad devices, with per-user opt-out, without changing mouse button settings. New login task reapplies it; physical touchpad test pending.
- Top bar 48 px / 26 px icons; dock 78 px / 56 px icons; calculator and capture launcher; larger menu. All six existing icon families and original wallpaper retained.
- Quick Settings (Win+I) has system-wide Pearl light theme and previous dark theme restoration, plus speed presets and device controls. Pearl has a distinct light GTK palette, window decorations and icon family. Software Center now follows the light Arc theme.
- Native Capture (Win+G), compact GTK animated reveal, full-screen X11 recording, 720p performance/1080p quality at 30 fps, optional desktop playback audio, MKV with graceful stop; no background encoding when idle. Files saved in Videos/TitanOS Captures. Actual capture overhead and recording quality need hardware validation.
- Real calculator already included; dock/menu access added. Existing repository software installation retained, explicit GDebi graphical installer for trusted downloaded Debian .deb files added. Does not promise Windows .exe compatibility.
- Shorter GTK hover transition and opt-in fast/balanced settings preserve the working hardware graphics path. No unsupported whole-OS speed claim.

Acceptance: run source/mocked tests, fresh build/manifest, boot in disposable VM, verify light/dark and icons, then physically boot candidate and test earbuds, tapping, recording, apps, and responsiveness. No reflash of the previously proven SSD without a verified replacement. Live USB app installs/recordings remain temporary unless saved externally. No Windows partitions or drivers modified.
