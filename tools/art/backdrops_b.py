"""Nockdown backdrop drafts, set B: the COUNTRIES chapter (5 scenes) and the FOREST chapter (5 scenes).

Same rules as backdrops.py: game coordinates (1920 x 1080), table edge at y 980, muted low-contrast
cut-paper cards with soft shadows, quiet looping CSS motion built with an(...)."""
import math

from backdrops import *
from characters import *


# ---------------------------------------------------------------- shared helpers

def fade(gid, color, a=0.5, mid=0.5):
    """Vertical gradient: transparent -> colour -> transparent (for mist and heat bands)."""
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{color}" stop-opacity="0"/>'
            f'<stop offset="{mid}" stop-color="{color}" stop-opacity="{a}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>')


def band(gid, y, h, x0=-240, x1=W + 240):
    return f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="{h}" fill="url(#{gid})"/>'


def bird(x, y, s=1.0, c="#7F8F95"):
    return (f'<path d="M{x - 16 * s:.0f} {y:.0f} q{8 * s:.0f} {-11 * s:.0f} {16 * s:.0f} {2 * s:.0f} '
            f'q{8 * s:.0f} {-13 * s:.0f} {16 * s:.0f} {-2 * s:.0f}" fill="none" stroke="{c}" '
            f'stroke-width="{3 * s:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')


def flock(x, y, s, c, n=5):
    offs = [(0, 0), (-38, 20), (36, 24), (-76, 42), (72, 50)]
    return "".join(bird(x + dx * s, y + dy * s, s * (1 - .06 * i), c) for i, (dx, dy) in enumerate(offs[:n]))


def blobs(cx, cy, rx, ry, cols, seed, n=12, rmin=.28, rmax=.5, shadow=True, hl=.4):
    """A leafy canopy: overlapping circles with a soft shadow and lighter top-left dapples."""
    r = rng(seed)
    cs = []
    for _ in range(n):
        rr = r.uniform(rmin, rmax) * min(rx, ry * 1.7)
        cs.append((cx + r.uniform(-rx, rx) * .78, cy + r.uniform(-ry, ry) * .78, rr))
    out = ""
    if shadow:
        out += (f'<g transform="translate(0 10)" fill="{INK}" opacity="0.10">'
                + "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr:.0f}"/>' for x, y, rr in cs) + '</g>')
    out += "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr:.0f}" fill="{cols[i % len(cols)]}"/>' for i, (x, y, rr) in enumerate(cs))
    out += "".join(f'<circle cx="{x - rr * .25:.0f}" cy="{y - rr * .32:.0f}" r="{rr * .55:.0f}" fill="{lighten(cols[i % len(cols)], hl)}" opacity=".5"/>'
                   for i, (x, y, rr) in enumerate(cs[::2]))
    return out


def trunk(x, base, h, w, c, lean=0, branches=True):
    tx = x + lean
    d = (f"M{x - w} {base} Q{x - w * .5 + lean * .2:.0f} {base - h * .5:.0f} {tx - w * .45:.0f} {base - h * .78:.0f} "
         f"L{tx + w * .45:.0f} {base - h * .78:.0f} Q{x + w * .5 + lean * .2:.0f} {base - h * .5:.0f} {x + w} {base}Z")
    out = f'<path d="{d}" fill="{c}"/>'
    if branches:
        out += (f'<path d="M{tx:.0f} {base - h * .6:.0f} Q{tx - h * .12:.0f} {base - h * .72:.0f} {tx - h * .2:.0f} {base - h * .82:.0f} '
                f'M{tx:.0f} {base - h * .66:.0f} Q{tx + h * .1:.0f} {base - h * .76:.0f} {tx + h * .2:.0f} {base - h * .86:.0f}" '
                f'fill="none" stroke="{c}" stroke-width="{w * .5:.0f}" stroke-linecap="round"/>')
    return out


_MAPLE = "M" + " L".join(f"{(10 if i % 2 == 0 else 5) * math.cos(-math.pi / 2 + i * math.pi / 5):.1f} "
                          f"{(10 if i % 2 == 0 else 5) * math.sin(-math.pi / 2 + i * math.pi / 5):.1f}" for i in range(10)) + "Z"


def leaf(x, y, s, rot, fill, kind=0):
    """A small leaf: kind 0 maple star with stem, kind 1 almond leaf with a vein."""
    if kind == 0:
        body = f'<path d="{_MAPLE}" fill="{fill}"/><path d="M0 4 V15" stroke="{fill}" stroke-width="1.8" stroke-linecap="round"/>'
    else:
        body = (f'<path d="M-13 0 Q0 -9 13 0 Q0 9 -13 0Z" fill="{fill}"/>'
                f'<path d="M-13 0 H13" stroke="{darken(fill, .25)}" stroke-width="1.2" opacity=".55"/>')
    return f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot}) scale({s:.2f})">{body}</g>'


def fall_layer(seed, n, make, dur, delay=0, rev=False, wafting=0):
    """Two-copy endless fall (rise when rev), optionally wafting side to side in an outer wrapper."""
    r = rng(seed)
    items = "".join(make(r) for _ in range(n))
    inner = f'<g>{items}</g><g transform="translate(0 {-H})">{items}</g>'
    layer = an("fall rev" if rev else "fall", inner, dur, delay)
    if wafting:
        layer = an("wave", layer, wafting, delay * .6 + 1)
    return layer


def blades(seed, n, x0, x1, base, hmin, hmax, cols, lean=26):
    r = rng(seed)
    out = ""
    for i in range(n):
        x = r.uniform(x0, x1)
        h = r.uniform(hmin, hmax)
        ln = r.uniform(-lean, lean)
        out += (f'<path d="M{x - 4:.0f} {base} Q{x + ln * .3:.0f} {base - h * .55:.0f} {x + ln:.0f} {base - h:.0f} '
                f'Q{x + ln * .3 + 5:.0f} {base - h * .5:.0f} {x + 4:.0f} {base}Z" fill="{cols[i % len(cols)]}"/>')
    return out


def lens(x, y, ang, L, wd, c, droop=0.0):
    """A leaf/frond lens from (x, y) pointing at angle `ang` degrees (0 = right, -90 = up)."""
    a = math.radians(ang)
    ex, ey = x + L * math.cos(a), y + L * math.sin(a) + droop
    mx, my = x + L * .55 * math.cos(a), y + L * .55 * math.sin(a) - droop * .2
    nx, ny = -math.sin(a) * wd, math.cos(a) * wd
    return (f'<path d="M{x:.0f} {y:.0f} Q{mx + nx:.0f} {my + ny:.0f} {ex:.0f} {ey:.0f} '
            f'Q{mx - nx:.0f} {my - ny:.0f} {x:.0f} {y:.0f}Z" fill="{c}"/>')


def palm(x, y, h, lean, trunk_c="#A58A63", leaf_c="#8EA27C"):
    tx, ty = x + lean * h, y - h
    out = (f'<path d="M{x} {y} Q{x + lean * h * .1:.0f} {y - h * .55:.0f} {tx:.0f} {ty:.0f}" fill="none" '
           f'stroke="{trunk_c}" stroke-width="{h * .04 + 3:.0f}" stroke-linecap="round"/>')
    for a, ln in ((-172, .46), (-146, .52), (-112, .4), (-76, .4), (-42, .52), (-14, .46), (160, .3), (22, .3)):
        out += lens(tx, ty, a, h * ln, h * .05, leaf_c if a % 2 == 0 else darken(leaf_c, .1), droop=h * ln * .35)
    return out


def fern(x, y, s, c1, c2):
    out = ""
    for i, th in enumerate((-78, -56, -34, -12, 12, 34, 56, 78)):
        t = math.radians(th)
        L = 125 * s * (0.62 + 0.38 * math.cos(t))
        tipx = x + L * math.sin(t)
        tipy = y - L * math.cos(t) * .9 + abs(math.sin(t)) * L * .3
        mx, my = x + .55 * L * math.sin(t), y - .8 * L * math.cos(t) - 8 * s
        nx, ny = math.cos(t) * 9 * s, math.sin(t) * 9 * s
        out += (f'<path d="M{x:.0f} {y:.0f} Q{mx + nx:.0f} {my + ny:.0f} {tipx:.0f} {tipy:.0f} '
                f'Q{mx - nx:.0f} {my - ny:.0f} {x:.0f} {y:.0f}Z" fill="{c1 if i % 2 else c2}"/>')
    return out


def reeds(x, base, seed, c="#8A9A5E", cap="#9A7A5A", n=6, hmax=170):
    r = rng(seed)
    out = ""
    for i in range(n):
        dx = r.uniform(-34, 34)
        h = r.uniform(hmax * .55, hmax)
        lean = dx * .9
        out += (f'<path d="M{x + dx:.0f} {base} Q{x + dx + lean * .3:.0f} {base - h * .55:.0f} {x + dx + lean:.0f} {base - h:.0f}" '
                f'fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round"/>')
        if i % 2 == 0:
            out += f'<ellipse cx="{x + dx + lean:.0f}" cy="{base - h + 14:.0f}" rx="6" ry="17" fill="{cap}" transform="rotate({lean * .5:.0f} {x + dx + lean:.0f} {base - h + 14:.0f})"/>'
    return an("sway", out, 4.5 + r.random() * 2, r.random() * 5, (x, base))


# ================================================================ COUNTRIES

# ---------------------------------------------------------------- n1: desert pyramids

def _pyramid(cx, base, w, h, lit, shade, line):
    ax, ay = cx, base - h
    split = cx + w * 0.06
    d = f"M{ax} {ay} L{cx - w / 2} {base} L{cx + w / 2} {base}Z"
    out = shadow_card(d, shade, dy=9, op=0.12)
    out += f'<path d="M{ax} {ay} L{cx - w / 2} {base} L{split:.0f} {base}Z" fill="{lit}"/>'
    for k in range(1, 8):
        t = k / 8
        hw = w / 2 * (1 - t)
        out += f'<path d="M{cx - hw:.0f} {base - h * t:.0f} H{cx + hw:.0f}" stroke="{line}" stroke-width="2" opacity="0.28"/>'
    return out


