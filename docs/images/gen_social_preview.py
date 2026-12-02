#!/usr/bin/env python3
"""Generate the RUP image (social preview) in English and Japanese.

Writes four files next to this script:
    social-preview.svg / .png      English (README.md, GitHub social preview)
    social-preview.ja.svg / .png   Japanese (README.ja.md, slide covers)

The RUP version appears twice in the image: the "Draft v0.2" tag and the
"> +VE02" line in the terminal (the +VE reply carries the protocol version).
Run this again whenever the RUP version changes:

    python3 docs/images/gen_social_preview.py --version 0.3
    python3 docs/images/gen_social_preview.py --version 1.0 --tag "v1.0"

The PNG is rendered by headless Chrome (google-chrome or chromium on PATH,
or the CHROME environment variable). Fonts: Noto Sans CJK JP, DejaVu Sans Mono.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 1280, 640

GOLD = "#c9a227"
TRACE = "#1b3a2a"
PILL = "#3f7a5a"
MUTED = "#b7cfc1"
WHITE = "#f2f5f3"
FAINT = "#6f8f7d"
JP = "'Noto Sans CJK JP', sans-serif"
MONO = "'DejaVu Sans Mono', monospace"

TEXT = {
    "ja": {
        "cpu": "自作 CPU",
        "sub": ["自作 CPU と PC を UART でつなぎ、", "リバーシを対局させるための通信仕様"],
    },
    "en": {
        "cpu": "Homebrew CPU",
        "sub": ["A protocol for playing Reversi between", "a homebrew CPU and a PC over UART"],
    },
}
OUTPUT_STEM = {"en": "social-preview", "ja": "social-preview.ja"}

# Chip with the 8x8 board, the PC terminal, and the TX/RX links between them.
CX, CY, CS = 60, 150, 220
BX, BY, CELL = CX + 22, CY + 22, 22
NPIN, PW, PL = 7, 12, 24
TX0, TY0, TW, TH = 400, 100, 200, 350


def esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def background() -> list[str]:
    trace = (
        f'<pattern id="trace" width="40" height="40" patternUnits="userSpaceOnUse">'
        f'<path d="M0 20H14L20 14V0M40 26H28L22 32V40" fill="none" stroke="{TRACE}" stroke-width="2"/>'
        f'<circle cx="14" cy="20" r="2.5" fill="{TRACE}"/><circle cx="28" cy="26" r="2.5" fill="{TRACE}"/></pattern>'
    )
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">',
        "<defs>",
        '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#10261b"/><stop offset="1" stop-color="#07110c"/></linearGradient>',
        '<radialGradient id="blk" cx="0.35" cy="0.3" r="0.8"><stop offset="0" stop-color="#4a4a4a"/><stop offset="1" stop-color="#0b0b0b"/></radialGradient>',
        '<radialGradient id="wht" cx="0.35" cy="0.3" r="0.8"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#cfd6d2"/></radialGradient>',
        trace,
        f'<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{GOLD}"/></marker>',
        "</defs>",
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#bg)"/>',
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#trace)" opacity="0.55"/>',
    ]


def chip(cpu_label: str) -> list[str]:
    out = []
    for i in range(NPIN):
        p = CX + 20 + i * (CS - 40 - PW) / (NPIN - 1)
        out.append(f'<rect x="{p:.1f}" y="{CY - PL}" width="{PW}" height="{PL}" rx="2" fill="{GOLD}"/>')
        out.append(f'<rect x="{p:.1f}" y="{CY + CS}" width="{PW}" height="{PL}" rx="2" fill="{GOLD}"/>')
        out.append(f'<rect x="{CX - PL}" y="{p - CX + CY:.1f}" width="{PL}" height="{PW}" rx="2" fill="{GOLD}"/>')
        out.append(f'<rect x="{CX + CS}" y="{p - CX + CY:.1f}" width="{PL}" height="{PW}" rx="2" fill="{GOLD}"/>')
    out.append(f'<rect x="{CX}" y="{CY}" width="{CS}" height="{CS}" rx="8" fill="#1c1f1e" stroke="#2e3431" stroke-width="2"/>')
    out.append(f'<circle cx="{CX + 11}" cy="{CY + 11}" r="4" fill="#2e3431"/>')
    out.append(f'<rect x="{BX}" y="{BY}" width="{8 * CELL}" height="{8 * CELL}" fill="#1f7a4a"/>')
    for i in range(9):
        v = i * CELL
        out.append(f'<line x1="{BX + v}" y1="{BY}" x2="{BX + v}" y2="{BY + 8 * CELL}" stroke="#0e4d2c" stroke-width="1.5"/>')
        out.append(f'<line x1="{BX}" y1="{BY + v}" x2="{BX + 8 * CELL}" y2="{BY + v}" stroke="#0e4d2c" stroke-width="1.5"/>')
    # The position after "MOf5": black plays f5 and flips e5.
    for square, colour in {"d4": "wht", "e4": "blk", "d5": "blk", "e5": "blk", "f5": "blk"}.items():
        x = BX + (ord(square[0]) - ord("a")) * CELL + CELL / 2
        y = BY + (int(square[1]) - 1) * CELL + CELL / 2
        out.append(f'<circle cx="{x}" cy="{y}" r="{CELL * 0.4:.1f}" fill="url(#{colour})"/>')
    out.append(f'<circle cx="{BX + 5.5 * CELL}" cy="{BY + 4.5 * CELL}" r="3" fill="#e0443e"/>')
    out.append(f'<text x="{CX + CS / 2}" y="{CY + CS + PL + 34}" text-anchor="middle" font-family="{JP}" font-size="20" fill="{MUTED}">{cpu_label}</text>')
    return out


def terminal(version_digits: str) -> list[str]:
    out = [
        f'<rect x="{TX0}" y="{TY0}" width="{TW}" height="{TH}" rx="10" fill="#0b1510" stroke="#2e3431" stroke-width="2"/>',
        f'<path d="M{TX0} {TY0 + 34}H{TX0 + TW}" stroke="#2e3431" stroke-width="2"/>',
    ]
    for i, colour in enumerate(["#e0443e", GOLD, "#3f9a6a"]):
        out.append(f'<circle cx="{TX0 + 20 + i * 18}" cy="{TY0 + 17}" r="5" fill="{colour}"/>')
    lines = ["< PI", "> +PI", "< VE", f"> +VE{version_digits}", "< SB", "> MOf5", "< MOd6", "> MOc3"]
    for i, line in enumerate(lines):
        colour = GOLD if line.startswith(">") else MUTED
        weight = ' font-weight="700"' if line == "> MOf5" else ""
        out.append(f'<text x="{TX0 + 22}" y="{TY0 + 72 + i * 34}" font-family="{MONO}" font-size="22"{weight} fill="{colour}">{esc(line)}</text>')
    out.append(f'<text x="{TX0 + TW - 16}" y="{TY0 + 23}" text-anchor="end" font-family="{JP}" font-size="17" fill="{MUTED}">PC</text>')
    return out


def links() -> list[str]:
    out = []
    l0, l1 = CX + CS + PL + 6, TX0 - 8
    for y, label, x1, x2 in [(215, "TX", l0, l1), (295, "RX", l1, l0)]:
        out.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{GOLD}" stroke-width="3" marker-end="url(#arr)"/>')
        out.append(f'<text x="{(l0 + l1) / 2}" y="{y - 12}" text-anchor="middle" font-family="{MONO}" font-size="18" fill="{MUTED}">{label}</text>')
    return out


def waveform() -> list[str]:
    """'M' (0x4D) sent as 8N1, LSB first, between two idle bits."""
    bits = [1, 0] + [(0x4D >> i) & 1 for i in range(8)] + [1, 1]
    labels = ["", "start"] + [str(b) for b in bits[2:10]] + ["stop", ""]
    wx, wy, bw, low = 60, 540, 45, 36
    path = []
    for i, bit in enumerate(bits):
        y = wy + (0 if bit else low)
        path.append(f"{'M' if i == 0 else 'L'}{wx + i * bw} {y}")
        path.append(f"L{wx + (i + 1) * bw} {y}")
    out = [f'<path d="{" ".join(path)}" fill="none" stroke="{GOLD}" stroke-width="3" stroke-linejoin="round"/>']
    for i, label in enumerate(labels):
        if label:
            size = 13 if len(label) > 1 else 16
            out.append(f'<text x="{wx + i * bw + bw / 2}" y="{wy - 12}" text-anchor="middle" font-family="{MONO}" font-size="{size}" fill="{FAINT}">{label}</text>')
    out.append(f'<text x="{wx}" y="{wy + 66}" font-family="{MONO}" font-size="16" fill="{FAINT}">\'M\' = 0x4D  8N1  LSB first</text>')
    return out


def title(sub: list[str], tag: str) -> list[str]:
    out = [
        f'<text x="660" y="176" font-family="{MONO}" font-size="24" fill="{GOLD}">&gt; MOf5\\r\\n</text>',
        f'<text x="660" y="252" font-family="{JP}" font-weight="900" font-size="64" fill="{WHITE}">Reversi UART</text>',
        f'<text x="660" y="330" font-family="{JP}" font-weight="900" font-size="64" fill="{WHITE}">Protocol (RUP)</text>',
        f'<text x="660" y="390" font-family="{JP}" font-size="25" fill="{MUTED}">{sub[0]}</text>',
        f'<text x="660" y="426" font-family="{JP}" font-size="25" fill="{MUTED}">{sub[1]}</text>',
    ]
    x = 660
    for pill in ["8N1", "ASCII", "CR+LF", tag]:
        width = 30 + len(pill) * 12
        out.append(f'<rect x="{x}" y="462" width="{width}" height="38" rx="19" fill="none" stroke="{PILL}" stroke-width="2"/>')
        out.append(f'<text x="{x + width / 2}" y="488" text-anchor="middle" font-family="{JP}" font-weight="500" font-size="20" fill="#d7e6dd">{esc(pill)}</text>')
        x += width + 10
    return out


def build_svg(lang: str, version: str, tag: str) -> str:
    text = TEXT[lang]
    digits = "".join(version.split("."))[:2].zfill(2)  # "0.2" -> "02", the +VE<NN> value
    parts = background() + chip(text["cpu"]) + terminal(digits) + links() + waveform() + title(text["sub"], tag)
    return "\n".join(parts + ["</svg>"]) + "\n"


def find_chrome() -> str:
    for name in [os.environ.get("CHROME", ""), "google-chrome", "chromium", "chromium-browser"]:
        if name and shutil.which(name):
            return shutil.which(name) or name
    raise SystemExit("Chrome not found: install google-chrome or chromium, or set CHROME")


def render_png(chrome: str, svg: Path, png: Path) -> None:
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(
            [chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
             f"--user-data-dir={profile}", f"--window-size={WIDTH},{HEIGHT}",
             f"--screenshot={png}", svg.as_uri()],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    if not png.exists():
        raise SystemExit(f"Chrome did not write {png}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--version", default="0.2", help='RUP version, e.g. "0.3" (default: 0.2)')
    parser.add_argument("--tag", help='text of the version tag (default: "Draft v<version>")')
    parser.add_argument("--svg-only", action="store_true", help="write the SVG files only")
    args = parser.parse_args()
    tag = args.tag or f"Draft v{args.version}"
    chrome = None if args.svg_only else find_chrome()
    for lang, stem in OUTPUT_STEM.items():
        svg = HERE / f"{stem}.svg"
        svg.write_text(build_svg(lang, args.version, tag), encoding="utf-8")
        print(f"wrote {svg.name}")
        if chrome:
            render_png(chrome, svg, HERE / f"{stem}.png")
            print(f"wrote {stem}.png")


if __name__ == "__main__":
    sys.exit(main())
