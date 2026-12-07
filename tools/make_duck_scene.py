"""Animated scene for the profile README: the grumpy duck walks across the
domain stations, stops at each one to take notes, and the hardware layer
(SystemVerilog RTL / FPGA / UVM) lights up under the station it is reviewing.

Pure SVG + SMIL: no scripts, no web fonts, no external requests. The static
(non-animated) frame shows the duck at the first station.

usage (from the repo root): python3 tools/make_duck_scene.py assets
"""
import sys
from html import escape

OUT = sys.argv[1]
W, H = 830, 334
BG, BORDER = "#111318", "#262b36"
GRAY, DIM, LIGHT = "#8b949e", "#4a505b", "#e6edf3"
ORANGE, RED = "#e1800f", "#c64041"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

# name, note the duck writes, hardware block label
STATIONS = [
    ("DSP",      "word growth?",        "fixed-point MAC"),
    ("Comms",    "line rate?",          "stream + framing"),
    ("Control",  "worst-case latency?", "solver pipeline"),
    ("AI",       "DSP utilization?",    "systolic array"),
    ("Embedded", "power budget?",       "SoC + AXI regs"),
]
XS = [95, 255, 415, 575, 735]          # station centres
RAIL_Y = 118                           # the duck walks on this line
ST_Y, ST_H, ST_W = 126, 60, 132        # stations
BAND_Y, BAND_B = 232, 326              # hardware band
BUS_Y = 243
BLK_Y, BLK_H = 252, 46                 # hardware blocks
CLK_Y = 316                            # clock trace baseline

SPEED, STOP, X_IN, X_OUT = 125.0, 2.4, -60.0, 900.0
EPS = 0.0005


def fmt(v):
    return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


# ------------------------------------------------------------------ timeline
def timeline():
    t, x, segs = 0.0, X_IN, []
    for i, xs in enumerate(XS):
        d = abs(xs - x) / SPEED
        segs.append(("walk", t, t + d, x, xs, None))
        t += d
        segs.append(("stop", t, t + STOP, xs, xs, i))
        t += STOP
        x = xs
    d = (X_OUT - x) / SPEED
    segs.append(("walk", t, t + d, x, X_OUT, None))
    return segs, t + d


SEGS, TOTAL = timeline()
STOPS = [s for s in SEGS if s[0] == "stop"]
WALKS = [s for s in SEGS if s[0] == "walk"]


def anim(tag, attr, events, mode="linear", extra=""):
    """SMIL animation over one TOTAL-long loop from (time, value) events."""
    ev = sorted(events, key=lambda e: e[0])
    clean = []
    for t, v in ev:
        t = min(max(t, 0.0), TOTAL)
        if clean and t <= clean[-1][0]:
            t = clean[-1][0] + EPS
        clean.append((t, v))
    if clean[0][0] > 0:
        clean.insert(0, (0.0, clean[0][1]))
    if clean[-1][0] < TOTAL:
        clean.append((TOTAL, clean[-1][1]))
    clean = [(min(t, TOTAL), v) for t, v in clean]
    # keyTimes must end exactly at 1 and stay non-decreasing
    kt = ";".join(fmt(t / TOTAL) for t, _ in clean[:-1]) + ";1"
    vs = ";".join(str(v) for _, v in clean)
    name = 'attributeName="transform" ' if tag == "animateTransform" else f'attributeName="{attr}" '
    typ = f'type="{attr}" ' if tag == "animateTransform" else ""
    return (f'<{tag} {name}{typ}dur="{fmt(TOTAL)}s" repeatCount="indefinite" '
            f'calcMode="{mode}" keyTimes="{kt}" values="{vs}" {extra}/>')


def window(a, b, fade=0.25, on="1", off="0"):
    """Opacity events: off, fade in to a, hold to b, fade out."""
    return [(a - fade, off), (a, on), (b, on), (b + fade, off)]


