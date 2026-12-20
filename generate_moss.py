#!/usr/bin/env python3
"""Generate the pixel-moss SVGs for the GitHub profile README.

    python3 generate_moss.py   ->  assets/moss-banner.svg, assets/moss-divider.svg

Needs numpy + Pillow. Edit TITLE / SUBTITLE / SEED to change the text or grow a different moss.
"""
import base64, io, math, os, random
import numpy as np
from PIL import Image

TITLE = "cameron laszlo"
SUBTITLE = "decision-making . embodiment . consciousness"
SEED = 7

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
    for ch in text.upper():
        for r, row in enumerate(GLYPHS.get(ch, GLYPHS[" "])):
            cells += [(cx + c, r) for c, v in enumerate(row) if v == "1"]
        cx += 6
    return cells, cx - 1


def grow(W, H, seeds, steps, rng, blocked=lambda x, y: False, branch=0.05, die=0.012, max_pix=1400):
    """Curling, branching tendrils (vine / lichen-like)."""
    born, ends = {}, []
    tips = [dict(x=x, y=y, a=a, k=rng.gauss(0, 0.05)) for x, y, a in seeds]
    for step in range(steps):
        if not tips or len(born) > max_pix:
            break
        new = []
        for t in tips:
            t["k"] = max(-0.15, min(0.15, t["k"] + rng.gauss(0, 0.02)))
            t["a"] += t["k"] + rng.gauss(0, 0.1)
            t["x"] += math.cos(t["a"]); t["y"] += math.sin(t["a"])
            cx, cy = int(round(t["x"])), int(round(t["y"]))
            if not (0 <= cx < W and 0 <= cy < H) or blocked(cx, cy):
                continue
            born.setdefault((cx, cy), step)
            if rng.random() < die:
                ends.append((cx, cy, step)); continue
            new.append(t)
            if rng.random() < branch:
                new.append(dict(x=t["x"], y=t["y"], a=t["a"] + rng.choice([-1, 1]) * rng.uniform(0.6, 1.2),
                                k=-t["k"] + rng.gauss(0, 0.06)))
        tips = new
    ends += [(int(round(t["x"])), int(round(t["y"])), steps) for t in tips
             if 0 <= round(t["x"]) < W and 0 <= round(t["y"]) < H]
    return born, ends


def growth_layers(born, total, grow_dur, rng, buckets=36):
    if not born:
        return ""
    mx = max(born.values()) or 1
    groups = {}
    for c, b in born.items():
        f = b / mx
        ci = min(len(LIGHT) - 1, max(0, int(f * (len(LIGHT) - 1) + rng.uniform(-1, 1))))
        groups.setdefault((int(f * (buckets - 1)), ci), []).append(c)
    out = []
    for (bk, ci), cells in sorted(groups.items()):
        t0 = 0.3 + bk / (buckets - 1) * grow_dur
        out.append(f'<path fill="{LIGHT[ci]}" d="{dots(cells, GROW, PX - 1)}">{fade(total, t0, t0 + 0.35)}</path>')
    return "\n".join(out)


def blooms(ends, born, total, grow_dur, rng, chance=0.45):
    mx = max(born.values()) if born else 1
    out = []
    for x, y, b in ends:
        if rng.random() > chance:
            continue
        t0 = 0.6 + min(b / mx, 1) * grow_dur
        petals = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        out.append(f'<g>{fade(total, t0, t0 + 0.4)}<path fill="{rng.choice(BLOOM)}" d="{dots(petals, GROW, PX - 1)}"/>'
                   f'<path fill="{rng.choice(GOLD)}" d="{dots([(x, y)], GROW, PX - 1)}"/></g>')
    return "".join(out)


