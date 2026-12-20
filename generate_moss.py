#!/usr/bin/env python3
"""Generate the pixel-moss SVGs for the GitHub profile README.

    python3 generate_moss.py   ->  assets/moss-banner.svg, assets/moss-divider.svg

Needs numpy + Pillow. Edit TITLE / SUBTITLE / SEED to change the text or grow a different moss.
"""
import base64, io, math, os, random
import numpy as np
from PIL import Image

TITLE = "cameron laszlo"
SUBTITLE = "time perception . embodiment . complex systems"
SEED = 7
VERSION = "v2"   # bump this (v3, v4 ...) whenever you regenerate, so GitHub shows the new images instead of cached ones

# moss carpet (dark -> sunlit)
MOSS = ["#0c2414", "#11331b", "#174322", "#1e5628", "#276a2d", "#357f31", "#479536", "#5eaa3b"]
GAP = "#08150c"                                   # the hairline between carpet pixels
# light growths on top, old -> fresh
LIGHT = ["#9fcf72", "#b7dd84", "#cde89a", "#e2f0b6", "#f3f1cf"]
LICHEN = ["#d7ea9f", "#e6f1b8", "#c4e08a", "#f2efc9"]
GOLD = ["#e2a536", "#f0c457", "#f7dc8a"]
BLOOM = ["#f08a5d", "#f4a83e", "#ef7f9a", "#d9a0e0"]
FONT = "'Fira Code','JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

PX = 4      # carpet pixel size
GROW = 8    # growth grid spacing (2 carpet pixels), dots are 3px -> airy, aligned to carpet

GLYPHS = {
 "A":["01110","10001","10001","11111","10001","10001","10001"], "B":["11110","10001","10001","11110","10001","10001","11110"],
 "C":["01111","10000","10000","10000","10000","10000","01111"], "D":["11110","10001","10001","10001","10001","10001","11110"],
 "E":["11111","10000","10000","11110","10000","10000","11111"], "F":["11111","10000","10000","11110","10000","10000","10000"],
 "G":["01111","10000","10000","10111","10001","10001","01111"], "H":["10001","10001","10001","11111","10001","10001","10001"],
 "I":["11111","00100","00100","00100","00100","00100","11111"], "J":["00111","00010","00010","00010","00010","10010","01100"],
 "K":["10001","10010","10100","11000","10100","10010","10001"], "L":["10000","10000","10000","10000","10000","10000","11111"],
 "M":["10001","11011","10101","10101","10001","10001","10001"], "N":["10001","11001","10101","10011","10001","10001","10001"],
 "O":["01110","10001","10001","10001","10001","10001","01110"], "P":["11110","10001","10001","11110","10000","10000","10000"],
 "Q":["01110","10001","10001","10001","10101","10010","01101"], "R":["11110","10001","10001","11110","10100","10010","10001"],
 "S":["01111","10000","10000","01110","00001","00001","11110"], "T":["11111","00100","00100","00100","00100","00100","00100"],
 "U":["10001","10001","10001","10001","10001","10001","01110"], "V":["10001","10001","10001","10001","10001","01010","00100"],
 "W":["10001","10001","10001","10101","10101","10101","01010"], "X":["10001","10001","01010","00100","01010","10001","10001"],
 "Y":["10001","10001","01010","00100","00100","00100","00100"], "Z":["11111","00001","00010","00100","01000","10000","11111"],
 "0":["01110","10011","10101","10101","11001","10001","01110"], "1":["00100","01100","00100","00100","00100","00100","01110"],
 "2":["01110","10001","00001","00010","00100","01000","11111"], "3":["11110","00001","00001","01110","00001","00001","11110"],
 "4":["00010","00110","01010","10010","11111","00010","00010"], "5":["11111","10000","11110","00001","00001","10001","01110"],
 "6":["00110","01000","10000","11110","10001","10001","01110"], "7":["11111","00001","00010","00100","01000","01000","01000"],
 "8":["01110","10001","10001","01110","10001","10001","01110"], "9":["01110","10001","10001","01111","00001","00010","01100"],
 ",":["00000","00000","00000","00000","00110","00100","01000"], ".":["00000","00000","00000","00000","00000","01100","01100"],
 "!":["00100","00100","00100","00100","00100","00000","00100"], "?":["01110","10001","00001","00010","00100","00000","00100"],
 "'":["00100","00100","01000","00000","00000","00000","00000"], "-":["00000","00000","00000","11111","00000","00000","00000"],
 "_":["00000","00000","00000","00000","00000","00000","11111"], ">":["01000","00100","00010","00001","00010","00100","01000"],
 "/":["00001","00010","00010","00100","01000","01000","10000"],
 "~":["00000","00000","01000","10101","00010","00000","00000"],
 ":":["00000","01100","01100","00000","01100","01100","00000"],
 "a":['00000', '00000', '01110', '00001', '01111', '10001', '01111'],
 "b":['10000', '10000', '10110', '11001', '10001', '10001', '11110'],
 "c":['00000', '00000', '01110', '10000', '10000', '10001', '01110'],
 "d":['00001', '00001', '01101', '10011', '10001', '10001', '01111'],
 "e":['00000', '00000', '01110', '10001', '11111', '10000', '01110'],
 "f":['00110', '01001', '01000', '11100', '01000', '01000', '01000'],
 "g":['00000', '01111', '10001', '10001', '01111', '00001', '01110'],
 "h":['10000', '10000', '10110', '11001', '10001', '10001', '10001'],
 "i":['00100', '00000', '01100', '00100', '00100', '00100', '01110'],
 "j":['00010', '00000', '00110', '00010', '00010', '10010', '01100'],
 "k":['10000', '10000', '10010', '10100', '11000', '10100', '10010'],
 "l":['01100', '00100', '00100', '00100', '00100', '00100', '01110'],
 "m":['00000', '00000', '11010', '10101', '10101', '10101', '10101'],
 "n":['00000', '00000', '10110', '11001', '10001', '10001', '10001'],
 "o":['00000', '00000', '01110', '10001', '10001', '10001', '01110'],
 "p":['00000', '11110', '10001', '10001', '11110', '10000', '10000'],
 "q":['00000', '01111', '10001', '10001', '01111', '00001', '00001'],
 "r":['00000', '00000', '10110', '11001', '10000', '10000', '10000'],
 "s":['00000', '00000', '01111', '10000', '01110', '00001', '11110'],
 "t":['01000', '01000', '11100', '01000', '01000', '01001', '00110'],
 "u":['00000', '00000', '10001', '10001', '10001', '10011', '01101'],
 "v":['00000', '00000', '10001', '10001', '10001', '01010', '00100'],
 "w":['00000', '00000', '10001', '10001', '10101', '10101', '01010'],
 "x":['00000', '00000', '10001', '01010', '00100', '01010', '10001'],
 "y":['00000', '10001', '10001', '10001', '01111', '00001', '01110'],
 "z":['00000', '00000', '11111', '00010', '00100', '01000', '11111'],
 " ":["00000"]*7,
}