# ---------------------------------------------------------------- the duck
def duck_svg():
    # outer: position along the rail
    pos = [(0.0, f"{fmt(X_IN)} {RAIL_Y}")]
    for kind, t0, t1, x0, x1, _ in SEGS:
        pos += [(t0, f"{fmt(x0)} {RAIL_Y}"), (t1, f"{fmt(x1)} {RAIL_Y}")]
    # walking: bob, tilt and alternating feet; still while stopped
    bob, tilt, fl, fr = [(0, "0 0")], [(0, "0 0 0")], [(0, "0 0")], [(0, "0 0")]
    p = 0.32
    for _, t0, t1, *_ in WALKS:
        n = max(1, round((t1 - t0) / p))
        step = (t1 - t0) / n
        for k in range(n):
            a = t0 + k * step
            m = a + step / 2
            side = 1 if k % 2 == 0 else -1
            bob += [(a, "0 0"), (m, "0 -3.2")]
            tilt += [(a, "0 0 0"), (m, f"{4 * side} 0 0")]
            up, down = (fl, fr) if side > 0 else (fr, fl)
            up += [(a, "0 0"), (m, "0 -2.6")]
            down += [(a, "0 0"), (m, "0 0")]
        for lst, v in ((bob, "0 0"), (tilt, "0 0 0"), (fl, "0 0"), (fr, "0 0")):
            lst.append((t1, v))
    # stopped: pencil scribbles across three lines, the lines appear on the clipboard
    pen = [(0, "0 0")]
    lines = [[(0, "0")] for _ in range(3)]
    for _, t0, t1, *_ in STOPS:
        a = t0 + 0.15
        for li in range(3):
            s, e = a + li * 0.72, a + li * 0.72 + 0.62
            y = li * 4.6
            k = 0
            t = s
            while t < e:
                pen.append((t, f"{fmt(k % 2 * 1.2 + (t - s) / 0.62 * 11)} {fmt(y - (k % 2) * 1.6)}"))
                t += 0.07
                k += 1
            lines[li] += [(s, "0"), (e, "12")]
        pen.append((t1 - 0.05, "0 0"))
        for li in range(3):
            lines[li] += [(t1 + 0.1, "12"), (t1 + 0.1 + EPS, "0")]

    body = "url(#duckBody)"
    rim = 'stroke="#363b45" stroke-width="1"'
    clip_lines = "".join(
        f'<rect x="8.5" y="{fmt(-29.5 + i * 4.6)}" width="0" height="1.5" rx=".7" fill="#5b6472">'
        f'{anim("animate", "width", lines[i])}</rect>' for i in range(3))
    return f"""
<g transform="translate({XS[0]} {RAIL_Y})">{anim("animateTransform", "translate", pos)}
 <g transform="scale(1.2)"><g>{anim("animateTransform", "translate", bob)}
  <g>{anim("animateTransform", "rotate", tilt)}
   <circle cx="3" cy="-44" r="46" fill="url(#duckGlow)"/>
   <path d="M -15 -1 q 6 -6 13 -1 q -6 3.4 -13 1 z" fill="{ORANGE}">{anim("animateTransform", "translate", fl)}</path>
   <path d="M 1 -1 q 6 -6 13 -1 q -6 3.4 -13 1 z" fill="{ORANGE}">{anim("animateTransform", "translate", fr)}</path>
   <ellipse cx="0" cy="-21" rx="18" ry="19" fill="{body}" {rim}/>
   <circle cx="3" cy="-51" r="20.5" fill="{body}" {rim}/>
   <path d="M 1 -70 C -4 -80 3 -88 8 -83 C 4 -82 3 -77 4 -71 Z" fill="#15171c" {rim}/>
   <ellipse cx="-3" cy="-53" rx="4.7" ry="4.3" fill="#f3efe8"/>
   <ellipse cx="11" cy="-53" rx="4.7" ry="4.3" fill="#f3efe8"/>
   <circle cx="-1.3" cy="-51.6" r="2.1" fill="#0d0e11"/>
   <circle cx="12.7" cy="-51.6" r="2.1" fill="#0d0e11"/>
   <path d="M -9 -61 L 3 -61 L 3 -54.6 L -9 -57.9 Z" fill="#101215"/>
   <path d="M 5 -61 L 17 -61 L 17 -57.9 L 5 -54.6 Z" fill="#101215"/>
   <path d="M -8.6 -59.4 L 2.6 -56.2" stroke="#59606c" stroke-width="2.6" stroke-linecap="round"/>
   <path d="M 5.4 -56.2 L 16.6 -59.4" stroke="#59606c" stroke-width="2.6" stroke-linecap="round"/>
   <circle cx="-3" cy="-53" r="7" fill="#fff" fill-opacity=".05" stroke="{ORANGE}" stroke-width="2.1"/>
   <circle cx="11" cy="-53" r="7" fill="#fff" fill-opacity=".05" stroke="{ORANGE}" stroke-width="2.1"/>
   <path d="M 3.4 -54.6 Q 4 -56.4 4.6 -54.6" fill="none" stroke="{ORANGE}" stroke-width="1.6"/>
   <path d="M -10 -54 L -16.5 -52" stroke="{ORANGE}" stroke-width="1.8" stroke-linecap="round"/>
   <path d="M 0 -46 Q 12 -50.5 24.5 -45.5 Q 27.5 -43 23.5 -41.4 Q 12 -40 1 -42.6 Z" fill="#ea8b1c"/>
   <path d="M 4 -42.2 Q 13 -40.2 22.5 -41.6 Q 20.5 -37.4 12.5 -37.4 Q 6 -38 4 -42.2 Z" fill="#c46a0d"/>
   <g transform="rotate(-8 15 -22)">
    <rect x="5" y="-36" width="21" height="27" rx="2" fill="#e9e0cc" stroke="#bba985"/>
    <rect x="11" y="-38.6" width="9" height="4.2" rx="1.2" fill="{GRAY}"/>
    {clip_lines}
   </g>
   <path d="M -13 -31 C -4 -35 6 -25 8 -15 C 3 -11.5 -8 -13.5 -13 -22 Z" fill="{body}" {rim}/>
   <g>{anim("animateTransform", "translate", pen)}
    <g transform="translate(10 -30) rotate(-55)">
     <rect x="0" y="-1.7" width="15" height="3.4" fill="#f2b233"/>
     <rect x="15" y="-1.7" width="2.6" height="3.4" fill="#d9776b"/>
     <path d="M 0 -1.7 L -4.6 0 L 0 1.7 Z" fill="#ead6ad"/>
     <path d="M -3 -0.6 L -4.6 0 L -3 0.6 Z" fill="#2b2b2b"/>
     <ellipse cx="11" cy="0" rx="4.4" ry="3.6" fill="{body}" {rim}/>
    </g>
   </g>
  </g>
 </g></g>
</g>"""