def _camel(x, y, s, c, pack="#D2B98F"):
    g = (f'<ellipse cx="0" cy="-70" rx="50" ry="21"/><circle cx="-14" cy="-88" r="17"/>'
         f'<path d="M30 -76 L60 -120 L75 -113 L52 -62Z"/><ellipse cx="80" cy="-117" rx="19" ry="8.5" transform="rotate(18 80 -117)"/>'
         f'<path d="M-40 -60 h8 v62 h-8Z M-22 -56 h8 v58 h-8Z M20 -56 h8 v58 h-8Z M38 -60 h8 v62 h-8Z"/>'
         f'<path d="M-48 -78 q-9 14 -5 32" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round"/>')
    return (f'<g transform="translate({x} {y}) scale({s})"><g fill="{c}">{g}</g>'
            f'<rect x="-30" y="-110" width="32" height="18" rx="6" fill="{pack}"/></g>')


def n1_pyramids(p):
    defs, s = sky(p, "#E6D3B6", "#F7EAD0", "#F1DFC0")
    defs += rad(p + "sun", [(0, "#FFF4D6", .85), (.6, "#FBEBC8", .35), (1, "#FBEBC8", 0)])
    defs += fade(p + "hz", "#FFF4DA", .42) + fade(p + "hz2", "#FFF0D2", .3)
    sx, sy = 1400, 390
    far = an("pulse", f'<circle cx="{sx}" cy="{sy}" r="300" fill="url(#{p}sun)"/>', 6)
    far += f'<circle cx="{sx}" cy="{sy}" r="150" fill="#FAEDCB"/>'
    far += an("pulse", f'<circle cx="{sx}" cy="{sy}" r="190" fill="none" stroke="#FAEDCB" stroke-width="10" opacity=".6"/>', 4.5, 1.5)
    far += an("drift", '<ellipse cx="430" cy="250" rx="230" ry="11" fill="#FAF0DD" opacity=".9"/><ellipse cx="560" cy="276" rx="150" ry="8" fill="#FAF0DD" opacity=".8"/>', 32, 6)
    far += _pyramid(1570, 782, 300, 190, "#E9CFA3", "#DDBE92", "#C9A672")
    far += hills(748, 8, 640, .6, "#EBD4AA")
    far += _pyramid(420, 812, 440, 290, "#E1C190", "#CDA877", "#B8935F")
    far += _pyramid(1010, 812, 660, 440, "#DDB988", "#C29B69", "#A98250")
    far += hills(792, 10, 560, 2.2, "#E3C898")
    far += "".join(f'<path d="M{x} {y} q60 -10 130 0" fill="none" stroke="#CDAA78" stroke-width="3" stroke-linecap="round" opacity=".5"/>'
                   for x, y in ((120, 826), (700, 836), (1320, 824), (1700, 834)))
    far += an("drift", band(p + "hz", 690, 110), 26, 3) + an("drift", band(p + "hz2", 800, 70), 34, 14)
    rope = f'<path d="M232 770 Q300 790 372 770 M382 770 Q452 790 522 770" fill="none" stroke="#B58F67" stroke-width="2.5"/>'
    far += an("glide", _camel(190, 858, .8, "#C4A079") + _camel(340, 858, .78, "#C09B74") + _camel(490, 858, .8, "#C4A079") + rope, 85, 22)
    far += hills(858, 7, 480, 4, "#DAB987")
    # oasis
    far += f'<ellipse cx="1790" cy="888" rx="115" ry="14" fill="#B8D0C8" stroke="#9DB7AC" stroke-width="3"/>'
    far += (palm(1722, 888, 240, -.08, leaf_c="#92A67F") + palm(1800, 888, 300, .05, leaf_c="#8EA27C")
            + palm(1860, 888, 205, .15, leaf_c="#9AAE87") + palm(70, 888, 270, .1, leaf_c="#93A780"))
    far += f'<path d="M1730 888 q-10 -30 -4 -50 M1760 888 q4 -34 -2 -54 M1840 888 q-6 -30 0 -44" fill="none" stroke="#8A9A5E" stroke-width="4" stroke-linecap="round"/>'
    far += an("glide", flock(300, 300, 1.0, "#9A8A74"), 62, 14) + an("glide", flock(900, 215, .75, "#A8997F", 3), 78, 52)
    near = hills(914, 7, 520, 1.3, "#D2AD7B", dy=-6)
    near += "".join(f'<path d="M{x} {y} q50 -9 110 0" fill="none" stroke="#BE9967" stroke-width="3" stroke-linecap="round" opacity=".5"/>'
                    for x, y in ((90, 942), (520, 954), (1010, 944), (1480, 956), (1800, 944)))
    near += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * .6:.0f}" fill="#C6A272"/>' for x, y, rx in ((430, 930, 14), (1330, 932, 18), (1690, 940, 11), (780, 936, 10)))
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- n2: fuji blossoms

def _fuji(cx, top, base, hw_top, hw_base, snow_y, body, snow, seed=3):
    def hw(y):
        t = (y - top) / (base - top)
        return hw_top + (hw_base - hw_top) * t ** 1.75
    ys = [top + (base - top) * i / 40 for i in range(41)]
    pts = [(cx - hw(y), y) for y in ys] + [(cx + hw(y), y) for y in ys][::-1]
    out = shadow_card("M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + "Z", body, dy=10, op=.12)
    sy = [y for y in ys if y <= snow_y]
    left = [(cx - hw(y), y) for y in sy]
    right = [(cx + hw(y), y) for y in sy]
    r = rng(seed)
    xl, yl = left[-1]
    xr, yr = right[-1]
    zz = []
    n = 9
    for i in range(1, n):
        x = xl + (xr - xl) * i / n
        zz.append((x, snow_y + (34 + r.randint(0, 20) if i % 2 else -4 + r.randint(0, 8))))
    poly = left + zz + right[::-1]
    out += f'<path d="M{" L".join(f"{x:.0f} {y:.0f}" for x, y in poly)}Z" fill="{snow}"/>'
    shade = [(cx, top)] + [(cx + hw(y), y) for y in ys] + [(cx + hw_base * .12, base)]
    out += f'<path d="M{" L".join(f"{x:.0f} {y:.0f}" for x, y in shade)}Z" fill="{INK}" opacity=".07"/>'
    return out


def _pagoda(x, base, h, wall, roof, post):
    out = shadow_card(f"M{x - 52} {base} H{x + 52} V{base - 26} H{x - 52}Z", "#B9AE9C", dy=6, op=.12)
    tiers = 5
    th = h / (tiers + .9)
    for i in range(tiers):
        rw = 160 - i * 22
        yb = base - 26 - i * th
        bw = rw * .52
        ry = yb - th * .6
        out += f'<rect x="{x - bw / 2:.0f}" y="{ry:.0f}" width="{bw:.0f}" height="{th * .6:.0f}" fill="{wall}"/>'
        out += f'<rect x="{x - bw / 2:.0f}" y="{ry:.0f}" width="6" height="{th * .6:.0f}" fill="{post}"/><rect x="{x + bw / 2 - 6:.0f}" y="{ry:.0f}" width="6" height="{th * .6:.0f}" fill="{post}"/>'
        out += (f'<path d="M{x - rw / 2 - 12:.0f} {ry + 2:.0f} Q{x - rw * .36:.0f} {ry + 2:.0f} {x - rw / 4:.0f} {ry - th * .42:.0f} '
                f'L{x + rw / 4:.0f} {ry - th * .42:.0f} Q{x + rw * .36:.0f} {ry + 2:.0f} {x + rw / 2 + 12:.0f} {ry + 2:.0f} '
                f'Q{x:.0f} {ry + 14:.0f} {x - rw / 2 - 12:.0f} {ry + 2:.0f}Z" fill="{roof}"/>')
    topy = base - 26 - tiers * th + th * .42
    out += f'<path d="M{x} {topy:.0f} V{topy - 52:.0f}" stroke="{roof}" stroke-width="5"/>' + "".join(
        f'<rect x="{x - 8}" y="{topy - 12 - k * 11:.0f}" width="16" height="4" rx="2" fill="{roof}"/>' for k in range(3))
    return out


def _torii(x, base, w, h, c):
    pw = w * .09
    top = base - h
    out = "".join(f'<rect x="{px - pw / 2:.0f}" y="{top}" width="{pw:.0f}" height="{h}" fill="{c}"/>' for px in (x - w * .38, x + w * .38))
    out += f'<rect x="{x - w * .46:.0f}" y="{top + h * .28:.0f}" width="{w * .92:.0f}" height="{pw * .8:.0f}" fill="{c}"/>'
    out += (f'<path d="M{x - w / 2 - 14:.0f} {top - 6:.0f} Q{x} {top - 26} {x + w / 2 + 14:.0f} {top - 6:.0f} '
            f'L{x + w / 2 - 6:.0f} {top + 14:.0f} Q{x} {top - 2} {x - w / 2 + 6:.0f} {top + 14:.0f}Z" fill="{darken(c, .12)}"/>')
    return out


def _sakura(x, base, h, rx, seed, lean=0):
    cols = ["#EDC0C1", "#E6ADB4", "#F3D3CE", "#E9B8BB"]
    out = trunk(x, base, h, h * .035, "#8B706B", lean)
    out += blobs(x + lean, base - h * .78, rx, rx * .72, cols, seed, n=15, rmin=.26, rmax=.44)
    return out


def n2_fuji(p):
    defs, s = sky(p, "#D4DEE8", "#F3E3D8", "#E8DEE0")
    defs += rad(p + "sun", [(0, "#F4CDBB", .8), (1, "#F4CDBB", 0)])
    defs += fade(p + "m1", "#F0F1EF", .45) + fade(p + "m2", "#F3EEEA", .55)
    far = f'<circle cx="1660" cy="520" r="250" fill="url(#{p}sun)"/><circle cx="1660" cy="520" r="80" fill="#DC9E8B"/>'
    far += an("drift", cloud(380, 260, 1.1, "#F7F0EC"), 28) + an("drift", cloud(1330, 190, .8, "#F7F0EC"), 34, 11)
    far += _fuji(800, 215, 800, 44, 760, 400, "#A3AFC4", "#F6F3F0")
    far += an("drift", '<ellipse cx="800" cy="330" rx="240" ry="12" fill="#F6F0EE" opacity=".85"/>', 30, 8)
    far += an("drift", band(p + "m1", 500, 120), 26, 3)
    far += hills(690, 10, 600, .3, "#B7C6C4")
    far += hills(742, 14, 640, .8, "#A9BFAB")
    far += _pagoda(1430, 758, 290, "#EADFCB", "#7E8196", "#C98F7F")
    for x, b, h, rx, sd in ((1250, 762, 150, 60, 1), (1580, 760, 120, 46, 2), (1740, 764, 170, 66, 3), (700, 756, 110, 44, 4)):
        far += _sakura(x, b, h, rx, sd)
    far += an("drift", band(p + "m2", 700, 100), 33, 17)
    far += hills(806, 12, 520, 2.0, "#9DB594")
    far += _torii(830, 822, 130, 150, "#C48E7C")
    far += _sakura(570, 816, 250, 88, 5, 10) + _sakura(1170, 816, 190, 66, 6, -8)
    far += _sakura(70, 905, 560, 160, 7, 24) + _sakura(1840, 905, 600, 170, 8, -26)
    near = hills(896, 8, 520, .3, "#8FAA86", dy=-6)
    near += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * .45:.0f}" fill="#EBC3C4" opacity=".75"/>'
                    for x, y, rx in ((120, 944, 20), (310, 960, 14), (640, 950, 18), (1010, 958, 12), (1420, 948, 20), (1780, 954, 16)))

    def petal(r):
        x, y = r.randint(0, W), r.randint(0, H)
        c = r.choice(["#F0C4C4", "#F7D9D4", "#E8B0B4", "#F2CFCC"])
        sc = r.uniform(.8, 1.35)
        return (f'<path d="M0 0 Q7 -8 15 -1 Q8 6 0 0Z" fill="{c}" opacity=".88" '
                f'transform="translate({x} {y}) rotate({r.randint(0, 359)}) scale({sc:.2f})"/>')
    near += fall_layer(41, 26, petal, 27, 0, wafting=7) + fall_layer(42, 20, petal, 19, 6, wafting=9)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- n3: alpine meadow