# ---------- helpers ----------
def hex2rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def png_uri(arr):
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def fbm(w, h, rng, octaves=5, base=6):
    """Fractal value noise in [0,1]."""
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        gw, gh = max(2, int(base * 2 ** o * w / h)), max(2, base * 2 ** o)
        g = (rng.random((gh, gw)) * 255).astype(np.uint8)
        up = np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC), np.float32) / 255
        out += up * amp; tot += amp; amp *= 0.55
    out /= tot
    return (out - out.min()) / (np.ptp(out) + 1e-6)


def moss_carpet(w, h, rng):
    """Index map into MOSS: clumpy cushions + fine speckle, brighter toward the top-left light."""
    n = fbm(w, h, rng)
    cushions = fbm(w, h, rng, octaves=3, base=9) ** 1.4
    yy, xx = np.mgrid[0:h, 0:w]
    light = 1 - np.hypot((xx / w - 0.35) * 1.2, yy / h - 0.0) * 0.7
    v = 0.45 * n + 0.35 * cushions + 0.2 * light + rng.normal(0, 0.09, (h, w))
    v = np.clip((v - 0.2) / 0.75, 0, 0.999)
    return (v * len(MOSS)).astype(int)


def paint(idx, palette):
    pal = np.array([hex2rgb(c) for c in palette], np.uint8)
    return pal[idx]


def fade(total, t0, t1):
    return (f'<animate attributeName="opacity" dur="{total}s" fill="freeze" values="0;0;1;1" '
            f'keyTimes="0;{t0/total:.4f};{min(t1/total, 1):.4f};1"/>')


def dots(cells, step, size, off=0):
    return "".join(f"M{x*step+off} {y*step+off}h{size}v{size}h-{size}z" for x, y in cells)


def text_cells(text):
    cells, cx = [], 0
    for ch in text:
        for r, row in enumerate(GLYPHS.get(ch) or GLYPHS.get(ch.upper(), GLYPHS[" "])):
            cells += [(cx + c, r) for c, v in enumerate(row) if v == "1"]
        cx += 6
    return cells, cx - 1


STEP = 0.4          # vine step in grow-cells (~3px): small steps = smooth curves
LEAF = ["#86bd62", "#9fcf72", "#b4db85", "#c9e69a"]


def _stem(x, y, a, g, rng):
    return dict(kind="stem", x=x, y=y, a=a, g=g, age=0.0, side=rng.choice([-1, 1]),
                ph=rng.uniform(0, 2 * math.pi), fr=rng.uniform(0.22, 0.34), amp=rng.uniform(0.45, 0.8),
                life=rng.uniform(55, 120) if g == 0 else rng.uniform(22, 55), node=rng.uniform(1.2, 2.4))


def _leaf(pts, x, y, ang, t, rng):
    """Almond-shaped leaf of tiny dots, angled off the stem."""
    L = rng.uniform(7, 12); W = L * rng.uniform(0.26, 0.36)
    col = rng.choice(LEAF)
    bx, by = x * GROW, y * GROW
    nx, ny = -math.sin(ang), math.cos(ang)
    n = int(L / 2.2) + 2
    for i in range(n):
        u = i / (n - 1)
        cx, cy = bx + math.cos(ang) * L * u, by + math.sin(ang) * L * u
        w = math.sin(math.pi * u) ** 0.8 * W
        if w < 0.9:
            pts.append((cx, cy, t, 1.3, col))
        else:
            pts.append((cx + nx * w, cy + ny * w, t, 1.3, col))
            pts.append((cx - nx * w, cy - ny * w, t, 1.3, col))


def grow(W, H, seeds, steps, rng, blocked=lambda x, y: False, branch=0.05, die=0.012, max_pix=1400):
    """Vines: gently waving stems that taper toward the tip, alternate leaves and curling tendrils
    at the nodes, occasional side shoots and flowers, and a spiral curl where each stem ends.
    Returns touched cells {cell: t}, flower points [(gx, gy, t)] and dots [(px, py, t, size, colour)]."""
    born, ends, pts = {}, [], []
    tips = [_stem(x, y, a, 0, rng) for x, y, a in seeds]
    for step in range(int(steps / STEP)):
        if not tips or len(born) > max_pix:
            break
        now, new = step * STEP, []
        for t in tips:
            if t["kind"] == "tendril":
                t["a"] += t["side"] * (0.22 + t["age"] * 0.1) * STEP            # tightening coil
            else:
                t["ph"] += t["fr"] * STEP
                t["a"] += math.cos(t["ph"]) * t["amp"] * t["fr"] * STEP + rng.gauss(0, 0.04 * STEP ** .5)
                if t["age"] > t["life"] - 9:                                    # curl at the tip
                    t["a"] += t["side"] * (0.12 + (t["age"] - t["life"] + 9) * 0.07) * STEP
            t["x"] += math.cos(t["a"]) * STEP; t["y"] += math.sin(t["a"]) * STEP; t["age"] += STEP
            cx, cy = int(round(t["x"])), int(round(t["y"]))
            if not (0 <= cx < W and 0 <= cy < H) or blocked(cx, cy):
                continue
            born.setdefault((cx, cy), now)
            f = min(1, t["age"] / t["life"])
            if t["kind"] == "tendril":
                pts.append((t["x"] * GROW, t["y"] * GROW, now, 1.1, LIGHT[3]))
            else:
                size = max(1.1, (2.3 if t["g"] == 0 else 1.7) - 1.0 * f)       # taper
                ci = min(len(LIGHT) - 1, max(0, int(f * (len(LIGHT) - 1) + rng.uniform(-0.8, 0.8))))
                pts.append((t["x"] * GROW, t["y"] * GROW, now, round(size, 1), LIGHT[ci]))
                t["node"] -= STEP
                if t["node"] <= 0 and t["age"] < t["life"] - 9:
                    t["node"] = rng.uniform(1.2, 2.4); t["side"] *= -1
                    r = rng.random()
                    if r < 0.55:
                        _leaf(pts, t["x"], t["y"], t["a"] + t["side"] * rng.uniform(0.6, 1.1), now, rng)
                    elif r < 0.75:
                        new.append(dict(kind="tendril", x=t["x"], y=t["y"], a=t["a"] + t["side"] * 0.9,
                                        side=t["side"], age=0.0, life=rng.uniform(5, 11)))
                    elif r < 0.75 + branch * 2.5:
                        new.append(_stem(t["x"], t["y"], t["a"] + t["side"] * rng.uniform(0.5, 0.9), t["g"] + 1, rng))
                    elif r < 0.9:
                        ends.append((t["x"], t["y"], now))
            if t["age"] > t["life"]:
                continue
            new.append(t)
        tips = new
    return born, ends, pts


