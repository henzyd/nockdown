"""Nockdown backdrops, set C: the jungle and volcano chapters (10 painted-card scenes).

Same rules as backdrops.py: game coordinates 1920 x 1080, layers sky / far / near, muted and
low-contrast so the teal player and red enemies keep their edge, ambient motion built with an()."""
import math

from backdrops import *
from characters import *


# ---------------------------------------------------------------- shared helpers

def f0(v):
    return f"{v:.0f}"


def bumpy(y, rmin, rmax, seed, x0=-80, x1=W + 80, bottom=1000, jit=.35, flip=False, top=-30, taper=0):
    """Foliage-edge card: a row of arcs along y. flip=True hangs from the top (canopy lip)."""
    r = rng(seed)
    x = x0
    sw = 0 if flip else 1
    d = f"M{x0} {top} L{x0} {y:.0f}" if flip else f"M{x0} {bottom} L{x0} {y:.0f}"
    ny = y
    while x < x1:
        rr = r.uniform(rmin, rmax)
        dx = rr * 2 * r.uniform(.8, 1.0)
        ny = y + r.uniform(-1, 1) * rr * jit
        x += dx
        d += f" A{rr:.0f} {rr:.0f} 0 0 {sw} {x:.0f} {ny:.0f}"
    if taper and not flip:
        d += f" Q{x + taper * .35:.0f} {ny:.0f} {x + taper:.0f} {bottom - 170}"
        x += taper
    return d + (f" L{x:.0f} {top}Z" if flip else f" L{x:.0f} {bottom}Z")


def ridge(y, amp, seed, step=130, x0=-60, x1=W + 60, bottom=1000):
    """Jagged mountain / rock-edge card."""
    r = rng(seed)
    pts, x, k = [], x0, 0
    while x <= x1 + step:
        pts.append((x, y - (amp * (.35 + .65 * r.random()) if k % 2 == 0 else amp * .3 * r.random())))
        x += r.uniform(step * .6, step * 1.2)
        k += 1
    return "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts) + f" L{pts[-1][0]:.0f} {bottom} L{x0} {bottom}Z"