def _peak(cx, top, base, hw, rock, snow, seed, snow_pts=3):
    r = rng(seed)
    n = 7

    def slope(sign):
        pts = []
        for i in range(1, n):
            t = i / n
            y = base - (base - top) * t
            x = cx + sign * hw * (1 - t) + sign * (r.randint(10, 30) if i % 2 else -r.randint(0, 10))
            pts.append((x, y))
        return pts
    L, R = slope(-1), slope(1)
    poly = [(cx - hw, base)] + L + [(cx, top)] + R[::-1] + [(cx + hw, base)]
    d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in poly) + "Z"
    out = shadow_card(d, rock, dy=10, op=.12)
    # shaded right face with a jagged ridge line
    ridge = [(cx, top)]
    for i in range(1, 6):
        t = i / 6
        ridge.append((cx + hw * .22 * t + (14 if i % 2 else -10), top + (base - top) * t))
    face = ridge + [(cx + hw * .2, base), (cx + hw, base)] + R[::-1]
    out += f'<path d="M{" L".join(f"{x:.0f} {y:.0f}" for x, y in face)}Z" fill="{darken(rock, .13)}" opacity=".75"/>'
    sl, sr = L[-snow_pts:], R[-snow_pts:]
    (xl, yl), (xr, yr) = sl[0], sr[0]
    zz = [(xr + (xl - xr) * i / 6, (yl + yr) / 2 + (30 if i % 2 else -6)) for i in range(1, 6)]
    cap = sl + [(cx, top)] + sr[::-1] + zz
    out += f'<path d="M{" L".join(f"{x:.0f} {y:.0f}" for x, y in cap)}Z" fill="{snow}"/>'
    return out


def _chalet(x, y, w, h, wall, roof, shutter):
    out = shadow_card(f"M{x - w / 2} {y} V{y - h} H{x + w / 2} V{y}Z", wall, dy=8, op=.13)
    out += "".join(f'<path d="M{x - w / 2 + k * w / 7:.0f} {y - h} V{y}" stroke="{darken(wall, .12)}" stroke-width="2" opacity=".5"/>' for k in range(1, 7))
    out += shadow_card(f"M{x - w / 2 - 16:.0f} {y - h + 6:.0f} L{x} {y - h - w * .3:.0f} L{x + w / 2 + 16:.0f} {y - h + 6:.0f}Z", roof, dy=6, op=.14)
    for k in (-1, 1):
        wx = x + k * w * .22
        out += (f'<rect x="{wx - 10:.0f}" y="{y - h * .7:.0f}" width="20" height="24" fill="#EFE5C6"/>'
                f'<rect x="{wx - 18:.0f}" y="{y - h * .7:.0f}" width="7" height="24" fill="{shutter}"/><rect x="{wx + 11:.0f}" y="{y - h * .7:.0f}" width="7" height="24" fill="{shutter}"/>')
    out += f'<rect x="{x - w * .46:.0f}" y="{y - h * .34:.0f}" width="{w * .92:.0f}" height="6" fill="{darken(wall, .22)}"/><rect x="{x - 9}" y="{y - h * .42:.0f}" width="18" height="{h * .42:.0f}" fill="{darken(wall, .3)}"/>'
    return out


def _pylon(x, top, base, c):
    return (f'<path d="M{x - 26} {base} L{x - 5} {top} H{x + 5} L{x + 26} {base}" fill="none" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M{x - 22} {base - 40} L{x + 21} {top + 70} M{x + 22} {base - 40} L{x - 21} {top + 70} M{x - 15} {base - 110} H{x + 15}" stroke="{c}" stroke-width="2.5"/>'
            f'<rect x="{x - 16}" y="{top - 6}" width="32" height="9" rx="3" fill="{c}"/>')


def _cow(x, y, s):
    return (f'<g transform="translate({x} {y}) scale({s})"><ellipse cx="0" cy="-30" rx="34" ry="19" fill="#EFE8D8"/>'
            f'<ellipse cx="-10" cy="-34" rx="12" ry="9" fill="#A38E78"/><ellipse cx="14" cy="-26" rx="8" ry="7" fill="#A38E78"/>'
            f'<ellipse cx="42" cy="-40" rx="13" ry="10" fill="#EFE8D8"/><ellipse cx="50" cy="-38" rx="6" ry="5" fill="#D9B7A6"/>'
            f'<path d="M-22 -16 h6 v18 h-6Z M-8 -14 h6 v16 h-6Z M10 -14 h6 v16 h-6Z M24 -16 h6 v18 h-6Z" fill="#E1D8C4"/>'
            f'<path d="M-34 -36 q-8 6 -6 22" fill="none" stroke="#C9BFAA" stroke-width="3" stroke-linecap="round"/></g>')


def n3_alps(p):
    defs, s = sky(p, "#C6DAEB", "#EFF3EF", "#DDE8EE")
    defs += fade(p + "m", "#F1F5F3", .6)
    far = an("drift", cloud(300, 330, 1.0, "#F7F9F9"), 30) + an("drift", cloud(1650, 360, .9, "#F7F9F9"), 36, 12)
    far += (_peak(290, 330, 740, 340, "#C0CDDB", "#F5F7F8", 11, 2) + _peak(1010, 290, 740, 380, "#BDCAD9", "#F5F7F8", 12, 2)
            + _peak(1660, 340, 740, 350, "#C0CDDB", "#F5F7F8", 13, 2))
    far += _peak(570, 210, 790, 430, "#A5B4C9", "#F6F8F9", 14, 3) + _peak(1330, 170, 790, 500, "#A2B1C7", "#F6F8F9", 15, 3)
    far += _peak(1840, 330, 790, 300, "#A7B6CA", "#F6F8F9", 16, 2) + _peak(70, 360, 790, 280, "#A7B6CA", "#F6F8F9", 17, 2)
    far += an("drift", band(p + "m", 560, 130), 30, 5)
    far += hills(738, 12, 560, .5, "#BCCDA5")
    far += _chalet(700, 748, 70, 46, "#C9AD84", "#8F7D6C", "#9DB08C") + _chalet(790, 750, 60, 40, "#C0A27A", "#8F7D6C", "#9DB08C")
    far += hills(796, 10, 480, 2.1, "#AEC498")
    for i, (x, y) in enumerate(((700, 815), (775, 822), (870, 816), (935, 824))):
        far += _cow(x, y, .62 if i % 2 else .55)
    # cable car on its wire
    wy = 336
    far += _pylon(520, wy, 720, "#8D99AA") + _pylon(1500, wy, 740, "#8D99AA")
    far += f'<path d="M-20 {wy} H1940" stroke="#8D99AA" stroke-width="3"/>'
    car = (f'<path d="M300 {wy} V{wy + 36}" stroke="#7A8798" stroke-width="3"/><rect x="286" y="{wy - 6}" width="28" height="9" rx="3" fill="#7A8798"/>'
           f'<path d="M258 {wy + 40} Q300 {wy + 26} 342 {wy + 40}Z" fill="#8B95A3"/>'
           f'<rect x="262" y="{wy + 40}" width="76" height="52" rx="8" fill="#D8C08C" stroke="#B49C68" stroke-width="3"/>'
           f'<rect x="272" y="{wy + 50}" width="22" height="22" rx="3" fill="#E4ECEE"/><rect x="306" y="{wy + 50}" width="22" height="22" rx="3" fill="#E4ECEE"/>')
    far += an("glide", an("sway", car, 5, 1, (300, wy)), 80, 24)
    # right-hand village
    for x, y, w, h, wl in ((1290, 806, 130, 84, "#C9AD84"), (1470, 810, 170, 108, "#BFA07A"), (1680, 806, 130, 82, "#CDB28A"), (1840, 812, 150, 98, "#C4A67E")):
        far += _chalet(x, y, w, h, wl, "#8F7D6C", "#9DB08C")
    far += _chalet(85, 800, 110, 72, "#C9AD84", "#8F7D6C", "#9DB08C")
    pc = ["#C98C7A", "#D8C27A", "#8FB0AA", "#B9A0C8"]
    for i, (px, py) in enumerate(((1470, 700), (1840, 714), (85, 718))):
        far += f'<path d="M{px} {py + 6} V{py - 54}" stroke="#7A6A5A" stroke-width="3"/>'
        far += an("flag", f'<path d="M{px} {py - 54} L{px + 40} {py - 44} L{px} {py - 32}Z" fill="{pc[i]}"/>', 2.2 + i * .5, i * 1.1, (px, py - 52))
    far += f'<path d="M1100 806 V740" stroke="#7A6A5A" stroke-width="3"/>' + an("flag", f'<path d="M1100 740 L1138 750 L1100 762Z" fill="{pc[1]}"/>', 2.8, .7, (1100, 742))
    # meadow
    near = hills(884, 10, 440, .8, "#9FB988", dy=-6)
    r = rng(23)
    fl = ["#EBDDA6", "#D9A9B6", "#F3F0E2", "#B9A8D1"]
    near += "".join(f'<circle cx="{r.randint(10, 1910)}" cy="{r.randint(902, 968)}" r="{r.choice([3, 4, 4, 5])}" fill="{fl[i % 4]}"/>' for i in range(70))
    far += "".join(f'<circle cx="{r.randint(10, 1910)}" cy="{r.randint(836, 880)}" r="3" fill="{fl[i % 4]}" opacity=".85"/>' for i in range(36))
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- n4: savanna sunset

