# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Generate the pixel-art deep-space SVGs for the GitHub profile README.

Run:   uv run scripts/gen_assets.py
Writes assets/header.svg and assets/terminal.svg.

The look borrows from the James Webb Space Telescope images: blue gas, dusty
amber cliffs lit from above, and stars with Webb's six-point diffraction
spikes. Everything sits on a pixel grid (one "unit" = P svg px). The nebula is
procedural noise with ordered dithering, baked into small indexed PNGs inside
the SVG; stars, text and the little telescope are SVG rects. Animation is CSS
and SMIL only, which GitHub keeps when it shows an SVG through <img>.
Edit NAME / TAGLINE / TERMINAL below and re-run to change the text.
"""
from __future__ import annotations

import base64
import math
import random
import struct
import zlib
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

# Muted Webb palette: steel-blue gas, rust/amber dust, cool and warm stars.
PAL = {
    "space": ["#04060c", "#070b15", "#0a101d"],
    "gas": ["#0d1b2d", "#13263c", "#1a334c", "#22425d", "#2d526e", "#3a6380"],
    "cliff": ["#0f0b0a", "#1a120f", "#281a13", "#3a251a", "#503221", "#6a4228",
              "#8a5936", "#ad7a4c"],
    "haze": "#b07a4a",
    "star_dim": "#4f5b72", "star_mid": "#8f9db5", "star_hi": "#dfe5ee",
    "gal_halo": "#5e4234", "gal_core": "#b98660",
    "text": "#eef1f5", "text_low": "#c4d2e3", "shadow": "#05080f",
    "accent": "#cfa06c",
    "gold": ["#dcbb78", "#ad8a4d", "#5f4a2b"],
    "shield": ["#b2abc4", "#857d9e", "#5a5473"],
    "beacon": "#c97b6b",
    "panel": "#070b14", "bar": "#0d1422", "border": "#26354f",
    "prompt": "#cfa06c", "cmd": "#e8ecf2", "out": "#9db6d2", "dim": "#6c7d97",
    "dots": ["#a8665a", "#cfa06c", "#7fa3c4"],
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

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


# ------------------------------------------------------------------ small helpers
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


def rgb(hex_colour: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_colour.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def dq(v, n, x, y):
    """Quantize v in [0,1] to 0..n-1 with 4x4 ordered (Bayer) dithering."""
    t = (BAYER[y % 4][x % 4] + 0.5) / 16
    return max(0, min(n - 1, int(v * (n - 1) + t)))


class Noise:
    """Smooth value noise with fractal sums; deterministic per seed."""

    def __init__(self, seed: int):
        rnd = random.Random(seed)
        self.t = [rnd.random() for _ in range(1024)]

    def _lat(self, ix, iy):
        h = (ix * 73856093) ^ (iy * 19349663)
        h = (h ^ (h >> 13)) * 1274126177
        return self.t[h & 1023]

    def v(self, x, y):
        ix, iy = math.floor(x), math.floor(y)
        fx, fy = x - ix, y - iy
        sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a, b = self._lat(ix, iy), self._lat(ix + 1, iy)
        c, d = self._lat(ix, iy + 1), self._lat(ix + 1, iy + 1)
        top, bot = a + (b - a) * sx, c + (d - c) * sx
        return top + (bot - top) * sy

    def fbm(self, x, y, octaves=5):
        s, amp, f, norm = 0.0, 1.0, 1.0, 0.0
        for _ in range(octaves):
            s += amp * self.v(x * f, y * f)
            norm += amp
            amp *= 0.5
            f *= 2.0
        return s / norm


def png_indexed(grid, palette, scale) -> bytes:
    """Indexed PNG (with per-entry alpha) of a grid of palette indices, upscaled."""
    h, w = len(grid), len(grid[0])
    raw = bytearray()
    for row in grid:
        line = bytes(i for i in row for _ in range(scale))
        raw += b"\x00" + line
        for _ in range(scale - 1):  # repeated rows: "Up" filter, all zeros
            raw += b"\x02" + bytes(len(line))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w * scale, h * scale, 8, 3, 0, 0, 0))
            + chunk(b"PLTE", b"".join(bytes(c[:3]) for c in palette))
            + chunk(b"tRNS", bytes(c[3] for c in palette))
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def image(grid, palette, p, extra=""):
    data = base64.b64encode(png_indexed(grid, palette, p)).decode()
    return (f'<image width="{len(grid[0]) * p}" height="{len(grid) * p}" '
            f'style="image-rendering:pixelated" href="data:image/png;base64,{data}"{extra}/>')


# --------------------------------------------------------------------------- header
P, W, H = 4, 240, 84
PAN_GAS, PAN_CLIFF = 8, 20          # units each layer drifts (parallax)
NAME_BOX = (76, 6, 164, 24)         # x0, y0, x1, y1 kept clear of stars
TAG_BOX = (14, 24, 226, 35)


def in_box(x, y, box, m=0):
    return box[0] - m <= x <= box[2] + m and box[1] - m <= y <= box[3] + m


def text_calm(x, y):
    """1 behind the text, falling to 0 away from it: keeps the words readable."""
    dx = max(0, abs(x - W / 2) - 70) / 30
    dy = max(0, abs(y - 20) - 10) / 10
    return clamp(1 - math.hypot(dx, dy))


def gas_layer(nz: Noise, rnd: random.Random):
    gw = W + PAN_GAS
    pal_hex = PAL["space"] + PAL["gas"] + [PAL["star_dim"], PAL["star_mid"], PAL["star_hi"],
                                          PAL["gal_halo"], PAL["gal_core"]]
    ix = {k: i for i, k in enumerate(["sp0", "sp1", "sp2", "g1", "g2", "g3", "g4", "g5", "g6",
                                      "sd", "sm", "sh", "gh", "gc"])}
    grid, dens = [], []
    for y in range(H):
        row, drow = [], []
        for x in range(gw):
            d = nz.fbm(x / 40, y / 19, 5)
            d = (d - 0.5) * 2.8 + 0.5
            weight = 0.3 + 0.7 * (y / H) ** 0.9 + 0.15 * (x / gw)
            d = clamp(d * weight * (1 - 0.6 * text_calm(x - PAN_GAS / 2, y)))
            g = dq(d, 7, x, y)
            row.append(dq(y / H, 3, x, y) if g == 0 else 2 + g)
            drow.append(g)
        grid.append(row)
        dens.append(drow)

    # Faint baked stars, thinner inside dense gas.
    for _ in range(gw * H // 34):
        x, y = rnd.randrange(gw), rnd.randrange(H)
        if dens[y][x] >= 4 and rnd.random() < 0.7:
            continue
        if text_calm(x - PAN_GAS / 2, y) > 0.4:
            continue
        roll = rnd.random()
        grid[y][x] = ix["sd"] if roll < 0.7 else ix["sm"] if roll < 0.95 else ix["sh"]

    # Tiny distant galaxies: a warm core with a smudged halo.
    for _ in range(14):
        x, y = rnd.randrange(2, gw - 3), rnd.randrange(2, H - 3)
        if text_calm(x - PAN_GAS / 2, y) > 0.05:
            continue
        shape = rnd.choice([[(-1, 0), (1, 0)], [(-1, 0), (1, 0), (2, 0)], [(-1, -1), (1, 1)],
                            [(0, -1), (0, 1)], [(-1, 1), (1, -1), (2, -1)]])
        grid[y][x] = ix["gc"]
        for dx, dy in shape:
            grid[y + dy][x + dx] = ix["gh"]

    return grid, [rgb(c) for c in pal_hex]


def cliff_layer(nz: Noise):
    cw = W + PAN_CLIFF
    pal = [(0, 0, 0, 0), rgb(PAL["haze"], 45), rgb(PAL["haze"], 95)] + [rgb(c) for c in PAL["cliff"]]
    grid = [[0] * cw for _ in range(H)]
    inside = [[False] * cw for _ in range(H)]
    for x in range(cw):
        u = x / cw
        e = (70 - 30 * u ** 1.25 + (nz.fbm(x / 15, 3.7, 4) - 0.5) * 34
             + (nz.fbm(x / 4, 9.1, 3) - 0.5) * 6)
        e = max(e, 41)
        for y in range(H):
            edge = e - (nz.fbm(x / 7, y / 7, 3) - 0.45) * 10   # billowing overhangs
            if y >= edge:
                inside[y][x] = True
                depth = y - edge
                b = (0.9 * math.exp(-depth / 11)
                     + (nz.fbm(x / 5, y / 5, 3) - 0.5) * 0.95
                     + (nz.fbm(x / 2.5, y / 12, 2) - 0.5) * 0.4 + 0.02)
                grid[y][x] = 3 + dq(clamp(b), 8, x, y)
            else:
                dist = edge - y
                if dist < 9:
                    grid[y][x] = dq((1 - dist / 9) ** 1.7 * 0.95, 3, x, y)
    # Rim light where dust meets open space (lit from above).
    for y in range(1, H):
        for x in range(cw):
            if inside[y][x] and not inside[y - 1][x]:
                grid[y][x] = 3 + 6 + (BAYER[y % 4][x % 4] < 7)
    return grid, pal


def spike_star(x, y, length, colour, cls):
    """A star with Webb's look: 6 long spikes (vertical + two at 30°) and 2 short ones."""
    px: dict[tuple[int, int], float] = {}

    def put(a, b, o):
        px[(a, b)] = max(px.get((a, b), 0.0), o)

    put(x, y, 1.0)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        put(x + dx, y + dy, 0.85)
    for dx, dy in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
        put(x + dx, y + dy, 0.35)
    for i in range(2, length + 1):
        o = (1 - i / (length + 1)) ** 1.3
        put(x, y - i, o)
        put(x, y + i, o)
        dy = round(i * 0.55)
        for s in (1, -1):
            put(x + s * i, y - dy, o * 0.85)
            put(x + s * i, y + dy, o * 0.85)
        if i <= max(2, length // 3):
            put(x + i, y, o * 0.45)
            put(x - i, y, o * 0.45)
    buckets: dict[float, list[str]] = {}
    for (a, b), o in px.items():
        q = round(o * 6) / 6
        if q > 0:
            buckets.setdefault(round(q, 2), []).append(r(a, b, 1, 1, P))
    inner = "".join(f'<g opacity="{q:g}">{"".join(v)}</g>' for q, v in sorted(buckets.items()))
    return f'<g class="{cls}" fill="{colour}">{inner}</g>'


TELESCOPE = [  # mirror (a/b gold, c dark), bus (k), sunshield (T/t/s)
    ".........aba.........",
    ".......abbabba.......",
    "......abbabbabb......",
    ".....abbabbabbab.....",
    ".....bbabbacbabb.....",
    ".....abbabbabbab.....",
    "......abbabbabb......",
    ".......abbabba.......",
    ".........bab.........",
    ".........kkk.........",
    "......ttttttttt......",
    "..tttttTTTTTTTttttt..",
    "tttTTTTTTTTTTTTTTTttt",
    "..sssssssssssssssss..",
]


def telescope(x0, y0):
    colours = {"a": PAL["gold"][1], "b": PAL["gold"][0], "c": PAL["gold"][2],
               "k": PAL["gold"][2], "T": PAL["shield"][0], "t": PAL["shield"][1],
               "s": PAL["shield"][2]}
    runs: dict[str, list[str]] = {}
    for y, line in enumerate(TELESCOPE):
        x = 0
        while x < len(line):
            ch = line[x]
            w = 1
            while x + w < len(line) and line[x + w] == ch:
                w += 1
            if ch in colours:
                runs.setdefault(colours[ch], []).append(r(x0 + x, y0 + y, w, 1, P))
            x += w
    body = "".join(f'<g fill="{c}">{"".join(v)}</g>' for c, v in runs.items())
    beacon = r(x0 + 19, y0 + 12, 1, 1, P, PAL["beacon"], ' class="blink"')
    return f'<g class="bob">{body}{beacon}</g>'


def header() -> str:
    rnd = random.Random(42)
    nz_gas, nz_cliff = Noise(11), Noise(23)
    defs, parts = [], []

    gas, gas_pal = gas_layer(nz_gas, rnd)
    cliffs, cliff_pal = cliff_layer(nz_cliff)

    # Far layer: gas, faint stars, twinkles and the bright spiked stars.
    far = [image(gas, gas_pal, P)]
    tw = []
    for _ in range(34):
        x, y = rnd.randrange(1, W + PAN_GAS - 1), rnd.randrange(1, 50)
        if in_box(x - PAN_GAS // 2, y, NAME_BOX, 2) or in_box(x - PAN_GAS // 2, y, TAG_BOX, 1):
            continue
        tw.append(r(x, y, 1, 1, P, extra=f' class="t{rnd.randrange(4)}"'))
    far.append(f'<g fill="{PAL["star_hi"]}">{"".join(tw)}</g>')
    for i, (x, y, length, colour) in enumerate([
        (14, 9, 9, PAL["star_hi"]), (54, 44, 6, "#c9dbef"), (186, 46, 7, "#f0dcbc"),
        (66, 3, 4, "#c9dbef"), (174, 13, 5, PAL["star_hi"]), (233, 40, 6, "#c9dbef"),
        (122, 41, 4, "#f0dcbc"), (6, 38, 4, "#f0dcbc"),
    ]):
        far.append(spike_star(x, y, length, colour, f"p{i % 3}"))
    parts.append(f'<g class="pan1">{"".join(far)}</g>')

    # Near layer: the dust cliffs drift a little faster (parallax).
    parts.append(f'<g class="pan2">{image(cliffs, cliff_pal, P)}</g>')

    parts.append(telescope(213, 3))

    # Name, two-tone with a drop shadow.
    sc = 2
    nx, ny = (W - text_width(NAME) * sc) // 2, 8
    parts.append(f'<g fill="{PAL["shadow"]}">{"".join(text_rects(NAME, nx + 1, ny + 1, sc, P))}</g>')
    parts.append("".join(text_rects(NAME, nx, ny, sc, P,
                                    row_fill=lambda row: PAL["text"] if row < 4 else PAL["text_low"])))

    # Tagline typed out, with a block cursor.
    tw_ = text_width(TAGLINE)
    tx, ty = (W - tw_) // 2, 26
    edges = char_edges(TAGLINE)
    cycle, t0, per_char, hold_end = 12.0, 0.6, 0.07, 11.2
    kts, widths, curx = [0.0], [0], [tx * P]
    for n, e in enumerate(edges):
        kts.append((t0 + n * per_char) / cycle)
        widths.append((e + 1) * P)
        curx.append((tx + e + 1) * P)
    kts.append(hold_end / cycle)
    widths.append(0)
    curx.append(tx * P)
    defs.append(f'<clipPath id="tag"><rect x="{tx * P}" y="{ty * P}" height="{8 * P}" width="0">'
                + discrete("width", widths, cycle, kts) + "</rect></clipPath>")
    parts.append(f'<g clip-path="url(#tag)"><g fill="{PAL["shadow"]}">'
                 f'{"".join(text_rects(TAGLINE, tx + 1, ty + 1, 1, P))}</g>'
                 f'<g fill="{PAL["accent"]}">{"".join(text_rects(TAGLINE, tx, ty, 1, P))}</g></g>')
    parts.append(f'<rect class="blink" y="{ty * P}" width="{4 * P}" height="{7 * P}" '
                 f'fill="{PAL["accent"]}" opacity=".75">' + discrete("x", curx, cycle, kts) + "</rect>")

    style = f"""
.t0{{animation:tw 3.1s steps(1) infinite}}
.t1{{animation:tw 4.3s steps(1) .8s infinite}}
.t2{{animation:tw 5.7s steps(1) 1.9s infinite}}
.t3{{animation:tw 2.3s steps(1) 1.2s infinite}}
@keyframes tw{{0%,100%{{opacity:1}}50%{{opacity:.15}}}}
.p0{{animation:pu 4s ease-in-out infinite}}
.p1{{animation:pu 5.5s ease-in-out 1.3s infinite}}
.p2{{animation:pu 3.2s ease-in-out .6s infinite}}
@keyframes pu{{0%,100%{{opacity:1}}50%{{opacity:.6}}}}
.pan1{{animation:pan1 60s steps({PAN_GAS}) infinite alternate}}
@keyframes pan1{{to{{transform:translateX(-{PAN_GAS * P}px)}}}}
.pan2{{animation:pan2 60s steps({PAN_CLIFF}) infinite alternate}}
@keyframes pan2{{to{{transform:translateX(-{PAN_CLIFF * P}px)}}}}
.bob{{animation:bob 5s steps(1) infinite}}
@keyframes bob{{50%{{transform:translateY({P}px)}}}}
.blink{{animation:bl 1s steps(1) infinite}}
@keyframes bl{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""
    return svg(W * P, H * P, defs, parts, style, notched(W, H, P),
               "Pixel-art deep-space nebula in the style of James Webb telescope images, "
               "with the name Tantely and the tagline data analyst, SQL, Power BI, Python")


# ------------------------------------------------------------------------- terminal
def terminal() -> str:
    P, W = 3, 320
    pad, bar, lh = 8, 10, 11
    H = bar + pad + lh * (len(TERMINAL) + 1) + pad - 4
    defs, parts = [], []

    parts.append(r(0, 0, W, H, P, PAL["panel"]))
    rnd = random.Random(5)  # a few faint stars behind the text
    parts.append(f'<g fill="{PAL["star_dim"]}" opacity=".5">'
                 + "".join(r(rnd.randrange(W), rnd.randrange(bar + 1, H), 1, 1, P) for _ in range(40))
                 + "</g>")
    parts.append(r(0, 0, W, bar, P, PAL["bar"]))
    parts.append(r(0, bar, W, 1, P, PAL["border"]))
    for i, c in enumerate(PAL["dots"]):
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
        return (f'<g fill="{PAL["prompt"]}" opacity="0">'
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
            reveal(n, y, widths, times, PAL["cmd"], line)
            t += len(line) * per_char + 0.45
        else:
            reveal(n, y, [0, (text_width(line) + 1) * P, 0], [0.0, t, END], PAL["out"], line)
            t += 0.7

    # Final empty prompt with a blinking cursor, then back to the top.
    y = first_y + len(TERMINAL) * lh
    parts.append(prompt(y, t))
    cursor_at(t, x0 + pw, y)
    cursor_at(END, x0 + pw, first_y)
    parts.append(f'<rect class="blink" width="{4 * P}" height="{7 * P}" fill="{PAL["cmd"]}" opacity=".8">'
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
