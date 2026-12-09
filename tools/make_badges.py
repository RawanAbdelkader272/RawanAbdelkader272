"""Badges and section icons for the profile README.

Badges look like the usual GitHub README badges but are drawn locally in the
profile's palette (dark fill, orange accent), so they need no outside service
and look the same in dark and light mode. Add a tool by adding a string to
STACK or DOMAINS and running the script again.

usage (from the repo root): python3 tools/make_badges.py assets
"""
import os
import re
import sys
from html import escape

OUT = sys.argv[1]
BG, BORDER = "#111318", "#2f3541"
GRAY, LIGHT, ORANGE = "#8b949e", "#e6edf3", "#e1800f"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

# Tech stack rows, in README order. Edit freely; badge files are named from the text.
# A row can hold several lists; the README puts each list on its own line.
STACK = {
    "RTL design": ["SystemVerilog", "Verilog", "HLS C++"],
    "Verification": ["UVM", "SVA", "RAL", "DPI-C", "cocotb", "pyUVM", "Functional coverage"],
    "FPGA": ["ZCU104 (Zynq UltraScale+)", "ZC702 (Zynq-7000)", "Cyclone III"],
    "EDA tools": ["QuestaSim", "AMD Vivado", "Vitis HLS", "Intel Quartus"],
    "Languages and tools": [["Python", "C/C++", "CUDA", "Tcl", "MATLAB"],
                            ["PyTorch", "Nsight Compute", "Git", "Linux"]],
}


def lines(row):
    """A STACK row as a list of badge lines."""
    return row if isinstance(row[0], list) else [row]


DOMAINS = ["Computer architecture", "Signal processing", "Communications", "SoC integration"]

# 24 x 24 line icons for the section headings, drawn in orange.
ICONS = {
    # a chip with pins and an inner grid
    "chip": ("M6 6h12v12H6z M9 9h2v2H9z M13 9h2v2h-2z M9 13h2v2H9z M13 13h2v2h-2z "
             "M9 2v4 M15 2v4 M9 18v4 M15 18v4 M2 9h4 M2 15h4 M18 9h4 M18 15h4"),
    # a lightning bolt
    "accel": "M13 2L4 14h7l-1 8 9-12h-7z",
    # a waveform with a check mark
    "verify": "M2 15h3l2-5 3 9 3-13 2 9h2 M15 6.5l2 2 4-4",
    # a graphics card: board, fan, edge pins
    "gpu": "M2 6h20v11H2z M14 11.5m-3.5 0a3.5 3.5 0 1 0 7 0a3.5 3.5 0 1 0-7 0 M5 9h4 M5 12h4 M5 20v-3 M8 20v-3 M11 20v-3",
}


def fmt(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def badge(label, path, accent=ORANGE):
    size, h, pad = 12.5, 26, 11
    cw = 0.6 * size
    w = pad + 8 + 8 + len(label) * cw + pad
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fmt(w)} {h}" width="{fmt(w)}" height="{h}" '
           f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>'
           f'<rect x="0.5" y="0.5" width="{fmt(w - 1)}" height="{h - 1}" rx="6" fill="{BG}" stroke="{BORDER}"/>'
           f'<rect x="{pad}" y="{fmt(h / 2 - 3.5)}" width="7" height="7" rx="1.5" fill="{accent}"/>'
           f'<text x="{pad + 16}" y="{fmt(h / 2 + 0.36 * size)}" font-family="{MONO}" font-size="{size}" '
           f'fill="{LIGHT}" textLength="{fmt(len(label) * cw)}" lengthAdjust="spacingAndGlyphs">{escape(label)}</text>'
           f'</svg>\n')
    with open(path, "w") as f:
        f.write(svg)


def icon(name, d, path):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true">'
           f'<path d="{d}" fill="none" stroke="{ORANGE}" stroke-width="1.8" stroke-linecap="round" '
           f'stroke-linejoin="round"/></svg>\n')
    with open(path, "w") as f:
        f.write(svg)


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "badges"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "icons"), exist_ok=True)
    n = 0
    for row in STACK.values():
        for t in sum(lines(row), []):
            badge(t, os.path.join(OUT, "badges", f"{slug(t)}.svg"))
            n += 1
    for d in DOMAINS:
        badge(d, os.path.join(OUT, "badges", f"domain-{slug(d)}.svg"), accent=GRAY)
        n += 1
    for name, d in ICONS.items():
        icon(name, d, os.path.join(OUT, "icons", f"{name}.svg"))
    print(f"{n} badges, {len(ICONS)} icons")