def growth_layers(pts, total, grow_dur, rng, buckets=36):
    """Dots grouped by when they appear, colour and size; each group fades in at its time."""
    if not pts:
        return ""
    mx = max(p[2] for p in pts) or 1
    groups = {}
    for x, y, b, size, col in pts:
        groups.setdefault((int(b / mx * (buckets - 1)), col, size), []).append((round(x), round(y)))
    out = []
    for (bk, col, size), cells in sorted(groups.items()):
        t0 = 0.3 + bk / (buckets - 1) * grow_dur
        d = "".join(f"M{x:g} {y:g}h{size:g}v{size:g}h-{size:g}z" for x, y in cells)
        out.append(f'<path fill="{col}" d="{d}">{fade(total, t0, t0 + 0.35)}</path>')
    return "\n".join(out)


def blooms(ends, pts, total, grow_dur, rng, chance=0.8):
    """Tiny flowers where some vines stop: four 2px petals around a gold heart."""
    mx = max(p[2] for p in pts) if pts else 1
    out = []
    for x, y, b in ends:
        if rng.random() > chance:
            continue
        t0 = 0.6 + min(b / mx, 1) * grow_dur
        px, py = x * GROW, y * GROW
        petals = "".join(f"M{px+dx:.1f} {py+dy:.1f}h2v2h-2z" for dx, dy in [(-3, 0), (3, 0), (0, -3), (0, 3)])
        out.append(f'<g>{fade(total, t0, t0 + 0.4)}<path fill="{rng.choice(BLOOM)}" d="{petals}"/>'
                   f'<path fill="{rng.choice(GOLD)}" d="M{px:.1f} {py:.1f}h2v2h-2z"/></g>')
    return "".join(out)


# ---------- organic lettering: smoothed, hand-drawn-looking lines of tiny pixels ----------
def glyph_strokes(ch):
    """Turn a 5x7 glyph into stroke polylines (font-pixel coordinates)."""
    g = GLYPHS.get(ch) or GLYPHS.get(ch.upper()) or GLYPHS[" "]
    on = {(c, r) for r, row in enumerate(g) for c, v in enumerate(row) if v == "1"}
    adj = {p: set() for p in on}
    def link(a, b):
        adj[a].add(b); adj[b].add(a)
    for x, y in on:
        if (x + 1, y) in on: link((x, y), (x + 1, y))
        if (x, y + 1) in on: link((x, y), (x, y + 1))
        for dx in (-1, 1):
            if (x + dx, y + 1) in on and (x + dx, y) not in on and (x, y + 1) not in on:
                link((x, y), (x + dx, y + 1))
    seen, paths = set(), []
    def walk(a, b):
        path = [a, b]; seen.add(frozenset((a, b)))
        while len(adj[b]) == 2:
            nxt = next((n for n in adj[b] if frozenset((b, n)) not in seen), None)
            if nxt is None: break
            seen.add(frozenset((b, nxt))); path.append(nxt); b = nxt
        return path
    for p in sorted(on):
        if len(adj[p]) != 2:
            if not adj[p]: paths.append(([p, p], False))
            for n in sorted(adj[p]):
                if frozenset((p, n)) not in seen: paths.append((walk(p, n), False))
    for p in sorted(on):                      # closed loops (o, a, e ...)
        for n in sorted(adj[p]):
            if frozenset((p, n)) not in seen:
                path = walk(p, n); paths.append((path, path[0] == path[-1]))
    return paths


def chaikin(pts, closed, it=3):
    for _ in range(it):
        if len(pts) < 3: return pts
        out = [] if closed else [pts[0]]
        seq = pts + [pts[0]] if closed and pts[0] != pts[-1] else pts
        for (x0, y0), (x1, y1) in zip(seq, seq[1:]):
            out += [(x0 * .75 + x1 * .25, y0 * .75 + y1 * .25), (x0 * .25 + x1 * .75, y0 * .25 + y1 * .75)]
        if not closed: out.append(pts[-1])
        pts = out
    return pts


def lettering(text, ox, oy, unit, rng, wobble=0.0, smooth=1):
    """Returns per-letter lists of smooth polylines in px. unit = px per font pixel."""
    letters, cx = [], 0
    for ch in text:
        polys = []
        for path, closed in glyph_strokes(ch):
            pts = [(ox + (cx + x + .5) * unit + rng.uniform(-wobble, wobble),
                    oy + (y + .5) * unit + rng.uniform(-wobble, wobble)) for x, y in path]
            if closed and len(pts) > 2: pts = pts[:-1]
            polys.append((chaikin(pts, closed, smooth), closed))
        letters.append(polys); cx += 6
    return letters, (cx - 1) * unit