def _giraffe(x, y, s, c, patch):
    pts = "".join(f'<ellipse cx="{px}" cy="{py}" rx="{rx}" ry="{ry}" fill="{patch}" opacity=".55" transform="rotate({rot} {px} {py})"/>'
                  for px, py, rx, ry, rot in ((-30, -154, 14, 10, 20), (4, -150, 12, 12, 0), (30, -160, 10, 9, -10), (-8, -176, 11, 8, 10),
                                              (62, -214, 7, 9, 20), (78, -256, 6, 9, 20), (94, -296, 5, 8, 20), (24, -186, 8, 7, 0)))
    g = (f'<ellipse cx="0" cy="-152" rx="68" ry="37"/><path d="M26 -178 L82 -328 L118 -314 L74 -138Z"/>'
         f'<ellipse cx="114" cy="-322" rx="26" ry="12" transform="rotate(-24 114 -322)"/>'
         f'<path d="M-52 -140 h14 v142 h-10Z M-30 -132 h13 v134 h-9Z M26 -132 h13 v134 h-9Z M46 -140 h14 v142 h-10Z"/>'
         f'<path d="M-60 -160 q-14 22 -12 56" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round"/>'
         f'<path d="M100 -336 l-4 -16 M110 -338 l2 -16" stroke="{c}" stroke-width="4" stroke-linecap="round"/>')
    return f'<g transform="translate({x} {y}) scale({s})"><g fill="{c}">{g}</g>{pts}</g>'


def _elephant(x, y, s, c, ear):
    g = (f'<ellipse cx="0" cy="-112" rx="102" ry="68"/><ellipse cx="98" cy="-128" rx="50" ry="54"/>'
         f'<path d="M-64 -70 h38 v70 h-34Z M-26 -66 h36 v66 h-32Z M32 -66 h38 v66 h-34Z M66 -72 h38 v72 h-34Z"/>'
         f'<path d="M132 -112 Q168 -90 160 -40 Q158 -12 142 -4" fill="none" stroke="{c}" stroke-width="26" stroke-linecap="round"/>'
         f'<path d="M-100 -130 q-18 26 -10 66" fill="none" stroke="{c}" stroke-width="6" stroke-linecap="round"/>')
    return (f'<g transform="translate({x} {y}) scale({s})"><g fill="{c}">{g}</g>'
            f'<ellipse cx="72" cy="-130" rx="34" ry="50" fill="{ear}" transform="rotate(8 72 -130)"/>'
            f'<path d="M122 -88 q22 6 30 26" fill="none" stroke="#E9DCC4" stroke-width="7" stroke-linecap="round"/></g>')


def _acacia(x, y, h, canopy, trunk_c, w=1.0):
    out = (f'<path d="M{x} {y} Q{x + h * .05:.0f} {y - h * .4:.0f} {x - h * .02:.0f} {y - h * .62:.0f}" fill="none" stroke="{trunk_c}" stroke-width="{h * .035 + 4:.0f}" stroke-linecap="round"/>'
           f'<path d="M{x - h * .02:.0f} {y - h * .6:.0f} Q{x - h * .15 * w:.0f} {y - h * .74:.0f} {x - h * .3 * w:.0f} {y - h * .86:.0f} '
           f'M{x - h * .02:.0f} {y - h * .62:.0f} Q{x + h * .12 * w:.0f} {y - h * .74:.0f} {x + h * .28 * w:.0f} {y - h * .87:.0f}" fill="none" stroke="{trunk_c}" stroke-width="{h * .022 + 3:.0f}" stroke-linecap="round"/>')
    out += f'<ellipse cx="{x}" cy="{y - h * .94:.0f}" rx="{h * .5 * w:.0f}" ry="{h * .075:.0f}" fill="{INK}" opacity=".08" transform="translate(0 9)"/>'
    for cx_, cy_, rx_, ry_ in ((0, .94, .5, .075), (-.3, .88, .28, .055), (.3, .89, .26, .05)):
        out += f'<ellipse cx="{x + cx_ * h * w:.0f}" cy="{y - cy_ * h:.0f}" rx="{rx_ * h * w:.0f}" ry="{ry_ * h:.0f}" fill="{canopy}"/>'
    out += f'<ellipse cx="{x - h * .06:.0f}" cy="{y - h * .965:.0f}" rx="{h * .32 * w:.0f}" ry="{h * .035:.0f}" fill="{lighten(canopy, .22)}" opacity=".6"/>'
    return out


def n4_savanna(p):
    defs, s = sky(p, "#BDB3C6", "#F4D9B0", "#E8BAA4")
    defs += rad(p + "glow", [(0, "#F6D5AE", .75), (.5, "#F2C9A6", .3), (1, "#F2C9A6", 0)])
    sx, sy = 880, 640
    far = an("pulse", f'<circle cx="{sx}" cy="{sy}" r="470" fill="url(#{p}glow)"/>', 7)
    far += f'<circle cx="{sx}" cy="{sy}" r="220" fill="#F1CDA6"/><circle cx="{sx}" cy="{sy}" r="170" fill="#F4D6B2" opacity=".6"/>'
    far += an("drift", '<ellipse cx="1500" cy="330" rx="260" ry="14" fill="#D9AFA6" opacity=".7"/><ellipse cx="1380" cy="356" rx="170" ry="9" fill="#D9AFA6" opacity=".6"/>', 36, 4)
    far += an("drift", '<ellipse cx="380" cy="420" rx="230" ry="13" fill="#D4A9A4" opacity=".6"/>', 40, 18)
    far += hills(694, 12, 700, .4, "#CFA9A4")
    far += "".join(_acacia(x, 748, h, "#B79D8C", "#A68E80", .9) for x, h in ((420, 120), (1000, 105), (1290, 135), (1560, 100)))
    far += hills(746, 9, 620, 1.8, "#DEBB94")
    far += _giraffe(540, 830, .92, "#B8927C", "#8F6F62") + _elephant(1410, 836, .95, "#B8978B", "#A98678")
    far += hills(815, 8, 560, 3.1, "#D8B286")
    far += _acacia(115, 868, 340, "#9A9072", "#8A7A68", 1.0) + _acacia(1790, 868, 390, "#9A9072", "#8A7A68", 1.05)
    far += an("glide", flock(260, 270, 1.0, "#8E7C88"), 66, 11) + an("glide", flock(700, 190, .7, "#9A8892", 3), 88, 58)
    near = hills(906, 8, 520, 2.4, "#CBA472", dy=-6)
    gcols = ["#BDA46A", "#AE9A5E", "#C9B27C", "#B49F64"]
    for i in range(6):
        x0 = i * 330 - 40
        near += an("sway", blades(30 + i, 24, x0, x0 + 340, 962, 70, 140, gcols), 4.5 + (i % 3) * 1.1, i * 1.4, (x0 + 170, 962))
    near += an("bob", motes(51, 18, 300, 1700, 330, 900, "#F7E5C2", .55), 9, 2) + an("twinkle", motes(52, 12, 300, 1700, 330, 900, "#F7E5C2", .55), 4.5, 1)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- n5: greek isles

def _cube(x, y, w, h, wall="#F4F1E8", side="#DCD8CA", door="#6F94AE", dome=None, drum=0):
    out = shadow_card(f"M{x} {y} h{w} v{-h} h{-w}Z", wall, dy=7, op=.13)
    out += f'<path d="M{x + w * .8:.0f} {y} v{-h} h{w * .2:.0f} v{h}Z" fill="{side}"/><rect x="{x - 4}" y="{y - h - 5}" width="{w + 8}" height="7" fill="{side}"/>'
    out += f'<path d="M{x + w * .2:.0f} {y} v-{h * .34:.0f} a{w * .1:.0f} {w * .1:.0f} 0 0 1 {w * .2:.0f} 0 v{h * .34:.0f}Z" fill="{door}"/>'
    out += f'<rect x="{x + w * .58:.0f}" y="{y - h * .66:.0f}" width="{w * .13:.0f}" height="{h * .2:.0f}" rx="2" fill="{door}" opacity=".85"/>'
    if dome:
        cx = x + w * .42
        out += (f'<rect x="{cx - w * .26:.0f}" y="{y - h - drum:.0f}" width="{w * .52:.0f}" height="{drum:.0f}" fill="{wall}"/>'
                f'<path d="M{cx - w * .3:.0f} {y - h - drum:.0f} a{w * .3:.0f} {w * .3:.0f} 0 0 1 {w * .6:.0f} 0Z" fill="{dome}"/>'
                f'<path d="M{cx} {y - h - drum - w * .3:.0f} v-12" stroke="{dome}" stroke-width="3"/>')
    return out


def _bougain(x, y, rx, seed):
    r = rng(seed)
    cols = ["#C98FA8", "#D6A3B8", "#BE7F9C"]
    return "".join(f'<circle cx="{x + r.uniform(-rx, rx):.0f}" cy="{y + r.uniform(-rx * .45, rx * .45):.0f}" r="{r.uniform(8, 15):.0f}" fill="{cols[i % 3]}"/>' for i in range(11))