# ---------------------------------------------------------------- stations
ICONS = {
    "DSP": "M -18 0 C -13 -12 -8 -12 -3 0 S 7 12 12 0 S 20 -10 22 -4",
    "Comms": "M 0 10 L 0 -6 M -5 10 L 5 10 M -7 -9 Q 0 -16 7 -9 M -12 -12 Q 0 -24 12 -12",
    "Control": "M -20 8 L -10 8 C -6 -14 -2 -10 2 -6 S 10 -2 20 -4 M -20 -4 L 20 -4",
    "AI": ("M -16 -8 L 0 -10 M -16 -8 L 0 0 M -16 -8 L 0 10 M -16 8 L 0 -10 M -16 8 L 0 0 "
           "M -16 8 L 0 10 M 0 -10 L 16 0 M 0 0 L 16 0 M 0 10 L 16 0"),
    "Embedded": ("M -10 -10 h 20 v 20 h -20 z M -5 -10 v -5 M 0 -10 v -5 M 5 -10 v -5 M -5 10 v 5 "
                 "M 0 10 v 5 M 5 10 v 5 M -10 -5 h -5 M -10 0 h -5 M -10 5 h -5 M 10 -5 h 5 "
                 "M 10 0 h 5 M 10 5 h 5"),
}
DOTS = {"AI": [(-16, -8), (-16, 8), (0, -10), (0, 0), (0, 10), (16, 0)]}


