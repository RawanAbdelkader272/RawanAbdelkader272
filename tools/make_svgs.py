"""Generate the animated SVGs for the GitHub profile README.

Pure SVG + SMIL (no scripts, no web fonts, no external requests), so GitHub
renders them as plain images. Every typed string uses textLength, so the
character grid stays exact whatever monospace font the viewer has. The
static (non-animated) state shows the first item in full.

usage (from the repo root): python3 tools/make_svgs.py assets
"""
import base64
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
def duck_log(duck_jpg):
    W, H = 830, 150
    msgs = ["0 mismatches? Run another seed.",
            "99.96% coverage is not 100%.",
            "Timing met. With how much slack?",
            "Fix RTL."]
    tc, hold, te, gap = 0.055, 2.2, 0.018, 0.45
    sched, total = schedule(msgs, tc, hold, te, gap)
    size = 20
    cw = 0.6 * size
    tag = "[DUCK]"
    x_tag, x_msg = 150, 150 + (len(tag) + 1) * cw
    defs, typed = typed_group("m", sched, total, x_msg, 98, size, LIGHT, tc, te)
    img = base64.b64encode(open(duck_jpg, "rb").read()).decode()
    dh = 132
    dw = dh * 240 / 402
    defs.append('<radialGradient id="fade" cx="50%" cy="48%" r="62%">'
                '<stop offset="0.62" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>'
                f'<mask id="dm"><rect x="40" y="9" width="{fmt(dw)}" height="{dh}" fill="url(#fade)"/></mask>')
    body = [f'<image x="40" y="9" width="{fmt(dw)}" height="{dh}" mask="url(#dm)" '
            f'href="data:image/jpeg;base64,{img}"/>',
            f'<text x="{x_tag}" y="58" font-size="15" fill="{GRAY}">duck@desk:~$ review --strict</text>',
            f'<g font-size="{size}">',
            f'<text x="{x_tag}" y="98" fill="{ORANGE}" font-weight="600" '
            f'textLength="{fmt(len(tag) * cw)}" lengthAdjust="spacingAndGlyphs">{tag}</text>']
    body += typed
    body.append(cursor("m", sched, total, x_msg, 98, size, tc, te, ORANGE))
    body.append("</g>")
    title = ("The grumpy black duck in orange glasses, with its review comments typing out one by one: "
             + " / ".join(msgs))
    open(f"{OUT}/duck-log.svg", "w").write(card(W, H, defs, body, title))
    return total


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
    t2 = duck_log(f"{OUT}/duck.jpg")
    wave()
    print(f"domains cycle {t1:.1f}s, duck-log cycle {t2:.1f}s")