def _windmill(x, base, h, tower, cap, blade):
    hubx, huby = x, base - h
    out = shadow_card(f"M{x - 38} {base} L{x - 24} {huby} H{x + 24} L{x + 38} {base}Z", tower, dy=8, op=.13)
    out += shadow_card(f"M{x - 34} {huby + 2} L{x} {huby - 52} L{x + 34} {huby + 2}Z", cap, dy=6, op=.13)
    out += f'<path d="M{x - 9} {base} v-30 a9 9 0 0 1 18 0 v30Z" fill="#8FA9B8"/>'
    sails = ""
    for k in range(4):
        sails += (f'<g transform="rotate({k * 90 + 20} {hubx} {huby})"><rect x="{hubx - 3}" y="{huby - 118}" width="6" height="118" fill="#8B7357"/>'
                  f'<rect x="{hubx + 3}" y="{huby - 114}" width="26" height="66" fill="{blade}" stroke="#B9AE98" stroke-width="2"/>'
                  f'<path d="M{hubx + 3} {huby - 92} H{hubx + 29} M{hubx + 3} {huby - 70} H{hubx + 29}" stroke="#B9AE98" stroke-width="1.5"/></g>')
    sails += f'<circle cx="{hubx}" cy="{huby}" r="9" fill="#8B7357"/>'
    return out + an("spin", sails, 26, 0, (hubx, huby))


def n5_greek_isles(p):
    defs, s = sky(p, "#CCE1EB", "#EEF1EA", "#E2EDEE")
    defs += lin(p + "sea", [(0, "#BCD7DD"), (1, "#8FB6C4")])
    far = an("drift", cloud(300, 250, 1.0, "#F7F9F7"), 30) + an("drift", cloud(980, 190, .75, "#F7F9F7"), 36, 12)
    far += f'<rect x="0" y="640" width="{W}" height="360" fill="url(#{p}sea)"/>'
    far += f'<path d="M-20 650 q120 -22 240 -6 q60 -30 150 -8 q40 -6 80 14Z" fill="#B3C7C4"/><path d="M1000 646 q80 -26 170 -8 q50 -10 100 8Z" fill="#B7CAC8"/>'
    far += waves(668, ["#A9CAD3", "#9EC1CC", "#93B9C5"], 6, 300, 1)
    # windmill islet
    far += shadow_card("M440 830 Q480 760 560 752 Q650 748 720 780 Q750 800 760 830Z", "#CDBFA5", "#B4A68C", 3, dy=9)
    far += f'<path d="M470 800 Q560 770 700 790 L750 830 H440Z" fill="#B9C39A" opacity=".7"/>'
    far += _windmill(600, 770, 170, "#F2EEE2", "#9C8266", "#EFE6D2")
    # cliff town
    cliff = "M1170 1000 L1170 810 Q1220 750 1290 712 L1400 652 Q1500 600 1620 534 L1720 462 Q1820 410 1930 390 V1000Z"
    far += shadow_card(cliff, "#D2C4A8", "#B9AB8F", 3, dy=10)
    far += f'<path d="M1170 860 Q1300 790 1440 760 Q1600 720 1760 640 Q1850 590 1930 570 V1000 H1170Z" fill="#C4B598" opacity=".5"/>'
    for x, y, w, h, kw in ((1300, 722, 100, 70, {}), (1410, 664, 96, 66, {"door": "#8FA9B8"}), (1500, 612, 120, 84, {"dome": "#6D98B5", "drum": 18}),
                           (1630, 546, 104, 72, {}), (1735, 476, 110, 76, {"dome": "#6D98B5", "drum": 16}), (1835, 424, 100, 70, {"door": "#8FA9B8"}),
                           (1260, 808, 92, 60, {}), (1400, 774, 104, 68, {"dome": "#6D98B5", "drum": 14}), (1560, 740, 120, 80, {"door": "#8FA9B8"}),
                           (1700, 668, 110, 74, {}), (1820, 590, 100, 70, {"dome": "#6D98B5", "drum": 15})):
        far += _cube(x, y, w, h, **kw)
    for i, (x, y, rx) in enumerate(((1520, 618, 44), (1660, 552, 34), (1770, 482, 38), (1430, 668, 28), (1340, 726, 26), (1850, 430, 30),
                                    (1590, 746, 40), (1280, 812, 24), (1730, 672, 34), (1860, 596, 28), (1450, 776, 30))):
        far += _bougain(x, y, rx, i + 1)
    far += "".join(f'<rect x="{1570 - i * 22}" y="{800 + i * 15}" width="34" height="8" rx="2" fill="#F4F1E8"/>' for i in range(9))
    far += (an("bob", sailboat(900, 716, .85, "#B8906E", "#F7F1DC"), 5, 0) + an("bob", sailboat(1090, 704, .55, "#7D9CB8", "#F7F1DC"), 6, 2)
            + an("bob", sailboat(330, 722, .65, "#C8AE86", "#F7F1DC"), 5.5, 3))
    far += "".join(sparkle(x, y, r, "#FFFFFF", .75) for x, y, r in ((700, 690, 7), (760, 720, 9), (830, 680, 6), (1000, 745, 8), (1120, 770, 6), (880, 760, 7), (1050, 700, 5)))
    near = waves(822, ["#8FB4C2", "#84ABBA", "#79A2B2", "#6E99AA"], 9, 280, 2)
    r = rng(61)
    near = an("twinkle", "".join(sparkle(r.randint(500, 1250), r.randint(826, 940), r.choice([5, 7, 9]), "#F3F8F8", .6) for _ in range(9)), 3.4, 1) + near
    far += an("twinkle", "".join(sparkle(x, y, r_, "#FFFFFF", .7) for x, y, r_ in ((640, 700, 7), (940, 690, 8), (1140, 730, 6), (500, 750, 7))), 2.6, .5)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ================================================================ FOREST

# ---------------------------------------------------------------- f1: misty pines

def _conifer(x, base, h, fill, tiers=6, wf=.2, stump="#8A8470"):
    w = h * wf
    top = base - h
    th = h / tiers
    right, left = [], []
    for i in range(tiers):
        yb = top + th * (i + 1)
        wi = w * (0.28 + 0.72 * (i + 1) / tiers)
        right += [(x + wi, yb), (x + wi * .45, yb - th * .22)]
        left += [(x - wi, yb), (x - wi * .45, yb - th * .22)]
    pts = [(x, top)] + right[:-1] + left[:-1][::-1]
    return f'<path d="M{" L".join(f"{a:.0f} {b:.0f}" for a, b in pts)}Z" fill="{fill}"/>'


def _pine_row(seed, x0, x1, step, base, hmin, hmax, fill, tiers=6, wf=.2):
    r = rng(seed)
    out = ""
    x = x0
    while x < x1:
        out += _conifer(x + r.randint(-20, 20), base + r.randint(-14, 14), r.randint(hmin, hmax), fill, tiers, wf)
        x += step
    return out + f'<rect x="-20" y="{base - 14}" width="{W + 40}" height="{1000 - base + 14}" fill="{fill}"/>'


def f1_misty_pines(p):
    defs, s = sky(p, "#C8DCDC", "#EEF4EC", "#DCEAE4")
    defs += fade(p + "m1", "#EDF4F0", .75) + fade(p + "m2", "#EEF4F0", .7) + fade(p + "m3", "#EAF2EE", .6)
    far = an("drift", cloud(520, 200, 1.1, "#F4F8F5"), 32) + an("drift", cloud(1500, 170, .8, "#F4F8F5"), 38, 9)
    far += _pine_row(71, -30, W + 60, 62, 600, 250, 330, "#C9DBD7", 7, .18)
    far += an("drift", band(p + "m1", 470, 170), 28, 4)
    far += _pine_row(72, -40, W + 60, 104, 690, 340, 440, "#B4CCC8", 7, .19)
    far += an("drift", band(p + "m2", 560, 160), 34, 13)
    far += _pine_row(73, -50, W + 60, 150, 780, 440, 560, "#9FBBB5", 8, .2)
    # light shafts through the trees
    for i, (x0, x1) in enumerate(((1200, 760), (1500, 1040), (900, 520))):
        far += an("pulse", f'<path d="M{x0} -20 L{x0 + 110} -20 L{x1 + 150} 920 L{x1 - 60} 920Z" fill="#FFF6DA" opacity="{.2 - i * .03:.2f}"/>', 6 + i * 1.8, i * 2.3)
    far += an("drift", band(p + "m3", 700, 150), 40, 21)
    far += _conifer(70, 905, 760, "#86A59F", 9, .2) + _conifer(1860, 905, 700, "#86A59F", 9, .2)
    far += _conifer(250, 905, 430, "#92B0AA", 7, .2) + _conifer(1700, 905, 400, "#92B0AA", 7, .2)
    far += an("glide", flock(500, 150, .9, "#7F9A9B", 4), 70, 20) + an("glide", flock(1100, 215, .65, "#8AA3A3", 3), 90, 60)
    near = hills(902, 8, 540, .7, "#7FA09A", dy=-6)
    near += (fern(110, 950, .9, "#6E9A8F", "#7FAB9D") + fern(700, 962, .7, "#6E9A8F", "#7FAB9D") + fern(1400, 962, .8, "#6E9A8F", "#7FAB9D") + fern(1810, 950, .95, "#6E9A8F", "#7FAB9D"))
    near += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * .6:.0f}" fill="#9CB1AB"/>' for x, y, rx in ((560, 940, 26), (1050, 950, 20), (1560, 942, 30)))
    near += an("bob", motes(81, 20, 300, 1700, 250, 900, "#F4FAF0", .65), 9, 2) + an("twinkle", motes(82, 12, 300, 1700, 250, 900, "#F8FBEF", .6), 4.5, 1)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- f2: autumn maples

def _autumn_tree(x, base, h, rx, cols, seed, trunk_c="#7D6455", lean=0, oak=False):
    if oak:   # oaks are broad and low with a thick trunk
        return trunk(x, base, h, h * .062, trunk_c, lean) + blobs(x + lean, base - h * .7, rx * 1.3, rx * .6, cols, seed, n=15, rmin=.3, rmax=.5)
    return trunk(x, base, h, h * .04, trunk_c, lean) + blobs(x + lean, base - h * .76, rx, rx * .72, cols, seed, n=14, rmin=.27, rmax=.46)


