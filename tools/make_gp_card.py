"""The graduation project highlight card for the profile README.

The arms-crossed duck wears a graduation cap (vector, drawn over the PNG
cutout) and its tassel swings slowly. The text sits in a fixed grid, like the
other cards. The README wraps the card in a link to the paper, because an SVG
shown as an image can't hold its own links.

usage (from the repo root): python3 tools/make_gp_card.py assets
"""
import re
import sys
from html import escape

from make_svgs import BG, BORDER, GRAY, LIGHT, MONO, ORANGE, fmt, png_image

OUT = sys.argv[1]
DIM = "#4a505b"

LABEL = "GRADUATION PROJECT · TEAM OF FIVE"
TITLE = "HCTA: A Unified Neural Processing Unit for Edge Vision"
LINE = "Runs CNN, ViT and hybrid models on single reconfigurable hardware at 109–281 images/s"
CHIPS = ["Paper accepted at JAC-ECC 2026"]   # the last chip gets an arrow
LOGO_VIEW = (0, 0, 236.2, 66)   # the mark and wordmark, without the tagline under them


def text(x, y, s, size, fill, weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return (f'<text x="{fmt(x)}" y="{fmt(y)}" font-size="{size}" fill="{fill}"{w} '
            f'textLength="{fmt(len(s) * 0.6 * size)}" lengthAdjust="spacingAndGlyphs">{escape(s)}</text>')


def chip(x, y, label, arrow=False):
    size, h, pad = 12.5, 26, 11
    cw = 0.6 * size
    w = pad + 16 + len(label) * cw + pad + (16 if arrow else 0)
    out = [f'<rect x="{fmt(x + 0.5)}" y="{fmt(y + 0.5)}" width="{fmt(w - 1)}" height="{h - 1}" rx="6" '
           f'fill="{BG}" stroke="#2f3541"/>',
           f'<rect x="{fmt(x + pad)}" y="{fmt(y + h / 2 - 3.5)}" width="7" height="7" rx="1.5" fill="{ORANGE}"/>',
           text(x + pad + 16, y + h / 2 + 0.36 * size, label, size, LIGHT)]
    if arrow:
        ax, ay = x + w - pad - 9, y + h / 2
        out.append(f'<path d="M{fmt(ax)} {fmt(ay + 4)}l8-8 M{fmt(ax + 2)} {fmt(ay - 4)}h6v6" fill="none" '
                   f'stroke="{ORANGE}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out), w


def cap(cx, cy):
    """A mortarboard seen from the front, tilted a little, with a swinging orange tassel."""
    swing = ('<animateTransform attributeName="transform" type="rotate" values="-7 25 -2;7 25 -2;-7 25 -2" '
             'keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" '
             'dur="3.6s" repeatCount="indefinite"/>')
    return (f'<g transform="translate({fmt(cx)} {fmt(cy)}) rotate(-9)">'
            f'<path d="M-16 -1H16L14 9Q0 13 -14 9Z" fill="#1a1d23" stroke="{DIM}" stroke-width="1.2"/>'
            f'<path d="M0 -12L34 -3L0 6L-34 -3Z" fill="#262a32" stroke="#5c6370" stroke-width="1.2" '
            f'stroke-linejoin="round"/>'
            f'<g>{swing}<path d="M0 -3.5Q14 -4 25 -2V15" fill="none" stroke="{ORANGE}" stroke-width="1.6" '
            f'stroke-linecap="round"/><path d="M22.2 13h5.6l1.4 8h-8.4z" fill="{ORANGE}"/></g>'
            f'<circle cx="0" cy="-3.5" r="2.2" fill="{ORANGE}"/></g>')


def logo(path, x_right, y, h, fill):
    """The mentor's logo in one flat color, right-aligned, with a small label to its left."""
    vx, vy, vw, vh = LOGO_VIEW
    w = h * vw / vh
    shapes = re.search(r'<g fill="#000">(.*)</g></svg>', open(path).read(), re.S).group(1)
    label = "MENTORED BY"
    return (text(x_right - w - 12 - len(label) * 6.6, y + h / 2 + 4, label, 11, GRAY, 600)
            + f'<svg x="{fmt(x_right - w)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" '
              f'viewBox="{vx} {vy} {vw} {vh}"><g fill="{fill}">{shapes}</g></svg>')


def gp_card(duck_png, logo_svg):
    W, H, FLOOR, X0 = 830, 172, 160, 162
    img, dw, dh = png_image(duck_png, 46, FLOOR)
    head_x, head_y = 46 + dw * 0.49, FLOOR - dh + dh * 0.105   # top of the head in the cutout
    body = [img, cap(head_x, head_y),
            logo(logo_svg, W - 32, 26, 30, "#d0d7de"),
            text(X0, 50, LABEL, 12, ORANGE, 600),
            text(X0, 82, TITLE, 18, LIGHT, 600),
            text(X0, 108, LINE, 12.5, GRAY)]
    x = X0
    for i, c in enumerate(CHIPS):
        svg, w = chip(x, 124, c, arrow=(i == len(CHIPS) - 1))
        body.append(svg)
        x += w + 10
    title = (f"Graduation project card. My duck wears a graduation cap, next to the Analog Devices logo. "
             f"{TITLE}. {LINE}. Team of five, mentored by Analog Devices, paper accepted at JAC-ECC 2026.")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>'
           f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="{BG}" stroke="{BORDER}"/>'
           f'<g font-family="{MONO}">{"".join(body)}</g></svg>\n')
    open(f"{OUT}/gp-card.svg", "w").write(svg)


if __name__ == "__main__":
    gp_card(f"{OUT}/duck-explainer.png", f"{OUT}/analog-devices-logo.svg")
    print("gp-card.svg")
