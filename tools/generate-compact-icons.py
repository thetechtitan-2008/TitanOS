#!/usr/bin/env python3
"""Rebuild original, high-contrast TitanOS glyphs for tiny panel/menu sizes.

Normal 44-128px dock artwork retains its existing detailed scalable treatment.
At 16-24px, bold simplified silhouettes avoid muddy background detail.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEME = ROOT / "config/includes.chroot/usr/share/icons/Titan-Cosmos"
SHELL = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">
<rect x="0.8" y="0.8" width="30.4" height="30.4" rx="8"
 fill="#101c35" stroke="#344b70" stroke-width="1.2"/>
<g stroke-linecap="round" stroke-linejoin="round">{glyph}</g>
</svg>
"""

GLYPHS = {
    "titan": """<ellipse cx="16" cy="16" rx="12" ry="6.5" transform="rotate(-32 16 16)"
 fill="none" stroke="#8bcffa" stroke-width="3.2"/>
<circle cx="16" cy="16" r="6.3" fill="#0b1028" stroke="#b6a6ff" stroke-width="2.8"/>
<circle cx="16" cy="16" r="2.3" fill="#dffaff"/>""",
    "folder": """<path d="M4.4 11.5V9.3c0-1.5 1.2-2.8 2.8-2.8h8.2l3 3.2h6.3
c1.7 0 2.9 1.3 2.9 3v11.7H4.4z" fill="#284d71"
stroke="#79dceb" stroke-width="2.5"/>
<path d="M4.7 14.6h22.6l-2.3 11H7z" fill="#396ca0"
stroke="#a5caff" stroke-width="2"/>
<path d="M11 20h10" stroke="#d4edff" stroke-width="2.2"/>""",
    "browser": """<circle cx="16" cy="16" r="11.1" fill="#182948"
stroke="#81e3eb" stroke-width="2.6"/>
<ellipse cx="16" cy="16" rx="4.6" ry="10.6" fill="none"
stroke="#bba2ff" stroke-width="2.1"/>
<path d="M5.7 16h20.6M8 10.2h16M8 21.8h16" fill="none"
stroke="#a9d5ff" stroke-width="1.8"/>""",
    "terminal": """<rect x="4.4" y="5.6" width="23.2" height="20.8" rx="4.4"
fill="#1b2a4e" stroke="#a69cff" stroke-width="2.1"/>
<path d="M5.7 11h20.6" stroke="#688dcd" stroke-width="2"/>
<circle cx="9" cy="8.5" r="1" fill="#81e7ed"/>
<circle cx="12.3" cy="8.5" r="1" fill="#c5a8fa"/>
<path d="M9 15l5 4-5 4M17 23h6" fill="none"
stroke="#7fe5ee" stroke-width="2.5"/>""",
    "settings": """<circle cx="16" cy="16" r="10.7" fill="#233356"
stroke="#a9a0f9" stroke-width="2.5"/>
<path d="M16 3.9v4.4M16 23.7v4.4M3.9 16h4.4M23.7 16h4.4
M7.4 7.4l3.1 3.1M21.5 21.5l3.1 3.1M24.6 7.4l-3.1 3.1
M10.5 21.5l-3.1 3.1" stroke="#83dce7" stroke-width="2.8"/>
<circle cx="16" cy="16" r="4" fill="#101c35"
stroke="#dfd0ff" stroke-width="2.2"/>""",
    "editor": """<path d="M8 4.5h12l4 4v17c0 1.4-1.1 2.5-2.5 2.5h-13
c-1.4 0-2.5-1.1-2.5-2.5v-18c0-1.7 1.2-3 2-3z"
fill="#bcd7f8" stroke="#739bd0" stroke-width="2.2"/>
<path d="M11 13h9M11 17h8M11 21h5" stroke="#466ca7" stroke-width="2.1"/>
<path d="M19.5 23.5l5.8-6.5 2.3 2.2-5.8 6.7-4 1z"
fill="#b5a1f7" stroke="#7765c8" stroke-width="1.5"/>""",
    "finder": """<rect x="5.5" y="5.5" width="8.7" height="8.7" rx="2.1"
fill="#3c78b1" stroke="#92e7ef" stroke-width="1.3"/>
<rect x="17.8" y="5.5" width="8.7" height="8.7" rx="2.1"
fill="#534c91" stroke="#baaffd" stroke-width="1.3"/>
<rect x="5.5" y="17.8" width="8.7" height="8.7" rx="2.1"
fill="#534c91" stroke="#baaffd" stroke-width="1.3"/>
<circle cx="21.5" cy="21.5" r="4.3" fill="none"
stroke="#91e2ef" stroke-width="2.2"/>
<path d="M25 25l2.5 2.4" stroke="#91e2ef" stroke-width="2.2"/>""",
    "software": """<rect x="5.4" y="5.4" width="9.6" height="9.6" rx="2.5"
fill="#3a73ac" stroke="#81e2ed" stroke-width="1.8"/>
<rect x="17" y="5.4" width="9.6" height="9.6" rx="2.5"
fill="#5c5895" stroke="#c2b1ff" stroke-width="1.8"/>
<rect x="5.4" y="17" width="9.6" height="9.6" rx="2.5"
fill="#43558f" stroke="#97aeff" stroke-width="1.8"/>
<rect x="17" y="17" width="9.6" height="9.6" rx="2.5"
fill="#71518b" stroke="#d8abed" stroke-width="1.8"/>
<path d="M8.2 10.2h4M10.2 8.2v4M20 8.5l3.6 3.5m0-3.5L20 12
M8.2 22h4M21.8 19.3v5M19.3 21.8h5"
stroke="#ecf8ff" stroke-width="1.5"/>""",
}
ALIASES = {
    "titan": ("titanos",),
    "folder": ("system-file-manager", "org.xfce.filemanager", "org.xfce.thunar"),
    "browser": ("web-browser", "org.xfce.webbrowser"),
    "terminal": ("utilities-terminal", "org.xfce.terminal", "org.xfce.terminalemulator"),
    "settings": ("preferences-system", "org.xfce.settings.manager"),
    "editor": ("org.xfce.mousepad",),
    "finder": ("org.xfce.appfinder",),
    "software": ("titanos-software",),
}


def main() -> None:
    count = 0
    for pixels in (16, 24):
        target = THEME / f"{pixels}x{pixels}/apps"
        target.mkdir(parents=True, exist_ok=True)
        for name, aliases in ALIASES.items():
            svg = SHELL.format(glyph=GLYPHS[name])
            for alias in aliases:
                (target / f"{alias}.svg").write_text(svg, encoding="utf-8")
                count += 1
    print(f"Generated {count} compact TitanOS SVG files for 16/24px display.")


if __name__ == "__main__":
    main()