def f2_autumn(p):
    defs, s = sky(p, "#D9E2E2", "#F2E7D2", "#E8E6D8")
    ora = ["#CFA27C", "#BC8176", "#D4BE84", "#B98F68"]
    gold = ["#D4BE84", "#C9A870", "#D9C78E"]
    red = ["#B87F76", "#C48D7C", "#AD7770"]
    far = an("drift", cloud(420, 230, 1.1, "#F6F1E6"), 30) + an("drift", cloud(1230, 180, .85, "#F6F1E6"), 36, 10) + an("drift", cloud(1730, 280, .7, "#F6F1E6"), 33, 18)
    far += hills(650, 10, 600, .4, "#C9C6A6")
    far += "".join(blobs(x, 628, 80, 55, [ora[i % 4], gold[i % 3]], 90 + i, n=7, shadow=False, hl=.2) for i, x in enumerate(range(60, W, 190)))
    far += hills(736, 12, 560, 1.3, "#C0B58A")
    for i, (x, b, h, rx) in enumerate(((330, 745, 190, 80), (700, 750, 170, 74), (1300, 748, 200, 82), (1560, 746, 180, 76), (980, 742, 150, 66))):
        far += _autumn_tree(x, b, h, rx, (ora, gold, red, gold, ora)[i], 100 + i, "#8B7766")
    far += hills(808, 10, 500, 2.6, "#C9A878")
    # fence and path
    for x0, x1 in ((420, 1040), (1280, 1920)):
        far += f'<path d="M{x0} 802 H{x1} M{x0} 826 H{x1}" stroke="#A58E6E" stroke-width="5"/>'
        far += "".join(f'<rect x="{x - 5}" y="{786}" width="10" height="58" rx="3" fill="#B39B7C"/>' for x in range(x0, x1, 72))
    pl, pr = [], []
    for y in range(796, 1001, 12):
        t = (y - 796) / 204
        cx = 930 + 80 * math.sin(t * 3.4 + .5)
        pl.append((cx - 24 - 170 * t, y))
        pr.append((cx + 24 + 170 * t, y))
    far += shadow_card("M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pl + pr[::-1]) + "Z", "#E2D1AB", dy=-4, op=.1)
    # big trees with swaying canopies
    sw = [(120, 880, 420, 130, ora, 110, 7.0, 0, False), (590, 880, 330, 120, red, 111, 8.5, 2, True), (1500, 880, 330, 124, gold, 112, 6.5, 4, True), (1810, 880, 440, 135, ora, 113, 7.8, 1, False)]
    for x, b, h, rx, cols, sd, dur, dl, oak in sw:
        far += an("sway", _autumn_tree(x, b, h, rx, cols, sd, "#7D6455", 10 if x < 900 else -10, oak), dur, dl, (x, b))
    near = hills(900, 8, 500, 1.1, "#BF9966", dy=-6)
    r = rng(121)
    lc = ["#C48D7C", "#CFA27C", "#D4BE84", "#B98F68", "#B87F76"]
    far += "".join(leaf(r.randint(10, 1910), r.randint(820, 975), r.uniform(.5, .8), r.randint(0, 359), lc[i % 5], i % 2) for i in range(60))
    near += "".join(leaf(r.randint(10, 1910), r.randint(912, 976), r.uniform(.7, 1.1), r.randint(0, 359), lc[i % 5], i % 2) for i in range(40))

    def fall(rr):
        return leaf(rr.randint(0, W), rr.randint(0, H), rr.uniform(.8, 1.4), rr.randint(0, 359), rr.choice(lc), rr.choice([0, 1, 1]))
    near += fall_layer(131, 20, fall, 24, 0, wafting=8) + fall_layer(132, 16, fall, 17, 7, wafting=10)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- f3: mushroom grove

def _mushroom(x, base, sw, sh, rx, ry, cap, spot, stem="#E8DFCB", seed=0, bobdur=10):
    cy = base - sh
    gill = darken(cap, .22)
    st = (f'<path d="M{x - sw / 2:.0f} {cy - 10:.0f} Q{x - sw * .4:.0f} {base - sh * .35:.0f} {x - sw * .85:.0f} {base} H{x + sw * .85:.0f} '
          f'Q{x + sw * .4:.0f} {base - sh * .35:.0f} {x + sw / 2:.0f} {cy - 10:.0f}Z" fill="{stem}"/>'
          f'<path d="M{x + sw * .1:.0f} {cy:.0f} Q{x + sw * .3:.0f} {base - sh * .35:.0f} {x + sw * .85:.0f} {base} H{x + sw * .5:.0f} Q{x + sw * .3:.0f} {base - sh * .4:.0f} {x + sw / 2:.0f} {cy:.0f}Z" fill="{darken(stem, .1)}" opacity=".7"/>'
          f'<ellipse cx="{x}" cy="{cy + sh * .22:.0f}" rx="{sw * .62:.0f}" ry="{sw * .13:.0f}" fill="{darken(stem, .08)}"/>')
    r = rng(seed)
    cp = shadow_card(f"M{x - rx} {cy} A{rx} {ry} 0 0 1 {x + rx} {cy} Q{x} {cy + ry * .42:.0f} {x - rx} {cy}Z", cap, dy=9, op=.14)
    cp += f'<path d="M{x - rx} {cy} Q{x} {cy + ry * .42:.0f} {x + rx} {cy} Q{x} {cy + ry * .14:.0f} {x - rx} {cy}Z" fill="{gill}"/>'
    for _ in range(7):
        a = r.uniform(math.pi * 1.1, math.pi * 1.9)
        d = r.uniform(.25, .8)
        sx_, sy_ = x + rx * d * math.cos(a), cy + ry * d * math.sin(a) * .85
        cp += f'<ellipse cx="{sx_:.0f}" cy="{sy_:.0f}" rx="{r.uniform(.07, .13) * rx:.0f}" ry="{r.uniform(.05, .09) * ry + 3:.0f}" fill="{spot}" opacity=".85"/>'
    cp += f'<path d="M{x - rx * .8:.0f} {cy - ry * .45:.0f} Q{x - rx * .4:.0f} {cy - ry * .95:.0f} {x + rx * .1:.0f} {cy - ry * .93:.0f}" fill="none" stroke="{lighten(cap, .35)}" stroke-width="6" stroke-linecap="round" opacity=".5"/>'
    return st + an("bob", cp, bobdur, seed * 1.7)


def f3_mushrooms(p):
    defs, s = sky(p, "#7C82A8", "#A3B8AA", "#8E9DB0")
    defs += rad(p + "hz", [(0, "#DDE6D2", .55), (1, "#DDE6D2", 0)], .5, .6, .55)
    defs += fade(p + "m1", "#C9D0E2", .45) + fade(p + "m2", "#CBD6DE", .4)
    far = f'<ellipse cx="1000" cy="520" rx="900" ry="420" fill="url(#{p}hz)"/>'
    r = rng(141)
    far += "".join(f'<circle cx="{r.randint(40, 1880)}" cy="{r.randint(60, 360)}" r="{r.choice([2, 3])}" fill="#E6EAF2" opacity=".6"/>' for _ in range(22))
    far += hills(700, 14, 560, .6, "#8FAAA4")
    far += (_mushroom(300, 724, 26, 90, 70, 38, "#C8A5B6", "#E8D6DA", "#DCD6CA", 1, 12) + _mushroom(780, 726, 28, 110, 80, 42, "#9DBDB8", "#DCE8E2", "#DCD6CA", 2, 11)
            + _mushroom(1280, 722, 24, 84, 62, 34, "#C8A5B6", "#E8D6DA", "#DCD6CA", 3, 13) + _mushroom(1700, 724, 26, 100, 74, 40, "#9DBDB8", "#DCE8E2", "#DCD6CA", 4, 10))
    far += an("drift", band(p + "m1", 640, 150), 30, 5)
    far += hills(780, 12, 480, 1.9, "#7DA498")
    far += _mushroom(610, 858, 70, 330, 235, 124, "#D9A3B0", "#F3E2DD", "#EADFCB", 5, 11)
    far += _mushroom(1470, 862, 76, 380, 262, 134, "#86B5B0", "#E4F0EA", "#EADFCB", 6, 12.5)
    far += _mushroom(970, 800, 40, 190, 120, 60, "#E8DCC0", "#F8F0DC", "#E8DFCB", 7, 9)
    far += _mushroom(100, 836, 44, 230, 150, 82, "#D9A3B0", "#F3E2DD", "#EADFCB", 8, 10)
    far += _mushroom(1840, 828, 40, 190, 124, 66, "#C8A5B6", "#E8D6DA", "#EADFCB", 9, 9.5)
    far += an("drift", band(p + "m2", 780, 120), 36, 15)
    far += hills(850, 9, 460, 3.0, "#6E9588")
    near = hills(908, 8, 520, 1.4, "#5F8A7E", dy=-6)
    near += (fern(120, 960, 1.0, "#5F9A88", "#76AE98") + fern(540, 968, .8, "#5F9A88", "#76AE98") + fern(900, 970, .7, "#5F9A88", "#76AE98")
             + fern(1330, 968, .85, "#5F9A88", "#76AE98") + fern(1790, 960, 1.0, "#5F9A88", "#76AE98"))
    near += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * .45:.0f}" fill="#7DA897"/>' for x, y, rx in ((340, 948, 34), (760, 962, 26), (1180, 954, 40), (1600, 962, 30)))

    def spore(rr):
        x, y = rr.randint(0, W), rr.randint(0, H)
        return f'<circle cx="{x}" cy="{y}" r="{rr.choice([3, 3, 4, 5])}" fill="#E6F2D2" opacity=".75"/><circle cx="{x}" cy="{y}" r="11" fill="#E6F2D2" opacity=".14"/>'
    near += fall_layer(151, 22, spore, 34, 0, rev=True) + fall_layer(152, 16, spore, 22, 9, rev=True)
    r = rng(161)
    ff = lambda n: "".join(f'<circle cx="{(x := r.randint(120, 1800))}" cy="{(y := r.randint(300, 900))}" r="4" fill="#F4F2B8"/><circle cx="{x}" cy="{y}" r="15" fill="#F4F2B8" opacity=".22"/>' for _ in range(n))
    near += an("twinkle", ff(11), 3.2, 0) + an("twinkle", ff(11), 4.4, 1.8)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- f4: birch river