# ---------- banner ----------
def banner(path):
    rng = random.Random(SEED)
    nrng = np.random.default_rng(SEED)
    Wpx, Hpx = 1200, 340
    W, H = Wpx // PX, Hpx // PX                     # carpet grid 300 x 85

    # title, in carpet pixels: each font pixel = 3x3 carpet pixels
    TS = 3
    tcells, tw = text_cells(TITLE)
    tx, ty = (W - tw * TS) // 2, 19
    # thin single-pixel strokes: draw through the centre of each font pixel and link neighbours
    tmask = np.zeros((H, W), bool)
    on = set(tcells)
    c = lambda x, y: (ty + y * TS + 1, tx + x * TS + 1)
    for x, y in on:
        cy, cx = c(x, y)
        tmask[cy, cx] = True
        if (x + 1, y) in on:
            tmask[cy, cx:cx + TS + 1] = True
        if (x, y + 1) in on:
            tmask[cy:cy + TS + 1, cx] = True
        for dx in (-1, 1):
            if (x + dx, y + 1) in on and (x + dx, y) not in on and (x, y + 1) not in on:
                for k in range(1, TS):
                    tmask[cy + k, cx + dx * k] = True
    # moss carpet with the title pressed in: a dark hollow around each letter
    idx = moss_carpet(W, H, nrng)
    halo = np.zeros_like(tmask)
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            if True:
                halo |= np.roll(np.roll(tmask, dy, 0), dx, 1)
    idx[halo] = np.minimum(idx[halo], 2)
    idx[tmask] = 1
    carpet = paint(idx, MOSS)

    # light growths on a coarser grid (every 2nd carpet pixel)
    GW, GH = Wpx // GROW, Hpx // GROW
    sub_y = (ty + 7 * TS) * PX + 44
    bx0, bx1 = (tx - 4) * PX // GROW, (tx + tw * TS + 8) * PX // GROW
    by0, by1 = (ty - 3) * PX // GROW, (sub_y + 16) // GROW
    blocked = lambda x, y: bx0 <= x <= bx1 and by0 <= y <= by1
    seeds = [(rng.uniform(0, GW), GH - 1, -math.pi / 2 + rng.gauss(0, 0.45)) for _ in range(16)]
    for _ in range(5):
        seeds.append((0, rng.uniform(GH * 0.2, GH), rng.gauss(0, 0.4)))
        seeds.append((GW - 1, rng.uniform(GH * 0.2, GH), math.pi + rng.gauss(0, 0.4)))
    seeds += [(rng.uniform(0, GW), 0, math.pi / 2 + rng.gauss(0, 0.5)) for _ in range(6)]
    born, ends = grow(GW, GH, seeds, 260, rng, blocked, branch=0.06, die=0.006, max_pix=2600)
    total, grow_dur = 6.5, 4.3

    # title as lichen: varied pale pixels that germinate left -> right
    lgroups = {}
    for yy, xx in zip(*np.nonzero(tmask)):
        if rng.random() < 0.05:
            continue                               # a few gaps, like real lichen
        col = rng.choices(range(len(LICHEN)), weights=[5, 3, 3, 1])[0]
        lgroups.setdefault(((xx - tx) // 9, col), []).append((xx, yy))
    title = []
    for (k, col), cells in sorted(lgroups.items()):
        t0 = 0.5 + k * 0.08
        title.append(f'<path fill="{LICHEN[col]}" d="{dots(cells, PX, PX - 1)}">{fade(total, t0, t0 + 0.3)}</path>')
    cur_x, cur_h = (tx + tw * TS + 3) * PX, 7 * TS * PX
    cursor = (f'<rect x="{cur_x}" y="{(ty+1)*PX}" width="{PX - 1}" height="{cur_h - TS*PX - 1}" fill="{GOLD[1]}">'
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
    plate_w = len("~/mind $ " + sub) * 10.3 + 36
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wpx} {Hpx}" width="{Wpx}" height="{Hpx}" shape-rendering="crispEdges">
<title>{TITLE}</title>
<defs>
  <clipPath id="r"><rect width="{Wpx}" height="{Hpx}" rx="14"/></clipPath>
  <pattern id="grid" width="{PX}" height="{PX}" patternUnits="userSpaceOnUse">
    <rect x="{PX-1}" width="1" height="{PX}" fill="{GAP}"/><rect y="{PX-1}" width="{PX}" height="1" fill="{GAP}"/>
  </pattern>
  <linearGradient id="sun" x1="0.15" y1="0" x2="0.75" y2="1">
    <stop offset="0" stop-color="#ffe39a" stop-opacity="0.26"/><stop offset="0.55" stop-color="#ffe9a0" stop-opacity="0.06"/>
    <stop offset="1" stop-color="#ffe9a0" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="beam" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff3c4" stop-opacity="0"/><stop offset="0.5" stop-color="#fff3c4" stop-opacity="0.08"/>
    <stop offset="1" stop-color="#fff3c4" stop-opacity="0"/>
  </linearGradient>
</defs>
<g clip-path="url(#r)">
<image href="{png_uri(carpet)}" width="{Wpx}" height="{Hpx}" preserveAspectRatio="none" style="image-rendering:pixelated;image-rendering:crisp-edges"/>
<rect width="100%" height="100%" fill="url(#grid)"/>
<rect width="100%" height="100%" fill="url(#sun)"/>
<g>
  <polygon points="160,0 260,0 560,{Hpx} 400,{Hpx}" fill="url(#beam)"><animate attributeName="opacity" values="0.4;1;0.4" dur="8s" repeatCount="indefinite"/></polygon>
  <polygon points="420,0 470,0 760,{Hpx} 680,{Hpx}" fill="url(#beam)"><animate attributeName="opacity" values="1;0.3;1" dur="9s" repeatCount="indefinite"/></polygon>
</g>
<g>{growth_layers(born, total, grow_dur, rng)}</g>
<g>{blooms(ends, born, total, grow_dur, rng)}</g>
<g>{"".join(title)}</g>
{cursor}
<g>{fade(total, 1.8, 2.6)}
  <rect x="{(Wpx - plate_w)/2:.0f}" y="{sub_y - 22}" width="{plate_w:.0f}" height="32" fill="{GAP}" opacity="0.72"/>
  <text xml:space="preserve" x="{Wpx/2}" y="{sub_y}" text-anchor="middle" font-family="{FONT}" font-size="17" fill="{LIGHT[3]}" letter-spacing="0.5"><tspan fill="{GOLD[1]}" font-weight="bold">~/mind $ </tspan>{sub}</text>
</g>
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


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "assets"), exist_ok=True)
    n = banner(os.path.join(here, "assets", "moss-banner.svg"))
    divider(os.path.join(here, "assets", "moss-divider.svg"))
    print("growth dots:", n)