def station(i):
    name, note, hw = STATIONS[i]
    x = XS[i]
    _, a, b, *_ = STOPS[i]
    lit = anim("animate", "opacity", window(a - 0.1, b + 0.1))
    ix, iy = x, ST_Y + 22
    dots = "".join(f'<circle cx="{ix + dx}" cy="{iy + dy}" r="2.2"/>' for dx, dy in DOTS.get(name, []))
    icon = (f'<g transform="translate({ix} {iy})" fill="none" stroke-width="1.6" stroke-linecap="round" '
            f'stroke-linejoin="round"><path d="{ICONS[name]}"/></g>')
    dots_g = f'<g stroke="none">{dots}</g>' if dots else ""
    left = x - ST_W / 2
    # the note the duck writes: pops up above its head and floats a little
    nw = 22 + len(note) * 7.6
    right = i < len(STATIONS) - 1
    bx = x + 36 if right else x - 36 - nw
    ny = 34
    tail = (f'M {fmt(bx)} {ny + 8} L {fmt(bx - 7)} {ny + 13} L {fmt(bx)} {ny + 15}' if right else
            f'M {fmt(bx + nw)} {ny + 8} L {fmt(bx + nw + 7)} {ny + 13} L {fmt(bx + nw)} {ny + 15}')
    note_g = (f'<g opacity="0">{anim("animate", "opacity", window(a + 0.35, b + 0.05, 0.2))}'
              f'<g>{anim("animateTransform", "translate", [(a + 0.15, "0 5"), (a + 0.55, "0 0"), (b, "0 -2")])}'
              f'<path d="{tail}" fill="#1a1d23" stroke="{ORANGE}" stroke-width="1.2" stroke-linejoin="round"/>'
              f'<rect x="{fmt(bx)}" y="{ny}" width="{fmt(nw)}" height="22" rx="5" fill="#1a1d23" '
              f'stroke="{ORANGE}" stroke-width="1.2"/>'
              f'<path d="M {fmt(bx + 0.6) if right else fmt(bx + nw - 0.6)} {ny + 8.6} v 5.8" stroke="#1a1d23" stroke-width="1.6"/>'
              f'<text x="{fmt(bx + 9)}" y="{ny + 15.5}" font-size="13" fill="{RED}" font-weight="700">!</text>'
              f'<text x="{fmt(bx + 19)}" y="{ny + 15.5}" font-size="13" fill="{LIGHT}">{escape(note)}</text>'
              f'</g></g>')
    return f"""
<g>
 <rect x="{fmt(left)}" y="{ST_Y}" width="{ST_W}" height="{ST_H}" rx="9" fill="#161a21" stroke="#2a2f3a"/>
 <g stroke="{GRAY}" fill="{GRAY}">{icon}{dots_g}</g>
 <text x="{x}" y="{ST_Y + 50}" font-size="13" fill="{GRAY}" text-anchor="middle">{name}</text>
 <g opacity="0">{lit}
  <rect x="{fmt(left)}" y="{ST_Y}" width="{ST_W}" height="{ST_H}" rx="9" fill="{ORANGE}" fill-opacity=".07"
        stroke="{ORANGE}" stroke-width="1.6" filter="url(#glow)"/>
  <g stroke="{ORANGE}" fill="{ORANGE}">{icon}{dots_g}</g>
  <text x="{x}" y="{ST_Y + 50}" font-size="13" fill="{LIGHT}" text-anchor="middle" font-weight="600">{name}</text>
 </g>
</g>{note_g}"""


