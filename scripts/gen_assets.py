# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Generate the pixel-art synthwave SVGs for the GitHub profile README.

Run:   uv run scripts/gen_assets.py
Writes assets/header.svg and assets/terminal.svg.

Everything is drawn on a pixel grid (one "unit" = P svg px) and animated with
CSS and SMIL only, which GitHub keeps when it shows an SVG through <img>.
Edit NAME / TAGLINE / TERMINAL below and re-run to change the text.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

NAME = "TANTELY"
TAGLINE = "DATA ANALYST · SQL · POWER BI · PYTHON"
# (kind, text): "cmd" lines are typed, "out" lines appear at once.
TERMINAL = [
    ("cmd", "WHOAMI"),
    ("out", "TANTELY RAKOTOARISOA · DATA ANALYST · CHILLIWACK, BC"),
    ("cmd", "CAT NOW.TXT"),
    ("out", "BUILDING JOB-APP WITH CLAUDE CODE"),
    ("cmd", "CAT NEXT.TXT"),
    ("out", "DOCKER · CI/CD WITH GITHUB ACTIONS"),
]

# Muted synthwave: low-saturation dusk colours, one cool accent.
PAL = {
    "sky": ["#0c0a18", "#100d1f", "#151126", "#1b152e", "#211a36", "#281f3d"],
    "sun": ["#dcae84", "#d39a7e", "#c6857c", "#b4727d", "#9c6381", "#805682"],
    "halo": "#3a2c50",
    "mtn_back": "#1a1530",
    "mtn_back_rim": "#4a3b66",
    "mtn_front": "#0f0c1c",
    "mtn_front_rim": "#2e2548",
    "ground": "#0d0b19",
    "grid": "#5e4d82",
    "horizon": "#8a6f9e",
    "star": "#d6cde6",
    "text": "#ece1d0",
    "text_low": "#d8b9a2",
    "shadow": "#5a4370",
    "accent": "#8fb5b0",
    "panel": "#100d1d",
    "bar": "#171329",
    "border": "#3d3159",
    "dim": "#8a80a3",
}

