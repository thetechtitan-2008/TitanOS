#!/usr/bin/env python3
"""Create original editable SVG icons for actual installed TitanOS utilities."""
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "config/includes.chroot/usr/share/icons/Titan-Cosmos/scalable/apps"
BODY = {
    "multimedia-video-player": '''
      <rect x="20" y="27" width="88" height="74" rx="18" fill="#233759"
        stroke="url(#edge)" stroke-width="4"/>
      <path d="M23 41h82M23 89h82" fill="none" stroke="#566d96" stroke-width="2"/>
      <path d="M53 46v36l33-18z" fill="#d8f6ff" stroke="#7fd7ff" stroke-width="2"/>
      <circle cx="35" cy="35" r="3" fill="#a9b6ed"/>
      <circle cx="94" cy="92" r="3" fill="#a9b6ed"/>''',
    "image-x-generic": '''
      <rect x="20" y="27" width="88" height="75" rx="15" fill="#253c62"
        stroke="url(#edge)" stroke-width="4"/>
      <circle cx="83" cy="47" r="10" fill="#b4e6fb"/>
      <path d="M25 88l27-29 16 18 12-12 24 27v4H24z"
        fill="#64c6db" stroke="#a2ebec" stroke-width="2"/>
      <path d="M29 95h70" stroke="#ddd4ff" stroke-width="2" opacity=".75"/>''',
    "accessories-calculator": '''
      <rect x="30" y="18" width="68" height="95" rx="15" fill="#273957"
        stroke="url(#edge)" stroke-width="4"/>
      <rect x="40" y="30" width="48" height="22" rx="5" fill="#0a1530"/>
      <path d="M45 45h37" stroke="#b6e4fa" stroke-width="4"/>
      <g fill="#74bfe3">
        <rect x="40" y="62" width="13" height="12" rx="3"/>
        <rect x="57" y="62" width="13" height="12" rx="3"/>
        <rect x="74" y="62" width="14" height="12" rx="3"/>
        <rect x="40" y="78" width="13" height="12" rx="3"/>
        <rect x="57" y="78" width="13" height="12" rx="3"/>
      </g>
      <rect x="74" y="78" width="14" height="27" rx="3" fill="#a598ef"/>
      <rect x="40" y="94" width="30" height="11" rx="3" fill="#94dbed"/>''',
    "x-office-calendar": '''
      <rect x="24" y="27" width="80" height="77" rx="14" fill="#e4efff"
        stroke="url(#edge)" stroke-width="4"/>
      <path d="M24 45V40a13 13 0 0113-13h54a13 13 0 0113 13v5z"
        fill="#5c8ad3"/>
      <path d="M47 20v20M81 20v20" stroke="#b3dfff"
        stroke-width="8" stroke-linecap="round"/>
      <text x="64" y="86" font-family="DejaVu Sans,sans-serif"
        font-size="41" font-weight="bold" fill="#26385f"
        text-anchor="middle">21</text>''',
}
ALIASES = {
    "multimedia-video-player": ("parole", "org.xfce.parole"),
    "image-x-generic": ("ristretto", "org.xfce.ristretto"),
    "accessories-calculator": ("galculator",),
    "x-office-calendar": ("gsimplecal",),
}
HEADER = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
<defs><linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
<stop stop-color="#65dbe8"/><stop offset="1" stop-color="#a18bfa"/>
</linearGradient></defs>
<rect x="3" y="3" width="122" height="122" rx="29" fill="#0c1329"/>
'''
def main():
    assert TARGET.is_dir() and not TARGET.is_symlink()
    for name, artwork in BODY.items():
        data = HEADER + artwork + "\n</svg>\n"
        ET.fromstring(data)
        for alias in (name,) + ALIASES[name]:
            output = TARGET / (alias + ".svg")
            assert not output.is_symlink(), output
            output.write_text(data, encoding="utf-8")
        print(name, "and", len(ALIASES[name]), "real application icon aliases")
    print("PASS: four new native vector app symbols and all compatible aliases")

if __name__ == "__main__":
    main()