# ---------------------------------------------------------------- hardware layer
def hw_block(i):
    _, _, hw = STATIONS[i]
    x = XS[i]
    _, a, b, *_ = STOPS[i]
    left = x - ST_W / 2
    tiles = []
    for k, lab in enumerate(["SV", "FPGA", "UVM"]):
        tx = left + 8 + k * 40
        lit = anim("animate", "opacity", window(a + 0.25 + k * 0.45, b + 0.15, 0.18))
        tiles.append(
            f'<rect x="{fmt(tx)}" y="{BLK_Y + 7}" width="36" height="16" rx="3" fill="#1b2029" stroke="#2f3541"/>'
            f'<text x="{fmt(tx + 18)}" y="{BLK_Y + 19}" font-size="10" fill="{DIM}" text-anchor="middle">{lab}</text>'
            f'<g opacity="0">{lit}<rect x="{fmt(tx)}" y="{BLK_Y + 7}" width="36" height="16" rx="3" '
            f'fill="{ORANGE}" fill-opacity=".9" filter="url(#glow)"/>'
            f'<text x="{fmt(tx + 18)}" y="{BLK_Y + 19}" font-size="10" fill="#111318" text-anchor="middle" '
            f'font-weight="700">{lab}</text></g>')
    lit = anim("animate", "opacity", window(a, b + 0.15))
    return f"""
<g>
 <rect x="{fmt(left)}" y="{BLK_Y}" width="{ST_W}" height="{BLK_H}" rx="7" fill="#14171d" stroke="#2a2f3a"/>
 <g opacity="0">{lit}<rect x="{fmt(left)}" y="{BLK_Y}" width="{ST_W}" height="{BLK_H}" rx="7" fill="none"
    stroke="{ORANGE}" stroke-width="1.4" filter="url(#glow)"/></g>
 {''.join(tiles)}
 <text x="{x}" y="{BLK_Y + 38}" font-size="10.5" fill="{GRAY}" text-anchor="middle">{escape(hw)}</text>
</g>"""


def channels(i):
    """Vertical links between a station and its hardware block: dashed lines that
    flow, packets going down (operands) and up (results), brighter while active."""
    x = XS[i]
    _, a, b, *_ = STOPS[i]
    y0, y1 = ST_Y + ST_H, BLK_Y
    out = []
    for dx, down in ((-14, True), (14, False)):
        cx = x + dx
        flow = "0;-12" if down else "0;12"
        out.append(f'<line x1="{cx}" y1="{y0}" x2="{cx}" y2="{y1}" stroke="{DIM}" stroke-width="1.2" '
                   f'stroke-dasharray="3 3"><animate attributeName="stroke-dashoffset" values="{flow}" '
                   f'dur="0.6s" repeatCount="indefinite"/></line>')
        out.append(f'<line x1="{cx}" y1="{y0}" x2="{cx}" y2="{y1}" stroke="{ORANGE}" stroke-width="1.6" '
                   f'opacity="0" filter="url(#glow)">{anim("animate", "opacity", window(a, b + 0.1))}</line>')
        color = ORANGE if down else LIGHT
        for k in range(2):
            begin = fmt(-(i * 0.37 + k * 0.8 + (0 if down else 0.4)))
            ys = f"{y0 - 3};{y1 - 3}" if down else f"{y1 - 3};{y0 - 3}"
            out.append(f'<rect x="{cx - 3}" y="{y0}" width="6" height="6" rx="1.5" fill="{color}" '
                       f'filter="url(#glow)" opacity="0">'
                       f'<animate attributeName="y" values="{ys}" dur="1.6s" begin="{begin}s" repeatCount="indefinite"/>'
                       f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.15;0.85;1" dur="1.6s" '
                       f'begin="{begin}s" repeatCount="indefinite"/></rect>')
    return "".join(out)