# 5x7 pixel font (variable width for space and the middle dot).
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "10001", "11001", "10101", "10011", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    " ": ["000"] * 7,
    "·": ["000", "000", "000", "010", "000", "000", "000"],
    ">": ["01000", "00100", "00010", "00001", "00010", "00100", "01000"],
    "_": ["00000"] * 6 + ["11111"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    ":": ["00", "11", "11", "00", "11", "11", "00"],
    ".": ["00", "00", "00", "00", "00", "11", "11"],
    ",": ["000", "000", "000", "000", "011", "001", "010"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "~": ["00000", "00000", "01000", "10101", "00010", "00000", "00000"],
    "?": ["01110", "10001", "00001", "00010", "00100", "00000", "00100"],
}


def glyph(ch: str) -> list[str]:
    return FONT.get(ch.upper(), FONT["?"])


def text_width(s: str, gap: int = 1) -> int:
    """Width of s in font dots (multiply by scale for units)."""
    return sum(len(glyph(c)[0]) + gap for c in s) - gap if s else 0


def char_edges(s: str, gap: int = 1) -> list[int]:
    """Right edge (in dots) after each character, for typing animations."""
    edges, x = [], 0
    for c in s:
        x += len(glyph(c)[0]) + gap
        edges.append(x - gap)
    return edges


def r(x, y, w, h, p, fill=None, extra=""):
    f = f' fill="{fill}"' if fill else ""
    return f'<rect x="{x * p:g}" y="{y * p:g}" width="{w * p:g}" height="{h * p:g}"{f}{extra}/>'


def text_rects(s, x, y, scale, p, row_fill=None, gap=1):
    """Pixel text as merged horizontal runs. row_fill(row) -> colour or None."""
    out, cx = [], x
    for c in s:
        g = glyph(c)
        for row, bits in enumerate(g):
            start = None
            for i, b in enumerate(bits + "0"):
                if b == "1" and start is None:
                    start = i
                elif b != "1" and start is not None:
                    fill = row_fill(row) if row_fill else None
                    out.append(r(cx + start * scale, y + row * scale,
                                 (i - start) * scale, scale, p, fill))
                    start = None
        cx += (len(g[0]) + gap) * scale
    return out


def notched(w, h, p):
    """Outline with stepped (pixel) corners, in svg px."""
    a, b = p, 2 * p
    W, H = w * p, h * p
    return (f"M{b},0H{W - b}V{a}H{W - a}V{b}H{W}V{H - b}H{W - a}V{H - a}H{W - b}V{H}"
            f"H{b}V{H - a}H{a}V{H - b}H0V{b}H{a}V{a}H{b}Z")


def discrete(attr, values, dur, key_times=None):
    kt = f' keyTimes="{";".join(f"{k:.4f}" for k in key_times)}"' if key_times else ""
    vals = ";".join(f"{v:g}" for v in values)
    return (f'<animate attributeName="{attr}" values="{vals}"{kt} dur="{dur}s" '
            f'calcMode="discrete" repeatCount="indefinite"/>')


def ridge(rnd, width, maxh, rough, center_dip):
    """Midpoint-displacement mountain heights, lower in the middle for the sun."""
    n = 256
    h = [0.0] * (n + 1)
    h[0], h[n] = rnd.random(), rnd.random()
    step, amp = n, 1.0
    while step > 1:
        half = step // 2
        for i in range(half, n, step):
            h[i] = (h[i - half] + h[i + half]) / 2 + (rnd.random() - 0.5) * amp
        step, amp = half, amp * rough
    lo, hi = min(h), max(h)
    h = [(v - lo) / (hi - lo) for v in h]
    out = []
    for x in range(width):
        d = abs(x - width / 2) / (width / 2)
        env = center_dip + (1 - center_dip) * d ** 1.3
        out.append(max(1, round(h[x] * maxh * env + 1)))
    return out


def columns(heights, base, p, fill, rim):
    """Mountain silhouette as merged column runs plus a 1-px lit rim."""
    body, top = [], []
    x = 0
    while x < len(heights):
        w = 1
        while x + w < len(heights) and heights[x + w] == heights[x]:
            w += 1
        hgt = heights[x]
        body.append(r(x, base - hgt, w, hgt, p))
        top.append(r(x, base - hgt, w, 1, p))
        x += w
    return (f'<g fill="{fill}">{"".join(body)}</g>'
            f'<g fill="{rim}">{"".join(top)}</g>')


# --------------------------------------------------------------------------- header
def header() -> str:
    P, W, H, HZ = 4, 240, 84, 58
    CX = W // 2
    rnd = random.Random(7)
    defs, parts = [], []

    # Sky: banded with 2-row checker dithering between bands.
    bounds = [0, 20, 33, 42, 48, 53, HZ]
    for i in range(len(bounds) - 1):
        parts.append(r(0, bounds[i], W, bounds[i + 1] - bounds[i], P, PAL["sky"][i]))
    for i in range(1, len(bounds) - 1):
        c = PAL["sky"][i]
        defs.append(f'<pattern id="d{i}" width="{2 * P}" height="{2 * P}" patternUnits="userSpaceOnUse">'
                    f'<rect width="{P}" height="{P}" fill="{c}"/>'
                    f'<rect x="{P}" y="{P}" width="{P}" height="{P}" fill="{c}"/></pattern>')
        parts.append(f'<rect y="{(bounds[i] - 2) * P}" width="{W * P}" height="{2 * P}" fill="url(#d{i})"/>')

    # Stars that twinkle on four different clocks.
    stars = []
    for _ in range(60):
        x, y = rnd.randrange(2, W - 2), rnd.randrange(1, 46)
        if abs(x - CX) < 26 and y > 33:
            continue
        if 6 <= y <= 34 and abs(x - CX) < 112:
            continue
        cls = f"t{rnd.randrange(4)}"
        if rnd.random() < 0.12:
            stars.append(f'<g class="{cls}">{r(x, y - 1, 1, 3, P)}{r(x - 1, y, 3, 1, P)}</g>')
        else:
            op = rnd.choice([0.35, 0.55, 0.8])
            stars.append(r(x, y, 1, 1, P, extra=f' class="{cls}" opacity="{op}"'))
    parts.append(f'<g fill="{PAL["star"]}">{"".join(stars)}</g>')

    # Shooting star, once per cycle.
    parts.append(f'<g class="shoot" fill="{PAL["star"]}">'
                 + r(200, 6, 1, 1, P) + r(201, 5, 2, 1, P, extra=' opacity=".6"')
                 + r(203, 4, 2, 1, P, extra=' opacity=".3"') + "</g>")

    # Sun with halo, gradient bands and stripes that slide down.
    cy, R = 56, 19
    top = cy - R

    def disc(rad):
        rows = []
        for y in range(cy - rad, HZ):
            dy = y + 0.5 - cy
            if abs(dy) >= rad:
                continue
            hw = math.sqrt(rad * rad - dy * dy)
            x0, x1 = round(CX - hw), round(CX + hw)
            rows.append((y, x0, x1 - x0))
        return rows

    for rad, op in ((R + 5, 0.25), (R + 2, 0.45)):
        parts.append(f'<g fill="{PAL["halo"]}" opacity="{op}">'
                     + "".join(r(x, y, w, 1, P) for y, x, w in disc(rad)) + "</g>")

    sun_rows = []
    span = HZ - top
    for y, x, w in disc(R):
        idx = min(len(PAL["sun"]) - 1, int((y - top) / span * len(PAL["sun"])))
        sun_rows.append(r(x, y, w, 1, P, PAL["sun"][idx]))

    s_top, n_str = 46, 3
    frames = max(2, round((HZ - s_top) / n_str))
    stripes = []
    for i in range(n_str):
        ys, hs = [], []
        for f in range(frames):
            ph = (i + f / frames) / n_str
            ys.append(round(s_top + ph * (HZ - s_top)) * P)
            hs.append((1 if ph < 0.45 else 2) * P)
        stripes.append(f'<rect width="{W * P}" fill="#000">'
                       + discrete("y", ys, 2.4) + discrete("height", hs, 2.4) + "</rect>")
    defs.append(f'<mask id="sunmask" maskUnits="userSpaceOnUse" x="0" y="0" width="{W * P}" height="{H * P}">'
                f'<rect width="{W * P}" height="{H * P}" fill="#fff"/>{"".join(stripes)}</mask>')
    parts.append(f'<g mask="url(#sunmask)">{"".join(sun_rows)}</g>')

    # Mountains, two layers.
    parts.append(columns(ridge(rnd, W, 30, 0.7, 0.2), HZ, P, PAL["mtn_back"], PAL["mtn_back_rim"]))
    parts.append(columns(ridge(rnd, W, 15, 0.7, 0.08), HZ, P, PAL["mtn_front"], PAL["mtn_front_rim"]))

    # Ground, horizon glow, sun reflection.
    parts.append(r(0, HZ, W, H - HZ, P, PAL["ground"]))
    parts.append(r(0, HZ, W, 1, P, PAL["horizon"]))
    defs.append(f'<pattern id="hz" width="{2 * P}" height="{P}" patternUnits="userSpaceOnUse">'
                f'<rect width="{P}" height="{P}" fill="{PAL["horizon"]}"/></pattern>')
    base_w = 2 * round(math.sqrt(R * R - (HZ - 0.5 - cy) ** 2))
    for j in range(1, 6):
        w = round(base_w * (1 - j * 0.16))
        if w > 0:
            parts.append(r(CX - w // 2, HZ + 1 + j * 2, w, 1, P, PAL["sun"][-2],
                           extra=f' opacity="{0.22 - j * 0.035:.2f}"'))

    # Perspective grid: vertical lines as stepped pixel runs.
    grid = []
    depth = H - HZ
    for k in range(-11, 12):
        prev = None
        for y in range(HZ + 3, H):
            t = (y - HZ) / depth
            x = round(CX + k * 22 * t)
            a, b = (x, x) if prev is None else (min(prev, x), max(prev, x))
            if b - a + 1 > 22 * t * 0.45:
                prev = x
                continue
            if b >= 0 and a < W:
                a, b = max(a, 0), min(b, W - 1)
                grid.append(r(a, y, b - a + 1, 1, P))
            prev = x
    # Horizontal lines rushing toward the viewer.
    n_h, fr, dur = 6, 5, 3.0
    for i in range(n_h):
        ys, ops = [], []
        for f in range(fr):
            ph = (i + f / fr) / n_h
            ys.append(max(HZ + 3, round(HZ + depth * ph ** 2.1)) * P)
            ops.append(round(0.15 + 0.8 * ph, 2))
        grid.append(f'<rect width="{W * P}" height="{P}">'
                    + discrete("y", ys, dur) + discrete("opacity", ops, dur) + "</rect>")
    parts.append(f'<g fill="{PAL["grid"]}" opacity=".7">{"".join(grid)}</g>')

    # Name, two-tone with a drop shadow.
    sc = 2
    nx = (W - text_width(NAME) * sc) // 2
    ny = 8
    parts.append(f'<g fill="{PAL["shadow"]}">{"".join(text_rects(NAME, nx + 1, ny + 1, sc, P))}</g>')
    parts.append("".join(text_rects(NAME, nx, ny, sc, P,
                                    row_fill=lambda row: PAL["text"] if row < 4 else PAL["text_low"])))

    # Tagline typed out, with a block cursor.
    tw = text_width(TAGLINE)
    tx, ty = (W - tw) // 2, 26
    edges = char_edges(TAGLINE)
    cycle, t0, per_char, hold_end = 12.0, 0.6, 0.07, 11.2
    kts, widths, curx = [0.0], [0], [tx]
    for n, e in enumerate(edges):
        kts.append((t0 + n * per_char) / cycle)
        widths.append(e * P)
        curx.append((tx + e + 1) * P)
    kts.append(hold_end / cycle)
    widths.append(0)
    curx.append(tx * P)
    defs.append(f'<clipPath id="tag"><rect x="{tx * P}" y="{ty * P}" height="{7 * P}" width="0">'
                + discrete("width", widths, cycle, kts) + "</rect></clipPath>")
    parts.append(f'<g clip-path="url(#tag)" fill="{PAL["accent"]}">{"".join(text_rects(TAGLINE, tx, ty, 1, P))}</g>')
    parts.append(f'<rect class="blink" y="{ty * P}" width="{4 * P}" height="{7 * P}" fill="{PAL["accent"]}" opacity=".75">'
                 + discrete("x", curx, cycle, kts) + "</rect>")

    style = """
.t0{animation:tw 3.1s steps(1) infinite}
.t1{animation:tw 4.3s steps(1) .8s infinite}
.t2{animation:tw 5.7s steps(1) 1.9s infinite}
.t3{animation:tw 2.3s steps(1) 1.2s infinite}
@keyframes tw{0%,100%{opacity:1}50%{opacity:.2}}
.blink{animation:bl 1s steps(1) infinite}
@keyframes bl{50%{opacity:0}}
.shoot{opacity:0;animation:sh 11s linear 2s infinite}
@keyframes sh{0%{opacity:0;transform:translate(0,0)}1%{opacity:1}
 9%{opacity:1;transform:translate(-160px,40px)}10%,100%{opacity:0;transform:translate(-176px,44px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""
    return svg(W * P, H * P, defs, parts, style, notched(W, H, P),
               "Pixel-art synthwave sunset with the name Tantely and the tagline "
               "data analyst, SQL, Power BI, Python")


# ------------------------------------------------------------------------- terminal
def terminal() -> str:
    P, W = 3, 320
    pad, bar, lh = 8, 10, 11
    H = bar + pad + lh * (len(TERMINAL) + 1) + pad - 4
    defs, parts = [], []

    parts.append(r(0, 0, W, H, P, PAL["panel"]))
    parts.append(r(0, 0, W, bar, P, PAL["bar"]))
    parts.append(r(0, bar, W, 1, P, PAL["border"]))
    for i, c in enumerate((PAL["sun"][3], PAL["sun"][0], PAL["accent"])):
        parts.append(r(5 + i * 7, 3, 4, 4, P, c))
    title = "~/TANTELYFOO"
    parts.append(f'<g fill="{PAL["dim"]}">'
                 + "".join(text_rects(title, (W - text_width(title)) // 2, 2, 1, P)) + "</g>")

    # Timeline (seconds): commands are typed, outputs pop in, all clear at END.
    cycle, END, per_char = 16.0, 15.2, 0.085
    t = 0.8
    x0 = pad
    pw = text_width("> ") + 1
    first_y = bar + pad
    cur_kts, cur_x, cur_y = [0.0], [(x0 + pw) * P], [first_y * P]

    def cursor_at(time, xu, yu):
        cur_kts.append(time / cycle)
        cur_x.append(xu * P)
        cur_y.append(yu * P)

    def prompt(y, start):
        return (f'<g fill="{PAL["sun"][1]}" opacity="0">'
                + discrete("opacity", [0, 1, 0], cycle, [0, start / cycle, END / cycle])
                + "".join(text_rects(">", x0, y, 1, P)) + "</g>")

    def reveal(n, y, widths, times, fill, line):
        defs.append(f'<clipPath id="c{n}"><rect x="{(x0 + pw) * P}" y="{y * P}" height="{7 * P}" width="0">'
                    + discrete("width", widths, cycle, [k / cycle for k in times]) + "</rect></clipPath>")
        parts.append(f'<g clip-path="url(#c{n})" fill="{fill}">'
                     + "".join(text_rects(line, x0 + pw, y, 1, P)) + "</g>")

    for n, (kind, line) in enumerate(TERMINAL):
        y = first_y + n * lh
        assert pad + pw + text_width(line) <= W - pad, f"terminal line too long: {line!r}"
        if kind == "cmd":
            parts.append(prompt(y, t))
            cursor_at(t, x0 + pw, y)
            times, widths = [0.0], [0]
            for i, e in enumerate(char_edges(line)):
                tt = t + (i + 1) * per_char
                times.append(tt)
                widths.append(e * P)
                cursor_at(tt, x0 + pw + e + 1, y)
            times.append(END)
            widths.append(0)
            reveal(n, y, widths, times, PAL["text"], line)
            t += len(line) * per_char + 0.45
        else:
            reveal(n, y, [0, (text_width(line) + 1) * P, 0], [0.0, t, END], PAL["accent"], line)
            t += 0.7

    # Final empty prompt with a blinking cursor, then back to the top.
    y = first_y + len(TERMINAL) * lh
    parts.append(prompt(y, t))
    cursor_at(t, x0 + pw, y)
    cursor_at(END, x0 + pw, first_y)
    parts.append(f'<rect class="blink" width="{4 * P}" height="{7 * P}" fill="{PAL["text"]}" opacity=".8">'
                 + discrete("x", cur_x, cycle, cur_kts) + discrete("y", cur_y, cycle, cur_kts) + "</rect>")

    # Pixel border.
    b = PAL["border"]
    parts.append(f'<g fill="{b}">{r(2, 0, W - 4, 1, P)}{r(2, H - 1, W - 4, 1, P)}'
                 f'{r(0, 2, 1, H - 4, P)}{r(W - 1, 2, 1, H - 4, P)}'
                 f'{r(1, 1, 1, 1, P)}{r(W - 2, 1, 1, 1, P)}{r(1, H - 2, 1, 1, P)}{r(W - 2, H - 2, 1, 1, P)}</g>')

    style = """
.blink{animation:bl 1s steps(1) infinite}
@keyframes bl{50%{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""
    return svg(W * P, H * P, defs, parts, style, notched(W, H, P),
               "Terminal: whoami, Tantely Rakotoarisoa, data analyst in Chilliwack BC; "
               "now building job-app with Claude Code; next Docker and CI/CD with GitHub Actions")


def svg(w, h, defs, parts, style, clip_d, title) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'shape-rendering="crispEdges" role="img" aria-label="{title}">'
            f"<title>{title}</title><style>{style}</style>"
            f'<defs><clipPath id="frame"><path d="{clip_d}"/></clipPath>{"".join(defs)}</defs>'
            f'<g clip-path="url(#frame)">{"".join(p for p in parts if p)}</g></svg>\n')


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name, fn in (("header.svg", header), ("terminal.svg", terminal)):
        data = fn()
        (OUT / name).write_text(data, encoding="utf-8")
        print(f"wrote assets/{name} ({len(data) / 1024:.1f} KiB)")


if __name__ == "__main__":
    main()