def _birch(x, base, h, w, leaf_cols, seed, trunk_c="#F1EEE3", mark="#A39A8C", leafy=True):
    r = rng(seed)
    out = shadow_card(f"M{x - w} {base} L{x - w * .8:.0f} {base - h} H{x + w * .8:.0f} L{x + w} {base}Z", trunk_c, dy=7, op=.1)
    for k in range(int(h / 62)):
        y = base - 30 - k * 62 - r.randint(0, 24)
        ww = w * r.uniform(.5, 1.5)
        out += f'<path d="M{x - w * .9 + r.uniform(-4, 4):.0f} {y} q{ww * .5:.0f} -7 {ww:.0f} 2" fill="none" stroke="{mark}" stroke-width="{max(3, w * .22):.0f}" stroke-linecap="round" opacity=".75"/>'
    out += f'<path d="M{x} {base - h * .5:.0f} Q{x - 40} {base - h * .6:.0f} {x - 70} {base - h * .7:.0f} M{x} {base - h * .62:.0f} Q{x + 40} {base - h * .72:.0f} {x + 70} {base - h * .8:.0f}" fill="none" stroke="{trunk_c}" stroke-width="{max(4, w * .35):.0f}" stroke-linecap="round"/>'
    if leafy:
        out += blobs(x, base - h * .86, max(60, h * .14), max(50, h * .1), leaf_cols, seed + 5, n=10, rmin=.3, rmax=.5, shadow=False, hl=.25)
    return out


def _river_cx_hw(y):
    t = (y - 735) / 210
    return 1500 - 700 * t ** 1.15, 58 + 400 * t ** 1.05


def _river_pts(y0=735, y1=945, step=12):
    left, right = [], []
    y = y0
    while y <= y1:
        cx, hw = _river_cx_hw(y)
        left.append((cx - hw, y))
        right.append((cx + hw, y))
        y += step
    return left, right


def f4_birch_river(p):
    defs, s = sky(p, "#DAE6DB", "#F0F0DC", "#E6EDDA")
    defs += fade(p + "m", "#F3F5E6", .5)
    lc = ["#C4CE86", "#B3C27A", "#D5D994", "#BDC980"]
    far = an("drift", cloud(480, 200, 1.0, "#F6F7EC"), 32) + an("drift", cloud(1500, 170, .8, "#F6F7EC"), 36, 11)
    far += hills(668, 10, 560, .5, "#C9D4A8")
    for i, x in enumerate(range(40, W, 120)):
        far += _birch(x + (i * 37) % 50, 700, 300 + (i * 53) % 120, 8, ["#D2DBAE", "#CBD6A2"], 200 + i, "#E9E9DB", "#C2BFB0")
    far += an("drift", band(p + "m", 560, 170), 30, 6)
    far += hills(724, 11, 540, 1.7, "#BFCB92")
    for x, b, h, w, sd in ((520, 750, 520, 20, 1), (610, 752, 460, 16, 2), (1130, 748, 500, 18, 3), (1260, 750, 440, 15, 4), (900, 746, 420, 14, 5)):
        far += _birch(x, b, h, w, lc, 210 + sd)
    # river
    left, right = _river_pts()
    poly = left + right[::-1]
    far += f'<path d="M{" L".join(f"{x:.0f} {y:.0f}" for x, y in poly)}Z" fill="#DCE4BE" transform="translate(0 6)" opacity=".7"/>'
    far += f'<path d="M{" L".join(f"{x:.0f} {y:.0f}" for x, y in poly)}Z" fill="#A9C9C5" stroke="#CAD6B0" stroke-width="5" stroke-linejoin="round"/>'
    deep = [(x + (rx - x) * .18, y) for (x, y), (rx, _) in zip(left, right)] + [(rx - (rx - x) * .18, y) for (x, y), (rx, _) in zip(left, right)][::-1]
    far += f'<path d="M{" L".join(f"{x:.0f} {y:.0f}" for x, y in deep)}Z" fill="#9BBFBC" opacity=".8"/>'
    streaks = ""
    for k, y in enumerate(range(770, 940, 30)):
        t = (y - 735) / 210
        cx, hw = _river_cx_hw(y)
        for j in (-1, 0, 1):
            if abs(j) * hw * .5 + 50 < hw:
                xx = cx + j * hw * .5 + (k % 3) * 14
                streaks += f'<path d="M{xx - 34 - t * 20:.0f} {y} q{34 + t * 20:.0f} -7 {68 + t * 40:.0f} 0" fill="none" stroke="#DDEBE6" stroke-width="3" stroke-linecap="round" opacity=".7"/>'
    far += an("wave", streaks, 7, 0) + an("wave", streaks.replace("#DDEBE6", "#CFE2DE"), 9, 4)
    # footbridge
    far += (f'<path d="M1400 744 Q1500 690 1600 744" fill="none" stroke="#7C6A52" stroke-width="22" stroke-linecap="round" transform="translate(0 7)" opacity=".15"/>'
            f'<path d="M1400 744 Q1500 690 1600 744" fill="none" stroke="#B09270" stroke-width="16" stroke-linecap="round"/>'
            f'<path d="M1406 722 Q1500 668 1594 722" fill="none" stroke="#9C8060" stroke-width="5"/>'
            + "".join(f'<path d="M{x} {y} v-28" stroke="#9C8060" stroke-width="5"/>' for x, y in ((1418, 728), (1460, 704), (1500, 696), (1540, 704), (1582, 728))))
    # stepping stones
    for x, y, rx in ((730, 902, 40), (830, 916, 36), (925, 906, 42), (1025, 896, 34)):
        far += f'<ellipse cx="{x}" cy="{y + 8}" rx="{rx + 4}" ry="{rx * .34:.0f}" fill="{INK}" opacity=".10"/><ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * .34:.0f}" fill="#CBC7B6"/>'
    for i, (x, h, dur, w, sd) in enumerate(((1760, 760, 0, 40, 6), (1870, 660, 0, 30, 7), (70, 780, 0, 40, 8), (160, 640, 0, 26, 9))):
        far += _birch(x, 910, h, w, lc, 230 + sd)
    far += (an("pulse", f'<path d="M1180 -20 L1300 -20 L860 940 L700 940Z" fill="#FFF8DC" opacity=".16"/>', 7, 1)
            + an("pulse", f'<path d="M1500 -20 L1600 -20 L1320 880 L1190 880Z" fill="#FFF8DC" opacity=".13"/>', 9, 4))
    far += an("glide", flock(400, 190, .8, "#8A9A86", 3), 70, 18)
    dfly = (f'<ellipse cx="0" cy="0" rx="12" ry="2.5" fill="#8BAFB5"/><ellipse cx="-3" cy="-5" rx="9" ry="3" fill="#E4F0EF" opacity=".8" transform="rotate(-20 -3 -5)"/>'
            f'<ellipse cx="-3" cy="5" rx="9" ry="3" fill="#E4F0EF" opacity=".8" transform="rotate(20 -3 5)"/>')
    far += an("glide", f'<g transform="translate(300 520)">{dfly}</g>', 48, 30)
    near = hills(934, 8, 480, 2.2, "#A9BC7F", dy=-6)
    for x, sd in ((60, 1), (440, 2), (1290, 3), (1790, 4)):
        near += reeds(x, 962, 240 + sd, hmax=185 if sd % 2 else 150)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- f5: treehouse village

def _giant(x, base, w, top, bark, line):
    d = (f"M{x - w * 1.15:.0f} {base} Q{x - w * .7:.0f} {base - 70} {x - w * .52:.0f} {base - 220} L{x - w * .44:.0f} {top} H{x + w * .44:.0f} "
         f"L{x + w * .52:.0f} {base - 220} Q{x + w * .7:.0f} {base - 70} {x + w * 1.15:.0f} {base}Z")
    out = shadow_card(d, bark, dy=10, op=.13)
    out += "".join(f'<path d="M{x + k * w * .22:.0f} {base - 20} Q{x + k * w * .2 + 8:.0f} {(base + top) / 2:.0f} {x + k * w * .2:.0f} {top + 30}" fill="none" stroke="{line}" stroke-width="3" opacity=".4"/>' for k in (-1.4, -.5, .5, 1.4))
    return out


def _pod(cx, cy, r, wall, roof, glow_id):
    out = f'<rect x="{cx - r - 14:.0f}" y="{cy + r * .78:.0f}" width="{2 * r + 28:.0f}" height="12" rx="3" fill="#8E7766"/>'
    out += "".join(f'<path d="M{cx + k * (r + 8):.0f} {cy + r * .78:.0f} v-26" stroke="#8E7766" stroke-width="4"/>' for k in (-1, 1))
    out += f'<path d="M{cx - r - 8:.0f} {cy + r * .78 - 26:.0f} H{cx + r + 8:.0f}" stroke="#8E7766" stroke-width="3"/>'
    out += shadow_card(f"M{cx - r} {cy + r * .78:.0f} V{cy} A{r} {r} 0 0 1 {cx + r} {cy} V{cy + r * .78:.0f}Z", wall, dy=8, op=.14)
    out += shadow_card(f"M{cx - r - 12} {cy - r * .12:.0f} L{cx} {cy - r * 1.55:.0f} L{cx + r + 12} {cy - r * .12:.0f}Z", roof, dy=7, op=.14)
    out += f'<circle cx="{cx}" cy="{cy + r * .12:.0f}" r="{r * .26:.0f}" fill="#F6E6B4" stroke="#9C8470" stroke-width="4"/>'
    out += f'<path d="M{cx - r * .17:.0f} {cy + r * .78:.0f} v-{r * .3:.0f} a{r * .17:.0f} {r * .17:.0f} 0 0 1 {r * .34:.0f} 0 v{r * .3:.0f}Z" fill="#8E7766"/>'
    return out