def bus_and_clock():
    out = [f'<line x1="22" y1="{BUS_Y}" x2="{W - 22}" y2="{BUS_Y}" stroke="#2a2f3a" stroke-width="1.4"/>']
    for k, (d, rev) in enumerate([(5.5, False), (5.5, False), (7.0, True), (6.2, False), (7.0, True)]):
        xs = f"{W - 30};24" if rev else f"24;{W - 30}"
        begin = fmt(-k * 1.3)
        col = LIGHT if rev else ORANGE
        out.append(f'<rect x="24" y="{BUS_Y - 2.5}" width="9" height="5" rx="2" fill="{col}" filter="url(#glow)" '
                   f'opacity=".85"><animate attributeName="x" values="{xs}" dur="{d}s" begin="{begin}s" '
                   f'repeatCount="indefinite"/></rect>')
    P = 24
    path = f"M {-P} {CLK_Y}"
    for k in range(-1, W // P + 3):
        x = k * P
        path += f" L {x} {CLK_Y} L {x} {CLK_Y - 8} L {x + P / 2} {CLK_Y - 8} L {x + P / 2} {CLK_Y}"
    out.append(f'<text x="24" y="{CLK_Y - 1}" font-size="10" fill="{DIM}">clk</text>')
    out.append(f'<g clip-path="url(#clkclip)"><path d="{path}" fill="none" stroke="{GRAY}" stroke-opacity=".55" '
               f'stroke-width="1.3"><animateTransform attributeName="transform" type="translate" '
               f'from="0 0" to="{-P} 0" dur="0.9s" repeatCount="indefinite"/></path></g>')
    return "".join(out)


def scene():
    title = ("Animated scene: a grumpy black duck in orange glasses walks across five stations, DSP, "
             "Comms, Control, AI and Embedded, and stops at each one to take notes. Its notes: "
             + "; ".join(f"{n}: {q}" for n, q, _ in STATIONS)
             + ". Under each station a hardware block (SystemVerilog, FPGA, UVM) lights up, "
             "with data packets moving between the stations and the hardware.")
    defs = f"""<defs>
 <radialGradient id="duckBody" cx="35%" cy="30%" r="75%">
  <stop offset="0" stop-color="#2c3039"/><stop offset=".55" stop-color="#121418"/><stop offset="1" stop-color="#07080a"/>
 </radialGradient>
 <radialGradient id="duckGlow"><stop offset="0" stop-color="{ORANGE}" stop-opacity=".22"/>
  <stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>
 <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
  <feGaussianBlur stdDeviation="2.2" result="b"/>
  <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 <clipPath id="clkclip"><rect x="50" y="{CLK_Y - 12}" width="{W - 74}" height="16"/></clipPath>
 <clipPath id="card"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12"/></clipPath>
</defs>"""
    rail = (f'<line x1="22" y1="{RAIL_Y + 1}" x2="{W - 22}" y2="{RAIL_Y + 1}" stroke="#2a2f3a" '
            f'stroke-width="1.2" stroke-dasharray="2 5"/>')
    band = (f'<rect x="14" y="{BAND_Y}" width="{W - 28}" height="{BAND_B - BAND_Y}" rx="10" '
            f'fill="#0d0f13" stroke="#232831"/>')
    parts = [defs,
             f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="{BG}" stroke="{BORDER}"/>',
             f'<g clip-path="url(#card)" font-family="{MONO}">',
             band, bus_and_clock(), rail,
             "".join(channels(i) for i in range(5)),
             "".join(hw_block(i) for i in range(5)),
             "".join(station(i) for i in range(5)),
             duck_svg(),
             "</g>"]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>{"".join(parts)}</svg>\n')
    open(f"{OUT}/duck-scene.svg", "w").write(svg)
    return TOTAL


if __name__ == "__main__":
    print(f"duck-scene cycle {scene():.1f}s, stops at " +
          ", ".join(f"{s[1]:.1f}s" for s in STOPS))
