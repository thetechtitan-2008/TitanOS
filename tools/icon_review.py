#!/usr/bin/env python3
"""Generate a self-contained, read-only visual QA sheet for Titan-Cosmos SVGs.

Usage: python3 tools/icon_review.py
Output: .vm-state/titanos-icon-review.html (never added to an ISO)
"""
from __future__ import annotations

import argparse
import base64
import html
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ICON_ROOT = ROOT / "config/includes.chroot/usr/share/icons/Titan-Cosmos/scalable"
SIZES = (16, 24, 32, 48, 64, 128)
BAD_TAGS = {"script", "foreignObject", "image"}


def validate_icon(path: Path) -> bytes:
    raw = path.read_bytes()
    root = ET.fromstring(raw)
    if root.tag.rsplit("}", 1)[-1] != "svg":
        raise ValueError(f"Not an SVG root: {path}")
    dims = root.attrib.get("viewBox", "").replace(",", " ").split()
    if len(dims) != 4 or any(float(x) <= 0 for x in dims[2:]):
        raise ValueError(f"Missing/invalid viewBox: {path}")
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] in BAD_TAGS:
            raise ValueError(f"Embedded active/raster content: {path}")
        for key, value in element.attrib.items():
            if key.rsplit("}", 1)[-1] == "href" and not value.startswith("#"):
                raise ValueError(f"External reference: {path}")
    return raw


def render(output: Path) -> None:
    files = sorted(ICON_ROOT.glob("*/*.svg"))
    if not files:
        raise FileNotFoundError(f"No icon SVGs in {ICON_ROOT}")
    cells = []
    for path in files:
        raw = validate_icon(path)
        uri = "data:image/svg+xml;base64," + base64.b64encode(raw).decode("ascii")
        label = html.escape(str(path.relative_to(ICON_ROOT)))
        samples = "".join(
            f'<div class="sample"><div class="frame"><img src="{uri}" '
            f'alt="{label} at {size}px" width="{size}" height="{size}"></div>'
            f'<small>{size}px</small></div>'
            for size in SIZES
        )
        cells.append(f'<section class="icon"><h2>{label}</h2><div class="samples">{samples}</div></section>')
    page = """<!doctype html><html lang="en"><meta charset="utf-8">
<title>TitanOS — Icon Quality Review</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{color-scheme:dark;font-family:system-ui,-apple-system,"Segoe UI",sans-serif}
*{box-sizing:border-box}body{margin:0;background:#080d1a;color:#edf2ff}
main{max-width:1700px;margin:0 auto;padding:40px 24px 70px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
header,footer{grid-column:1/-1}header{padding:0 0 24px;border-bottom:1px solid #263249}
@media(max-width:1300px){main{grid-template-columns:1fr}}
h1{font-size:28px;letter-spacing:-.025em;margin:0 0 10px}
p{color:#aabbd6;line-height:1.6;max-width:780px}
.icon{margin:18px 0;padding:22px;border:1px solid #263650;background:#101a2d;border-radius:20px}
h2{font-size:14px;font-weight:600;color:#c7d3ed;margin:0 0 14px}
.samples{display:flex;align-items:stretch;gap:8px;flex-wrap:wrap}
.sample{min-width:110px;display:flex;flex-direction:column;align-items:center;justify-content:space-between;gap:9px}
.frame{width:134px;max-width:100%;height:140px;display:grid;place-items:center;border-radius:13px;
background:linear-gradient(145deg,#23314a,#0f1828);border:1px solid #35435b}
img{max-width:100%;max-height:100%;object-fit:contain;image-rendering:auto}
small{color:#9ab0ce;font-variant-numeric:tabular-nums}
footer{font-size:12px;margin-top:24px;color:#99acc9}
</style>
<main><header><h1>TitanOS — Icon Quality Review</h1>
<p>Rendered from the original SVG source at six real pixel sizes. Look for sharp edges,
recognizable silhouettes at 16–24px, consistent padding, aligned glyphs and clear contrast.
Zoom the browser to 100% and do not judge this sheet from an upscaled remote desktop.</p>
</header>""" + "\n".join(cells) + """<footer>Static local preview only. This is not an app store or a running application.</footer>
</main></html>"""
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(page, encoding="utf-8")
    print(f"Reviewed {len(files)} SVGs; open {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / ".vm-state/titanos-icon-review.html")
    args = parser.parse_args()
    render(args.output)