def _rope_bridge(x0, y0, x1, y1, sag, seed):
    n = 14
    pts = []
    for i in range(n + 1):
        t = i / n
        bx = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * (x0 + x1) / 2 + t * t * x1
        by = (1 - t) ** 2 * y0 + 2 * t * (1 - t) * ((y0 + y1) / 2 + sag * 2) + t * t * y1
        pts.append((bx, by))
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + sag
    out = f'<path d="M{x0} {y0} Q{(x0 + x1) / 2:.0f} {(y0 + y1) / 2 + sag * 2:.0f} {x1} {y1}" fill="none" stroke="#7F6A5E" stroke-width="5"/>'
    out += f'<path d="M{x0} {y0 - 52} Q{(x0 + x1) / 2:.0f} {(y0 + y1) / 2 + sag * 2 - 52:.0f} {x1} {y1 - 52}" fill="none" stroke="#7F6A5E" stroke-width="3.5"/>'
    for i, (bx, by) in enumerate(pts):
        out += f'<rect x="{bx - 9:.0f}" y="{by - 4:.0f}" width="18" height="8" rx="2" fill="#A68E78"/>'
        if i % 2 == 0:
            out += f'<path d="M{bx:.0f} {by:.0f} v-{52}" stroke="#7F6A5E" stroke-width="2.5"/>'
    return an("flutter", out, 6 + seed * 1.3, seed * 2.1, (mx, my))


def _lantern(x, y, ln=36):
    return (f'<path d="M{x} {y} v{ln}" stroke="#7F6A5E" stroke-width="2.5"/><rect x="{x - 11}" y="{y + ln}" width="22" height="28" rx="8" fill="#EFDAA8" stroke="#A88E64" stroke-width="3"/>'
            f'<path d="M{x - 8} {y + ln} h16" stroke="#A88E64" stroke-width="4"/>')


def f5_treehouses(p):
    defs, s = sky(p, "#7D80AC", "#E9C5A5", "#C79DB0")
    defs += rad(p + "lg", [(0, "#F8E8B8", .75), (1, "#F8E8B8", 0)])
    defs += rad(p + "hz", [(0, "#F5D2A8", .6), (1, "#F5D2A8", 0)])
    far = f'<ellipse cx="960" cy="800" rx="1000" ry="420" fill="url(#{p}hz)"/>'
    r = rng(171)
    far += "".join(f'<circle cx="{r.randint(60, 1860)}" cy="{r.randint(40, 250)}" r="{r.choice([2, 3])}" fill="#EEE8EE" opacity=".6"/>' for _ in range(20))
    far += hills(690, 26, 340, .4, "#8C8FAE") + hills(756, 22, 300, 2.0, "#7E8FA0")
    bark, foliage = "#8A7482", ["#70887E", "#7E9886", "#6A8276"]
    # giant trunks
    for x, w, top in ((130, 80, 120), (700, 96, 60), (1340, 100, 80), (1800, 84, 140)):
        far += _giant(x, 930, w, top, bark, "#5F4E5C")
    # foliage cards at the crowns
    for x, cy, rx in ((130, 150, 190), (700, 110, 250), (1340, 120, 260), (1800, 170, 200)):
        far += blobs(x, cy, rx, 110, foliage, int(x) % 97, n=11, rmin=.3, rmax=.5)
    # treehouses, higher up and out of the arrow lane
    far += _pod(262, 450, 58, "#D9C2A0", "#9B7F82", "") + _pod(580, 392, 66, "#D4BC9A", "#8F7A8A", "") + _pod(822, 468, 54, "#DCC6A6", "#9B7F82", "")
    far += _pod(1220, 430, 62, "#D9C2A0", "#8F7A8A", "") + _pod(1470, 372, 52, "#DCC6A6", "#9B7F82", "") + _pod(1690, 458, 56, "#D4BC9A", "#8F7A8A", "")
    for cx, cy, r_, tx in ((262, 450, 58, 130), (580, 392, 66, 700), (822, 468, 54, 700), (1220, 430, 62, 1340), (1470, 372, 52, 1340), (1690, 458, 56, 1800)):
        py = cy + r_ * .78 + 6
        sgn = 1 if cx > tx else -1
        ex = cx - sgn * (r_ + 14)
        far += f'<path d="M{tx} {py:.0f} H{ex:.0f} M{tx + sgn * 12} {py + 70:.0f} L{cx - sgn * (r_ * .5):.0f} {py + 8:.0f}" stroke="#8E7766" stroke-width="9" stroke-linecap="round" fill="none"/>'
    win = [(262, 457), (580, 400), (822, 474), (1220, 438), (1470, 378), (1690, 464)]
    far += an("twinkle", "".join(f'<circle cx="{x}" cy="{y}" r="48" fill="url(#{p}lg)"/>' for x, y in win[:3]), 3.4, .5)
    far += an("twinkle", "".join(f'<circle cx="{x}" cy="{y}" r="48" fill="url(#{p}lg)"/>' for x, y in win[3:]), 4.1, 2)
    # rope bridges and ladders
    far += _rope_bridge(166, 560, 654, 546, 40, 1) + _rope_bridge(750, 548, 1292, 540, 46, 2) + _rope_bridge(1390, 544, 1764, 558, 36, 3)
    far += "".join(f'<rect x="{x}" y="{y}" width="34" height="10" rx="3" fill="#8E7766"/>' for x, y in ((150, 558), (650, 544), (734, 546), (1286, 538), (1374, 542), (1758, 556)))
    for lx, ly in ((690, 572), (1790, 584)):
        rungs = "".join(f'<path d="M{lx - 14} {y} h28" stroke="#B9A58E" stroke-width="4"/>' for y in range(ly + 24, 930, 30))
        far += an("sway", f'<path d="M{lx - 14} {ly} V930 M{lx + 14} {ly} V930" stroke="#B9A58E" stroke-width="3.5"/>{rungs}', 6.2 + lx % 3, lx % 5, (lx, ly))
    # lanterns on sway groups, with pulsing glows
    lan = [(330, 575), (400, 588), (480, 580), (880, 580), (1000, 590), (1100, 584), (1180, 574), (1500, 580), (1580, 590), (1680, 584)]
    far += an("pulse", "".join(f'<circle cx="{x}" cy="{y + 56}" r="38" fill="url(#{p}lg)"/>' for x, y in lan[::2]), 3.1, 0)
    far += an("pulse", "".join(f'<circle cx="{x}" cy="{y + 56}" r="38" fill="url(#{p}lg)"/>' for x, y in lan[1::2]), 3.8, 1.6)
    for k, (a, b) in enumerate(((0, 3), (3, 7), (7, 10))):
        gx = sum(x for x, _ in lan[a:b]) / (b - a)
        far += an("sway", "".join(_lantern(x, y - 40) for x, y in lan[a:b]), 5.2 + k * .9, k * 1.7, (gx, 520))
    far += an("glide", flock(300, 250, .8, "#6A6C92", 4), 64, 15)
    far += hills(870, 10, 520, 1.1, "#6C8478")
    near = hills(912, 9, 500, .5, "#5C7468", dy=-6)
    near += fern(110, 962, .95, "#52705F", "#608470") + fern(900, 968, .7, "#52705F", "#608470") + fern(1400, 966, .8, "#52705F", "#608470") + fern(1820, 962, .95, "#52705F", "#608470")

    def lf(rr):
        return leaf(rr.randint(0, W), rr.randint(0, H), rr.uniform(.8, 1.2), rr.randint(0, 359), rr.choice(["#8FAA8A", "#A7B98F", "#7E9886"]), 1)
    near += fall_layer(181, 16, lf, 42, 0, wafting=9)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- registry

MAPS = [
    ("n1", "Desert pyramids", "Three pyramids at three depths rise behind layered sand dunes, a big pale sun and a small palm oasis, with a camel caravan on a far ridge.",
     "The caravan glides slowly across, the sun halo pulses, a pale heat shimmer drifts, and a few birds glide.", n1_pyramids, False),
    ("n2", "Fuji blossoms", "A snow-capped cone mountain behind a five-tier pagoda, a torii gate and pink cherry trees, with a low muted sun and mist bands.",
     "Petals fall and waft in two layers, mist bands and clouds drift.", n2_fuji, False),
    ("n3", "Alpine meadow", "Jagged snowy peaks over wooden chalets, grazing cows and a flowered meadow, with a cable car on a wire between two pylons.",
     "The cable car glides along its wire, clouds drift, and little pennants flutter.", n3_alps, False),
    ("n4", "Savanna sunset", "A huge soft sun sinks behind flat-topped acacias, a giraffe and an elephant, with tall grass on the near card.",
     "Bird flocks glide, the sun glow pulses, the tall grass sways and dust motes float.", n4_savanna, False),
    ("n5", "Greek isles", "Whitewashed cube houses with blue domes and bougainvillea climb a cliff beside a calm sea, a windmill islet and little sailboats.",
     "The sea slides in layers, boats bob, the windmill sails spin and sun sparkles twinkle on the water.", n5_greek_isles, False),
    ("f1", "Misty pines", "Four layers of tall pines fade into pale blue-green morning mist, with soft shafts of light between the trunks.",
     "Mist bands drift, the light shafts pulse, birds glide and a few motes float.", f1_misty_pines, False),
    ("f2", "Autumn maples", "Maples and oaks in muted orange, red and gold stand over a leaf-covered ground with a pale path and a wooden fence.",
     "Leaves of several colours fall and waft, clouds drift and the big canopies sway slightly.", f2_autumn, False),
    ("f3", "Mushroom grove", "Giant toadstools in soft pink, cream and teal tower over ferns under a dusky lavender-green sky.",
     "Glowing spores rise, fireflies twinkle, the mushroom caps bob very slightly and mist drifts.", f3_mushrooms, True),
    ("f4", "Birch river", "White birches with soft grey marks and yellow-green leaves lean over a slow river with a footbridge, stepping stones and reeds.",
     "The river slides, reeds sway, a bird and a dragonfly glide and the light shafts pulse.", f4_birch_river, False),
    ("f5", "Treehouse village", "Giant trees carry round treehouses linked by rope bridges and ladders, with hanging lanterns under a dusk sky.",
     "Rope bridges, ladders and lanterns sway, the lantern and window glows pulse, birds glide and leaves drift.", f5_treehouses, False),
]
