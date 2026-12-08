"""Generate the animated SVGs for the GitHub profile README.

Pure SVG + SMIL (no scripts, no web fonts, no external requests), so GitHub
renders them as plain images. Every typed string uses textLength, so the
character grid stays exact whatever monospace font the viewer has. The
static (non-animated) state shows the first item in full.

usage (from the repo root): python3 tools/make_svgs.py assets
"""
import base64
import struct
import sys
from html import escape

OUT = sys.argv[1]

BG, BORDER = "#111318", "#262b36"
GRAY, LIGHT = "#8b949e", "#e6edf3"
ORANGE, RED = "#e1800f", "#c64041"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"


def fmt(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


def smil(attr, events, total, initial):
    """Discrete SMIL animation from (time_s, value) events over a looping cycle."""
    ev = sorted(events)
    times, vals = [], []
    for t, v in ev:
        if times and abs(t - times[-1]) < 1e-9:
            vals[-1] = v
        else:
            times.append(t)
            vals.append(v)
    if times[0] > 0:
        times.insert(0, 0.0)
        vals.insert(0, initial)
    kt = ";".join(fmt(t / total) for t in times)
    vs = ";".join(str(v) for v in vals)
    return (f'<animate attributeName="{attr}" dur="{fmt(total)}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{kt}" values="{vs}"/>')


def schedule(items, t_char, hold, t_erase, gap):
    """Start/typed/erase-start/end times for each string, back to back."""
    t, out = 0.4, []
    for s in items:
        n = len(s)
        typed = t + n * t_char
        erase = typed + hold
        end = erase + n * t_erase
        out.append(dict(s=s, n=n, start=t, typed=typed, erase=erase, end=end))
        t = end + gap
    return out, t


def typed_group(prefix, sched, total, x, y, size, color, t_char, t_erase):
    """clipPaths with stepped widths + the text elements they reveal."""
    cw = 0.6 * size
    defs, body = [], []
    for i, it in enumerate(sched):
        n = it["n"]
        ev = [(it["start"] + k * t_char, fmt(k * cw)) for k in range(1, n + 1)]
        ev += [(it["erase"] + k * t_erase, fmt((n - k) * cw)) for k in range(1, n + 1)]
        ev.append((it["start"], "0"))
        static_w = fmt(n * cw) if i == 0 else "0"
        cid = f"{prefix}{i}"
        defs.append(f'<clipPath id="{cid}"><rect x="{fmt(x)}" y="{fmt(y - size)}" '
                    f'width="{static_w}" height="{fmt(size * 1.4)}">'
                    f'{smil("width", ev, total, "0")}</rect></clipPath>')
        body.append(f'<text x="{fmt(x)}" y="{fmt(y)}" clip-path="url(#{cid})" '
                    f'textLength="{fmt(n * cw)}" lengthAdjust="spacingAndGlyphs" '
                    f'fill="{color}">{escape(it["s"])}</text>')
    return defs, body


def cursor(prefix, sched, total, x, y, size, t_char, t_erase, color):
    """A block cursor that follows whichever string is being typed, and blinks."""
    cw = 0.6 * size
    ev = []
    for it in sched:
        n = it["n"]
        ev.append((it["start"], fmt(x)))
        ev += [(it["start"] + k * t_char, fmt(x + k * cw)) for k in range(1, n + 1)]
        ev += [(it["erase"] + k * t_erase, fmt(x + (n - k) * cw)) for k in range(1, n + 1)]
    x0 = fmt(x + sched[0]["n"] * cw)
    return (f'<rect id="{prefix}cur" x="{x0}" y="{fmt(y - size * 0.82)}" width="{fmt(cw * 0.55)}" '
            f'height="{fmt(size * 1.0)}" fill="{color}">'
            f'{smil("x", ev, total, fmt(x))}'
            f'<animate attributeName="opacity" values="1;0" dur="1.06s" calcMode="discrete" '
            f'repeatCount="indefinite"/></rect>')


def card(w, h, defs, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>'
            f'<defs>{"".join(defs)}</defs>'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{BG}" stroke="{BORDER}"/>'
            f'<g font-family="{MONO}">{"".join(body)}</g></svg>\n')


# ---------------------------------------------------------------- domains.svg
def domains():
    W, H, X = 830, 118, 40
    words = ["signal processing", "communications", "optimization", "AI"]
    tc, hold, te, gap = 0.075, 1.9, 0.028, 0.35
    sched, total = schedule(words, tc, hold, te, gap)
    size = 24
    cw = 0.6 * size
    defs, body = typed_group("d", sched, total, X, 84, size, LIGHT, tc, te)
    body.insert(0, f'<text x="{X}" y="42" font-size="15" fill="{GRAY}">'
                   f'// different domains, same questions: datapath, timing, throughput</text>')
    body = [body[0], f'<g font-size="{size}">'] + body[1:]
    body.append(cursor("d", sched, total, X, 84, size, tc, te, ORANGE))
    # "-> hardware" sits in a fixed column; it lights up while a word is complete
    col = X + 19 * cw
    ev = []
    for it in sched:
        ev += [(it["start"], "0.35"), (it["typed"], "1"), (it["erase"], "0.35")]
    label = "→ hardware"
    body.append(f'<text x="{fmt(col)}" y="84" fill="{ORANGE}" font-weight="600" '
                f'textLength="{fmt(len(label) * cw)}" lengthAdjust="spacingAndGlyphs" opacity="1">'
                f'{escape(label)}{smil("opacity", ev, total, "0.35")}</text>')
    body.append("</g>")
    title = ("Animated line: signal processing, communications, optimization and AI type out "
             "one after another, and each one points to the same word: hardware.")
    open(f"{OUT}/domains.svg", "w").write(card(W, H, defs, body, title))
    return total


# ---------------------------------------------------------------- duck-log.svg
def duck_log(duck_png):
    W, H = 830, 120
    msgs = ["Run it again.", "Not yet.", "Fix RTL."]
    tc, hold, te, gap = 0.055, 2.2, 0.018, 0.45
    sched, total = schedule(msgs, tc, hold, te, gap)
    size = 20
    cw = 0.6 * size
    tag = "[DUCK]"
    x_tag, x_msg = 150, 150 + (len(tag) + 1) * cw
    defs, typed = typed_group("m", sched, total, x_msg, 67, size, LIGHT, tc, te)
    png = open(duck_png, "rb").read()               # the duck cut out with a transparent background
    pw, ph = struct.unpack(">II", png[16:24])       # PNG IHDR width, height
    dh = 104
    dw = dh * pw / ph
    body = [f'<image x="40" y="{fmt((H - dh) / 2)}" width="{fmt(dw)}" height="{dh}" '
            f'href="data:image/png;base64,{base64.b64encode(png).decode()}"/>',
            f'<g font-size="{size}">',
            f'<text x="{x_tag}" y="67" fill="{ORANGE}" font-weight="600" '
            f'textLength="{fmt(len(tag) * cw)}" lengthAdjust="spacingAndGlyphs">{tag}</text>']
    body += typed
    body.append(cursor("m", sched, total, x_msg, 67, size, tc, te, ORANGE))
    body.append("</g>")
    title = ("The grumpy black duck in orange glasses holds up a hand while its review comments type out one by one. "
             + " ".join(msgs))
    open(f"{OUT}/duck-log.svg", "w").write(card(W, H, defs, body, title))
    return total


# ---------------------------------------------------------------- duck-meet.svg
def png_size(path):
    data = open(path, "rb").read()
    return struct.unpack(">II", data[16:24])        # PNG IHDR width, height


def png_image(path, x, y_bottom):
    """<image> for a 2x PNG cutout (transparent background), drawn at half its pixel size."""
    data = open(path, "rb").read()
    w, h = (v / 2 for v in png_size(path))
    return (f'<image x="{fmt(x)}" y="{fmt(y_bottom - h)}" width="{fmt(w)}" height="{fmt(h)}" '
            f'href="data:image/png;base64,{base64.b64encode(data).decode()}"/>'), w, h


def duck_meet(listener_png, explainer_png):
    """My duck (standing, arms crossed) explains concepts to your duck (sitting, hand on cheek)."""
    W, H, FLOOR, M = 830, 172, 160, 40
    concepts = ["CDC.", "STA.", "metastability.", "FIFO depth."]
    tc, hold, te, gap = 0.08, 2.6, 0.02, 0.7
    sched, total = schedule(concepts, tc, hold, te, gap)
    size, pad = 18, 18
    cw = 0.6 * size
    prefix = "Let me explain"

    you, yw, yh = png_image(listener_png, M, FLOOR)
    me_x = W - M - png_size(explainer_png)[0] / 2
    me, mw, mh = png_image(explainer_png, me_x, FLOOR)

    # my duck's speech bubble, tail pointing at it
    bx1 = me_x - 14
    bw = (len(prefix) + 1 + max(len(c) for c in concepts) + 1) * cw + 2 * pad
    bx0, by0, bh = bx1 - bw, 56, 48
    ty = by0 + 30
    x_msg = bx0 + pad + (len(prefix) + 1) * cw
    defs, typed = typed_group("c", sched, total, x_msg, ty, size, ORANGE, tc, te)
    bubble = (f'<path d="M {fmt(bx1 - 1)} {by0 + 16} L {fmt(bx1 + 14)} {by0 + 23} L {fmt(bx1 - 1)} {by0 + 32} Z" '
              f'fill="#1b2029" stroke="#2f3541"/>'
              f'<rect x="{fmt(bx0)}" y="{by0}" width="{fmt(bw)}" height="{bh}" rx="12" fill="#1b2029" stroke="#2f3541"/>'
              f'<rect x="{fmt(bx1 - 2)}" y="{by0 + 17}" width="2" height="14" fill="#1b2029"/>')

    # your duck's reaction: "?" while it listens, "!" once the concept is typed
    rx0, ry0, rw, rh = M + yw + 2, FLOOR - yh - 6, 40, 36
    q_ev, e_ev = [], []
    for it in sched:
        q_ev += [(max(it["start"] - 0.35, 0.0), "1"), (it["typed"] + 0.45, "0")]
        e_ev += [(it["typed"] + 0.45, "1"), (it["end"] + 0.05, "0")]
    react = (f'<path d="M {fmt(rx0 + 8)} {fmt(ry0 + rh - 1)} L {fmt(rx0 - 7)} {fmt(ry0 + rh + 12)} '
             f'L {fmt(rx0 + 22)} {fmt(ry0 + rh - 1)} Z" fill="#1b2029" stroke="#2f3541"/>'
             f'<rect x="{fmt(rx0)}" y="{fmt(ry0)}" width="{rw}" height="{rh}" rx="10" fill="#1b2029" stroke="#2f3541"/>'
             f'<rect x="{fmt(rx0 + 7)}" y="{fmt(ry0 + rh - 2)}" width="16" height="3" fill="#1b2029"/>'
             f'<g font-size="22" font-weight="700" fill="{ORANGE}" text-anchor="middle">'
             f'<text x="{fmt(rx0 + rw / 2)}" y="{fmt(ry0 + 26)}" opacity="0">?{smil("opacity", q_ev, total, "0")}</text>'
             f'<text x="{fmt(rx0 + rw / 2)}" y="{fmt(ry0 + 26)}" opacity="1">!{smil("opacity", e_ev, total, "0")}</text></g>')

    body = [you, me, bubble, react,
            f'<g font-size="{size}">'
            f'<text x="{fmt(bx0 + pad)}" y="{ty}" fill="{LIGHT}" textLength="{fmt(len(prefix) * cw)}" '
            f'lengthAdjust="spacingAndGlyphs">{prefix}</text>'
            f'<g font-weight="600">{"".join(typed)}</g>'
            f'{cursor("c", sched, total, x_msg, ty, size, tc, te, ORANGE)}</g>']
    title = ("My grumpy duck, standing with its arms crossed, explains concepts to your duck, which sits with a hand "
             "on its cheek. Its speech bubble types Let me explain CDC, then STA, metastability and FIFO depth, "
             "and your duck's question mark turns into an exclamation mark each time.")
    open(f"{OUT}/duck-meet.svg", "w").write(card(W, H, defs, body, title))
    return total


# ---------------------------------------------------------------- contact-*.svg
# the "in" of the LinkedIn mark (Simple Icons, CC0) on a 24 x 24 grid
LINKEDIN_IN = ("M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667"
               "H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286z"
               "M5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063"
               " 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452z")
CONTACT_ICONS = {
    "linkedin": f'<rect width="24" height="24" rx="4" fill="{ORANGE}"/><path d="{LINKEDIN_IN}" fill="{BG}"/>',
    "email": (f'<rect x="1.5" y="4.5" width="21" height="15" rx="2.5" fill="none" stroke="{ORANGE}" stroke-width="2"/>'
              f'<path d="M3.5 7 L12 13.2 L20.5 7" fill="none" stroke="{ORANGE}" stroke-width="2" '
              'stroke-linecap="round" stroke-linejoin="round"/>'),
}


def contact_buttons():
    """One small button per contact link. The README wraps each one in its own <a>, since an SVG
    shown as an <img> cannot hold a link of its own."""
    W, H, size, ic, gap = 164, 48, 16, 22, 10
    cw = 0.6 * size
    for key, label in (("linkedin", "LinkedIn"), ("email", "Email")):
        x0 = (W - (ic + gap + len(label) * cw)) / 2
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
               f'role="img" aria-label="{label}"><title>{label}</title>'
               f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{BG}" stroke="#2f3541"/>'
               f'<g transform="translate({fmt(x0)} {fmt((H - ic) / 2)}) scale({fmt(ic / 24)})">{CONTACT_ICONS[key]}</g>'
               f'<text x="{fmt(x0 + ic + gap)}" y="{fmt(H / 2 + 0.35 * size)}" font-family="{MONO}" '
               f'font-size="{size}" font-weight="600" fill="{LIGHT}" textLength="{fmt(len(label) * cw)}" '
               f'lengthAdjust="spacingAndGlyphs">{label}</text></svg>\n')
        open(f"{OUT}/contact-{key}.svg", "w").write(svg)