def leafp(x, y, L, w, ang, fill, vein=None, edge=None, sw=2, veins=0):
    """One pointed leaf from base (x,y), length L, bulge ~w/2, angle in degrees (0 = right, 90 = down)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    mx, my = x + L * .5 * ca, y + L * .5 * sa
    nx, ny = -sa, ca
    c1 = (mx + nx * w, my + ny * w)
    c2 = (mx - nx * w, my - ny * w)
    d = (f"M{f0(x)} {f0(y)} Q{f0(c1[0])} {f0(c1[1])} {f0(x + L * ca)} {f0(y + L * sa)} "
         f"Q{f0(c2[0])} {f0(c2[1])} {f0(x)} {f0(y)}Z")
    e = f' stroke="{edge}" stroke-width="{sw}" stroke-linejoin="round"' if edge else ""
    out = f'<path d="{d}" fill="{fill}"{e}/>'
    if vein:
        out += (f'<path d="M{f0(x)} {f0(y)} L{f0(x + L * .92 * ca)} {f0(y + L * .92 * sa)}" stroke="{vein}" '
                f'stroke-width="{max(2, w * .06):.1f}" stroke-linecap="round" fill="none"/>')
        for i in range(veins):
            t = (i + 1) / (veins + 1) * .85
            px, py = x + L * t * ca, y + L * t * sa
            for sg in (-1, 1):
                ea = a + sg * math.radians(48)
                ln = w * .62 * (1 - t * .5)
                out += (f'<path d="M{f0(px)} {f0(py)} L{f0(px + ln * math.cos(ea))} {f0(py + ln * math.sin(ea))}" '
                        f'stroke="{vein}" stroke-width="{max(1.5, w * .035):.1f}" stroke-linecap="round" fill="none" opacity=".8"/>')
    return out


def fan(x, y, n, lr, a0, a1, cols, wr=(.26, .34), seed=0, veins=2, edge=None):
    """A fan of leaves from one base point."""
    r = rng(seed)
    out = ""
    for i in range(n):
        a = a0 + (a1 - a0) * i / max(1, n - 1) + r.uniform(-4, 4)
        L = r.uniform(*lr)
        c = cols[i % len(cols)]
        out += leafp(x, y, L, L * r.uniform(*wr), a, c, vein=darken(c, .16), edge=edge, veins=veins)
    return out


def vine(x, y0, L, seed, col="#8FA37E", leafc="#A3B993", amp=14, sw=5, seg=(70, 100)):
    """A hanging vine with alternating leaves, drawn in absolute coordinates (wrap it in an('sway', origin=(x, y0)))."""
    r = rng(seed)
    y = y0
    sg = r.choice([-1, 1])
    d = f"M{x} {y0}"
    leaves = ""
    k = 0
    while y < y0 + L:
        sl = r.uniform(*seg)
        d += f" C{x + sg * amp:.0f} {y + sl * .33:.0f} {x - sg * amp:.0f} {y + sl * .66:.0f} {x} {y + sl:.0f}"
        y += sl
        side = 25 if k % 2 == 0 else 155
        leaves += leafp(x, y, r.uniform(30, 44), 13, side + r.uniform(-10, 10), leafc, vein=darken(leafc, .2))
        k += 1
    leaves += leafp(x, y, 46, 18, 90, leafc, vein=darken(leafc, .2))
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>{leaves}'


def mist(y, ry, col, op, seed, x0=-160, x1=W + 160, rx=(110, 220)):
    """A fog band made of overlapping ellipses, group opacity so overlaps do not stack."""
    r = rng(seed)
    out, x = "", x0
    while x < x1:
        rr = r.uniform(*rx)
        out += (f'<ellipse cx="{x + rr:.0f}" cy="{y + r.uniform(-.5, .5) * ry:.0f}" rx="{rr:.0f}" '
                f'ry="{ry * r.uniform(.7, 1.1):.0f}"/>')
        x += rr * 1.1
    return f'<g fill="{col}" opacity="{op}">{out}</g>'


def flies(seed, n, x0, x1, y0, y1, col="#E6EBBB", halo=.16):
    r = rng(seed)
    out = ""
    for _ in range(n):
        x, y = r.randint(x0, x1), r.randint(y0, y1)
        out += (f'<circle cx="{x}" cy="{y}" r="15" fill="{col}" opacity="{halo}"/>'
                f'<circle cx="{x}" cy="{y}" r="3.2" fill="{col}" opacity=".8"/>')
    return out


def canopy(x, y, w, fill, seed, hi=None, shade=None, sh_op=.10):
    """A lumpy foliage cloud centred on x, with a soft offset shadow."""
    r = rng(seed)
    n = max(3, int(w / 55))
    parts = []
    for i in range(n):
        t = (i + .5) / n
        dx = -w + 2 * w * t + r.uniform(-10, 10)
        rx = w / n * r.uniform(1.0, 1.5)
        ry = rx * r.uniform(.6, .85)
        dy = -math.sin(t * math.pi) * ry * .6 + r.uniform(-8, 8)
        parts.append((x + dx, y + dy, rx, ry))
    sh = "".join(f'<ellipse cx="{cx:.0f}" cy="{cy + 9:.0f}" rx="{rx:.0f}" ry="{ry:.0f}"/>' for cx, cy, rx, ry in parts)
    fi = "".join(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}"/>' for cx, cy, rx, ry in parts)
    out = f'<g fill="{INK}" opacity="{sh_op}">{sh}</g><g fill="{fill}">{fi}</g>'
    if shade:
        out += f'<ellipse cx="{x:.0f}" cy="{y + 14:.0f}" rx="{w * .92:.0f}" ry="{w * .1:.0f}" fill="{shade}" opacity=".45"/>'
    if hi:
        out += "".join(f'<ellipse cx="{cx - rx * .18:.0f}" cy="{cy - ry * .3:.0f}" rx="{rx * .55:.0f}" ry="{ry * .4:.0f}" fill="{hi}" opacity=".55"/>'
                       for cx, cy, rx, ry in parts)
    return out


def utree(x, base, h, cw, trunk, leaf, seed, hi=None):
    """Umbrella jungle tree: slim bent trunk and a flat lumpy crown."""
    top = base - h
    t = (f'<path d="M{x - 10} {base} Q{x - 4} {base - h * .5:.0f} {x - 5} {top + 20:.0f} L{x + 7} {top + 20:.0f} '
         f'Q{x + 8} {base - h * .5:.0f} {x + 12} {base}Z" fill="{trunk}"/>')
    return t + canopy(x, top, cw, leaf, seed, hi=hi)


def fall_layer(item_fn, dur, delay=0, rev=False):
    one = item_fn()
    return an("fall rev" if rev else "fall", f'<g>{one}</g><g transform="translate(0 {-H})">{one}</g>', dur, delay)


def embers(seed, n, x0, x1, dur, delay=0, size=(2, 4), op=.75, cols=("#C47A68", "#CE8C7B")):
    r = rng(seed)

    def items():
        return "".join(f'<circle cx="{r.randint(x0, x1)}" cy="{r.randint(0, H)}" r="{r.uniform(*size):.1f}" '
                       f'fill="{cols[i % 2]}" opacity="{op}"/>' for i in range(n))
    return fall_layer(items, dur, delay, rev=True)


def bez(pts, t):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
    u = 1 - t
    return (u ** 3 * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t ** 3 * x3,
            u ** 3 * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t ** 3 * y3)


def branch(pts, sw, col):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
    d = f"M{x0} {y0} C{x1} {y1} {x2} {y2} {x3} {y3}"
    return (f'<path d="{d}" transform="translate(0 9)" stroke="{INK}" stroke-opacity=".12" stroke-width="{sw}" fill="none" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="{col}" stroke-width="{sw}" fill="none" stroke-linecap="round"/>'
            f'<path d="{d}" transform="translate(0 {-sw * .22:.0f})" stroke="{lighten(col, .25)}" stroke-width="{sw * .26:.0f}" fill="none" stroke-linecap="round" opacity=".7"/>')


def parrot(x, y, s, body, wing):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M-14 0 L-56 8 L-52 15 L-12 8Z" fill="{darken(body, .12)}"/>'
            f'<ellipse cx="0" cy="2" rx="22" ry="9" fill="{body}"/>'
            f'<path d="M-8 -3 Q8 -34 30 -28 Q14 -16 8 4Z" fill="{wing}"/>'
            f'<circle cx="22" cy="-4" r="8" fill="{body}"/>'
            f'<path d="M27 -8 Q38 -5 32 5 L28 0Z" fill="#D8C79F"/><circle cx="24" cy="-6" r="2" fill="{INK}" opacity=".5"/></g>')


def birdv(x, y, s=1, col="#7D8F85"):
    return (f'<path d="M{x - 15 * s} {y} q{7.5 * s} {-11 * s} {15 * s} 0 q{7.5 * s} {-11 * s} {15 * s} 0" fill="none" '
            f'stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>')


def toucan(x, y, s=1.0, flip=False, body="#7C7571", beak="#D8BC8E", tip="#C99484", chest="#EDE4CE"):
    """Perched toucan, (x, y) = feet."""
    g = (f'<path d="M-6 -4 L-30 10 L-21 14 L-2 0Z" fill="{darken(body, .1)}"/>'
         f'<ellipse cx="0" cy="-34" rx="19" ry="32" fill="{body}"/>'
         f'<ellipse cx="9" cy="-30" rx="10" ry="19" fill="{chest}"/>'
         f'<circle cx="10" cy="-68" r="13" fill="{body}"/>'
         f'<path d="M18 -78 Q56 -80 66 -60 Q46 -57 18 -58Z" fill="{beak}"/>'
         f'<path d="M48 -75 Q62 -72 66 -60 Q58 -59 48 -62Z" fill="{tip}"/>'
         f'<circle cx="14" cy="-71" r="3" fill="{INK}" opacity=".45"/>'
         f'<path d="M-4 -2 v6 M7 -2 v6" stroke="{darken(body, .2)}" stroke-width="3"/>')
    sx = -s if flip else s
    return f'<g transform="translate({x} {y}) scale({sx} {s})">{g}</g>'


def toucan_fly(x, y, s, body="#80797A", beak="#D8BC8E", tip="#C99484"):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M-16 0 L-54 6 L-52 13 L-14 8Z" fill="{darken(body, .1)}"/>'
            f'<ellipse cx="0" cy="3" rx="24" ry="10" fill="{body}"/>'
            f'<path d="M-6 -2 Q4 -38 30 -34 Q16 -18 8 6Z" fill="{darken(body, .08)}"/>'
            f'<ellipse cx="18" cy="2" rx="9" ry="6" fill="#EDE4CE"/>'
            f'<circle cx="26" cy="-3" r="9" fill="{body}"/>'
            f'<path d="M31 -9 Q64 -10 72 4 Q52 6 31 3Z" fill="{beak}"/><path d="M54 -8 Q68 -6 72 4 Q64 5 54 1Z" fill="{tip}"/>'
            f'<circle cx="28" cy="-6" r="2.4" fill="{INK}" opacity=".45"/></g>')


def monkey(x, y, s=1.0, col="#8D7E70", face="#CDB89E"):
    """Sitting monkey silhouette, (x, y) = seat on the branch."""
    g = (f'<path d="M-18 -14 C-62 -6 -72 -58 -44 -66 C-30 -70 -26 -56 -36 -54" stroke="{col}" stroke-width="10" fill="none" stroke-linecap="round"/>'
         f'<ellipse cx="0" cy="-34" rx="24" ry="33" fill="{col}"/>'
         f'<ellipse cx="4" cy="-28" rx="13" ry="21" fill="{lighten(col, .22)}"/>'
         f'<ellipse cx="6" cy="2" rx="26" ry="9" fill="{col}"/>'
         f'<circle cx="6" cy="-82" r="19" fill="{col}"/>'
         f'<circle cx="-10" cy="-86" r="8" fill="{col}"/><circle cx="23" cy="-90" r="8" fill="{col}"/>'
         f'<ellipse cx="11" cy="-79" rx="12" ry="11" fill="{face}"/>'
         f'<circle cx="8" cy="-82" r="2.4" fill="{INK}" opacity=".5"/><circle cx="17" cy="-82" r="2.4" fill="{INK}" opacity=".5"/>'
         f'<path d="M14 -52 Q38 -44 42 -18" stroke="{col}" stroke-width="10" fill="none" stroke-linecap="round"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def light_shaft(a, b, shift, gid, y0=-20, y1=1000):
    return f'<path d="M{a} {y0} L{b} {y0} L{b + shift} {y1} L{a + shift} {y1}Z" fill="url(#{gid})"/>'


def shaft_grad(gid, col="#FFF6D4", op=.5):
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>')


def stalac(seed, y0, x0, x1, n, lmin, lmax, wmin, wmax):
    r = rng(seed)
    xs = sorted(r.uniform(x0, x1) for _ in range(n))
    d = f"M{x0 - 40} -30 L{x0 - 40} {y0}"
    tips = []
    for x in xs:
        w = r.uniform(wmin, wmax)
        L = r.uniform(lmin, lmax)
        d += f" L{x - w:.0f} {y0 + r.uniform(-8, 8):.0f} L{x + r.uniform(-8, 8):.0f} {y0 + L:.0f} L{x + w:.0f} {y0 + r.uniform(-8, 8):.0f}"
        tips.append((x, y0 + L))
    d += f" L{x1 + 40} {y0} L{x1 + 40} -30Z"
    return d, tips


def zig(x, y, seed, n=7, dx=34, dy=34, col="#E3A593", sw=4, op=.7):
    """A jagged glowing crack."""
    r = rng(seed)
    d = f"M{x} {y}"
    for _ in range(n):
        x += r.uniform(-dx, dx)
        y += r.uniform(dy * .3, dy)
        d += f" L{x:.0f} {y:.0f}"
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'


def stone_lines(x0, y0, x1, y1, rows, seed, col="#B3AD94", sw=3, op=.7, cols=6):
    r = rng(seed)
    out = ""
    h = (y1 - y0) / rows
    for i in range(1, rows):
        out += f'<path d="M{x0} {y0 + i * h:.0f} H{x1}" stroke="{col}" stroke-width="{sw}" opacity="{op}"/>'
    for i in range(rows):
        off = r.uniform(0, 1)
        for j in range(cols):
            xx = x0 + (x1 - x0) * ((j + off) / cols)
            if x0 < xx < x1:
                out += f'<path d="M{xx:.0f} {y0 + i * h:.0f} v{h:.0f}" stroke="{col}" stroke-width="{sw}" opacity="{op}"/>'
    return out


# ================================================================ JUNGLE

def j1_waterfall(p):
    defs, s = sky(p, "#D8E4CD", "#EEEFD9", "#E4EBD3")
    defs += rad(p + "sun", [(0, "#FFF5D2", .85), (1, "#FFF5D2", 0)])
    defs += lin(p + "wf", [(0, "#CFE3DE"), (1, "#EBF4EF")])
    defs += lin(p + "pool", [(0, "#BDD6CF"), (1, "#A8C6BE")])
    far = an("pulse", f'<circle cx="520" cy="240" r="380" fill="url(#{p}sun)"/>', 7)
    far += shadow_card(bumpy(470, 46, 84, 1), "#CBD9BE", dy=6, op=.07)
    for i, (x, h, cw) in enumerate(((540, 300, 170), (820, 250, 140), (1010, 340, 175))):
        far += utree(x, 640, h, cw, "#B6B39E", "#B9CCAA", 20 + i, hi="#CBDABD")
    far += shadow_card(bumpy(575, 56, 96, 2), "#BACDAB")
    # the cliff, with a recess the water pours through
    far += f'<rect x="1346" y="-10" width="198" height="900" fill="#9FAE98"/>'
    far += f'<rect x="1366" y="-10" width="158" height="900" fill="url(#{p}wf)"/>'
    far += (f'<rect x="1366" y="-10" width="9" height="900" fill="#A9C4BE" opacity=".55"/>'
            f'<rect x="1515" y="-10" width="9" height="900" fill="#A9C4BE" opacity=".55"/>')
    r = rng(5)
    st = ""
    for i in range(26):
        x, w = r.randint(1378, 1506), r.choice([4, 5, 6, 8, 10])
        y0 = r.randint(0, 960)
        ln = min(r.randint(110, 340), H - y0)
        st += (f'<rect x="{x}" y="{y0}" width="{w}" height="{ln}" rx="{w / 2}" fill="{r.choice(["#F6FAF3", "#F6FAF3", "#C2DAD5"])}" '
               f'opacity="{r.choice([.7, .85, .9])}"/>')
    far += an("fall", f'<g>{st}</g><g transform="translate(0 {-H})">{st}</g>', 6)
    left = ("M1160 -10 H1372 V600 L1360 690 L1338 760 L1290 826 L1262 900 L1226 1000 H1090 L1126 880 L1176 760 L1166 640 "
            "L1196 520 L1182 300Z")
    right = "M1518 -10 H1940 V1000 H1580 L1564 886 L1534 786 L1520 700 L1528 596 L1514 420Z"
    far += shadow_card(left, "#B7BCA4", "#A2A890", 3, dy=12) + shadow_card(right, "#B2B7A0", "#9FA58D", 3, dy=12)
    far += "".join(f'<path d="M{x0} {y} H{x1}" stroke="#A2A890" stroke-width="3" opacity=".5"/>'
                   for x0, x1, y in ((1180, 1372, 180), (1190, 1366, 330), (1180, 1360, 470), (1530, 1920, 250), (1524, 1920, 420), (1520, 1920, 580), (1540, 1920, 730)))
    far += canopy(1250, 520, 90, "#A9BF99", 41, hi="#BCCFAC") + canopy(1700, 470, 170, "#A3BA94", 42, hi="#B8CDA9")
    far += canopy(1810, 700, 120, "#9DB48E", 43, hi="#B2C7A2") + canopy(1330, 380, 50, "#A9BF99", 44)
    far += vine(1215, -10, 360, 46, "#86A077", "#9DB48E", 10, 5) + vine(1740, -10, 300, 47, "#86A077", "#9DB48E", 10, 5) + vine(1620, -10, 220, 48, "#86A077", "#9DB48E", 8, 4)
    far += shadow_card(bumpy(720, 40, 74, 4, x1=1000, taper=170), "#A6BC96")
    far += canopy(190, 420, 190, "#A8BE98", 45, hi="#BDD0AD")
    far += f'<path d="M140 560 Q150 470 160 410 L196 410 Q196 480 204 560Z" fill="#A89E88" opacity=".9"/>'
    # misty pool
    far += an("wave", shadow_card(wave_path(808, 6, 340, 0), f"url(#{p}pool)", dy=-5, op=.08), 9)
    far += f'<g fill="none" stroke="#EAF3EE" stroke-width="4" opacity=".7"><ellipse cx="1440" cy="838" rx="130" ry="22"/><ellipse cx="1440" cy="838" rx="200" ry="34" opacity=".6"/></g>'
    far += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#B3B8A2" stroke="#9FA58D" stroke-width="2"/>'
                   for x, y, rx, ry in ((880, 880, 44, 14), (1010, 920, 30, 10), (1730, 870, 52, 16)))
    far += an("wave", shadow_card(wave_path(872, 6, 300, 1.5), "#B3CEC6", dy=-5, op=.08), 11, 3)
    far += an("pulse", ('<g fill="#F4F8F0">'
                        '<ellipse cx="1440" cy="800" rx="230" ry="56" opacity=".6"/><ellipse cx="1440" cy="740" rx="150" ry="62" opacity=".42"/>'
                        '<ellipse cx="1420" cy="670" rx="96" ry="60" opacity=".3"/></g>'), 5)
    far += an("drift", mist(790, 24, "#F2F6EC", .38, 7), 19, 4)
    far += an("glide", parrot(60, 300, .9, "#C9887A", "#A9B98D"), 58, 8) + an("glide", parrot(60, 420, .7, "#D2B07C", "#9DB4A4"), 72, 44)
    near = shadow_card(bumpy(920, 46, 78, 6), "#8FA680", dy=-6, op=.1)
    near += an("sway", fan(30, 1000, 7, (250, 360), -80, -25, ["#8FA87F", "#A1B792", "#7F9672"], seed=51, veins=2), 7.5, 0, (30, 1000))
    near += an("sway", fan(1890, 1000, 7, (240, 350), -155, -100, ["#8FA87F", "#A1B792", "#7F9672"], seed=52, veins=2), 8.5, 3, (1890, 1000))
    near += an("sway", fan(-20, -20, 6, (280, 440), 55, 95, ["#9BB48C", "#8CA67E", "#A8BE98"], seed=53, veins=3), 9, 1, (-20, -20))
    near += an("sway", fan(1940, -20, 6, (260, 420), 85, 125, ["#9BB48C", "#8CA67E", "#A8BE98"], seed=54, veins=3), 10, 5, (1940, -20))
    return defs, [("sky", s), ("far", far), ("near", near)]


def j2_temple(p):
    defs, s = sky(p, "#C6D6CD", "#F1E4CC", "#DCE3D2")
    defs += rad(p + "glow", [(0, "#F7E4BE", .95), (.5, "#F0D9B6", .35), (1, "#F0D9B6", 0)])
    far = shadow_card(bumpy(430, 50, 90, 61), "#BBCCB6", dy=6, op=.07)
    for i, (x, h, cw) in enumerate(((150, 360, 170), (470, 300, 150), (760, 270, 140), (1000, 330, 150))):
        far += utree(x, 640, h, cw, "#B1AD98", "#B0C6A8", 70 + i, hi="#C3D5B8")
    far += shadow_card(bumpy(540, 56, 96, 62), "#A9BFA1")
    # the stepped temple
    cx, base, th = 1500, 892, 78
    widths = (800, 660, 520, 380, 250)
    for i, w in enumerate(widths):
        top = base - th * (i + 1)
        far += shadow_card(f"M{cx - w / 2} {base - th * i + 2} V{top} H{cx + w / 2} V{base - th * i + 2}Z", "#CDBF98", "#B3A580", 3, dy=12, op=.18)
        far += f'<rect x="{cx - w / 2}" y="{top}" width="{w}" height="12" fill="#DDD2AE"/>'
        far += stone_lines(cx - w / 2, top + 12, cx + w / 2, base - th * i, 2, 80 + i, "#A89F7C", 3, .75, 8)
        far += f'<path d="{bumpy(top + 14, 12, 22, 90 + i, cx - w / 2, cx + w / 2, flip=True, top=top - 6)}" fill="#9FB591"/>'
    far += (f'<path d="M{cx - 75} {base} L{cx - 40} {base - th * 5} H{cx + 40} L{cx + 75} {base}Z" fill="#DCD1AC" stroke="#B3A580" stroke-width="3"/>'
            + "".join(f'<path d="M{cx - 74 + k * 1.1:.0f} {base - k * 15:.0f} H{cx + 74 - k * 1.1:.0f}" stroke="#A89F7C" stroke-width="3"/>' for k in range(1, 26))
            + f'<path d="M{cx - 75} {base} L{cx - 40} {base - th * 5}" stroke="#B3A580" stroke-width="10"/><path d="M{cx + 75} {base} L{cx + 40} {base - th * 5}" stroke="#B3A580" stroke-width="10"/>')
    top = base - th * 5
    far += (shadow_card(f"M{cx - 78} {top} V{top - 78} H{cx + 78} V{top}Z", "#CBC6AD", "#B5AF96", 3, dy=10)
            + shadow_card(f"M{cx - 98} {top - 78} H{cx + 98} V{top - 98} H{cx - 98}Z", "#D4CFB7", "#B5AF96", 3, dy=8)
            + shadow_card(f"M{cx - 50} {top - 98} L{cx - 36} {top - 150} H{cx + 36} L{cx + 50} {top - 98}Z", "#C2BDA4", "#B5AF96", 3, dy=8)
            + f'<path d="M{cx - 26} {top} V{top - 44} Q{cx} {top - 64} {cx + 26} {top - 44} V{top}Z" fill="#8D8A78"/>'
            + an("pulse", f'<circle cx="{cx}" cy="{top - 30}" r="170" fill="url(#{p}glow)"/><path d="M{cx - 18} {top} V{top - 38} Q{cx} {top - 54} {cx + 18} {top - 38} V{top}Z" fill="#F0DDB8"/>', 4.4))
    far += canopy(cx - 380, base - th * 2 - 4, 90, "#9FB591", 95) + canopy(cx + 330, base - th - 6, 80, "#9FB591", 96)
    # vines creeping down the steps
    vs = [(cx - 300, base - th * 3, 110, 101), (cx - 190, base - th * 4, 90, 102), (cx + 215, base - th * 4, 100, 103), (cx + 290, base - th * 3, 120, 104), (cx - 340, base - th * 2, 80, 105)]
    far += an("sway", "".join(vine(x, y, L, sd, "#8FA67F", "#A3BA93", 8, 4, (36, 54)) for x, y, L, sd in vs[:3]), 6.5, 1, (cx, base - th * 4))
    far += an("sway", "".join(vine(x, y, L, sd, "#8FA67F", "#A3BA93", 8, 4, (36, 54)) for x, y, L, sd in vs[3:]), 8, 4, (cx, base - th * 3))
    far += shadow_card(bumpy(878, 44, 76, 63, x0=-80, x1=W + 80), "#9DB48E")
    far += an("drift", mist(780, 24, "#F3F2E6", .3, 64), 24) + an("glide", birdv(0, 250, 1) + birdv(48, 232, .8), 60, 6) + an("glide", birdv(0, 330, .9), 76, 38)
    far += (an("twinkle", flies(11, 7, 80, 700, 560, 840), 3.1, 0) + an("twinkle", flies(12, 7, 760, 1300, 700, 880), 4.3, 1.4)
            + an("twinkle", flies(13, 6, 1400, 1860, 520, 700), 3.7, 2.4))
    near = shadow_card(bumpy(930, 44, 70, 65), "#869F79", dy=-6, op=.1)
    near += (shadow_card("M1760 930 V850 H1890 V930Z", "#CBC6AD", "#B5AF96", 3, dy=8) + stone_lines(1760, 850, 1890, 930, 2, 110, "#B4AE95", 3, .7, 3)
             + shadow_card("M1690 930 V890 H1780 V930Z", "#C7C2A9", "#B5AF96", 3, dy=8))
    near += an("drift", mist(900, 22, "#F3F2E6", .32, 66), 30, 12)
    near += an("sway", vine(60, -10, 440, 111, "#869F79", "#9DB48E", 16, 6, (70, 100)), 8.5, 2, (60, -10))
    near += an("sway", vine(1860, -10, 400, 112, "#869F79", "#9DB48E", 16, 6, (70, 100)), 7, 5, (1860, -10))
    near += fan(40, 1000, 6, (200, 300), -75, -30, ["#8FA87F", "#9DB48E", "#7F9672"], seed=113) + fan(1540, 1000, 5, (170, 250), -140, -100, ["#8FA87F", "#9DB48E"], seed=114)
    return defs, [("sky", s), ("far", far), ("near", near)]


def j3_canopy(p):
    defs, s = sky(p, "#E4EBCB", "#CDDFBE", "#DAE7C3")
    defs += shaft_grad(p + "sh")
    far = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#F6F3D6" opacity=".75"/>'
                  for x, y, rx, ry in ((760, 110, 150, 50), (1150, 70, 200, 46), (1500, 130, 120, 40), (380, 150, 130, 44)))
    far += shadow_card(bumpy(330, 50, 90, 31), "#C5D4B4", dy=6, op=.07)
    for x, w, c in ((440, 54, "#BDB9A0"), (1010, 72, "#B9B49A"), (1440, 52, "#C0BBA2")):
        far += (f'<rect x="{x - w / 2}" y="-10" width="{w}" height="1010" fill="{c}"/>'
                + "".join(f'<path d="M{x + k * w * .22:.0f} -10 V1000" stroke="{darken(c, .12)}" stroke-width="3" opacity=".6"/>' for k in (-1, 0, 1)))
    far += shadow_card(bumpy(430, 56, 100, 32), "#B3C7A2")
    # right branch with the toucan
    br = ((1990, 330), (1800, 360), (1560, 410), (1230, 440))
    far += branch(br, 46, "#A29280") + canopy(1250, 440, 70, "#A8BE98", 33, hi="#BCCFAC")
    tx, ty = bez(br, .5)
    far += toucan(tx, ty - 21, 1.55, flip=True) + leafp(tx + 130, ty - 20, 80, 24, -35, "#9DB48E", vein="#86A077")
    # left branch with the monkey
    bl = ((-60, 440), (160, 410), (420, 480), (700, 450))
    far += branch(bl, 44, "#A29280") + canopy(720, 452, 80, "#A8BE98", 34, hi="#BCCFAC")
    mx, my = bez(bl, .55)
    far += monkey(mx, my - 18, 1.4)
    # light shafts
    far += an("pulse", light_shaft(560, 760, -520, p + "sh") + light_shaft(900, 1010, -520, p + "sh"), 6.5, 0)
    far += an("pulse", light_shaft(1280, 1500, -560, p + "sh") + light_shaft(1650, 1740, -520, p + "sh"), 8.5, 3)
    far += an("glide", toucan_fly(0, 205, 1.2), 62, 22)
    near = shadow_card(bumpy(150, 60, 110, 35, flip=True), "#A5BC95", dy=8, op=.1)
    vx = [(70, 330), (215, 300), (520, 470), (760, 420), (1040, 380), (1330, 500), (1580, 430), (1800, 370)]
    for i, (x, L) in enumerate(vx):
        near += an("sway", vine(x, 130, L, 200 + i, "#86A077", "#9DB48E", 12 + i % 3 * 3, 5, (70, 100)), 5.5 + (i * 1.3) % 4, i * 1.7, (x, 130))
    near += an("flutter", fan(-20, -20, 6, (300, 470), 55, 100, ["#9BB48C", "#8CA67E", "#A8BE98"], seed=36, veins=3), 6, 0, (-20, -20))
    near += an("flutter", fan(1940, -20, 6, (280, 440), 80, 128, ["#9BB48C", "#8CA67E", "#A8BE98"], seed=37, veins=3), 7, 2, (1940, -20))
    near += shadow_card(bumpy(930, 44, 76, 38), "#8FA680", dy=-6, op=.1)
    near += an("flutter", fan(30, 1000, 6, (230, 340), -85, -30, ["#8FA87F", "#A1B792", "#7F9672"], seed=39, veins=2), 8, 1, (30, 1000))
    near += fan(1890, 1000, 6, (220, 320), -150, -100, ["#8FA87F", "#A1B792", "#7F9672"], seed=40, veins=2)
    return defs, [("sky", s), ("far", far), ("near", near)]


def mangrove(x, base, h, s, trunk, leaf, seed, nroots=6):
    """Canopy on a trunk, with prop roots arching down into the water. Returns (roots+trunk, canopy)."""
    r = rng(seed)
    top = base - h
    roots = hi = shd = ""
    for k in range(nroots):
        side = -1 if k % 2 else 1
        reach = (60 + r.uniform(0, 110)) * s * (1 + k * .05)
        y0 = top + h * r.uniform(.35, .62)
        x0 = x + side * r.uniform(2, 14) * s
        d = (f"M{x0:.0f} {y0:.0f} C{x0 + side * reach * .5:.0f} {y0 - h * .02:.0f} {x0 + side * reach:.0f} {y0 + (base - y0) * .25:.0f} "
             f"{x0 + side * reach * 1.05:.0f} {base + 30:.0f}")
        w = max(5, (12 - k * .6) * s)
        roots += f'<path d="{d}" stroke="{trunk}" stroke-width="{w:.1f}" fill="none" stroke-linecap="round"/>'
        shd += f'<path d="{d}" stroke="{INK}" stroke-width="{w:.1f}" fill="none" stroke-linecap="round"/>'
        hi += f'<path d="{d}" transform="translate(-2 -2)" stroke="{lighten(trunk, .25)}" stroke-width="{w * .28:.1f}" fill="none" stroke-linecap="round" opacity=".6"/>'
    tr = f'<path d="M{x - 11 * s:.0f} {base + 30} L{x - 7 * s:.0f} {top + 30:.0f} L{x + 7 * s:.0f} {top + 30:.0f} L{x + 11 * s:.0f} {base + 30}Z" fill="{trunk}"/>'
    return (f'<g transform="translate(5 8)" opacity=".1">{shd}</g>' + roots + tr + hi,
            canopy(x, top + 10, 120 * s, leaf, seed + 5, hi=lighten(leaf, .14)))


def moss(x, y, L, seed, col="#B8C8AC"):
    r = rng(seed)
    out = ""
    for k in range(3):
        xx = x + (k - 1) * 22 + r.uniform(-6, 6)
        ll = L * r.uniform(.6, 1)
        d = (f"M{xx:.0f} {y} C{xx + 10:.0f} {y + ll * .3:.0f} {xx - 10:.0f} {y + ll * .6:.0f} {xx + 4:.0f} {y + ll:.0f}")
        out += (f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{r.choice([8, 10, 12])}" stroke-linecap="round" '
                f'stroke-dasharray="{r.choice([12, 16])} 6" opacity=".85"/>')
    return out


def pad(x, y, rx, col="#9DB78E", flower=False):
    out = (f'<ellipse cx="{x}" cy="{y + 4}" rx="{rx}" ry="{rx * .27:.0f}" fill="{INK}" opacity=".1"/>'
           f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * .27:.0f}" fill="{col}" stroke="{darken(col, .22)}" stroke-width="2"/>'
           f'<path d="M{x} {y} L{x + rx * .8:.0f} {y - rx * .08:.0f}" stroke="{darken(col, .22)}" stroke-width="2"/>')
    if flower:
        out += f'<circle cx="{x - rx * .25:.0f}" cy="{y - 6}" r="7" fill="#DDB9B2"/><circle cx="{x - rx * .25:.0f}" cy="{y - 7}" r="3" fill="#EFE3C8"/>'
    return out


def j4_mangrove(p):
    defs, s = sky(p, "#8FA399", "#BDC9B3", "#A5B6A4")
    defs += rad(p + "sun", [(0, "#EDEFD2", .9), (1, "#EDEFD2", 0)])
    far = an("pulse", f'<circle cx="1010" cy="400" r="300" fill="url(#{p}sun)"/>', 7) + '<circle cx="1010" cy="400" r="62" fill="#E2E7CC" opacity=".7"/>'
    far += shadow_card(bumpy(520, 50, 90, 71), "#9FB29C", dy=6, op=.07)
    mo = ["", ""]
    for i, (x, bs, h, sc) in enumerate(((620, 745, 400, 1.3), (1010, 735, 250, .8), (1450, 745, 380, 1.25), (1820, 735, 300, 1.0))):
        roots, cn = mangrove(x, bs, h, sc, "#948B77", "#98AE98", 80 + i)
        far += roots + cn
        mo[i // 2] += moss(x - 50 * sc, bs - h + 40, 190 * sc, 90 + i) + moss(x + 46 * sc, bs - h + 46, 150 * sc, 95 + i)
    far += an("sway", mo[0], 6.5, 1.3, (800, 380)) + an("sway", mo[1], 8, 3.1, (1600, 380))
    far += an("drift", mist(690, 30, "#E9EFE1", .42, 72), 25, 3)
    # water bands slide gently, lily pads ride along
    bands = [(702, "#A9BCAD"), (752, "#9FB4A6"), (804, "#96AC9E"), (858, "#8CA496")]
    pads = [[(1500, 730, 36, False), (300, 740, 30, False), (800, 725, 24, False)],
            [(640, 790, 40, True), (1220, 780, 34, False), (1640, 790, 38, True), (120, 790, 34, False)],
            [(940, 836, 44, False), (460, 845, 40, False), (1800, 840, 36, True)],
            [(260, 900, 46, True), (1330, 905, 50, False), (700, 910, 36, False)]]
    for i, (y, c) in enumerate(bands):
        far += an("wave", shadow_card(wave_path(y, 4, 300 + i * 50, i * 1.7), c, dy=-5, op=.08) + "".join(pad(a[0], a[1], a[2], flower=a[3]) for a in pads[i]), 8 + i * 1.6, i * 2)
    far += an("twinkle", flies(21, 8, 100, 900, 560, 880), 3.4, 0) + an("bob", flies(22, 8, 900, 1850, 540, 860), 7, 2)
    far += an("glide", birdv(0, 300, 1, "#6F8479") + birdv(50, 280, .8, "#6F8479"), 66, 14)
    near = shadow_card(bumpy(120, 54, 96, 76, flip=True), "#8DA48B", dy=8, op=.1)
    near += shadow_card(bumpy(940, 44, 70, 73), "#7F9673", dy=-6, op=.1)
    near += an("sway", fan(60, 1000, 9, (260, 400), -100, -45, ["#8EA583", "#9DB48E"], wr=(.05, .08), seed=150, veins=0), 7, 0, (60, 1000))
    near += fan(1860, 1000, 9, (260, 400), -135, -80, ["#8EA583", "#9DB48E"], wr=(.05, .08), seed=151, veins=0)
    near += (f'<path d="M1650 1000 C1680 880 1760 850 1800 1000" stroke="#8B8270" stroke-width="22" fill="none" stroke-linecap="round"/>'
             f'<path d="M1760 1000 C1790 900 1860 880 1900 1000" stroke="#948B77" stroke-width="18" fill="none" stroke-linecap="round"/>')
    near += an("sway", moss(120, 90, 330, 160) + moss(300, 100, 260, 161) + moss(760, 110, 200, 164) + moss(1250, 100, 240, 165) + moss(1560, 100, 300, 162) + moss(1790, 90, 380, 163), 7.5, 1, (900, 90))
    near += an("drift", mist(860, 26, "#E9EFE1", .3, 74), 32, 9)
    return defs, [("sky", s), ("far", far), ("near", near)]


def bamboo(x, top, bot, w, col, seed, ring_gap=150, leaves=3, leafc="#A9C096"):
    r = rng(seed)
    out = (f'<rect x="{x - w / 2:.0f}" y="{top}" width="{w}" height="{bot - top}" fill="{col}"/>'
           f'<rect x="{x - w / 2:.0f}" y="{top}" width="{w * .26:.0f}" height="{bot - top}" fill="{lighten(col, .3)}" opacity=".7"/>'
           f'<rect x="{x + w * .26:.0f}" y="{top}" width="{w * .24:.0f}" height="{bot - top}" fill="{darken(col, .14)}" opacity=".45"/>')
    y = bot - r.uniform(30, ring_gap)
    ys = []
    while y > top:
        out += f'<rect x="{x - w / 2 - 3:.0f}" y="{y:.0f}" width="{w + 6:.0f}" height="{max(6, w * .3):.0f}" rx="{max(3, w * .15):.0f}" fill="{darken(col, .2)}"/>'
        ys.append(y)
        y -= ring_gap * r.uniform(.8, 1.15)
    ys = [yy for yy in ys if 90 < yy < 600]
    r.shuffle(ys)
    for yy in ys[:leaves]:
        sd = 1 if r.random() < .5 else -1
        for k in range(4):
            a = (-30 + k * 22) if sd > 0 else (210 - k * 22)
            out += leafp(x, yy, r.uniform(70, 110), 14, a, leafc, vein=darken(leafc, .2))
    return out


def lantern(x, y):
    st, ed = "#C5C2B0", "#9E9C8B"
    out = f'<ellipse cx="{x}" cy="{y + 4}" rx="80" ry="12" fill="{INK}" opacity=".12"/>'
    out += shadow_card(f"M{x - 56} {y} V{y - 20} H{x + 56} V{y}Z", st, ed, 3, dy=6)
    out += shadow_card(f"M{x - 18} {y - 20} V{y - 110} H{x + 18} V{y - 20}Z", st, ed, 3, dy=6)
    out += shadow_card(f"M{x - 52} {y - 110} V{y - 126} H{x + 52} V{y - 110}Z", st, ed, 3, dy=6)
    out += shadow_card(f"M{x - 36} {y - 126} V{y - 190} H{x + 36} V{y - 126}Z", st, ed, 3, dy=6)
    out += an("pulse", f'<circle cx="{x}" cy="{y - 158}" r="86" fill="#F7E9C4" opacity=".4"/><rect x="{x - 15}" y="{y - 178}" width="30" height="40" rx="4" fill="#F5E5BC"/>', 3.6)
    out += shadow_card(f"M{x - 92} {y - 190} L{x - 40} {y - 232} Q{x} {y - 244} {x + 40} {y - 232} L{x + 92} {y - 190}Z", "#BDBAA8", ed, 3, dy=6)
    out += f'<circle cx="{x}" cy="{y - 250}" r="13" fill="{st}" stroke="{ed}" stroke-width="3"/>'
    out += f'<ellipse cx="{x - 20}" cy="{y - 6}" rx="22" ry="7" fill="#9DB48E" opacity=".8"/><ellipse cx="{x + 30}" cy="{y - 128}" rx="20" ry="6" fill="#9DB48E" opacity=".8"/>'
    return out


def j5_bamboo(p):
    defs, s = sky(p, "#E8EED3", "#F3F1DC", "#EFF1D9")
    defs += shaft_grad(p + "sh", "#FFF8D6", .5)
    far = shadow_card(bumpy(560, 70, 120, 81), "#D3E0C4", dy=6, op=.06)
    fs = "".join(bamboo(x, -10, 900, 14, "#CCDBBC", 100 + i, 120, 2, "#C3D4B4") for i, x in enumerate(range(30, 1920, 105)))
    far += an("sway", fs, 11, 2, (960, 900))
    far += an("drift", mist(520, 34, "#F4F6E6", .5, 82), 26)
    far += shadow_card(bumpy(780, 80, 130, 83), "#BDD0A7", dy=6, op=.08)
    far += an("pulse", light_shaft(520, 700, -420, p + "sh") + light_shaft(1260, 1450, -420, p + "sh"), 7, 1)
    mid = (70, 470, 640, 900, 1010, 1330, 1480, 1790)
    groups = [mid[:3], mid[3:6], mid[6:]]
    for gi, g in enumerate(groups):
        far += an("flutter", "".join(bamboo(x, -10, 960, 26, "#B2C99E" if i % 2 else "#A9C296", 200 + gi * 10 + i, 150, 2) for i, x in enumerate(g)),
                  7 + gi * 1.3, gi * 2.2, (round(sum(g) / len(g)), 960))
    far += an("drift", mist(700, 30, "#F4F6E6", .42, 84), 33, 14)
    far += '<g transform="translate(780 905) scale(1.3) translate(-780 -905)">' + lantern(780, 905) + '</g>'
    far += shadow_card(bumpy(890, 40, 70, 85), "#B0C79B", dy=-4, op=.08)
    far += an("wave", shadow_card(wave_path(910, 5, 420, 0), "#C0D6CE", dy=-4, op=.08), 10)
    far += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#B5B8A8" stroke="#9FA290" stroke-width="2"/>' for x, y, rx, ry in ((560, 935, 40, 12), (1330, 945, 52, 14), (1780, 930, 36, 11)))
    near = shadow_card(bumpy(950, 40, 66, 86), "#9DB78A", dy=-6, op=.1)
    for x, gi in ((120, 0), (1820, 1)):
        near += an("flutter", bamboo(x, -10, 1000, 54, "#97B186", 300 + gi, 190, 3, "#A0BA8C"), 8 + gi * 2, gi * 3, (x, 1000))
    near += leaves_fall(91, 13, ["#C5CF98", "#A4BC8C", "#B7C98E"], 26)
    near += an("sway", fan(1900, 1000, 5, (200, 290), -150, -105, ["#8FA87F", "#A1B792"], seed=92, veins=2), 8, 2, (1900, 1000))
    return defs, [("sky", s), ("far", far), ("near", near)]


def leaves_fall(seed, n, cols, dur, delay=0):
    r = rng(seed)
    one = ""
    for i in range(n):
        x, y, L = r.randint(40, W - 40), r.randint(0, H), r.uniform(26, 44)
        one += leafp(x, y, L, L * .32, r.randint(0, 359), cols[i % len(cols)])
    return an("fall", an("wave", f'<g>{one}</g><g transform="translate(0 {-H})">{one}</g>', 4.6, delay), dur, delay)


# ================================================================ VOLCANO

def v1_volcano(p):
    defs, s = sky(p, "#B9A7AE", "#E6CBC0", "#D3B9B6")
    defs += rad(p + "crater", [(0, "#F2C9B4", .95), (.5, "#E3A794", .4), (1, "#E3A794", 0)])
    far = an("drift", cloud(300, 250, 1.3, "#D7C2C2"), 32) + an("drift", cloud(1780, 340, .9, "#D7C2C2"), 38, 14) + an("drift", cloud(700, 160, .8, "#D7C2C2"), 44, 22)
    far += shadow_card(ridge(660, 130, 111), "#B8A3A5", dy=8, op=.08) + shadow_card(ridge(760, 90, 112, 150), "#A89395", dy=8, op=.1)
    cone = "M640 940 C880 900 1100 640 1235 415 Q1320 452 1405 415 C1540 640 1740 900 1990 940Z"
    far += shadow_card(cone, "#946F6B", "#7F6360", 3, dy=14, op=.14)
    far += f'<path d="M1320 430 L1405 415 C1540 640 1740 900 1990 940 L1320 940Z" fill="#6E5A59" opacity=".2"/>'
    far += "".join(f'<path d="{d}" fill="none" stroke="#7C6666" stroke-width="3" opacity=".3"/>' for d in
                   ("M1000 700 Q1160 640 1330 690 T1620 720", "M880 800 Q1100 740 1330 790 T1760 830", "M1180 560 Q1260 530 1330 556 T1470 570"))
    far += f'<ellipse cx="1320" cy="414" rx="88" ry="22" fill="#74605F"/>'
    far += an("pulse", f'<ellipse cx="1320" cy="416" rx="70" ry="14" fill="#E7B49F"/><circle cx="1320" cy="400" r="320" fill="url(#{p}crater)"/>', 5.5)
    lava = ("M1262 424 C1246 520 1204 560 1182 640 S1124 780 1062 930", "M1344 428 C1362 520 1420 600 1442 700 S1522 830 1604 935", "M1304 430 C1296 560 1340 650 1306 790")
    ls = "".join(f'<path d="{d}" fill="none" stroke="#B15F50" stroke-width="{w + 10}" stroke-linecap="round" opacity=".9"/>'
                 f'<path d="{d}" fill="none" stroke="#DE9C8B" stroke-width="{w - 4}" stroke-linecap="round" opacity=".9"/>' for d, w in zip(lava, (16, 16, 20)))
    far += an("pulse", ls, 4.2, 1)
    far += an("pulse", '<path d="M1182 640 C1160 720 1120 760 1062 930 M1442 700 C1470 780 1520 830 1604 935" fill="none" stroke="#F0C6B6" stroke-width="5" stroke-linecap="round" opacity=".6"/>', 3.1, 2)
    # ash plume
    pl = [(1320, 345, 40), (1330, 292, 52), (1312, 236, 68), (1345, 170, 84), (1300, 112, 98), (1205, 112, 78), (1415, 100, 90), (1488, 124, 58)]
    sh = "".join(f'<circle cx="{x + 14}" cy="{y + 12}" r="{r_}" fill="#9D8A8F"/>' for x, y, r_ in pl)
    fi = "".join(f'<circle cx="{x}" cy="{y}" r="{r_}" fill="#C4B2B2"/>' for x, y, r_ in pl)
    hi = "".join(f'<circle cx="{x - r_ * .25:.0f}" cy="{y - r_ * .25:.0f}" r="{r_ * .55:.0f}" fill="#D6C7C4"/>' for x, y, r_ in pl)
    far += an("drift", f'<g opacity=".95">{sh}{fi}</g>' + an("pulse", hi, 5.5, 1), 22, 5)
    far += shadow_card(ridge(870, 70, 113, 160), "#887272", dy=-6, op=.12)
    near = shadow_card(ridge(930, 48, 114, 190), "#7F6B6A", dy=-6, op=.14)
    near += an("pulse", zig(300, 940, 1, 3, 22, 18) + zig(820, 950, 2, 3, 22, 18) + zig(1700, 945, 3, 3, 22, 16), 4.4)
    near += embers(121, 18, 700, 1900, 17, 0) + embers(122, 14, 900, 1800, 12, 5, (1.5, 3), .65)
    return defs, [("sky", s), ("far", far), ("near", near)]


def ribbon(y0, y1, amp, wl, ph, x0=-40, x1=W + 40, step=16):
    top = [(x, y0 + amp * math.sin(x / wl * 2 * math.pi + ph)) for x in range(x0, x1 + 1, step)]
    bot = [(x, y1 + amp * 1.3 * math.sin(x / (wl * 1.15) * 2 * math.pi + ph + 1)) for x in range(x1, x0 - 1, -step)]
    return "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in top + bot) + "Z"


def stalagmite(x, base, h, w, fill):
    return shadow_card(f"M{x - w} {base} L{x - w * .3:.0f} {base - h * .6:.0f} L{x:.0f} {base - h} L{x + w * .35:.0f} {base - h * .55:.0f} L{x + w} {base}Z", fill, dy=6, op=.14)


def v2_lava_cave(p):
    defs, s = sky(p, "#8E7B73", "#A89288", "#9A857B")
    defs += rad(p + "glow", [(0, "#EBC4AE", .8), (1, "#EBC4AE", 0)], .5, .5, .5)
    defs += lin(p + "refl", [(0, "#E7B6A2"), (1, "#E7B6A2")])
    defs = defs.replace(f'<stop offset="1" stop-color="#E7B6A2"/>', f'<stop offset="1" stop-color="#E7B6A2" stop-opacity="0"/>').replace(f'<stop offset="0" stop-color="#E7B6A2"/>', f'<stop offset="0" stop-color="#E7B6A2" stop-opacity=".5"/>')
    far = shadow_card(ridge(580, 130, 131, 150), "#9C8981", dy=8, op=.08)
    # a lit cavern opening far behind: nested arches
    far += shadow_card("M690 700 V470 Q690 290 960 290 Q1230 290 1230 470 V700Z", "#7F6D66", "#6F5F5A", 3, dy=8)
    far += f'<path d="M730 700 V474 Q730 336 960 336 Q1190 336 1190 474 V700Z" fill="#D9AC98"/>'
    far += an("pulse", f'<ellipse cx="960" cy="560" rx="620" ry="380" fill="url(#{p}glow)"/><path d="M780 700 V484 Q780 380 960 380 Q1140 380 1140 484 V700Z" fill="#EBC4AE" opacity=".75"/>', 6)
    far += '<path d="M770 392 L790 470 L806 392Z M930 360 L944 430 L958 360Z M1040 366 L1054 400 L1066 366Z M1110 392 L1122 450 L1136 392Z" fill="#B58F80" opacity=".6"/>'
    far += shadow_card(ridge(660, 80, 132, 170), "#907D75", dy=8, op=.1)
    far += shadow_card("M-20 -20 H330 L360 300 L310 460 L340 640 L260 760 L-20 780Z", "#806E67", "#6F5F5A", 3, dy=10)
    far += shadow_card("M1600 -20 H1940 V780 L1700 760 L1660 620 L1700 440 L1620 300Z", "#806E67", "#6F5F5A", 3, dy=10)
    d1, _ = stalac(133, 90, 100, 1850, 14, 70, 190, 22, 40)
    far += shadow_card(d1, "#8C7A73", dy=10, op=.12)
    d2, tips = stalac(134, 40, 150, 1800, 8, 110, 310, 40, 70)
    far += shadow_card(d2, "#76655F", dy=12, op=.14)
    # the slow lava river: dark crust banks, rose-peach flow, hot core
    far += shadow_card(ribbon(606, 706, 14, 760, 0), "#8A6D63", dy=4, op=.1)
    far += an("wave", f'<path d="{ribbon(620, 694, 10, 560, .5)}" fill="#C98676"/>', 8, 0)
    far += an("wave", f'<path d="{ribbon(640, 676, 8, 440, 1.5)}" fill="#DEA391"/>', 6.5, 2)
    far += an("pulse", f'<path d="{ribbon(654, 664, 6, 380, 2.4)}" fill="#F1CBB9" opacity=".85"/>', 4.2)
    far += an("pulse", '<g fill="none" stroke="#F0CCBA" stroke-width="4" stroke-linecap="round" opacity=".7"><path d="M200 640 q50 -8 110 0"/><path d="M720 652 q60 -9 130 0"/><path d="M1250 636 q50 -8 110 0"/><path d="M1650 650 q50 -8 100 0"/></g>', 5.3, 1)
    far += "".join(an("fall", f'<path d="M{x} {ty + 6:.0f} q-6 12 0 18 q6 -6 0 -18Z" fill="#E2D2C8" opacity=".85"/>', 7 + i * 1.8, i * 2.6)
                   for i, (x, ty) in enumerate((tips[1], tips[3], tips[5])))
    near = f'<rect x="0" y="690" width="{W}" height="140" fill="url(#{p}refl)"/>'
    near += shadow_card("M-20 730 Q300 700 640 722 T1300 716 T1940 722 V1000 H-20Z", "#A38E80", "#8D7A6D", 3, dy=-8, op=.12)
    near += f'<path d="M-20 740 Q300 710 640 732 T1300 726 T1940 732" fill="none" stroke="#BDA899" stroke-width="6" opacity=".7"/>'
    near += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" opacity=".7"/>' for x, y, rx, ry, c in
                    ((560, 830, 34, 9, "#8D7A6D"), (820, 900, 50, 12, "#B7A293"), (1010, 840, 28, 8, "#8D7A6D"), (1480, 880, 44, 11, "#B7A293"), (1760, 830, 36, 9, "#8D7A6D")))
    near += an("pulse", zig(560, 790, 4, 5, 22, 36, "#DDA591", 3, .6) + zig(1000, 770, 5, 5, 22, 40, "#DDA591", 3, .6) + zig(1450, 800, 6, 4, 22, 30, "#DDA591", 3, .6)
              + zig(860, 880, 7, 3, 20, 22, "#DDA591", 3, .6), 5)
    near += shadow_card("M-20 860 Q120 800 250 850 Q300 900 360 1000 H-20Z", "#85746C", dy=-6, op=.14)
    near += shadow_card("M1560 1000 Q1620 880 1760 860 Q1860 850 1940 880 V1000Z", "#85746C", dy=-6, op=.14)
    near += stalagmite(70, 900, 150, 44, "#7F6D66") + stalagmite(140, 920, 90, 30, "#85746C") + stalagmite(1850, 910, 170, 48, "#7F6D66") + stalagmite(1770, 930, 100, 30, "#85746C")
    near += embers(136, 16, 100, 1850, 16, 2) + embers(137, 12, 300, 1700, 11, 6, (1.5, 3), .65)
    return defs, [("sky", s), ("far", far), ("near", near)]


def deadtree(x, y, h, seed, col="#8C7C79"):
    r = rng(seed)
    segs = []

    def br(x, y, a, L, w, d):
        x2, y2 = x + L * math.sin(a), y - L * math.cos(a)
        cx, cy = (x + x2) / 2 + r.uniform(-.18, .18) * L, (y + y2) / 2
        segs.append(f'<path d="M{x:.0f} {y:.0f} Q{cx:.0f} {cy:.0f} {x2:.0f} {y2:.0f}" stroke-width="{w:.1f}"/>')
        if d > 0:
            for _ in range(2 if r.random() < .8 else 3):
                br(x2, y2, a + r.uniform(-.95, .95), L * r.uniform(.62, .78), w * .68, d - 1)
    br(x, y, r.uniform(-.12, .12), h * .34, max(8, h * .045), 4)
    body = "".join(segs)
    return (f'<g fill="none" stroke="{INK}" stroke-linecap="round" opacity=".1" transform="translate(9 8)">{body}</g>'
            f'<g fill="none" stroke="{col}" stroke-linecap="round">{body}</g>')


def v3_ash_plains(p):
    defs, s = sky(p, "#A98E92", "#DDC3B8", "#C9A9A6")
    defs += rad(p + "sun", [(0, "#E9B7A8", .95), (.45, "#E0A596", .4), (1, "#E0A596", 0)])
    defs += rad(p + "flash", [(0, "#F2DAD2", .7), (1, "#F2DAD2", 0)])
    far = an("pulse", f'<circle cx="640" cy="560" r="560" fill="url(#{p}sun)"/>', 7.5) + '<circle cx="640" cy="560" r="86" fill="#E3B1A3" opacity=".8"/>'
    far += an("drift", cloud(420, 190, 1.5, "#B79DA0"), 36) + an("drift", cloud(1500, 150, 1.7, "#B09599"), 42, 14) + an("drift", cloud(1000, 280, 1.1, "#BBA2A4"), 50, 28)
    far += an("pulse", f'<ellipse cx="1620" cy="280" rx="180" ry="90" fill="url(#{p}flash)"/><path d="M1642 196 L1620 262 L1644 268 L1610 350" fill="none" stroke="#F4E2DB" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" opacity=".5"/>', 3.8, 1.5)
    far += shadow_card("M880 760 L1000 600 L1052 560 Q1100 540 1132 566 L1180 604 L1330 760Z", "#A58C90", dy=8, op=.08)
    far += an("pulse", '<ellipse cx="1092" cy="560" rx="38" ry="9" fill="#E3A99A"/>', 4.5)
    far += an("drift", '<g fill="#BCA5A8" opacity=".85"><circle cx="1092" cy="520" r="30"/><circle cx="1100" cy="470" r="40"/><circle cx="1086" cy="410" r="52"/><circle cx="1120" cy="340" r="62"/><circle cx="1080" cy="270" r="70"/></g>', 20, 4)
    far += shadow_card(ridge(770, 70, 141, 150), "#B49C9F", dy=8, op=.08)
    far += deadtree(880, 800, 250, 142, "#9A8886") + deadtree(1300, 800, 210, 143, "#9A8886")
    far += shadow_card(wave_path(800, 8, 700, .5, bottom=1000), "#CABFBB", "#B5A7A4", 3, dy=-6, op=.08)
    # cracks on the far plain
    r = rng(144)
    far += "".join(f'<path d="M{x} {y} l{r.randint(-60, 60)} {r.randint(4, 14)} l{r.randint(-60, 60)} {r.randint(4, 14)}" fill="none" stroke="#B3A5A3" stroke-width="3" stroke-linecap="round"/>'
                   for x, y in [(r.randint(0, 1900), r.randint(830, 900)) for _ in range(16)])
    far += deadtree(560, 830, 380, 145) + deadtree(1790, 840, 400, 146) + deadtree(90, 850, 330, 147)
    # ruined arch
    st, ed = "#C9C3BB", "#A9A099"
    far += (shadow_card("M1340 884 V570 H1410 V884Z", st, ed, 3, dy=10) + shadow_card("M1550 884 V656 L1572 640 L1590 660 L1620 648 V884Z", st, ed, 3, dy=10)
            + f'<path d="M1375 580 A105 105 0 0 1 1500 477" stroke="{ed}" stroke-width="70" fill="none"/><path d="M1375 580 A105 105 0 0 1 1500 477" stroke="{st}" stroke-width="62" fill="none"/>'
            + f'<path d="M1375 580 A105 105 0 0 1 1500 477" stroke="{ed}" stroke-width="3" stroke-dasharray="3 40" fill="none"/>'
            + f'<path d="M1340 620 H1410 M1340 700 H1410 M1340 780 H1410 M1550 710 H1620 M1550 790 H1620" stroke="{ed}" stroke-width="3" opacity=".7"/>'
            + shadow_card("M1690 884 l14 -26 l42 -6 l16 30Z", st, ed, 2, dy=6) + shadow_card("M1480 886 l10 -18 l30 -4 l10 22Z", st, ed, 2, dy=6))
    near = shadow_card(wave_path(895, 6, 520, 1.2, bottom=1000), "#D4CBC6", "#BDB0AC", 3, dy=-6, op=.1)
    r = rng(148)
    cr = ""
    for _ in range(14):
        x, y = r.randint(0, 1900), r.randint(910, 965)
        cr += f'<path d="M{x} {y} l{r.randint(-90, 90)} {r.randint(5, 18)} l{r.randint(-90, 90)} {r.randint(-6, 16)}" fill="none" stroke="#B3A5A3" stroke-width="4" stroke-linecap="round"/>'
    near += cr

    def flakes(sd, n, rr):
        rg = rng(sd)
        return "".join(f'<ellipse cx="{rg.randint(0, W)}" cy="{rg.randint(0, H)}" rx="{rr * rg.uniform(1, 1.6):.1f}" ry="{rr * rg.uniform(.6, .9):.1f}" '
                       f'transform="rotate({rg.randint(0, 180)} 0 0)" fill="{rg.choice(["#EFE9E5", "#DDD3CF"])}" opacity=".78"/>' for _ in range(n))
    for i, (sd, n, rr, dur) in enumerate(((151, 26, 3, 30), (152, 20, 4.2, 20), (153, 14, 5.4, 14))):
        one_a = flakes(sd, n, rr)
        near += an("fall", f'<g>{one_a}</g><g transform="translate(0 {-H})">{one_a}</g>', dur, i * 5)
    return defs, [("sky", s), ("far", far), ("near", near)]


def spire(x, base, h, w, fill, seed, edge=None):
    d = (f"M{x - w * .6:.0f} {base} L{x - w * .36:.0f} {base - h * .5:.0f} L{x - w * .26:.0f} {base - h * .8:.0f} L{x - w * .56:.0f} {base - h * .86:.0f} "
         f"Q{x:.0f} {base - h * 1.06:.0f} {x + w * .56:.0f} {base - h * .86:.0f} L{x + w * .26:.0f} {base - h * .8:.0f} L{x + w * .36:.0f} {base - h * .5:.0f} L{x + w * .6:.0f} {base}Z")
    r = rng(seed)
    out = shadow_card(d, fill, edge, 3, dy=10, op=.12)
    out += f'<path d="M{x + w * .12:.0f} {base - h * .9:.0f} L{x + w * .26:.0f} {base - h * .8:.0f} L{x + w * .36:.0f} {base - h * .5:.0f} L{x + w * .6:.0f} {base} L{x + w * .15:.0f} {base}Z" fill="{INK}" opacity=".06"/>'
    for i in range(1, 6):
        yy = base - h * (.12 + i * .13)
        out += f'<path d="M{x - w * .3:.0f} {yy:.0f} q{w * .3:.0f} {r.uniform(-6, 8):.0f} {w * .6:.0f} 0" stroke="{darken(fill, .14)}" stroke-width="3" fill="none" opacity=".5"/>'
    return out


def hot_pool(cx, cy, rx, ry, water, light, rim="#EADFCE"):
    return (f'<ellipse cx="{cx}" cy="{cy + 8}" rx="{rx + 16}" ry="{ry + 8}" fill="{INK}" opacity=".1"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx + 16}" ry="{ry + 8}" fill="{rim}" stroke="{darken(rim, .15)}" stroke-width="3"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{water}"/>'
            f'<ellipse cx="{cx - rx * .1:.0f}" cy="{cy - ry * .1:.0f}" rx="{rx * .62:.0f}" ry="{ry * .5:.0f}" fill="{light}" opacity=".85"/>')


def terrace(cx, top, tiers, w0, cols, seed):
    out = ""
    rim, face = "#EBE0D0", "#E1D4C2"
    for i in range(tiers - 1, -1, -1):
        rx = w0 + i * 70
        y = top + i * 40
        water, light = cols[i % len(cols)]
        out += (f'<path d="M{cx - rx} {y} V{y + 44} A{rx} {rx * .17:.0f} 0 0 0 {cx + rx} {y + 44} V{y}Z" fill="{face}" stroke="{darken(face, .14)}" stroke-width="3"/>'
                f'<path d="M{cx - rx + 30} {y + 14} q30 22 60 6 M{cx + 40} {y + 30} q40 10 80 -6" stroke="{darken(face, .12)}" stroke-width="3" fill="none" opacity=".6"/>'
                + hot_pool(cx, y, rx - 16, rx * .17 - 8, water, light, rim))
    return out


def steam(x, y, h, w, seed, col="#F6F1EB", shade="#E2DAD6"):
    r = rng(seed)
    n = 22
    pts = []
    for i in range(n):
        t = i / (n - 1)
        pts.append((x + math.sin(t * 4 + seed) * 12 * t + r.uniform(-4, 4), y - h * t * .82, w * (.55 + .5 * t + 1.1 * t * t) + r.uniform(-3, 3)))
    cap = [(x + dx * w, y - h * .86 - dy * w, w * rr) for dx, dy, rr in ((-1.7, 0, 1.2), (-.8, .5, 1.5), (.2, .8, 1.7), (1.1, .4, 1.4), (1.8, -.1, 1.1), (0, -.1, 1.5))]
    sh = "".join(f'<circle cx="{a + 9:.0f}" cy="{b + 9:.0f}" r="{c:.0f}"/>' for a, b, c in pts + cap)
    fi = "".join(f'<circle cx="{a:.0f}" cy="{b:.0f}" r="{c:.0f}"/>' for a, b, c in pts + cap)
    hi = "".join(f'<circle cx="{a - c * .25:.0f}" cy="{b - c * .25:.0f}" r="{c * .55:.0f}"/>' for a, b, c in cap)
    return f'<g fill="{shade}">{sh}</g><g fill="{col}">{fi}</g><g fill="#FFFFFF" opacity=".55">{hi}</g>'


def v4_geysers(p):
    defs, s = sky(p, "#C9D4D8", "#F1E2D3", "#E3DDD8")
    far = an("drift", cloud(360, 230, 1.3, "#F6F0EA"), 34) + an("drift", cloud(1100, 150, 1.0, "#F6F0EA"), 40, 12) + an("drift", cloud(1700, 270, 1.2, "#F6F0EA"), 38, 22)
    far += shadow_card(ridge(640, 150, 161, 170), "#D2C2BB", dy=8, op=.07) + shadow_card(ridge(740, 100, 162, 150), "#C6B4AE", dy=8, op=.08)
    for x, b, h, w, c, sd in ((660, 760, 200, 80, "#D3C3BB", 163), (1000, 770, 170, 70, "#D3C3BB", 164), (170, 800, 440, 120, "#CDB9AE", 165),
                              (320, 810, 320, 100, "#C8B3A9", 166), (1790, 800, 380, 110, "#CDB9AE", 167), (1650, 810, 290, 96, "#C8B3A9", 168)):
        far += spire(x, b, h, w, c, sd)
    far += shadow_card("M560 900 Q680 790 780 780 Q880 790 1000 900Z", "#D8C9BA", dy=8, op=.1)
    far += shadow_card("M1280 900 Q1400 780 1500 770 Q1620 780 1720 900Z", "#D8C9BA", dy=8, op=.1)
    far += terrace(430, 810, 3, 150, [("#9BC7BD", "#B8DAD0"), ("#E0CC9C", "#EBDDB4"), ("#E0B3AE", "#EBCBC6")], 169)
    far += terrace(1480, 800, 3, 130, [("#E0B3AE", "#EBCBC6"), ("#9BC7BD", "#B8DAD0"), ("#E0CC9C", "#EBDDB4")], 170)
    far += an("twinkle", '<g fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" opacity=".85"><path d="M360 790 q20 -5 44 0"/><path d="M470 836 q22 -5 46 0"/><path d="M1420 780 q20 -5 44 0"/><path d="M1540 826 q22 -5 46 0"/></g>', 2.6, 0)
    far += an("bob", steam(780, 790, 400, 30, 1), 6, 0) + an("bob", steam(1500, 780, 460, 32, 3), 7.5, 3)
    far += an("pulse", '<ellipse cx="780" cy="420" rx="110" ry="50" fill="#FBF8F3" opacity=".6"/>', 4.5, 1) + an("pulse", '<ellipse cx="1500" cy="340" rx="120" ry="52" fill="#FBF8F3" opacity=".6"/>', 5.5, 2)

    def wisps():
        rg = rng(171)
        return "".join(f'<circle cx="{rg.choice([rg.randint(755, 805), rg.randint(1475, 1525)])}" cy="{rg.randint(0, H)}" r="{rg.randint(10, 18)}" fill="#F9F6F1" opacity=".3"/>' for _ in range(12))
    far += fall_layer(wisps, 15, 0, rev=True)
    far += an("drift", mist(700, 24, "#F6F0EA", .32, 172), 26, 6)
    near = shadow_card(wave_path(922, 8, 360, .4, bottom=1010), "#E6D8C8", "#CDBBA8", 3, dy=-6, op=.1)
    near += hot_pool(180, 950, 120, 20, "#9BC7BD", "#B8DAD0") + hot_pool(640, 960, 100, 16, "#E0CC9C", "#EBDDB4") + hot_pool(960, 958, 110, 18, "#E0B3AE", "#EBCBC6")
    near += hot_pool(1420, 960, 100, 16, "#A9C4D4", "#C4D8E2") + hot_pool(1800, 952, 120, 20, "#9BC7BD", "#B8DAD0")
    near += an("twinkle", '<g fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" opacity=".85"><path d="M130 946 q18 -4 40 0"/><path d="M610 958 q16 -4 34 0"/><path d="M930 954 q18 -4 40 0"/></g>', 2.9, .6)
    near += an("twinkle", '<g fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" opacity=".85"><path d="M1390 958 q16 -4 34 0"/><path d="M1770 948 q18 -4 40 0"/><path d="M210 960 q14 -3 30 0"/></g>', 3.4, 1.8)
    return defs, [("sky", s), ("far", far), ("near", near)]


def v5_fire_temple(p):
    defs, s = sky(p, "#8C7C76", "#A8968B", "#9A8A81")
    defs += rad(p + "gate", [(0, "#EFC9B4", 1), (.6, "#E3B09E", .85), (1, "#C99C8B", .7)])
    defs += rad(p + "halo", [(0, "#EDC1AB", .6), (1, "#EDC1AB", 0)])
    far = shadow_card(ridge(520, 120, 181, 160), "#968379", dy=8, op=.08)
    far += "".join(shadow_card(f"M{x - 28} 880 V230 H{x + 28} V880Z", "#A39489", dy=8, op=.08) + f'<rect x="{x - 40}" y="206" width="80" height="28" fill="#A99A8F"/>' for x in (330, 1650))
    gx, gy, R = 990, 400, 232
    far += f'<ellipse cx="{gx}" cy="{gy + 12}" rx="{R + 36}" ry="{R + 36}" fill="{INK}" opacity=".12"/>'
    far += f'<circle cx="{gx}" cy="{gy}" r="{R + 30}" fill="#B3A495" stroke="#968779" stroke-width="4"/>'
    far += f'<circle cx="{gx}" cy="{gy}" r="{R - 26}" fill="#9F8F82"/>'
    far += an("pulse", f'<circle cx="{gx}" cy="{gy}" r="{R - 34}" fill="url(#{p}gate)"/>', 4.8)
    far += "".join(f'<path d="M{gx + (R - 18) * math.cos(a):.0f} {gy + (R - 18) * math.sin(a):.0f} L{gx + (R + 24) * math.cos(a):.0f} {gy + (R + 24) * math.sin(a):.0f}" stroke="#968779" stroke-width="7" stroke-linecap="round"/>'
                   for a in [i * math.pi / 12 for i in range(24)])
    far += "".join(f'<path d="M{gx + 40 * math.cos(a):.0f} {gy + 40 * math.sin(a):.0f} L{gx + 150 * math.cos(a):.0f} {gy + 150 * math.sin(a):.0f}" stroke="#D9AE9B" stroke-width="3" opacity=".5"/>'
                   for a in [i * math.pi / 6 for i in range(12)])
    far += f'<circle cx="{gx}" cy="{gy}" r="34" fill="#F2D7C6" opacity=".6"/>'
    # platform and carved steps
    far += shadow_card("M560 905 V650 H1420 V905Z", "#B0A08F", "#8F8072", 3, dy=10)
    far += stone_lines(560, 650, 1420, 760, 2, 182, "#8F8072", 3, .55, 12)
    far += shadow_card("M700 905 L760 790 H1220 L1280 905Z", "#B3A596", "#8F8072", 3, dy=8)
    far += "".join(f'<path d="M{745 - k * 8} {790 + k * 19} H{1235 + k * 8}" stroke="#8F8072" stroke-width="3" opacity=".7"/>' for k in range(1, 6))
    # columns, lintel, banners
    for x, w in ((470, 96), (1500, 96)):
        far += shadow_card(f"M{x - w / 2} 880 V190 H{x + w / 2} V880Z", "#B1A294", "#968779", 3, dy=12)
        far += "".join(f'<path d="M{x + k * w * .24:.0f} 200 V870" stroke="#968779" stroke-width="3" opacity=".6"/>' for k in (-1, 0, 1))
        far += shadow_card(f"M{x - w * .72:.0f} 190 V150 H{x + w * .72:.0f} V190Z", "#B8A99A", "#968779", 3, dy=8) + shadow_card(f"M{x - w * .7:.0f} 905 V870 H{x + w * .7:.0f} V905Z", "#B8A99A", "#968779", 3, dy=8)
    far += shadow_card("M400 150 V96 H1570 V150Z", "#B8A99A", "#968779", 3, dy=10)
    for i, (bx, dur, dl) in enumerate(((730, 5.5, 0), (1250, 6.5, 2.4))):
        far += an("sway", (f'<path d="M{bx - 42} 150 H{bx + 42} V330 L{bx} 372 L{bx - 42} 330Z" fill="#B98A7C" stroke="#9C6F63" stroke-width="3"/>'
                           f'<circle cx="{bx}" cy="236" r="22" fill="#E8D4C0" opacity=".85"/><path d="M{bx - 42} 168 H{bx + 42}" stroke="#E8D4C0" stroke-width="5" opacity=".7"/>'), dur, dl, (bx, 150))
    for x in (650, 1340):
        far += an("pulse", f'<circle cx="{x}" cy="700" r="210" fill="url(#{p}halo)"/>', 3.6 + x % 3, x % 4)
        far += (shadow_card(f"M{x - 50} 898 V882 H{x + 50} V898Z", "#B8A99A", "#968779", 3, dy=4)
                + shadow_card(f"M{x - 26} 882 L{x - 18} 800 H{x + 18} L{x + 26} 882Z", "#B1A294", "#968779", 3, dy=6)
                + shadow_card(f"M{x - 76} 768 Q{x} 836 {x + 76} 768Z", "#A79788", "#8F8072", 3, dy=6) + shadow_card(f"M{x - 84} 768 H{x + 84} V750 H{x - 84}Z", "#B8A99A", "#968779", 3, dy=4))
        far += an("pulse", f'<path d="M{x - 46} 752 Q{x - 62} 676 {x - 8} 626 Q{x - 14} 686 {x + 10} 704 Q{x + 20} 664 {x + 12} 642 Q{x + 64} 692 {x + 46} 752Z" fill="#DD9E8E" opacity=".92"/>'
                           f'<path d="M{x - 24} 752 Q{x - 28} 702 {x} 668 Q{x + 4} 704 {x + 16} 716 Q{x + 28} 736 {x + 24} 752Z" fill="#F0CDB9"/>', 1.7 + (x % 5) * .15, x % 3)
    far += shadow_card("M-20 -20 H290 L330 280 L270 460 L310 700 L240 880 L-20 900Z", "#7E6D67", "#6F5F5A", 3, dy=10)
    far += shadow_card("M1690 -20 H1940 V900 L1700 880 L1650 700 L1700 460 L1640 260Z", "#7E6D67", "#6F5F5A", 3, dy=10)
    near = shadow_card("M-20 895 H1940 V1010 H-20Z", "#A39182", "#8A796B", 3, dy=-8, op=.14)
    near += "".join(f'<path d="M{x} 895 V1000" stroke="#8A796B" stroke-width="3" opacity=".5"/>' for x in range(60, W, 180))
    near += an("pulse", zig(420, 905, 8, 3, 18, 14, "#DDA591", 3, .55) + zig(1500, 905, 9, 3, 18, 14, "#DDA591", 3, .55) + zig(980, 910, 10, 3, 18, 14, "#DDA591", 3, .55), 5)
    near += embers(184, 14, 300, 1700, 15, 0) + embers(185, 10, 500, 1500, 10, 4, (1.5, 3), .65)
    return defs, [("sky", s), ("far", far), ("near", near)]


MAPS = [
    ("j1", "Waterfall jungle", "Layered sage and moss foliage cards frame a tall waterfall that pours into a misty pool, with big leaves in front.",
     "The waterfall streaks fall, mist drifts and pulses, parrots glide across, the big leaves sway.", j1_waterfall, False),
    ("j2", "Temple ruins", "A vine-covered stepped temple with a softly glowing shrine, stone blocks and fog among jungle trees.",
     "Fog drifts, fireflies twinkle in three groups, vines sway, birds glide, the shrine glow pulses.", j2_temple, False),
    ("j3", "Canopy vines", "Seen through giant leaves and hanging vines, a toucan and a monkey rest on branches in shafts of sunlight.",
     "Vines sway on staggered timings, light shafts pulse, a toucan glides past, leaves flutter.", j3_canopy, False),
    ("j4", "Mangrove swamp", "Arching mangrove roots stand in still water with lily pads, hanging moss and pale mist under a dusky green-grey sky.",
     "The water slides softly with its lily pads, fireflies twinkle and bob, mist drifts, moss sways.", j4_mangrove, True),
    ("j5", "Bamboo grove", "Tall ringed bamboo stalks in several depths, a stone lantern and a small stream in morning mist.",
     "Bamboo sways from its base, leaves fall, mist drifts, light shafts and the lantern glow pulse.", j5_bamboo, False),
    ("v1", "Erupting volcano", "A big cone volcano with a glowing crater, muted lava streams and a tall ash plume under a dusky rose-grey sky.",
     "The plume drifts and billows, lava streams and crater glow pulse, embers rise, clouds drift.", v1_volcano, False),
    ("v2", "Lava cavern", "A warm-grey cave with stalactites, a slow pale lava river, glowing cracks and a lit opening far behind.",
     "The lava slides and pulses, embers rise, stalactites drip, the cracks pulse.", v2_lava_cave, True),
    ("v3", "Ash plains", "Cracked pale-grey ground, twisted dead trees and a ruined stone arch under a red-grey sky with a distant volcano.",
     "Ash flakes fall, smoke and clouds drift, the red sun glow pulses, distant lightning flickers softly.", v3_ash_plains, False),
    ("v4", "Geyser field", "Muted turquoise, ochre and rose hot springs on crusted terraces, strange rock spires and two steaming geysers.",
     "Geyser columns bob and pulse, steam rises and drifts, pool surfaces shimmer, clouds drift.", v4_geysers, False),
    ("v5", "Fire temple", "An ancient stone temple with columns, braziers, carved steps and a big round gate glowing between rock walls.",
     "Brazier flames flicker, embers rise, banners sway, the gate glow pulses.", v5_fire_temple, True),
]