def lettering_mask(letters, W, H):
    m = np.zeros((H, W), bool)
    for polys in letters:
        for pts, closed in polys:
            seq = pts + [pts[0]] if closed else pts
            for (x0, y0), (x1, y1) in zip(seq, seq[1:] or seq):
                n = max(1, int(math.hypot(x1 - x0, y1 - y0)))
                for i in range(n + 1):
                    x, y = int((x0 + (x1 - x0) * i / n) // PX), int((y0 + (y1 - y0) * i / n) // PX)
                    if 0 <= x < W and 0 <= y < H: m[y, x] = True
    return m


def lettering_svg(letters, total, start, rng, width=2.0, gap=3.0):
    """Each letter is a dotted line of tiny square pixels that follow the curve; letters appear in turn."""
    out = []
    for i, polys in enumerate(letters):
        d = ""
        for pts, closed in polys:
            d += "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + (" Z" if closed else "")
        if not d: continue
        col = rng.choice([LICHEN[1], LICHEN[3]])
        t0 = start + i * 0.09
        out.append(f'<path d="{d}" stroke="{col}">{fade(total, t0, t0 + 0.35)}</path>')
    return (f'<g fill="none" stroke-width="{width}" stroke-linecap="square" stroke-linejoin="round" '
            f'stroke-dasharray="0.01 {gap}" shape-rendering="geometricPrecision">' + "".join(out) + "</g>")



def metal_plate(cx, base_y, prompt, text, total, size=12.5, uid="m"):
    """A small brushed-steel plate with chrome lettering, a brass prompt and four tiny screws."""
    chars = len(prompt + text)
    w, h = chars * (size * 0.6 + 1.6) + 44, size + 16
    x, y = cx - w / 2, base_y - size - 6
    screws = "".join(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="1.7" fill="url(#{uid}screw)"/>'
                     f'<path d="M{sx-1.1:.1f} {sy:.1f}h2.2" stroke="#3b4246" stroke-width="0.6"/>'
                     for sx in (x + 7, x + w - 7) for sy in (y + 6, y + h - 6))
    return f'''<g shape-rendering="geometricPrecision">{fade(total, 1.8, 2.6)}
  <defs>
    <linearGradient id="{uid}plate" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#3a4347"/><stop offset="0.5" stop-color="#262d30"/><stop offset="1" stop-color="#15191b"/></linearGradient>
    <linearGradient id="{uid}chrome" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#f7fafb"/><stop offset="0.42" stop-color="#cfd7db"/><stop offset="0.52" stop-color="#7c868b"/>
      <stop offset="0.72" stop-color="#b9c3c7"/><stop offset="1" stop-color="#eef2f4"/></linearGradient>
    <linearGradient id="{uid}brass" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fbe7a8"/><stop offset="0.48" stop-color="#d9a63f"/><stop offset="0.55" stop-color="#8a6420"/>
      <stop offset="1" stop-color="#e9c46a"/></linearGradient>
    <radialGradient id="{uid}screw" cx="0.35" cy="0.35" r="0.7"><stop offset="0" stop-color="#e8edef"/><stop offset="1" stop-color="#59636a"/></radialGradient>
    <pattern id="{uid}brush" width="6" height="2" patternUnits="userSpaceOnUse"><rect width="6" height="1" fill="#ffffff" opacity="0.035"/></pattern>
  </defs>
  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3" fill="url(#{uid}plate)" stroke="#5f696e" stroke-width="0.8"/>
  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3" fill="url(#{uid}brush)"/>
  <path d="M{x+3:.1f} {y+0.8:.1f}h{w-6:.1f}" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.8"/>
  {screws}
  <text xml:space="preserve" x="{cx:.1f}" y="{base_y:.1f}" text-anchor="middle" font-family="{FONT}" font-size="{size}" font-weight="600" letter-spacing="1.6"><tspan fill="url(#{uid}brass)">{prompt}</tspan><tspan fill="url(#{uid}chrome)">{text}</tspan></text>
</g>'''



def organic_edge(Wpx, Hpx, seed, depth=7):
    """A mask that frays the panel's border like a patch of moss: an uneven, noisy edge
    made of whole carpet pixels, with a fringe of stray tufts and gaps."""
    nrng = np.random.default_rng(seed + 500)
    W, H = Wpx // PX, Hpx // PX
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.minimum.reduce([xx, yy, W - 1 - xx, H - 1 - yy]).astype(np.float32)
    # round the corners a little so they don't stay square
    cr = 6
    for cx, cy in ((cr, cr), (W - 1 - cr, cr), (cr, H - 1 - cr), (W - 1 - cr, H - 1 - cr)):
        corner = (np.abs(xx - cx) <= cr) & (np.abs(yy - cy) <= cr) & \
                 ((xx - cx) * np.sign(cx - W / 2) > 0) & ((yy - cy) * np.sign(cy - H / 2) > 0)
        d = np.where(corner, np.minimum(d, cr - np.hypot(xx - cx, yy - cy)), d)
    n = fbm(W, H, nrng, octaves=4, base=3)
    thr = 0.5 + n * depth + nrng.random((H, W)) * 1.6
    inside = d >= thr
    fringe = (d >= thr - 2.5) & ~inside & (nrng.random((H, W)) < 0.28)     # stray tufts
    gaps = inside & (d < thr + 2.5) & (nrng.random((H, W)) < 0.12)          # small bites
    alpha = ((inside | fringe) & ~gaps).astype(np.uint8) * 255
    img = np.dstack([alpha, alpha, alpha])
    return (f'<mask id="edge" maskUnits="userSpaceOnUse" x="0" y="0" width="{Wpx}" height="{Hpx}">'
            f'<image href="{png_uri(img)}" width="{Wpx}" height="{Hpx}" preserveAspectRatio="none" '
            f'style="image-rendering:pixelated;image-rendering:crisp-edges"/></mask>')

# ---------- exposed tech: circuit-board layer and display modules ----------
COPPER, PAD, SILK = "#c9a35a", "#e2bf6e", "#dfe6d8"
PHOS, PHOS_DIM, AMBER, PHOS_HI = "#a8f5cf", "#5fae8a", "#ffc46b", "#e6fff3"


def pcb_layer(Wpx, Hpx, rng, keep=(), total=6.0, traces=16, chips=2):
    """Copper traces (orthogonal + 45-degree runs, some in parallel buses) ending in vias and pads,
    a few chips, mounting holes and silkscreen labels. Traces draw themselves in; pulses run along some."""
    inside = lambda x, y: any(a - 6 <= x <= c + 6 and b - 6 <= y <= d + 6 for a, b, c, d in keep) or not (6 <= x <= Wpx - 6 and 6 <= y <= Hpx - 6)
    G = 8
    paths, ends, out = [], [], []
    for _ in range(traces):
        side = rng.choice("lrtb")
        if side == "l": x, y, dx, dy = 0, rng.randrange(2, Hpx // G - 2) * G, 1, 0
        elif side == "r": x, y, dx, dy = Wpx, rng.randrange(2, Hpx // G - 2) * G, -1, 0
        elif side == "t": x, y, dx, dy = rng.randrange(2, Wpx // G - 2) * G, 0, 0, 1
        else: x, y, dx, dy = rng.randrange(2, Wpx // G - 2) * G, Hpx, 0, -1
        lanes = rng.choice([1, 1, 1, 2, 3, 4])
        pts = [(x, y)]
        for seg in range(rng.randint(2, 5)):
            n = rng.randint(3, 14)
            stop = False
            for _ in range(n):
                nx, ny = x + dx * G, y + dy * G
                if inside(nx, ny) or any(inside(nx + k * 5 * abs(dy), ny + k * 5 * abs(dx)) for k in range(lanes)):
                    stop = True; break
                x, y = nx, ny
            pts.append((x, y))
            if stop: break
            # turn 45 degrees left or right
            ang = math.atan2(dy, dx) + rng.choice([-1, 1]) * math.pi / 4
            dx, dy = round(math.cos(ang)), round(math.sin(ang))
        if len(pts) < 2 or pts[0] == pts[-1]:
            continue
        for k in range(lanes):
            ox, oy = (k * 5, 0) if pts[0][0] not in (0, Wpx) else (0, k * 5)
            lp = [(px + ox, py + oy) for px, py in pts]
            paths.append(lp); ends.append(lp[-1])
    d_all = []
    for i, lp in enumerate(paths):
        d = "M" + " L".join(f"{x} {y}" for x, y in lp)
        d_all.append(d)
        t0 = 0.1 + rng.uniform(0, 0.9)
        out.append(f'<path d="{d}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1">'
                   f'<animate attributeName="stroke-dashoffset" dur="{total}s" fill="freeze" values="1;1;0;0" '
                   f'keyTimes="0;{t0/total:.3f};{(t0+1.1)/total:.3f};1"/></path>')
    traces_svg = f'<g fill="none" stroke="{COPPER}" stroke-width="1.4" stroke-opacity="0.62" stroke-linejoin="round">{"".join(out)}</g>'
    # vias / pads at the ends
    vias = []
    for x, y in ends:
        if rng.random() < 0.6:
            vias.append(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#0b140e" stroke="{PAD}" stroke-width="1.3"/>')
        else:
            vias.append(f'<rect x="{x-3}" y="{y-2}" width="6" height="4" fill="{PAD}" opacity="0.85"/>')
    # signal pulses
    pulses = []
    for d in rng.sample(d_all, min(4, len(d_all))):
        dur = rng.uniform(2.5, 5)
        pulses.append(f'<circle r="1.6" fill="#fff6cf"><animateMotion dur="{dur:.1f}s" begin="{rng.uniform(1.5, 4):.1f}s" '
                      f'repeatCount="indefinite" path="{d}"/><animate attributeName="opacity" values="0;1;1;0" dur="{dur:.1f}s" '
                      f'begin="{rng.uniform(1.5, 4):.1f}s" repeatCount="indefinite"/></circle>')
    # chips
    parts = []
    for i in range(chips):
        for _ in range(30):
            w, h = rng.choice([(34, 18), (26, 26), (44, 16)])
            cx, cy = rng.randrange(20, Wpx - 60), rng.randrange(16, Hpx - 40)
            if not any(inside(px, py) for px in (cx - 8, cx + w + 8) for py in (cy - 8, cy + h + 8)):
                break
        else:
            continue
        pins = ""
        for k in range(3, w - 2, 5):
            pins += f'<rect x="{cx+k}" y="{cy-4}" width="2" height="4"/><rect x="{cx+k}" y="{cy+h}" width="2" height="4"/>'
        if w == h:
            for k in range(3, h - 2, 5):
                pins += f'<rect x="{cx-4}" y="{cy+k}" width="4" height="2"/><rect x="{cx+w}" y="{cy+k}" width="4" height="2"/>'
        parts.append(f'<g><g fill="{PAD}" opacity="0.9">{pins}</g><rect x="{cx}" y="{cy}" width="{w}" height="{h}" rx="1.5" fill="#101413" stroke="#2b302e"/>'
                     f'<circle cx="{cx+4}" cy="{cy+4}" r="1.1" fill="#3a403d"/>'
                     f'<text x="{cx}" y="{cy-7}" font-size="7" fill="{SILK}" opacity="0.6" font-family="{FONT}">U{i+1}</text></g>')
    # silkscreen labels + mounting holes
    labels = ["R12", "C7", "TP3", "R4", "C21", "L1", "D2", "J1", "Q3", "FB1"]
    silk = []
    for (x, y), lab in zip(rng.sample(ends, min(len(ends), 7)), labels):
        silk.append(f'<text x="{x+5}" y="{y-4}" font-size="7" fill="{SILK}" opacity="0.5" font-family="{FONT}">{lab}</text>')
    holes = "".join(f'<circle cx="{x}" cy="{y}" r="5.5" fill="#06100a" stroke="{PAD}" stroke-width="1.6" opacity="0.85"/>'
                    for x, y in ((34, 34), (Wpx - 34, 34), (34, Hpx - 34), (Wpx - 34, Hpx - 34)))
    return (f'<g shape-rendering="geometricPrecision">{traces_svg}{"".join(vias)}{"".join(parts)}'
            f'{"".join(silk)}{holes}{"".join(pulses)}</g>')


def screen_module(x, y, w, h, label="DISP1", pins=("GND", "VCC", "SCL", "SDA"), uid="s"):
    """A small display module: black glass with scanlines on its own little board, header pins + silkscreen."""
    bx, by, bw, bh = x - 9, y - 9, w + 18, h + 25
    pin_x0 = bx + bw - 12 - len(pins) * 14
    pins_svg = "".join(f'<rect x="{pin_x0 + i*14}" y="{by+bh-11}" width="6" height="6" fill="{PAD}"/>'
                       f'<rect x="{pin_x0 + i*14 + 2}" y="{by+bh-9}" width="2" height="2" fill="#2a2412"/>'
                       f'<text x="{pin_x0 + i*14 + 3}" y="{by+bh-14}" font-size="5" text-anchor="middle" fill="{SILK}" opacity="0.6">{p}</text>'
                       for i, p in enumerate(pins))
    holes = "".join(f'<circle cx="{cx}" cy="{cy}" r="2.2" fill="#06100a" stroke="{PAD}" stroke-width="1"/>'
                    for cx, cy in ((bx + 5, by + 5), (bx + bw - 5, by + 5), (bx + 5, by + bh - 5)))
    return f'''<g shape-rendering="geometricPrecision" font-family="{FONT}">
  <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="2.5" fill="#0c1d15" stroke="#2f4a3a"/>
  {holes}{pins_svg}
  <text x="{bx + 12}" y="{by+bh-5}" font-size="5.5" fill="{SILK}" opacity="0.55" letter-spacing="0.5">{label}</text>
  <rect x="{x-2}" y="{y-2}" width="{w+4}" height="{h+4}" rx="1.5" fill="#1b2420"/>
  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{uid}glass)"/>
  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{uid}scan)"/>
</g>'''


def screen_defs(uid="s"):
    return (f'<linearGradient id="{uid}glass" x1="0" y1="0" x2="0.3" y2="1"><stop offset="0" stop-color="#07110d"/>'
            f'<stop offset="1" stop-color="#020504"/></linearGradient>'
            f'<pattern id="{uid}scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity="0.45"/></pattern>'
            f'<filter id="{uid}glow" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="1.6" result="b"/>'
            f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')

# ---------- banner ----------
def banner(path):
    rng = random.Random(SEED)
    nrng = np.random.default_rng(SEED)
    Wpx, Hpx = 1200, 340
    W, H = Wpx // PX, Hpx // PX                     # carpet grid 300 x 85

    # title: organic lettering, pressed into the moss
    unit = 8                                         # px per font pixel (smaller, technical)
    letters, tw_px = lettering(TITLE, 0, 0, unit, rng)
    tx_px, ty_px = (Wpx - tw_px) / 2, 104
    letters, _ = lettering(TITLE, tx_px, ty_px, unit, random.Random(SEED))
    tmask = lettering_mask(letters, W, H)
    idx = moss_carpet(W, H, nrng)
    halo = np.zeros_like(tmask)
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            halo |= np.roll(np.roll(tmask, dy, 0), dx, 1)
    idx[halo] = np.minimum(idx[halo], 2)
    carpet = paint(idx, MOSS)

    # light vines
    GW, GH = Wpx // GROW, Hpx // GROW
    sub_y = int(ty_px + 7 * unit + 40)
    bx0, bx1 = (tx_px - 16) / GROW, (tx_px + tw_px + 30) / GROW
    by0, by1 = (ty_px - 14) / GROW, (sub_y + 16) / GROW
    blocked = lambda x, y: bx0 <= x <= bx1 and by0 <= y <= by1
    seeds = [(rng.uniform(0, GW), GH - 1, -math.pi / 2 + rng.gauss(0, 0.45)) for _ in range(8)]
    for _ in range(2):
        seeds.append((0, rng.uniform(GH * 0.2, GH), rng.gauss(0, 0.4)))
        seeds.append((GW - 1, rng.uniform(GH * 0.2, GH), math.pi + rng.gauss(0, 0.4)))
    seeds += [(rng.uniform(0, GW), 0, math.pi / 2 + rng.gauss(0, 0.5)) for _ in range(3)]
    born, ends, pts = grow(GW, GH, seeds, 260, rng, blocked, branch=0.04, die=0.006, max_pix=1300)
    total, grow_dur = 6.5, 4.3

    title = [lettering_svg(letters, total, 0.5, rng, width=1.5, gap=2.4)]
    cur_x = tx_px + tw_px + 12
    cursor = (f'<rect x="{cur_x:.0f}" y="{ty_px + 2 * unit:.0f}" width="2" height="{5 * unit:.0f}" fill="{GOLD[1]}">'
              f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/></rect>')

    # pollen / spores
    pollen = []
    for _ in range(44):
        x, y = rng.randrange(GW) * GROW, rng.randrange(GH) * GROW
        d, b, dy = rng.uniform(3, 7), rng.uniform(0, 6), -rng.choice([8, 16, 24])
        pollen.append(f'<rect x="{x}" y="{y}" width="{PX-1}" height="{PX-1}" fill="{rng.choice(GOLD + [LIGHT[-1]])}" opacity="0">'
                      f'<animate attributeName="opacity" values="0;0.95;0" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/>'
                      f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {dy}" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/></rect>')

    sub = SUBTITLE
    fs = 12.5
    sw = len("~/mind $ " + sub) * (fs * 0.6 + 1.2) + 28
    sx, sy, sh = Wpx / 2 - sw / 2, sub_y - fs - 7, fs + 14
    metal = (f'<g>{fade(total, 1.8, 2.6)}{screen_module(sx, sy, sw, sh, "DISP1  128x32")}'
             f'<text xml:space="preserve" x="{Wpx/2}" y="{sub_y}" text-anchor="middle" font-family="{FONT}" font-size="{fs}" '
             f'letter-spacing="1.2" filter="url(#sglow)"><tspan fill="{AMBER}">~/mind $ </tspan><tspan fill="{PHOS}">{sub}</tspan>'
             f'<animate attributeName="opacity" values="1;0.86;1;0.95;1" dur="3.7s" repeatCount="indefinite"/></text></g>')
    pcb = pcb_layer(Wpx, Hpx, random.Random(SEED + 1), keep=[(tx_px - 20, ty_px - 16, tx_px + tw_px + 30, ty_px + 7 * unit + 8),
                                                            (sx - 16, sy - 16, sx + sw + 16, sy + sh + 24)], total=total)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wpx} {Hpx}" width="{Wpx}" height="{Hpx}" shape-rendering="crispEdges">
<title>{TITLE}</title>
<defs>
  {organic_edge(Wpx, Hpx, SEED)}
  <pattern id="grid" width="{PX}" height="{PX}" patternUnits="userSpaceOnUse">
    <rect x="{PX-1}" width="1" height="{PX}" fill="{GAP}"/><rect y="{PX-1}" width="{PX}" height="1" fill="{GAP}"/>
  </pattern>
  <linearGradient id="sun" x1="0.15" y1="0" x2="0.75" y2="1">
    <stop offset="0" stop-color="#ffe39a" stop-opacity="0.26"/><stop offset="0.55" stop-color="#ffe9a0" stop-opacity="0.06"/>
    <stop offset="1" stop-color="#ffe9a0" stop-opacity="0"/>
  </linearGradient>
  {screen_defs()}
  <linearGradient id="beam" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff3c4" stop-opacity="0"/><stop offset="0.5" stop-color="#fff3c4" stop-opacity="0.08"/>
    <stop offset="1" stop-color="#fff3c4" stop-opacity="0"/>
  </linearGradient>
</defs>
<g mask="url(#edge)">
<image href="{png_uri(carpet)}" width="{Wpx}" height="{Hpx}" preserveAspectRatio="none" style="image-rendering:pixelated;image-rendering:crisp-edges"/>
<rect width="100%" height="100%" fill="url(#grid)"/>
<rect width="100%" height="100%" fill="url(#sun)"/>
{pcb}
<g>
  <polygon points="160,0 260,0 560,{Hpx} 400,{Hpx}" fill="url(#beam)"><animate attributeName="opacity" values="0.4;1;0.4" dur="8s" repeatCount="indefinite"/></polygon>
  <polygon points="420,0 470,0 760,{Hpx} 680,{Hpx}" fill="url(#beam)"><animate attributeName="opacity" values="1;0.3;1" dur="9s" repeatCount="indefinite"/></polygon>
</g>
<g shape-rendering="geometricPrecision">{growth_layers(pts, total, grow_dur, rng)}</g>
<g shape-rendering="geometricPrecision">{blooms(ends, pts, total, grow_dur, rng)}</g>
{"".join(title)}
{cursor}
{metal}
<g>{"".join(pollen)}</g>
</g>
</svg>'''
    open(path, "w").write(svg)
    return len(born)


# ---------- divider: a ragged strip of moss with a few light sprouts ----------
def divider(path, seed=3):
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    Wpx, Hpx = 1200, 36
    W, H = Wpx // PX, Hpx // PX
    idx = moss_carpet(W, H, nrng)
    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., :3] = paint(idx, MOSS)
    edge = fbm(W, 1, nrng, octaves=4, base=3)[0]
    for x in range(W):
        top = int(1 + edge[x] * 4 + nrng.integers(0, 2))
        rgba[top:H - 1 - nrng.integers(0, 2), x, 3] = 255
    sprouts = []
    for _ in range(26):
        x = rng.randrange(W // 2) * 2
        col = rng.choice(LIGHT[1:] + [GOLD[1]])
        top = int(1 + edge[x] * 4)
        sprouts.append(f'<path fill="{col}" d="{dots([(x, top + 1), (x, top + 3)], PX, PX - 1)}"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wpx} {Hpx}" width="{Wpx}" height="{Hpx}" shape-rendering="crispEdges">'
           f'<defs><mask id="m"><rect width="100%" height="100%" fill="#fff"/>'
           f'<g fill="#000"><rect width="100%" height="100%" fill="url(#gl)"/></g></mask>'
           f'<pattern id="gl" width="{PX}" height="{PX}" patternUnits="userSpaceOnUse">'
           f'<rect x="{PX-1}" width="1" height="{PX}" fill="#000"/><rect y="{PX-1}" width="{PX}" height="1" fill="#000"/></pattern></defs>'
           f'<image href="{png_uri(rgba)}" width="{Wpx}" height="{Hpx}" preserveAspectRatio="none" '
           f'style="image-rendering:pixelated;image-rendering:crisp-edges" mask="url(#m)"/>'
           f'{"".join(sprouts)}</svg>')
    open(path, "w").write(svg)



# ---------- generic moss panels for the README ----------
def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def panel(path, Wpx, Hpx, seed, heading=None, heading_at=(6, 5), heading_ts=2, plates=(), texts=(),
          growth=700, extra="", total=5.0):
    """A moss-carpet tile. plates: (x, y, w, h) dark text plates in px (also keep growth away).
    texts: (x, y, size, anchor, [(text, colour, bold), ...])."""
    rng, nrng = random.Random(seed), np.random.default_rng(seed)
    W, H = Wpx // PX, Hpx // PX
    idx = moss_carpet(W, H, nrng)
    hmask = np.zeros((H, W), bool)
    if heading:
        unit = heading_ts * PX
        hletters, hw_px = lettering(heading, heading_at[0] * PX, heading_at[1] * PX, unit, random.Random(seed))
        hw = int(hw_px // PX)
        hmask = lettering_mask(hletters, W, H)
        halo = np.zeros_like(hmask)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                halo |= np.roll(np.roll(hmask, dy, 0), dx, 1)
        idx[halo] = np.minimum(idx[halo], 2)
    carpet = paint(idx, MOSS)

    GW, GH = Wpx // GROW, Hpx // GROW
    keep = [(x - 14, y - 14, x + w + 14, y + h + 22) for x, y, w, h in plates]
    if heading:
        keep.append(((heading_at[0] - 2) * PX, (heading_at[1] - 2) * PX,
                     (heading_at[0] + hw + 2) * PX, (heading_at[1] + 7 * heading_ts + 2) * PX))
    blocked = lambda gx, gy: any(a <= gx * GROW <= c and b <= gy * GROW <= d for a, b, c, d in keep)
    n = max(3, Wpx // 150)
    seeds = [(rng.uniform(0, GW), GH - 1, -math.pi / 2 + rng.gauss(0, 0.5)) for _ in range(n)]
    seeds += [(rng.uniform(0, GW), 0, math.pi / 2 + rng.gauss(0, 0.5)) for _ in range(n // 2)]
    seeds += [(0, rng.uniform(0, GH), rng.gauss(0, 0.4)), (GW - 1, rng.uniform(0, GH), math.pi + rng.gauss(0, 0.4))]
    born, ends, pts = grow(GW, GH, seeds, 240, rng, blocked, branch=0.04, die=0.006, max_pix=growth)
    grow_dur = total * 0.65

    hparts = []
    if heading:
        hparts.append(lettering_svg(hletters, total, 0.3, rng, width=1.4, gap=2.3))

    pl = "".join(screen_module(x, y, w, h, f"DISP{i+1}") for i, (x, y, w, h) in enumerate(plates))
    pcb = pcb_layer(Wpx, Hpx, random.Random(seed + 100), keep=keep, total=total,
                    traces=max(4, Wpx // 90), chips=1 if Wpx > 700 else 0)
    tx = []
    for x, y, size, anchor, spans in texts:
        sp = "".join(f'<tspan fill="{c}"{" font-weight=\"bold\"" if b else ""}>{esc(t)}</tspan>' for t, c, b in spans)
        tx.append(f'<text xml:space="preserve" x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" filter="url(#sglow)">{sp}</text>')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wpx} {Hpx}" width="{Wpx}" height="{Hpx}" shape-rendering="crispEdges">
<defs>
  {organic_edge(Wpx, Hpx, seed, depth=5 if Hpx < 200 else 7)}
  <pattern id="grid" width="{PX}" height="{PX}" patternUnits="userSpaceOnUse">
    <rect x="{PX-1}" width="1" height="{PX}" fill="{GAP}"/><rect y="{PX-1}" width="{PX}" height="1" fill="{GAP}"/>
  </pattern>
  <linearGradient id="sun" x1="0.1" y1="0" x2="0.8" y2="1">
    <stop offset="0" stop-color="#ffe39a" stop-opacity="0.2"/><stop offset="1" stop-color="#ffe39a" stop-opacity="0"/>
  </linearGradient>
  {screen_defs()}
</defs>
<g mask="url(#edge)">
<image href="{png_uri(carpet)}" width="{Wpx}" height="{Hpx}" preserveAspectRatio="none" style="image-rendering:pixelated;image-rendering:crisp-edges"/>
<rect width="100%" height="100%" fill="url(#grid)"/>
<rect width="100%" height="100%" fill="url(#sun)"/>
{pcb}
<g shape-rendering="geometricPrecision">{growth_layers(pts, total, grow_dur, rng)}</g>
<g shape-rendering="geometricPrecision">{blooms(ends, pts, total, grow_dur, rng, 0.35)}</g>
<g>{"".join(hparts)}</g>
<g font-family="{FONT}">{fade(total, 0.9, 1.6)}{pl}{"".join(tx)}</g>
{extra}
</g>
</svg>'''
    open(path, "w").write(svg)


def readme_panels(out):
    L, G, M = PHOS, AMBER, PHOS_DIM
    key = lambda k, v: [(k + " ", G, True), (v, L, False)]   # "role: research intern ..." (no column padding)

    # about
    rows = [("role:", PROFILE["role"]), ("based_at:", PROFILE["based_at"]), ("studying:", PROFILE["studying"]),
            ("approach:", PROFILE["approach"]), ("status:", PROFILE["status"])]
    panel(os.path.join(out, f"panel-about-{VERSION}.svg"), 1200, 270, 11, heading="about me", heading_at=(10, 9), heading_ts=1.5,
          plates=[(40, 100, 760, 146)],
          texts=[(64, 132 + i * 26, 17, "start", key(k, v)) for i, (k, v) in enumerate(rows)])

    # interests: three cards, text wrapped to fit
    import textwrap
    cols = PROFILE["interests"]
    wrapped = [textwrap.wrap(l1, 38) + textwrap.wrap(l2, 38) for _, l1, l2 in cols]
    n = max(len(w) for w in wrapped)
    card_h = 58 + n * 22
    plates, texts = [], []
    for i, ((name, _, _), lines) in enumerate(zip(cols, wrapped)):
        x = 40 + i * 384
        plates.append((x, 96, 352, card_h))
        texts.append((x + 22, 130, 17, "start", [("> ", G, True), (name, PHOS_HI, True)]))
        texts += [(x + 22, 162 + j * 22, 14, "start", [(ln, L, False)]) for j, ln in enumerate(lines)]
    panel(os.path.join(out, f"panel-interests-{VERSION}.svg"), 1200, 96 + card_h + 28, 12, heading="interests", heading_at=(10, 9), heading_ts=1.5,
          plates=plates, texts=texts)

    # enter the moss (links to the interactive site)
    bud = []
    rng = random.Random(5)
    cx, cy = 1020, 92
    for ring, (r, col) in enumerate([(0, GOLD[2]), (8, GOLD[1]), (16, GOLD[0]), (28, BLOOM[0]), (40, BLOOM[2])]):
        k = max(1, int(2 * math.pi * r / 9))
        pts = {(round(math.cos(i * 2 * math.pi / k) * r / 4) * 4, round(math.sin(i * 2 * math.pi / k) * r / 4) * 4) for i in range(k)}
        d = "".join(f"M{cx+x} {cy+y}h{PX-1}v{PX-1}h-{PX-1}z" for x, y in pts)
        bud.append(f'<path fill="{col}" d="{d}"><animate attributeName="opacity" values="0.3;1;0.3" dur="2.4s" '
                   f'begin="{ring*0.3}s" repeatCount="indefinite"/></path>')
    panel(os.path.join(out, f"panel-enter-{VERSION}.svg"), 1200, 180, 13, heading="enter the moss", heading_at=(10, 10), heading_ts=1.5,
          plates=[(40, 104, 720, 52), (960, 32, 120, 120)],
          texts=[(64, 137, 17, "start", [("~/mind $ ", G, True), ("open ", L, False), (PROFILE["site"], PHOS_HI, True),
                                          ("  // hover the growths", M, False)])],
          extra="".join(bud))

    # contact tiles (each one is its own link in the README)
    for i, (label, value) in enumerate(PROFILE["contact"]):
        panel(os.path.join(out, f"contact-{i}-{VERSION}.svg"), 600, 120, 20 + i, plates=[(40, 34, 520, 52)], growth=400,
              texts=[(300, 66, 16, "middle", [(f"{label} ", G, True), ("-> ", M, False), (value, L, False)])])


PROFILE = {
    "role": "research intern, computational cognitive science",
    "based_at": "OIST, Okinawa",
    "studying": "time perception, embodiment, complex systems",
    "approach": "computational + statistical + experimental",
    "status": "growing steadily, spreading across fields",
    "interests": [
        ("time_perception", "how do agents act and decide, under", "uncertainty and in real time?"),
        ("embodiment", "how do bodies + environments", "shape cognitive mechanisms?"),
        ("complex_systems", "what makes a system complex", "can physiological measures converge to singular origins?"),
    ],
    "site": "cameronlaszlo.github.io",
    "contact": [("linkedin", "cameronlaszlofilkin")],
}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "assets"), exist_ok=True)
    n = banner(os.path.join(here, "assets", f"moss-banner-{VERSION}.svg"))
    divider(os.path.join(here, "assets", "moss-divider.svg"))
    readme_panels(os.path.join(here, "assets"))
    print("growth dots:", n)