# ---------------------------------------------------------------- wave.svg
def wave():
    W, H, P, hi, lo = 830, 30, 36, 8, 22
    n = W // P + 3
    d = f"M {-P} {lo}"
    for k in range(-1, n):
        x = k * P
        d += f" L {x} {lo} L {x} {hi} L {x + P / 2} {hi} L {x + P / 2} {lo}"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" aria-hidden="true">'
           '<defs><linearGradient id="edge" x1="0" x2="1">'
           '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
           '<stop offset="0.18" stop-color="#fff" stop-opacity="1"/>'
           '<stop offset="0.82" stop-color="#fff" stop-opacity="1"/>'
           '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
           f'<mask id="m"><rect width="{W}" height="{H}" fill="url(#edge)"/></mask></defs>'
           f'<g mask="url(#m)"><path d="{d}" fill="none" stroke="{GRAY}" stroke-opacity="0.5" stroke-width="1.5">'
           f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{-P} 0" '
           'dur="3s" repeatCount="indefinite"/></path></g></svg>\n')
    open(f"{OUT}/wave.svg", "w").write(svg)


if __name__ == "__main__":
    t1 = domains()
    t2 = duck_log(f"{OUT}/duck-reviewer.png")
    t3 = duck_meet(f"{OUT}/duck-listener.png", f"{OUT}/duck-explainer.png")
    contact_buttons()
    wave()
    print(f"domains cycle {t1:.1f}s, duck-log cycle {t2:.1f}s, duck-meet cycle {t3:.1f}s")
