"""Nockdown backdrops, set D: the Deep (a toy aquarium diorama) and Dreamland chapters.

Ten painted-card scenes in the style of backdrops.py. Underwater scenes stay pale and muted
(aqua, sage, sand) because the cast stands on a wooden table; fish and coral are small and soft."""
import math

from backdrops import *
from characters import *


# ---------------------------------------------------------------- shared helpers

def fade(gid, color, a0, a1, y1=0.0, y2=1.0, user=False):
    """Vertical gradient of one colour whose opacity runs a0 -> a1 (user=True: y1/y2 in canvas units)."""
    u = ' gradientUnits="userSpaceOnUse"' if user else ""
    return (f'<linearGradient id="{gid}" x1="0" y1="{y1}" x2="0" y2="{y2}"{u}>'
            f'<stop offset="0" stop-color="{color}" stop-opacity="{a0}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="{a1}"/></linearGradient>')


def ray_polys(fid, specs, y0=-20, y1=900):
    """Light shafts: (x_top, w_top, x_bottom, w_bottom) trapezoids filled with a fading gradient."""
    return "".join(f'<path d="M{xt} {y0} H{xt + wt} L{xb + wb} {y1} H{xb}Z" fill="url(#{fid})"/>' for xt, wt, xb, wb in specs)


def wline(y, amp, wl, phase, color, sw, op, x0=-60, x1=W + 60):
    pts = " L".join(f"{x:.0f} {y + amp * math.sin(x / wl * 2 * math.pi + phase):.0f}" for x in range(x0, x1 + 1, 20))
    return f'<path d="M{pts}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" opacity="{op}"/>'


def tile(items):
    """Two copies of a full-height layer, the second one screen above, for endless fall / rise loops."""
    return f'<g>{items}</g><g transform="translate(0 {-H})">{items}</g>'


def bubble_tile(seed, n, x0, x1, rmin=4, rmax=10, c="#FFFFFF"):
    r = rng(seed)
    items = ""
    for _ in range(n):
        x, y, rr = r.randint(x0, x1), r.randint(0, H), r.uniform(rmin, rmax)
        items += (f'<circle cx="{x}" cy="{y}" r="{rr:.1f}" fill="{c}" fill-opacity=".16" stroke="{c}" stroke-opacity=".75" stroke-width="2"/>'
                  f'<circle cx="{x - rr * .3:.0f}" cy="{y - rr * .3:.0f}" r="{rr * .22:.1f}" fill="{c}" opacity=".85"/>')
    return tile(items)


def dots_tile(seed, n, x0, x1, c, rmin=2, rmax=4, op=.7):
    r = rng(seed)
    items = "".join(f'<circle cx="{r.randint(x0, x1)}" cy="{r.randint(0, H)}" r="{r.uniform(rmin, rmax):.1f}" fill="{c}" opacity="{op}"/>' for _ in range(n))
    return tile(items)


def fish(x, y, s, c, fin=None, flip=False):
    """A tiny soft fish, nose to the right (flip: nose to the left)."""
    fin = fin or darken(c, .16)
    sx = -s if flip else s
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({sx:.2f} {s:.2f})">'
            f'<path d="M-14 0 L-32 -12 Q-28 0 -32 12Z" fill="{fin}"/>'
            f'<path d="M20 0 Q14 -13 -2 -12 Q-14 -8 -16 0 Q-14 8 -2 12 Q14 13 20 0Z" fill="{c}"/>'
            f'<path d="M-2 -11 Q4 -20 10 -9Z" fill="{fin}" opacity=".8"/>'
            f'<circle cx="11" cy="-3" r="2.2" fill="{INK}" opacity=".45"/></g>')


def school(seed, cx, cy, n, spread, s, cols, flip=False):
    r = rng(seed)
    return "".join(fish(cx + r.uniform(-spread, spread), cy + r.uniform(-spread * .3, spread * .3), s * r.uniform(.8, 1.15),
                         r.choice(cols), flip=flip) for _ in range(n))


def ribbon(x, base, h, w, c, seed, amp=40, leaves=True, bulbs=False, op=1.0):
    """A tall wavy kelp strand rooted at (x, base): tapering ribbon with a mid-rib and side blades."""
    r = rng(seed)
    ph, k = r.uniform(0, 6.28), r.uniform(.8, 1.4)
    n = 22
    L, R, C = [], [], []
    for i in range(n + 1):
        t = i / n
        y = base - h * t
        cx = x + amp * math.sin(ph + t * k * 2 * math.pi) * (t ** .7)
        ww = w * (1 - .78 * t) + 1.5
        L.append((cx - ww, y))
        R.append((cx + ww, y))
        C.append((cx, y))
    d = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in L) + " L" + " L".join(f"{a:.0f} {b:.0f}" for a, b in reversed(R)) + "Z"
    out = f'<path d="{d}" fill="{c}" stroke="{c}" stroke-width="3" stroke-linejoin="round"/>'
    out += f'<path d="M{" L".join(f"{a:.0f} {b:.0f}" for a, b in C)}" fill="none" stroke="{lighten(c, .3)}" stroke-width="2.5" opacity=".6"/>'
    if leaves:
        for j, t in enumerate((.18, .3, .42, .54, .66, .78)):
            a, b = C[int(t * n)]
            dr = 1 if j % 2 == 0 else -1
            ln = h * .075 * (1.1 - t * .5)
            out += f'<path d="M{a:.0f} {b:.0f} Q{a + dr * ln * .8:.0f} {b - ln * .2:.0f} {a + dr * ln * .5:.0f} {b - ln * 1.1:.0f} Q{a + dr * ln * .1:.0f} {b - ln * .5:.0f} {a:.0f} {b - 8:.0f}Z" fill="{c}"/>'
    if bulbs:
        for t in (.34, .5, .66):
            a, b = C[int(t * n)]
            out += f'<circle cx="{a:.0f}" cy="{b:.0f}" r="{w * .42:.0f}" fill="{lighten(c, .18)}" stroke="{darken(c, .12)}" stroke-width="2"/>'
    return f'<g opacity="{op}">{out}</g>'


def branching(x, base, h, c, seed, depth=4, spread=.55, shadow=True, tips=True):
    """Branching (staghorn) coral: curved tapering limbs, a soft offset shadow, pale polyp tips."""
    r = rng(seed)
    segs, tipc = [], []

    def grow(px, py, ang, ln, w, d):
        ex, ey = px + ln * math.sin(ang), py - ln * math.cos(ang)
        bend = r.uniform(-.25, .25) * ln
        qx, qy = (px + ex) / 2 + bend * math.cos(ang), (py + ey) / 2 + bend * math.sin(ang)
        segs.append(f'<path d="M{px:.0f} {py:.0f} Q{qx:.0f} {qy:.0f} {ex:.0f} {ey:.0f}" stroke-width="{w:.1f}"/>')
        if d == 0:
            if tips:
                tipc.append(f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="{w * .72 + 1:.1f}" fill="{lighten(c, .38)}"/>')
            return
        k = 2 if r.random() < .6 else 3
        for i in range(k):
            grow(ex, ey, ang + (i - (k - 1) / 2) * spread + r.uniform(-.14, .14), ln * r.uniform(.68, .8), w * .74, d - 1)

    grow(x, base, r.uniform(-.1, .1), h * .33, h * .075, depth)
    body = "".join(segs)
    sh = f'<g fill="none" stroke="{INK}" stroke-opacity=".10" stroke-linecap="round" transform="translate(7 9)">{body}</g>' if shadow else ""
    return sh + f'<g fill="none" stroke="{c}" stroke-linecap="round">{body}</g>' + "".join(tipc)


def brain_coral(x, base, w, h, c):
    d = f"M{x - w / 2} {base} C{x - w / 2} {base - h * 1.45} {x + w / 2} {base - h * 1.45} {x + w / 2} {base}Z"
    out = shadow_card(d, c, None, dy=8, op=.12)
    for k, f in enumerate((.84, .64, .44, .24)):
        pts = []
        for i in range(25):
            t = math.pi + math.pi * i / 24
            rr = f * (1 + .06 * math.sin(t * 9 + k * 2))
            pts.append(f"{x + (w / 2) * rr * math.cos(t) * .96:.0f} {base + h * 1.0 * rr * math.sin(t):.0f}")
        out += f'<path d="M{" L".join(pts)}" fill="none" stroke="{darken(c, .14)}" stroke-width="3.5" stroke-linecap="round" opacity=".55"/>'
    out += f'<path d="M{x - w * .3} {base - h * .5} Q{x - w * .1} {base - h * .95} {x + w * .12} {base - h * .9}" fill="none" stroke="{lighten(c, .4)}" stroke-width="6" stroke-linecap="round" opacity=".5"/>'
    return out


def anemone(x, base, w, h, c, tipc, seed, n=11):
    r = rng(seed)
    out = (f'<path d="M{x - w * .3:.0f} {base} Q{x - w * .38:.0f} {base - h * .3:.0f} {x - w * .26:.0f} {base - h * .45:.0f} H{x + w * .26:.0f} '
           f'Q{x + w * .38:.0f} {base - h * .3:.0f} {x + w * .3:.0f} {base}Z" fill="{darken(c, .1)}"/>')
    for i in range(n):
        a = (i / (n - 1) - .5) * 2.0
        ang = a * 1.0
        ln = h * r.uniform(.85, 1.15)
        x0, y0 = x + a * w * .22, base - h * .43
        x1, y1 = x0 + ln * math.sin(ang) * .8, y0 - ln * math.cos(ang)
        qx, qy = x0 + a * 9, y0 - ln * .55
        out += (f'<path d="M{x0:.0f} {y0:.0f} Q{qx:.0f} {qy:.0f} {x1:.0f} {y1:.0f}" stroke="{c}" stroke-width="{w * .075:.1f}" stroke-linecap="round" fill="none"/>'
                f'<circle cx="{x1:.0f}" cy="{y1:.0f}" r="{w * .05 + 1.5:.1f}" fill="{tipc}"/>')
    return out


def fan_coral(x, base, r, c):
    out = f'<path d="M{x} {base + 6} V{base - r * .12:.0f}" stroke="{darken(c, .15)}" stroke-width="9" stroke-linecap="round"/>'
    n = 11
    angs = [math.radians(-60 + 120 * i / (n - 1)) for i in range(n)]
    for a in angs:
        out += f'<path d="M{x} {base - r * .1:.0f} L{x + r * math.sin(a):.0f} {base - r * .1 - r * math.cos(a):.0f}" stroke="{c}" stroke-width="4.5" stroke-linecap="round"/>'
    for k in (.4, .62, .85):
        pts = " L".join(f"{x + r * k * math.sin(a):.0f} {base - r * .1 - r * k * math.cos(a) + 5 * math.sin(i * 2.3):.0f}" for i, a in enumerate(angs))
        out += f'<path d="M{pts}" fill="none" stroke="{c}" stroke-width="3" opacity=".8"/>'
    return f'<g fill="none">{out}</g>'


def tube_coral(x, base, c, seed, n=5):
    r = rng(seed)
    out = ""
    for i in range(n):
        tx, hh, ww = x + i * 34 + r.randint(-6, 6), r.randint(70, 150), 30
        out += (f'<rect x="{tx - ww / 2}" y="{base - hh}" width="{ww}" height="{hh}" rx="10" fill="{c}" stroke="{darken(c, .12)}" stroke-width="2"/>'
                f'<ellipse cx="{tx}" cy="{base - hh + 4}" rx="{ww / 2 - 3}" ry="{ww * .26}" fill="{darken(c, .22)}"/>'
                f'<ellipse cx="{tx}" cy="{base - hh + 7}" rx="{ww / 2 - 8}" ry="{ww * .16}" fill="{lighten(c, .3)}" opacity=".6"/>')
    return shadow_card(f"M{x - 24} {base} H{x + n * 34 + 4} V{base - 8} H{x - 24}Z", c, None, dy=6, op=.1) + out


# ---------------------------------------------------------------- DEEP: toy aquarium diorama

def d1_coral_reef(p):
    defs, s = sky(p, "#DDEFEA", "#BADBD3", "#C9E4DE")
    defs += rad(p + "glow", [(0, "#FFFFFF", .8), (1, "#FFFFFF", 0)])
    defs += fade(p + "ray", "#FFFFFF", .5, 0)
    far = f'<ellipse cx="960" cy="-30" rx="1150" ry="420" fill="url(#{p}glow)"/>'
    far += an("pulse", ray_polys(p + "ray", [(120, 90, 20, 210), (560, 70, 470, 170), (980, 100, 930, 240), (1420, 80, 1470, 190)]), 7, 1)
    far += an("pulse", ray_polys(p + "ray", [(330, 60, 250, 140), (780, 120, 690, 260), (1240, 70, 1250, 180), (1700, 90, 1760, 220)]), 9, 5)
    far += an("wave", wline(80, 10, 300, 0, "#FFFFFF", 16, .32), 9) + an("wave", wline(160, 12, 380, 2, "#FFFFFF", 10, .26), 12, 4)
    # far reef ridge with silhouette corals
    far += hills(700, 16, 560, .4, "#B3CDDA")
    for i, (x, h) in enumerate(((120, 130), (430, 110), (860, 150), (1230, 120), (1640, 140), (1860, 100))):
        far += branching(x, 722 + (i % 2) * 8, h, "#A8C3D6", 40 + i, depth=3, shadow=False, tips=False)
    far += an("glide", school(3, 200, 330, 7, 90, .75, ["#E7C9B8", "#D8C8E4", "#EFD9C4"]), 52, 8)
    # a rock arch landmark with coral on top
    far += shadow_card("M1250 800 V650 Q1250 470 1480 470 Q1710 470 1710 650 V800 H1600 V660 Q1600 580 1480 580 Q1360 580 1360 660 V800Z", "#B9D1DD", None, dy=10, op=.1)
    far += branching(1420, 484, 90, "#A3BFD3", 44, depth=3, shadow=False, tips=False) + branching(1580, 500, 70, "#A3BFD3", 45, depth=3, shadow=False, tips=False)
    # mid sand and corals
    far += hills(815, 12, 700, 1.1, "#DCE0C8")
    sy = lambda x: 815 + 12 * math.sin(x / 700 * 2 * math.pi + 1.1)
    far += an("sway", branching(560, sy(560) + 14, 210, "#EBC1A6", 11), 6.5, 1, (560, sy(560) + 14))
    far += an("sway", branching(1080, sy(1080) + 14, 170, "#E5AFBE", 12), 7.5, 4, (1080, sy(1080) + 14))
    far += an("sway", branching(1420, sy(1420) + 14, 220, "#C9B6E0", 13), 6, 2, (1420, sy(1420) + 14))
    far += fan_coral(960, sy(960) + 14, 130, "#C9B6E0") + branching(800, sy(800) + 14, 110, "#D9DDA8", 14, depth=3) + branching(1730, sy(1730) + 14, 120, "#EBC1A6", 15, depth=3)
    far += an("glide rev", school(7, 1300, 470, 6, 80, .95, ["#EFD9C4", "#E7C0C8", "#CFE0E0"], flip=True), 36, 20)
    # near sand lip with the showpiece corals
    near = hills(910, 8, 520, 2.0, "#EBE0C2", "#D9CEAE", dy=-6)
    near += brain_coral(760, 912, 210, 100, "#E3B7B0") + brain_coral(1510, 914, 170, 82, "#CDB8DC")
    near += an("sway", branching(90, 925, 310, "#E8B4A6", 21, depth=4), 8, 3, (90, 925))
    near += an("sway", branching(1850, 925, 300, "#CFBBE2", 22, depth=4), 7, 0, (1850, 925))
    near += tube_coral(1255, 915, "#D8B4C6", 5, 4) + tube_coral(470, 920, "#E8CDB2", 6, 3)
    near += an("sway", anemone(600, 915, 120, 130, "#E7A9B4", "#F6D9DE", 3), 5, 0, (600, 915))
    near += anemone(1340, 918, 100, 105, "#B8D4C8", "#E6F2EC", 4)
    near += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * .55:.0f}" fill="#F3EBD6" stroke="#CFC4A4" stroke-width="2"/>' for x, y, rx in ((950, 940, 18), (1700, 948, 14), (300, 950, 12)))
    near += an("fall rev", bubble_tile(5, 14, 40, 1880), 26, 0) + an("fall rev", bubble_tile(6, 9, 100, 1800, 3, 6), 17, 7)
    return defs, [("sky", s), ("far", far), ("near", near)]


def d2_shipwreck(p):
    defs, s = sky(p, "#D5E9E4", "#B2D3CB", "#C3DDD6")
    defs += fade(p + "ray", "#FFFFFF", .5, 0)
    defs += lin(p + "hull", [(0, "#BDB095"), (1, "#97A48C")])
    far = an("pulse", ray_polys(p + "ray", [(200, 110, 60, 260), (700, 80, 600, 200), (1150, 120, 1100, 280), (1600, 90, 1650, 200)]), 8, 2)
    far += an("pulse", ray_polys(p + "ray", [(420, 70, 330, 150), (900, 60, 880, 140), (1380, 80, 1330, 190), (1800, 70, 1850, 150)]), 11, 6)
    far += hills(690, 14, 760, .5, "#C2D8D3")
    far += an("glide", school(31, 300, 300, 6, 80, .8, ["#E6D2B4", "#D3DCE8", "#EBCFC6"]), 48, 14)
    far += an("glide rev", school(32, 1000, 330, 5, 70, .9, ["#E6D2B4", "#D3DCE8", "#EBCFC6"], flip=True), 62, 40)
    # the wreck, drawn in local coordinates and tilted by T
    cx, cy, ang = 960, 655, -11
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def T(x, y):
        return cx + x * ca - y * sa, cy + x * sa + y * ca

    def tp(*cmds):
        out = ""
        for c in cmds:
            v = c[1:]
            out += c[0] + " ".join(f"{T(v[i], v[i + 1])[0]:.0f} {T(v[i], v[i + 1])[1]:.0f}" for i in range(0, len(v), 2)) + " "
        return out

    wood, wd = "#B5A88D", "#8C7F68"
    hull = tp(("M", -490, -120), ("Q", -470, 20, -330, 85), ("Q", -150, 130, 100, 125), ("Q", 330, 115, 430, 40), ("Q", 470, -20, 470, -100),
              ("L", 470, -215), ("L", 300, -215), ("L", 300, -100), ("L", -150, -90), ("L", -420, -105), ("Z",))
    ship = shadow_card(hull, f"url(#{p}hull)", wd, 4, dy=12, op=.12)
    for yy, xa, xb in ((-45, -470, 460), (5, -440, 455), (55, -360, 405), (95, -250, 305)):
        ship += f'<path d="{tp(("M", xa, yy), ("Q", (xa + xb) / 2, yy + 14, xb, yy))}" fill="none" stroke="{wd}" stroke-width="3" opacity=".45"/>'
    ship += f'<path d="{tp(("M", 300, -150), ("L", 470, -150), ("M", 300, -185), ("L", 470, -185))}" stroke="{wd}" stroke-width="3" opacity=".45"/>'
    for i, xx in enumerate((-300, -180, -60, 60, 180)):
        px, py = T(xx, -22 + i * 1.5)
        ship += (f'<circle cx="{px:.0f}" cy="{py:.0f}" r="24" fill="{BRASS_DIM}" stroke="{darken(BRASS_DIM, .35)}" stroke-width="3"/>'
                 f'<circle cx="{px:.0f}" cy="{py:.0f}" r="15" fill="#C9E0DE" stroke="{darken(BRASS_DIM, .35)}" stroke-width="2"/>'
                 f'<path d="M{px - 8:.0f} {py - 4:.0f} Q{px:.0f} {py - 11:.0f} {px + 8:.0f} {py - 5:.0f}" stroke="#FFFFFF" stroke-width="3" fill="none" opacity=".8"/>')
    for xx in (350, 420):
        qx, qy = T(xx, -178)
        ship += f'<rect x="{qx - 14:.0f}" y="{qy - 14:.0f}" width="28" height="28" rx="5" fill="#C9E0DE" stroke="{wd}" stroke-width="3" transform="rotate({ang} {qx:.0f} {qy:.0f})"/>'
    # a hole in the planking
    ship += f'<path d="{tp(("M", -110, 30), ("L", -70, 10), ("L", -48, 40), ("L", -64, 80), ("L", -100, 62), ("Z",))}" fill="#7E8C84" opacity=".75"/>'
    # masts, yard, bowsprit
    mast = tp(("M", -70, -90), ("L", -62, -400), ("L", -50, -432), ("L", -42, -392), ("L", -28, -446), ("L", -16, -404), ("L", -8, -90), ("Z",))
    fore = tp(("M", -335, -95), ("L", -326, -255), ("L", -314, -280), ("L", -306, -240), ("L", -296, -95), ("Z",))
    yard = tp(("M", -190, -352), ("L", 105, -362), ("L", 128, -350), ("L", 92, -338), ("L", -190, -332), ("Z",))
    spr = tp(("M", -480, -112), ("L", -620, -190), ("L", -614, -200), ("L", -470, -128), ("Z",))
    for d in (mast, fore, yard, spr):
        ship += shadow_card(d, wood, wd, 3, dy=6, op=.12)
    # torn sail on the yard
    sail = tp(("M", -170, -332), ("L", 80, -338), ("L", 70, -250), ("L", 54, -205), ("L", 36, -250), ("L", 12, -170), ("L", -14, -240), ("L", -50, -210),
              ("L", -86, -262), ("L", -120, -180), ("L", -160, -250), ("Z",))
    ship += f'<path d="{sail}" fill="#DDD7C3" stroke="#B8AF96" stroke-width="3" stroke-linejoin="round" opacity=".92"/>'
    # rigging
    for (a, b), (c2, d2) in ((((-45), -400), (300, -215)), ((-45, -400), (-480, -120)), ((-50, -300), (300, -170)), ((-60, -250), (-330, -100))):
        ax, ay = T(a, b)
        bx, by = T(c2, d2)
        ship += f'<path d="M{ax:.0f} {ay:.0f} L{bx:.0f} {by:.0f}" stroke="#7F8E86" stroke-width="2.5" opacity=".7"/>'
    # barnacles and weed
    r = rng(8)
    for bx0, by0 in ((-420, -60), (-250, 70), (130, 100), (370, 50), (-60, -230), (-320, -170), (200, 10), (-30, 118)):
        qx, qy = T(bx0, by0)
        for _ in range(6):
            ox, oy, rr = qx + r.randint(-22, 22), qy + r.randint(-12, 12), r.choice([4, 5, 6])
            ship += f'<circle cx="{ox}" cy="{oy}" r="{rr}" fill="#EDE7D4" stroke="#B9B09A" stroke-width="1.5"/><circle cx="{ox}" cy="{oy}" r="{rr * .4:.1f}" fill="#B9B09A"/>'
    far += ship
    # swaying rope from the yard end
    rx, ry = T(112, -346)
    far += an("sway", (f'<path d="M{rx:.0f} {ry:.0f} Q{rx + 14:.0f} {ry + 70:.0f} {rx - 4:.0f} {ry + 150:.0f}" fill="none" stroke="#9C8F74" stroke-width="5" stroke-linecap="round"/>'
                       f'<circle cx="{rx - 4:.0f}" cy="{ry + 160:.0f}" r="11" fill="none" stroke="#9C8F74" stroke-width="5"/>'), 5.5, 1, (round(rx), round(ry)))
    # dunes in front of the hull and the kelp
    far += hills(752, 14, 700, 2.6, "#E4D8B6", "#CFC3A0")
    far += "".join(f'<path d="M{x} {y} q30 -10 60 0" stroke="#CFC3A0" stroke-width="3" fill="none" stroke-linecap="round" opacity=".7"/>' for x, y in ((520, 830), (1180, 850), (1500, 820), (760, 870)))
    far += (shadow_card("M610 880 V840 Q610 812 645 812 H715 Q750 812 750 840 V880Z", "#B7A78C", "#8C7F68", 3, dy=7, op=.12)
            + f'<path d="M610 842 H750 M640 812 V880 M720 812 V880" stroke="#8C7F68" stroke-width="3" fill="none"/><rect x="668" y="836" width="24" height="18" rx="3" fill="{BRASS_DIM}" stroke="#8C7740" stroke-width="2"/>'
            + shadow_card("M1490 876 C1470 850 1480 818 1500 812 H1560 C1580 818 1590 850 1570 876Z", "#B7A78C", "#8C7F68", 3, dy=7, op=.12)
            + '<path d="M1480 836 Q1530 846 1582 836 M1478 858 Q1530 868 1582 858" stroke="#8C7F68" stroke-width="3" fill="none"/>')
    near = hills(905, 9, 560, .8, "#EBE0C2", "#D9CEAE", dy=-6)
    for i, (x, h, c, sd) in enumerate(((60, 460, "#9DBB97", 1), (140, 330, "#B0C9A2", 2), (1690, 420, "#A9C49A", 3), (1790, 520, "#9DBB97", 4), (1870, 350, "#B8D0A8", 5))):
        near += an("sway", ribbon(x, 930, h, 15, c, sd, 34), 5.5 + i * .8, i * 1.7, (x, 930))
    near += an("fall rev", bubble_tile(9, 13, 40, 1880), 25, 0) + an("fall rev", bubble_tile(10, 8, 700, 1400, 3, 6), 16, 6)
    return defs, [("sky", s), ("far", far), ("near", near)]


def crystal(x, base, w, h, c, tilt=0.0, tip=.1):
    """A faceted hexagonal crystal standing on (x, base); returns (markup, apex point)."""
    xm = x + w * tip
    tl, tr = base - h * .74, base - h * .68
    outline = f"M{x - w / 2:.0f} {base} V{tl:.0f} L{xm:.0f} {base - h:.0f} L{x + w / 2:.0f} {tr:.0f} V{base}Z"
    left = f"M{x - w / 2:.0f} {base} V{tl:.0f} L{xm:.0f} {base - h:.0f} V{base}Z"
    right = f"M{xm:.0f} {base} V{base - h:.0f} L{x + w / 2:.0f} {tr:.0f} V{base}Z"
    out = f'<g transform="rotate({tilt} {x} {base})">'
    out += f'<path d="{outline}" transform="translate(10 8)" fill="{INK}" opacity=".12"/>'
    out += f'<path d="{left}" fill="{lighten(c, .14)}"/><path d="{right}" fill="{darken(c, .1)}"/>'
    out += f'<path d="M{x - w * .33:.0f} {base - h * .05:.0f} V{tl + h * .12:.0f}" stroke="#FFFFFF" stroke-width="{w * .1:.0f}" stroke-linecap="round" opacity=".4"/>'
    out += f'<path d="M{x - w / 2:.0f} {tl:.0f} L{xm:.0f} {tl + h * .1:.0f} L{x + w / 2:.0f} {tr:.0f}" fill="none" stroke="{lighten(c, .5)}" stroke-width="2" opacity=".6"/>'
    out += f'<path d="{outline}" fill="none" stroke="{lighten(c, .5)}" stroke-width="2.5" stroke-linejoin="round" opacity=".8"/></g>'
    a = math.radians(tilt)
    dx, dy = xm - x, -h
    return out, (x + dx * math.cos(a) - dy * math.sin(a), base + dx * math.sin(a) + dy * math.cos(a))


def stalactite(x, y0, w, h, fill, edge):
    d = f"M{x - w / 2:.0f} {y0 - 6} Q{x - w * .2:.0f} {y0 + h * .55:.0f} {x + w * .05:.0f} {y0 + h:.0f} Q{x + w * .25:.0f} {y0 + h * .5:.0f} {x + w / 2:.0f} {y0 - 6}Z"
    return shadow_card(d, fill, edge, 2.5, dy=9, op=.12)


def d3_crystal_cave(p):
    defs, s = sky(p, "#7370A4", "#A19BC6", "#8985B4")
    defs += rad(p + "cham", [(0, "#EAE3F6", .85), (.6, "#D8D0EE", .35), (1, "#D8D0EE", 0)])
    defs += rad(p + "hl", [(0, "#F6EEFF", .75), (1, "#F6EEFF", 0)])
    defs += f'<clipPath id="{p}dc"><rect x="0" y="0" width="{W}" height="918"/></clipPath>'
    far = ""
    for xa, xb, top, c in ((90, 1830, 150, "#8480B1"), (360, 1560, 250, "#908CBC"), (640, 1280, 370, "#A19DC9")):
        far += shadow_card(f"M{xa} 980 V{top + 320} Q{xa} {top} {(xa + xb) / 2} {top} Q{xb} {top} {xb} {top + 320} V980Z", c, None, dy=10, op=.1)
    far += an("pulse", f'<ellipse cx="960" cy="600" rx="520" ry="400" fill="url(#{p}cham)"/>', 6, 1)
    # ceiling and stalactites
    ceil = "M-20 -20 H1940 V120 " + " ".join(f"L{1940 - i * 80} {120 + (i * 37 % 5) * 12}" for i in range(1, 25)) + " L-20 130Z"
    far += shadow_card(ceil, "#69669A", None, dy=12, op=.12)
    tips = {}
    for x, y0, w, h in ((90, 120, 90, 250), (230, 125, 60, 140), (420, 128, 80, 190), (640, 128, 70, 230), (860, 130, 60, 150), (1010, 128, 80, 270),
                        (1230, 126, 90, 180), (1420, 124, 60, 130), (1590, 122, 100, 260), (1780, 120, 80, 170)):
        far += stalactite(x, y0, w, h, "#68649A", "#9894C6")
        tips[x] = (x + w * .05, y0 + h)
    # far crystal group in the chamber, pale
    apexes = []

    def cluster(specs, x0, base):
        out = ""
        for dx, w, h, col, tilt in specs:
            m, a = crystal(x0 + dx, base, w, h, col, tilt)
            out += m
            apexes.append(a)
        return out

    lil, ros, aqu, pal = "#B7A5DB", "#E3A9BF", "#9CCFD5", "#D2C6EB"
    far += an("pulse", f'<ellipse cx="965" cy="620" rx="260" ry="300" fill="url(#{p}hl)"/>', 7, 2)
    far += cluster(((0, 80, 250, "#CBBFE6", -5), (70, 100, 340, pal, 3), (140, 70, 210, "#C9D9EC", 9)), 900, 810)
    far += hills(880, 8, 640, .7, "#BDB6D9")
    far += an("pulse", f'<ellipse cx="690" cy="640" rx="320" ry="320" fill="url(#{p}hl)"/>', 5, 0) + an("pulse", f'<ellipse cx="1420" cy="650" rx="300" ry="320" fill="url(#{p}hl)"/>', 6.5, 3)
    far += cluster(((0, 100, 270, lil, -6), (90, 130, 400, aqu, 2), (190, 90, 230, ros, 9), (-70, 70, 170, pal, -14)), 600, 895)
    far += cluster(((0, 100, 300, aqu, -5), (95, 130, 430, ros, 2), (190, 90, 260, lil, 9), (260, 60, 160, pal, 14)), 1300, 895)
    far += cluster(((0, 120, 380, lil, -4), (95, 90, 290, aqu, 5), (-70, 70, 220, ros, -10)), 1790, 905)
    far += cluster(((0, 90, 330, ros, -8), (72, 70, 230, lil, 6), (-45, 56, 150, pal, -16)), 70, 910)
    # still pool with reflections
    far += (f'<ellipse cx="780" cy="926" rx="340" ry="40" fill="#C9D9E8" stroke="#A9BDD3" stroke-width="3"/>'
            f'<ellipse cx="780" cy="926" rx="300" ry="30" fill="#B9D2E0" opacity=".8"/>')
    for x, c in ((640, aqu), (700, lil), (840, ros), (780, aqu), (900, lil)):
        far += f'<path d="M{x} 916 V{938 + x % 7}" stroke="{c}" stroke-width="12" stroke-linecap="round" opacity=".55"/>'
    far += f'<path d="M560 930 q60 -8 130 0 M800 940 q70 -8 140 -2" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" opacity=".6"/>'
    far += an("pulse", f'<ellipse cx="640" cy="934" rx="50" ry="8" fill="none" stroke="#FFFFFF" stroke-width="3"/><ellipse cx="640" cy="934" rx="28" ry="4" fill="none" stroke="#FFFFFF" stroke-width="3"/>', 3.4, 0.5)
    far += an("pulse", f'<ellipse cx="1010" cy="936" rx="50" ry="8" fill="none" stroke="#FFFFFF" stroke-width="3"/>', 4.2, 2)
    drop = lambda x, y: f'<path d="M{x} {y - 9} Q{x + 6} {y} {x} {y + 6} Q{x - 6} {y} {x} {y - 9}Z" fill="#DDEEF6" stroke="#FFFFFF" stroke-width="1.5"/>'
    far += f'<g clip-path="url(#{p}dc)">' + an("fall", drop(*[tips[640][0], tips[640][1] + 12]), 5.2, 1.4) + an("fall", drop(tips[1010][0], tips[1010][1] + 12), 6.4, 3.6) + '</g>'
    # twinkling facets in three groups
    for gi in range(3):
        sp = "".join(sparkle(ax, ay - 2, 14 + (i % 3) * 4, "#FFFFFF", .95) for i, (ax, ay) in enumerate(apexes) if i % 3 == gi)
        sp += "".join(sparkle(x, y, 9, "#FFFFFF", .9) for x, y in ((520 + gi * 380, 560 - gi * 40), (700 + gi * 300, 760), (1500 - gi * 200, 520 + gi * 30)))
        far += an("twinkle", sp, 2.6 + gi * .9, gi * 1.1)
    near = hills(930, 8, 500, 1.5, "#D3CDE6", "#B9B2D6", dy=-6)
    for x, h, col in ((470, 54, ros), (1170, 70, aqu), (1480, 46, lil), (230, 40, aqu)):
        m, a = crystal(x, 960, 26, h, col, x % 5 * 4 - 8)
        near += m
    near += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .6:.0f}" fill="#BFB8D9" opacity=".8"/>' for x, y, r in ((960, 950, 22), (330, 960, 16), (1690, 950, 20)))
    near += an("fall rev", tile(motes(4, 26, 40, 1880, 0, H, "#F3EBFF", .75)), 80, 0) + an("fall rev", tile(motes(5, 14, 40, 1880, 0, H, "#FFFFFF", .6)), 56, 20)
    return defs, [("sky", s), ("far", far), ("near", near)]


def otter(x, y, s, rot=-6):
    fur, belly, face = "#B8A78F", "#D9CCB6", "#E8DFCC"
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
            f'<path d="M-85 2 Q-130 14 -168 -4 Q-130 -4 -98 -18Z" fill="{darken(fur, .08)}"/>'
            f'<ellipse cx="0" cy="0" rx="98" ry="40" fill="{fur}"/><ellipse cx="6" cy="14" rx="70" ry="20" fill="{belly}"/>'
            f'<ellipse cx="-74" cy="26" rx="22" ry="9" fill="{darken(fur, .1)}" transform="rotate(-14 -74 26)"/>'
            f'<circle cx="96" cy="-14" r="31" fill="{fur}"/><ellipse cx="108" cy="-6" rx="24" ry="18" fill="{face}"/>'
            f'<circle cx="84" cy="-42" r="8" fill="{fur}"/><circle cx="108" cy="-41" r="8" fill="{fur}"/>'
            f'<ellipse cx="128" cy="-12" rx="6" ry="4.5" fill="#6F6454"/>'
            f'<circle cx="104" cy="-22" r="3" fill="#5E5446"/><circle cx="120" cy="-22" r="3" fill="#5E5446"/>'
            f'<ellipse cx="70" cy="14" rx="14" ry="8" fill="{darken(fur, .1)}"/></g>')


def d4_kelp_forest(p):
    defs, s = sky(p, "#E3EED2", "#B3D1A9", "#CDE2BC")
    defs += fade(p + "ray", "#FFF7D8", .55, 0)
    far = an("pulse", ray_polys(p + "ray", [(160, 100, 40, 230), (640, 80, 560, 190), (1100, 110, 1040, 250), (1560, 90, 1620, 210)]), 8, 1)
    far += an("pulse", ray_polys(p + "ray", [(400, 60, 320, 140), (870, 70, 800, 170), (1340, 70, 1330, 160), (1780, 80, 1830, 190)]), 10.5, 6)
    far += an("wave", wline(70, 9, 340, 1, "#FFFBE8", 14, .3), 10)
    far += hills(820, 14, 780, .6, "#CBDDB4")
    # far kelp: pale, partly animated in neighbouring pairs
    fk = "#BFD5AE"
    far += an("sway", ribbon(70, 900, 780, 16, fk, 51, 50) + ribbon(150, 900, 700, 14, "#C4D9B4", 52, 46), 8, 1, (110, 900))
    far += an("sway", ribbon(520, 880, 740, 15, fk, 53, 50) + ribbon(590, 880, 660, 13, "#C4D9B4", 54, 42), 9.5, 4, (555, 880))
    far += ribbon(960, 880, 700, 14, fk, 55, 48) + ribbon(1330, 880, 740, 15, "#C4D9B4", 56, 46) + ribbon(1700, 890, 760, 15, fk, 57, 50)
    far += "".join(ribbon(x, 890, h, 13, "#C6DAB6", sd, 44, op=.85) for x, h, sd in ((250, 640, 58), (420, 700, 59), (740, 620, 60), (1160, 660, 61), (1490, 700, 62), (1880, 640, 63)))
    far += an("bob", otter(1400, 300, .8), 7, 1)
    far += an("glide", school(61, 200, 400, 7, 90, .8, ["#E3D4B0", "#CFDCD0", "#E6C9BA"]), 50, 6)
    far += an("glide rev", school(62, 1200, 560, 5, 70, .9, ["#E3D4B0", "#CFDCD0", "#E6C9BA"], flip=True), 58, 30)
    # mid kelp (golden)
    far += hills(870, 10, 600, 1.9, "#D9D4AE")
    far += an("sway", ribbon(300, 905, 600, 17, "#C9CB8C", 71, 44, bulbs=True), 6.5, 2, (300, 905))
    far += ribbon(800, 905, 520, 16, "#BFC987", 72, 40, bulbs=True)
    far += an("sway", ribbon(1520, 905, 580, 17, "#C9CB8C", 73, 44, bulbs=True), 7, 0, (1520, 905))
    far += "".join(ribbon(x, 905, h, 15, "#C4C88A", sd, 40, bulbs=True) for x, h, sd in ((1000, 470, 74), (1230, 520, 75), (430, 440, 76)))
    far += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * .6:.0f}" fill="#BCC4A8" stroke="#A3AB8E" stroke-width="2"/>' for x, y, rx in ((620, 905, 50), (1100, 912, 64), (1240, 910, 36), (420, 910, 34)))
    near = hills(918, 8, 540, .3, "#E6E0BD", "#D3CCA5", dy=-6)
    for i, (x, h, c, sd) in enumerate(((50, 600, "#A6BE86", 81), (1760, 640, "#9FB880", 82), (1860, 480, "#B2C792", 83))):
        near += an("sway", ribbon(x, 945, h, 19, c, sd, 40, bulbs=True), 6 + i * 1.2, i * 2.3, (x, 945))
    near += an("fall rev", bubble_tile(14, 14, 40, 1880), 26, 0)
    return defs, [("sky", s), ("far", far), ("near", near)]


def jelly(x, y, r, c, seed, hid, tl=5):
    rr = rng(seed)
    out = ""
    for i in range(tl):
        tx = x + (i / (tl - 1) - .5) * r * 1.5
        ln = r * rr.uniform(2.2, 3.4)
        out += (f'<path d="M{tx:.0f} {y + r * .1:.0f} q{r * .16:.0f} {ln * .25:.0f} 0 {ln * .5:.0f} t 0 {ln * .5:.0f}" fill="none" stroke="{c}" '
                f'stroke-width="3.5" stroke-linecap="round" opacity=".65"/>')
    for sgn in (-1, 1):
        out += (f'<path d="M{x + sgn * r * .2:.0f} {y + r * .1:.0f} q{-sgn * r * .3:.0f} {r * .5:.0f} 0 {r:.0f} t 0 {r * .9:.0f}" fill="none" '
                f'stroke="{lighten(c, .4)}" stroke-width="8" stroke-linecap="round" opacity=".5"/>')
    bell = (f"M{x - r} {y} C{x - r} {y - r * 1.35} {x + r} {y - r * 1.35} {x + r} {y} Q{x + r * .55:.0f} {y + r * .22:.0f} {x} {y + r * .08:.0f} "
            f"Q{x - r * .55:.0f} {y + r * .22:.0f} {x - r} {y}Z")
    out += f'<path d="{bell}" fill="{c}" opacity=".82"/>'
    out += f'<ellipse cx="{x}" cy="{y - r * .38:.0f}" rx="{r * .62:.0f}" ry="{r * .5:.0f}" fill="{lighten(c, .5)}" opacity=".5"/>'
    out += f'<path d="M{x - r} {y} Q{x - r * .55:.0f} {y + r * .22:.0f} {x} {y + r * .08:.0f} Q{x + r * .55:.0f} {y + r * .22:.0f} {x + r} {y}" fill="none" stroke="{lighten(c, .55)}" stroke-width="4" stroke-linecap="round" opacity=".9"/>'
    out += "".join(f'<circle cx="{x + dx * r:.0f}" cy="{y - dy * r:.0f}" r="{r * .06 + 2:.1f}" fill="{lighten(c, .6)}" opacity=".8"/>' for dx, dy in ((-.45, .62), (.1, .85), (.5, .55), (-.1, .45), (.62, .25), (-.6, .25)))
    halo = an("pulse", f'<circle cx="{x}" cy="{y - r * .3:.0f}" r="{r * 2.4:.0f}" fill="url(#{hid})"/>', 3.2 + seed % 3, seed % 4)
    return halo + out


def spire(x, base, w, h, c, seed):
    r = rng(seed)
    L = [(x - w / 2 * (1 - i / 5) * r.uniform(.85, 1.15), base - h * i / 5) for i in range(0, 5)]
    R = [(x + w / 2 * (1 - i / 5) * r.uniform(.85, 1.15), base - h * i / 5) for i in range(4, -1, -1)]
    apex = (x + r.uniform(-.06, .06) * w, base - h)
    pts = L + [apex] + R
    d = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts) + "Z"
    lit = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in L + [apex, (x, base - h * .4), (x, base)]) + "Z"
    return shadow_card(d, c, None, dy=10, op=.12) + f'<path d="{lit}" fill="#FFFFFF" opacity=".1"/>'


def d5_glow_depths(p):
    defs, s = sky(p, "#4A5A86", "#7F96B2", "#5F739B")
    defs += rad(p + "mist", [(0, "#A9C0D6", .5), (1, "#A9C0D6", 0)])
    for i, c in enumerate(("#D8B4D8", "#A8DCE0", "#E8BDC4", "#D6E4B6")):
        defs += rad(p + f"jh{i}", [(0, c, .5), (1, c, 0)])
    defs += rad(p + "lure", [(0, "#F0ECC8", .9), (1, "#F0ECC8", 0)])
    far = f'<ellipse cx="960" cy="640" rx="1000" ry="420" fill="url(#{p}mist)"/>'
    for i, (x, h, w) in enumerate(((60, 420, 210), (330, 260, 150), (760, 300, 170), (1500, 380, 200), (1840, 450, 220))):
        far += spire(x, 900, w, h, "#627AA6", 90 + i)
    # angler fish, far away
    ax, ay = 1060, 300
    far += (f'<path d="M{ax + 36} {ay - 24} Q{ax + 78} {ay - 96} {ax + 118} {ay - 70}" fill="none" stroke="#5E71A0" stroke-width="5" stroke-linecap="round"/>'
            + an("pulse", f'<circle cx="{ax + 118}" cy="{ay - 70}" r="44" fill="url(#{p}lure)"/>', 2.8, .6)
            + f'<circle cx="{ax + 118}" cy="{ay - 70}" r="9" fill="#EFEBC9"/>'
            f'<path d="M{ax - 34} {ay - 10} Q{ax - 72} {ay - 30} {ax - 70} {ay + 14} Q{ax - 66} {ay + 4} {ax - 34} {ay + 12}Z" fill="#5E71A0"/>'
            f'<circle cx="{ax}" cy="{ay}" r="40" fill="#6479A6" stroke="#7E92BA" stroke-width="3"/>'
            f'<path d="M{ax + 4} {ay + 6} Q{ax + 24} {ay + 36} {ax + 44} {ay + 6}Z" fill="#4E6090"/>'
            + "".join(f'<path d="M{ax + 10 + i * 8} {ay + 8 + (i % 2)} l3 9 l3 -9Z" fill="#E5ECF3"/>' for i in range(4))
            + f'<circle cx="{ax + 20}" cy="{ay - 12}" r="8" fill="#E9EEF5"/><circle cx="{ax + 22}" cy="{ay - 12}" r="3.5" fill="#44527A"/>')
    # jellyfish
    far += an("bob", jelly(560, 300, 82, "#D8B4D8", 3, p + "jh0"), 6.5, 1)
    far += an("bob", jelly(1450, 250, 100, "#A8DCE0", 4, p + "jh1", 6), 8, 4)
    far += an("bob", jelly(840, 470, 52, "#E8BDC4", 5, p + "jh2", 4), 5.2, 2)
    far += an("bob", jelly(1760, 470, 62, "#D6E4B6", 6, p + "jh3", 5), 7, 0)
    for gi, c in enumerate(("#CDEBEF", "#F0D5E4")):
        far += an("twinkle", motes(70 + gi, 26, 40, 1880, 120, 860, c, .85), 3 + gi * 1.3, gi * 1.7)
    near = hills(905, 9, 560, 1.2, "#6F86AD", "#8AA0C2", dy=-6)
    for x, y, r in ((420, 930, 40), (1010, 940, 54), (1590, 935, 36), (160, 945, 30)):
        near += f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .55:.0f}" fill="#7F96B9" stroke="#93A8C8" stroke-width="2"/>'
    near += "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#CDEBEF" opacity=".8"/>' for x, y in ((420, 892), (1012, 906), (1600, 902)))
    near += an("fall rev", bubble_tile(24, 13, 40, 1880, 3, 8, "#DCEBF5"), 27, 0)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- DREAMLAND

def puff(x, y, w, h, fill, seed=0, shadow=True, under=None, op=.10):
    """A cotton-wool cloud card sitting on baseline y: overlapping round bumps on a flat pill."""
    r = rng(seed)
    n = max(3, int(w / (h * .62)))
    x0 = x - w / 2
    d = ""
    for i in range(n):
        t = i / (n - 1)
        rr = h * r.uniform(.36, .5) * (1 - .3 * abs(t - .5) * 2)
        cx, cy = x0 + w * t, y - rr
        d += f"M{cx - rr:.0f} {cy:.0f} a{rr:.0f} {rr:.0f} 0 1 0 {2 * rr:.0f} 0 a{rr:.0f} {rr:.0f} 0 1 0 {-2 * rr:.0f} 0Z"
    xa, xb = x0 + h * .1, x0 + w - h * .1
    d += f"M{xa:.0f} {y - h * .32:.0f} V{y} H{xb:.0f} V{y - h * .32:.0f}Z"
    out = shadow_card(d, fill, None, dy=9, op=op) if shadow else f'<path d="{d}" fill="{fill}"/>'
    if under:
        out += f'<path d="M{xa:.0f} {y - h * .16:.0f} V{y} H{xb:.0f} V{y - h * .16:.0f}Z" fill="{under}" opacity=".7"/>'
    return out


def tower(x, w, base, top, roof_h, roof, wall, edge):
    out = shadow_card(f"M{x - w / 2:.0f} {base} V{top} H{x + w / 2:.0f} V{base}Z", wall, edge, 3, dy=8, op=.12)
    out += shadow_card(f"M{x - w * .62:.0f} {top + 4} L{x} {top - roof_h} L{x + w * .62:.0f} {top + 4}Z", roof, darken(roof, .15), 3, dy=6, op=.12)
    out += f'<path d="M{x - w * .62:.0f} {top + 4} Q{x} {top + 16} {x + w * .62:.0f} {top + 4}" fill="none" stroke="{lighten(roof, .35)}" stroke-width="5" stroke-linecap="round"/>'
    wy = top + (base - top) * .3
    out += f'<path d="M{x - w * .13:.0f} {wy + w * .3:.0f} V{wy:.0f} a{w * .13:.0f} {w * .13:.0f} 0 0 1 {w * .26:.0f} 0 V{wy + w * .3:.0f}Z" fill="#B9C3DE" opacity=".85"/>'
    return out


def z1_cloud_kingdom(p):
    defs, s = sky(p, "#B7CCE8", "#F7E8DD", "#DFDDEE")
    defs += rad(p + "sun", [(0, "#FFF7E2", .9), (1, "#FFF7E2", 0)])
    far = an("pulse", f'<circle cx="960" cy="560" r="620" fill="url(#{p}sun)"/>', 7, 1)
    fan = ""
    for i in range(16):
        a0, a1 = math.radians(-90 + i * 11.25), math.radians(-90 + i * 11.25 + 5)
        fan += f'<path d="M960 560 L{960 + 1500 * math.sin(a0):.0f} {560 - 1500 * math.cos(a0):.0f} L{960 + 1500 * math.sin(a1):.0f} {560 - 1500 * math.cos(a1):.0f}Z" fill="#FFF8E6" opacity=".2"/>'
    far += an("sweep", fan, 18, 3, (960, 560))
    cols = ["#E8B4BA", "#F0CBA8", "#F2E3AA", "#C3DEB9", "#B1D0E8", "#C7B8E2"]
    bows = "".join(f'<path d="M{1000 - r} 800 A{r} {r} 0 0 1 {1000 + r} 800" fill="none" stroke="{c}" stroke-width="26"/>' for r, c in zip(range(560, 400, -26), cols))
    far += an("pulse", f'<g opacity=".78">{bows}</g>', 6.5, 2)
    far += (an("drift", puff(300, 300, 280, 80, "#F9F4F6", 1), 26, 2) + an("drift", puff(1580, 250, 320, 90, "#F6EBEF", 2), 32, 11)
            + an("drift", puff(1720, 450, 240, 70, "#EEF1F9", 3), 28, 19) + puff(560, 470, 220, 64, "#F3EAF3", 4))
    # the castle
    ox, by = 880, 785
    wall, edge = "#F1EAF3", "#C2B6D0"
    cast = shadow_card(f"M{ox - 140} {by} V{by - 200} H{ox + 140} V{by}Z", wall, edge, 3, dy=9, op=.12)
    cast += "".join(f'<rect x="{ox - 140 + i * 40}" y="{by - 218}" width="24" height="20" fill="{wall}" stroke="{edge}" stroke-width="3"/>' for i in range(7))
    cast += tower(ox - 200, 80, by, by - 320, 120, "#B5C8E6", wall, edge) + tower(ox + 200, 80, by, by - 280, 110, "#BFE0CC", wall, edge)
    cast += tower(ox, 110, by - 150, by - 410, 160, "#E8B9C0", wall, edge)
    cast += tower(ox - 100, 58, by, by - 250, 80, "#EBDDAE", wall, edge) + tower(ox + 100, 58, by, by - 240, 76, "#C9B8E2", wall, edge)
    cast += f'<path d="M{ox - 40} {by} V{by - 70} Q{ox - 40} {by - 118} {ox} {by - 118} Q{ox + 40} {by - 118} {ox + 40} {by - 70} V{by}Z" fill="#BFB3D2" stroke="{edge}" stroke-width="3"/>'
    cast += "".join(f'<path d="M{wx - 11} {by - 120} V{by - 146} a11 11 0 0 1 22 0 V{by - 120}Z" fill="#B9C3DE" opacity=".85"/>' for wx in (ox - 120, ox + 120))
    far += cast
    for fx, fy, fc, dur, dl in ((ox - 200, by - 440, "#E8A9B2", 2.6, 0), (ox, by - 570, "#F2D88E", 3.0, 1), (ox + 200, by - 390, "#9EC9AE", 2.4, 2)):
        far += (f'<path d="M{fx} {fy + 42} V{fy}" stroke="#A89BB6" stroke-width="4"/>'
                + an("flag", f'<path d="M{fx} {fy} L{fx + 42} {fy + 11} L{fx} {fy + 24}Z" fill="{fc}"/>', dur, dl, (fx, fy + 12)))
    far += an("glide", gull(300, 340, 1.5) + gull(380, 305, 1.2) + gull(240, 295, 1.0), 60, 14) + an("glide", gull(1300, 230, 1.4) + gull(1390, 258, 1.1), 74, 50)
    for gi, pts in enumerate((((700, 330), (1100, 300), (880, 150), (560, 560), (1250, 520)), ((780, 200), (1000, 430), (460, 330), (1400, 340), (680, 600)))):
        far += an("twinkle", "".join(sparkle(x, y, 12 + (i % 3) * 4, "#FFFFFF", .95) for i, (x, y) in enumerate(pts)), 2.6 + gi * 1.1, gi * 1.4)
    # cloud bank and front row
    far += puff(200, 880, 520, 140, "#E5DFEF", 5) + puff(720, 890, 540, 130, "#EAE4F2", 6) + puff(1280, 880, 560, 140, "#E5DFEF", 7) + puff(1780, 890, 520, 140, "#EAE4F2", 8)
    near = an("wave", puff(160, 975, 500, 120, "#FBF6F6", 9, under="#EEE6F0") + puff(640, 985, 480, 100, "#F9F2F5", 10, under="#EEE6F0")
              + puff(1120, 975, 520, 120, "#FBF6F6", 11, under="#EEE6F0") + puff(1620, 985, 560, 110, "#F9F2F5", 12, under="#EEE6F0"), 12, 0)
    return defs, [("sky", s), ("far", far), ("near", near)]


def tree(x, y, s, c):
    return (f'<rect x="{x - 4 * s:.0f}" y="{y - 26 * s:.0f}" width="{8 * s:.0f}" height="{28 * s:.0f}" fill="#9C8468"/>'
            f'<circle cx="{x - 15 * s:.0f}" cy="{y - 36 * s:.0f}" r="{19 * s:.0f}" fill="{c}"/><circle cx="{x + 15 * s:.0f}" cy="{y - 36 * s:.0f}" r="{19 * s:.0f}" fill="{c}"/>'
            f'<circle cx="{x}" cy="{y - 52 * s:.0f}" r="{26 * s:.0f}" fill="{c}"/><circle cx="{x - 8 * s:.0f}" cy="{y - 58 * s:.0f}" r="{12 * s:.0f}" fill="{lighten(c, .3)}" opacity=".7"/>')


def house(x, y, s, wall, roof):
    w, h = 64 * s, 46 * s
    return (shadow_card(f"M{x - w / 2:.0f} {y} V{y - h:.0f} H{x + w / 2:.0f} V{y}Z", wall, "#C9BBA3", 2.5, dy=5, op=.12)
            + shadow_card(f"M{x - w * .62:.0f} {y - h + 3:.0f} L{x:.0f} {y - h - 38 * s:.0f} L{x + w * .62:.0f} {y - h + 3:.0f}Z", roof, darken(roof, .15), 2.5, dy=4, op=.12)
            + f'<rect x="{x - 8 * s:.0f}" y="{y - 24 * s:.0f}" width="{16 * s:.0f}" height="{24 * s:.0f}" rx="{5 * s:.0f}" fill="#A99880"/>'
            f'<rect x="{x + 16 * s:.0f}" y="{y - 36 * s:.0f}" width="{12 * s:.0f}" height="{12 * s:.0f}" fill="#CFE0EA"/>')


def island(x, y, w, depth, seed, rock="#BDAE9D", grass="#B4CFA3", items="", wf=None, wid=""):
    """A floating island card: grass lip with scallops, striped rock cone, hanging roots, items on top."""
    r = rng(seed)
    n = 7
    fr = lambda i: (1 - (i / n) ** 1.5) ** .7
    L = [(x - w / 2 * fr(i) * r.uniform(.93, 1.04) + 8, y + 12 + depth * (i / n) ** 1.1) for i in range(n)]
    R = [(x + w / 2 * fr(i) * r.uniform(.93, 1.04) - 8, y + 12 + depth * (i / n) ** 1.1) for i in range(n - 1, -1, -1)]
    tip = (x + r.uniform(-.06, .06) * w, y + depth + 12)
    d = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in L + [tip] + R) + "Z"
    out = ""
    if wf:  # waterfall behind the rock so it spills from the lip
        wx = wf
        out += (f'<rect x="{wx - 7}" y="{y + 10}" width="14" height="{depth + 250}" fill="url(#{wid})"/>'
                f'<path class="an march" style="animation-duration: 1.1s" d="M{wx} {y + 10} V{y + depth + 260}" stroke="url(#{wid})" stroke-width="6" stroke-dasharray="10 8" fill="none"/>')
    out += shadow_card(d, rock, darken(rock, .12), 3, dy=10, op=.12)
    for k in (.25, .5, .72):
        xl, xr = x - w / 2 * fr(int(k * n)) + 14, x + w / 2 * fr(int(k * n)) - 14
        yy = y + 12 + depth * k ** 1.1
        out += f'<path d="M{xl:.0f} {yy:.0f} Q{x:.0f} {yy + 14:.0f} {xr:.0f} {yy:.0f}" fill="none" stroke="{lighten(rock, .3)}" stroke-width="3" opacity=".6"/>'
    for _ in range(5):
        rx = x + r.uniform(-.36, .36) * w
        out += f'<path d="M{rx:.0f} {y + 16 + depth * .12:.0f} q{r.uniform(-12, 12):.0f} {r.uniform(30, 60):.0f} {r.uniform(-8, 8):.0f} {r.uniform(70, 120):.0f}" fill="none" stroke="#8E8068" stroke-width="3" stroke-linecap="round" opacity=".6"/>'
    m = max(4, int(w / 56))
    step = w / m
    g = f"M{x - w / 2:.0f} {y} Q{x:.0f} {y - w * .09:.0f} {x + w / 2:.0f} {y}" + "".join(f" q{-step / 2:.0f} 24 {-step:.0f} 0" for _ in range(m)) + "Z"
    out += shadow_card(g, grass, darken(grass, .14), 3, dy=7, op=.12)
    out += f'<path d="M{x - w * .4:.0f} {y - w * .03:.0f} Q{x:.0f} {y - w * .1:.0f} {x + w * .4:.0f} {y - w * .03:.0f}" fill="none" stroke="{lighten(grass, .35)}" stroke-width="5" stroke-linecap="round" opacity=".7"/>'
    return out + items


def surf(x, y, w, tx):
    t = (tx - (x - w / 2)) / w
    return y - 2 * t * (1 - t) * w * .09 + 4


def z2_floating_isles(p):
    defs, s = sky(p, "#BDD3EA", "#F6E6DC", "#E1E0EE")
    far = an("drift", cloud(300, 520, 1.3, "#F8F4F6"), 30, 3) + an("drift", cloud(1020, 680, 1.0, "#F6EEF2"), 38, 14) + an("drift", cloud(1700, 250, .9, "#F8F4F6"), 34, 22)
    # hazy far islands
    far += island(190, 190, 150, 70, 41, "#D6D9E6", "#C7D9CC") + an("bob", island(1330, 135, 130, 60, 42, "#D6D9E6", "#C7D9CC"), 7, 3)
    wfs = []
    for i, (wx, wy, ww, dp) in enumerate(((420, 330, 440, 240), (1560, 390, 520, 260), (1790, 160, 200, 120))):
        wfs.append((p + f"wf{i}", wy + 10, wy + dp + 260))
    for gid, y1, y2 in wfs:
        defs += fade(gid, "#FFFFFF", .85, 0, y1, y2, True)
    i1 = tree(470, surf(420, 330, 440, 470), 1.1, "#9CC299") + house(350, surf(420, 330, 440, 350), 1.1, "#F1E7D2", "#D9A9A3") + tree(270, surf(420, 330, 440, 270), .8, "#A9C9A0")
    i2 = tree(1050, surf(1070, 230, 300, 1050), 1.1, "#A5C9A0") + house(1130, surf(1070, 230, 300, 1130), .8, "#EFE4D4", "#A9BCD6")
    i3 = (house(1470, surf(1560, 390, 520, 1470), 1.1, "#F1E7D2", "#A9BCD6") + house(1610, surf(1560, 390, 520, 1610), 1.3, "#F4EBDD", "#D9A9A3")
          + tree(1390, surf(1560, 390, 520, 1390), 1.0, "#9CC299") + tree(1730, surf(1560, 390, 520, 1730), 1.1, "#A9C9A0"))
    i4 = tree(740, surf(790, 560, 260, 740), 1.0, "#A5C9A0") + house(840, surf(790, 560, 260, 840), .8, "#EFE4D4", "#D9A9A3")
    i5 = tree(1790, surf(1790, 160, 200, 1790), .9, "#9CC299")
    far += an("bob", island(420, 330, 440, 240, 1, "#BFB0A0", "#B4CFA3", i1, 420 - 220 + 40, wfs[0][0]), 7.5, 1)
    far += an("bob", island(1070, 230, 300, 170, 2, "#C4B6A6", "#B9D3A8", i2), 6.2, 4)
    far += an("bob", island(1560, 390, 520, 260, 3, "#BCAE9E", "#B4CFA3", i3, 1560 + 260 - 44, wfs[1][0]), 8.4, 2)
    far += an("bob", island(790, 560, 260, 130, 4, "#C2B4A4", "#B9D3A8", i4), 5.6, 5)
    far += an("bob", island(1790, 160, 200, 120, 5, "#C6B8A8", "#B4CFA3", i5, 1790 - 100 + 30, wfs[2][0]), 9.2, 0)
    far += an("glide", gull(300, 560) + gull(350, 535, .8), 62, 20)
    near = an("wave", puff(100, 985, 500, 120, "#FBF6F6", 21, under="#EEE6F0") + puff(600, 990, 460, 100, "#F9F2F5", 22, under="#EEE6F0")
              + puff(1100, 985, 520, 120, "#FBF6F6", 23, under="#EEE6F0") + puff(1640, 990, 560, 110, "#F9F2F5", 24, under="#EEE6F0"), 13, 0)
    return defs, [("sky", s), ("far", far), ("near", near)]


def crater(x, y, rx, ry, sw=4):
    return (f'<ellipse cx="{x}" cy="{y + 5}" rx="{rx}" ry="{ry}" fill="{INK}" opacity=".08"/>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#8D95B9" stroke="#B4BBD6" stroke-width="{sw}"/>'
            f'<ellipse cx="{x - rx * .06:.0f}" cy="{y - ry * .12:.0f}" rx="{rx * .78:.0f}" ry="{ry * .6:.0f}" fill="#7F88AE" opacity=".6"/>')


def rocket(x, base, s):
    pink, body, edge = "#D9A4AC", "#E4E8F2", "#AEB6D2"
    g = (f'<path d="M-26 -60 L-36 -4 H36 L26 -60Z" fill="#B3BAD3"/>'
         f'<path d="M-34 -70 L-60 -8 L-60 6 L-34 -30Z" fill="{pink}" stroke="{darken(pink, .15)}" stroke-width="3" stroke-linejoin="round"/>'
         f'<path d="M34 -70 L60 -8 L60 6 L34 -30Z" fill="{pink}" stroke="{darken(pink, .15)}" stroke-width="3" stroke-linejoin="round"/>'
         f'<path d="M0 -250 C44 -200 44 -110 38 -56 H-38 C-44 -110 -44 -200 0 -250Z" fill="{body}" stroke="{edge}" stroke-width="3.5"/>'
         f'<path d="M0 -250 C28 -222 38 -196 40 -184 H-40 C-38 -196 -28 -222 0 -250Z" fill="{pink}" stroke="{darken(pink, .15)}" stroke-width="3"/>'
         f'<path d="M-40 -64 H40" stroke="{edge}" stroke-width="5"/><circle cx="0" cy="-130" r="22" fill="#A9C4DA" stroke="#9AA4C2" stroke-width="7"/>'
         f'<path d="M-9 -138 Q0 -148 10 -139" stroke="#FFFFFF" stroke-width="4" fill="none" stroke-linecap="round" opacity=".8"/>'
         f'<path d="M-44 -34 L-70 0 M44 -34 L70 0" stroke="{edge}" stroke-width="6" stroke-linecap="round"/>'
         f'<ellipse cx="-70" cy="2" rx="12" ry="4" fill="{edge}"/><ellipse cx="70" cy="2" rx="12" ry="4" fill="{edge}"/>')
    return f'<g transform="translate({x} {base}) scale({s})"><ellipse cx="0" cy="6" rx="90" ry="9" fill="{INK}" opacity=".12"/>{g}</g>'


def dome(x, y, r, base_w, ant_h, lid):
    out = shadow_card(f"M{x - r} {y} A{r} {r} 0 0 1 {x + r} {y}Z", "#DCE0EE", "#B3BAD3", 4, dy=10, op=.14)
    out += f'<path d="M{x} {y} V{y - r} M{x - r * .5:.0f} {y} Q{x - r * .52:.0f} {y - r * .7:.0f} {x - r * .22:.0f} {y - r * .96:.0f} M{x + r * .5:.0f} {y} Q{x + r * .52:.0f} {y - r * .7:.0f} {x + r * .22:.0f} {y - r * .96:.0f}" fill="none" stroke="#B3BAD3" stroke-width="3"/>'
    out += f'<path d="M{x - r * .93:.0f} {y - r * .3:.0f} Q{x} {y - r * .45:.0f} {x + r * .93:.0f} {y - r * .3:.0f}" fill="none" stroke="#B3BAD3" stroke-width="3"/>'
    out += "".join(f'<rect x="{x + k * r * .3 - r * .1:.0f}" y="{y - r * .27:.0f}" width="{r * .2:.0f}" height="{r * .22:.0f}" rx="{r * .06:.0f}" fill="#A9C4DA" opacity=".9"/>' for k in (-2, -1, 0, 1, 2) if abs(k * r * .3) < r * .8)
    out += f'<rect x="{x - base_w / 2}" y="{y - 4}" width="{base_w}" height="26" rx="6" fill="#B8BFD8" stroke="#9AA3C4" stroke-width="3"/>'
    ty = y - r
    out += f'<path d="M{x} {ty} V{ty - ant_h} M{x - 14} {ty - ant_h * .4:.0f} L{x + 14} {ty - ant_h * .6:.0f} M{x + 14} {ty - ant_h * .4:.0f} L{x - 14} {ty - ant_h * .6:.0f}" stroke="#9AA3C4" stroke-width="4" stroke-linecap="round"/>'
    out += (an("pulse", f'<circle cx="{x}" cy="{ty - ant_h}" r="30" fill="url(#{lid})"/>', 1.8, 0.3 + x % 3)
            + f'<circle cx="{x}" cy="{ty - ant_h}" r="8" fill="#E8B6BC" stroke="#B88A92" stroke-width="2"/>')
    return out


def z3_moon_base(p):
    defs, s = sky(p, "#38487A", "#7283AD", "#55669A")
    ex, ey, er = 1450, 300, 135
    defs += f'<clipPath id="{p}ec"><circle cx="{ex}" cy="{ey}" r="{er}"/></clipPath>'
    defs += rad(p + "eh", [(0, "#BFD6EE", .55), (.55, "#9DBAD9", .22), (1, "#9DBAD9", 0)])
    defs += rad(p + "es", [(0, "#FFFFFF", .16), (.65, "#2F3B66", 0), (1, "#2F3B66", .38)], .36, .32, .8)
    defs += rad(p + "lamp", [(0, "#F0C2C8", .85), (1, "#F0C2C8", 0)])
    far = ""
    for gi, (n, c) in enumerate(((34, "#F1EBD5"), (26, "#DCE4F5"))):
        far += an("twinkle", motes(50 + gi, n, 30, 1890, 20, 640, c, .8), 3.2 + gi * 1.5, gi * 1.3)
    far += an("twinkle", "".join(sparkle(x, y, r, "#F5EFD9", .9) for x, y, r in ((300, 150, 14), (720, 90, 11), (1100, 210, 13), (1780, 120, 12), (180, 420, 10), (980, 420, 9))), 4.4, .6)
    far += an("pulse", f'<circle cx="{ex}" cy="{ey}" r="{er * 2.2:.0f}" fill="url(#{p}eh)"/>', 6, 1)
    far += f'<circle cx="{ex}" cy="{ey + 8}" r="{er}" fill="{INK}" opacity=".14"/><circle cx="{ex}" cy="{ey}" r="{er}" fill="#86AACD"/>'
    far += (f'<g clip-path="url(#{p}ec)"><path d="M1340 220 Q1380 200 1420 230 Q1440 270 1410 300 Q1380 290 1350 330 Q1320 290 1340 220Z" fill="#AEC2A0"/>'
            f'<path d="M1480 330 Q1530 300 1570 340 Q1560 400 1510 420 Q1470 390 1480 330Z" fill="#AEC2A0"/><path d="M1390 380 Q1430 370 1440 410 Q1410 440 1380 420Z" fill="#B9C79F"/>'
            f'<path d="M1330 270 Q1400 250 1560 275 M1350 350 Q1450 330 1580 360 M1380 205 Q1450 190 1540 220" fill="none" stroke="#FFFFFF" stroke-width="11" stroke-linecap="round" opacity=".55"/>'
            f'<circle cx="{ex}" cy="{ey}" r="{er}" fill="url(#{p}es)"/></g>')
    # moonscape
    ridge = "M-20 760 " + " ".join(f"L{x} {700 - ((x * 7) % 5) * 14 - (30 if x % 360 < 120 else 0)}" for x in range(0, 1941, 90)) + " L1940 760Z"
    far += f'<path d="{ridge}" fill="#7A87B2" stroke="#7A87B2" stroke-width="6" stroke-linejoin="round"/>'
    far += hills(715, 14, 760, .5, "#8892B8")
    far += crater(600, 742, 80, 11, 2.5) + crater(930, 738, 60, 9, 2.5) + crater(1840, 745, 80, 12, 2.5)
    far += an("glide", f'<g transform="translate(120 200)"><path d="M-70 -10 H-20 V12 H-70Z M20 -10 H70 V12 H20Z" fill="#8FA4C8" stroke="#6F84AA" stroke-width="2.5"/>'
                       f'<path d="M-45 -10 V12 M45 -10 V12" stroke="#6F84AA" stroke-width="2"/><rect x="-20" y="-14" width="40" height="30" rx="6" fill="#DCE0EE" stroke="#AEB6D2" stroke-width="3"/><path d="M0 -14 V-30" stroke="#AEB6D2" stroke-width="3"/><circle cx="0" cy="-32" r="3.5" fill="#E8B6BC"/></g>', 62, 20)
    far += rocket(740, 800, .95)
    far += hills(800, 10, 600, 1.4, "#9BA3C4")
    far += dome(1560, 876, 150, 330, 150, p + "lamp") + dome(1810, 880, 74, 170, 90, p + "lamp")
    far += f'<path d="M1710 860 H1740" stroke="#9AA3C4" stroke-width="12"/>'
    far += crater(520, 870, 120, 18) + crater(1000, 880, 80, 12) + crater(1330, 886, 100, 14)
    near = hills(905, 8, 520, 2.3, "#B2B9D2", "#9AA2C0", dy=-6)
    near += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * .55:.0f}" fill="#A3ABC7" stroke="#C4CADF" stroke-width="2"/>' for x, y, rx in ((640, 950, 26), (1380, 960, 20), (60, 940, 30), (1860, 945, 24)))
    near += an("fall rev", tile(motes(60, 22, 40, 1880, 0, H, "#E6E3F4", .7)), 90, 0) + an("fall rev", tile(motes(61, 12, 40, 1880, 0, H, "#FFFFFF", .55)), 60, 25)
    return defs, [("sky", s), ("far", far), ("near", near)]


def wband(y0, y1, c, amp, wl, ph, x0=690, x1=1340):
    pts = " L".join(f"{x} {y0 + amp * math.sin(x / wl * 2 * math.pi + ph):.0f}" for x in range(x0, x1 + 1, 20))
    return f'<path d="M{pts} L{x1} {y1} L{x0} {y1}Z" fill="{c}"/>'


def z4_ringed_planet(p):
    defs, s = sky(p, "#3F4585", "#7078B2", "#5660A0")
    cx, cy, R = 1010, 400, 290
    defs += f'<clipPath id="{p}pc"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>'
    defs += rad(p + "ph", [(0, "#C9C3F0", .5), (.6, "#A9A6E0", .2), (1, "#A9A6E0", 0)])
    defs += rad(p + "ps", [(0, "#FFFFFF", .18), (.6, "#2F3270", 0), (1, "#2F3270", .42)], .34, .3, .85)
    defs += rad(p + "n1", [(0, "#E8AACD", .5), (1, "#E8AACD", 0)])
    defs += rad(p + "n2", [(0, "#86A8EA", .45), (1, "#86A8EA", 0)])
    far = an("drift", f'<ellipse cx="380" cy="320" rx="520" ry="230" fill="url(#{p}n1)" transform="rotate(-18 380 320)"/>', 30, 4)
    far += an("drift", f'<ellipse cx="1600" cy="220" rx="480" ry="200" fill="url(#{p}n2)" transform="rotate(14 1600 220)"/>', 38, 15)
    far += an("drift", f'<ellipse cx="1500" cy="640" rx="420" ry="150" fill="url(#{p}n1)" transform="rotate(-8 1500 640)"/>', 44, 22)
    for gi, (n, c) in enumerate(((34, "#EDE8F8"), (28, "#D6DEF5"), (18, "#F4E6EE"))):
        far += an("twinkle", motes(80 + gi, n, 20, 1900, 20, 760, c, .85), 3 + gi * 1.2, gi * 1.5)
    far += an("pulse", f'<circle cx="{cx}" cy="{cy}" r="{R * 1.6:.0f}" fill="url(#{p}ph)"/>', 7, 2)
    ring = ((600, 125, 14, "#E4D6E8"), (560, 117, 36, "#D2C3DF"), (514, 108, 22, "#E8DDEA"), (478, 100, 8, "#BFB2D8"))
    far += f'<g transform="translate({cx} {cy}) rotate(-16)" fill="none">' + "".join(f'<ellipse rx="{rx}" ry="{ry}" stroke="{c}" stroke-width="{sw}"/>' for rx, ry, sw, c in ring) + '</g>'
    far += f'<circle cx="{cx}" cy="{cy + 12}" r="{R}" fill="{INK}" opacity=".12"/><circle cx="{cx}" cy="{cy}" r="{R}" fill="#B3A9DA"/>'
    bands = [(130, "#BDB3DF"), (210, "#CDB3D2"), (268, "#AAB5E2"), (338, "#D8BFCD"), (410, "#B5A8D8"), (478, "#C9C4E8"), (548, "#A1ABDC"), (615, "#BAA4D0")]
    far += f'<g clip-path="url(#{p}pc)">' + "".join(wband(y, 760, c, 7 + (i % 3) * 3, 220 + i * 31, i * 1.3) for i, (y, c) in enumerate(bands))
    far += (f'<ellipse cx="1110" cy="498" rx="62" ry="28" fill="#DCAABA" opacity=".7"/><ellipse cx="1110" cy="498" rx="36" ry="14" fill="#E8C0CA" opacity=".7"/>'
            f'<g transform="translate({cx} {cy}) rotate(-16)"><path d="M-560 12 A560 117 0 0 0 560 12" fill="none" stroke="{INK}" stroke-width="30" opacity=".12"/></g>'
            f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#{p}ps)"/></g>')
    far += f'<g transform="translate({cx} {cy}) rotate(-16)" fill="none">' + "".join(f'<path d="M{-rx} 0 A{rx} {ry} 0 0 0 {rx} 0" stroke="{c}" stroke-width="{sw}"/>' for rx, ry, sw, c in ring) + '</g>'
    far += an("spin", f'<circle cx="{cx}" cy="{cy - 470}" r="26" fill="#E6DCEC" stroke="#C7BBD6" stroke-width="3"/><circle cx="{cx - 8}" cy="{cy - 478}" r="6" fill="#C7BBD6"/><circle cx="{cx + 9}" cy="{cy - 462}" r="4" fill="#C7BBD6"/>', 120, 0, (cx, cy))
    far += an("spin rev", f'<circle cx="{cx + 395}" cy="{cy}" r="34" fill="#C9D5EE" stroke="#A8B6D6" stroke-width="3"/><circle cx="{cx + 386}" cy="{cy - 10}" r="8" fill="#A8B6D6"/><circle cx="{cx + 404}" cy="{cy + 12}" r="5" fill="#A8B6D6"/>', 76, 20, (cx, cy))
    near = f'<path d="{wave_path(900, 22, 420, .6)}" fill="#8A82BE" opacity=".45"/><path d="{wave_path(940, 18, 360, 2.2)}" fill="#9A92C8" opacity=".5"/>'
    near += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * .6:.0f}" fill="#8C85BE" stroke="#A9A3D2" stroke-width="2"/>' for x, y, rx in ((70, 930, 40), (1860, 925, 46), (700, 950, 24), (1480, 945, 28)))
    return defs, [("sky", s), ("far", far), ("near", near)]


def lollipop(x, base, h, r, c1, c2):
    top = base - h
    pts = " L".join(f"{x + r * .86 * (i / 68) * math.cos(i * .28):.1f} {top + r * .86 * (i / 68) * math.sin(i * .28):.1f}" for i in range(69))
    return (f'<rect x="{x - 5}" y="{top}" width="10" height="{h}" rx="5" fill="#F4ECE0" stroke="#D8CDBE" stroke-width="2"/>'
            f'<circle cx="{x + 8}" cy="{top + 9}" r="{r}" fill="{INK}" opacity=".12"/>'
            f'<circle cx="{x}" cy="{top}" r="{r}" fill="{c1}" stroke="{darken(c1, .14)}" stroke-width="3"/>'
            f'<path d="M{pts}" fill="none" stroke="{c2}" stroke-width="{r * .17:.0f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M{x - r * .7:.0f} {top - r * .3:.0f} Q{x - r * .5:.0f} {top - r * .72:.0f} {x - r * .1:.0f} {top - r * .8:.0f}" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" opacity=".6"/>')


def cane(x, base, h, c="#D98F9C"):
    r = h * .17
    d = f"M{x} {base} V{base - h + r:.0f} A{r:.0f} {r:.0f} 0 0 1 {x + 2 * r:.0f} {base - h + r:.0f} V{base - h + r * 1.5:.0f}"
    return (f'<path d="{d}" fill="none" stroke="#D9CABF" stroke-width="23" stroke-linecap="round" stroke-linejoin="round" transform="translate(5 7)" opacity=".5"/>'
            f'<path d="{d}" fill="none" stroke="#F8F1EA" stroke-width="20" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{c}" stroke-width="20" stroke-dasharray="13 17" stroke-linecap="butt"/>')


def ginger(x, base, w, h, rh, wall="#CDAE90", roof="#B89478"):
    ice = "#FBF5EC"
    out = shadow_card(f"M{x - w / 2} {base} V{base - h} H{x + w / 2} V{base}Z", wall, darken(wall, .2), 3, dy=9, op=.12)
    out += shadow_card(f"M{x - w / 2 - 16} {base - h + 6} L{x} {base - h - rh} L{x + w / 2 + 16} {base - h + 6}Z", roof, darken(roof, .18), 3, dy=7, op=.12)
    out += f'<path d="M{x - w / 2 - 16} {base - h + 6} L{x} {base - h - rh} L{x + w / 2 + 16} {base - h + 6}" fill="none" stroke="{ice}" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"/>'
    m = int((w + 32) / 28)
    out += f'<path d="M{x - w / 2 - 16} {base - h + 6} h{w + 32}" stroke="{ice}" stroke-width="8" stroke-linecap="round"/>'
    out += "".join(f'<path d="M{x - w / 2 - 16 + i * (w + 32) / m:.0f} {base - h + 8} q{(w + 32) / m / 2:.0f} 22 {(w + 32) / m:.0f} 0" fill="{ice}"/>' for i in range(m))
    gc = ["#E8A9B4", "#A9D0BC", "#A9C3E6", "#EBD79C"]
    for i in range(4):
        t = (i + 1) / 5
        out += f'<circle cx="{x - (w / 2 + 6) * (1 - t) * 1.0 - 4 + 0:.0f}" cy="{base - h + 6 - (rh + 6) * t:.0f}" r="7" fill="{gc[i]}" stroke="{ice}" stroke-width="2"/>'
        out += f'<circle cx="{x + (w / 2 + 6) * (1 - t) + 4:.0f}" cy="{base - h + 6 - (rh + 6) * t:.0f}" r="7" fill="{gc[(i + 2) % 4]}" stroke="{ice}" stroke-width="2"/>'
    out += f'<path d="M{x - w * .13:.0f} {base} V{base - h * .5:.0f} a{w * .13:.0f} {w * .13:.0f} 0 0 1 {w * .26:.0f} 0 V{base}Z" fill="#9F7E66" stroke="{ice}" stroke-width="4"/>'
    for k, wx in enumerate((x - w * .33, x + w * .33)):
        out += (f'<rect x="{wx - 14:.0f}" y="{base - h * .72:.0f}" width="28" height="28" rx="6" fill="{["#B9D3E8", "#EBC3CC"][k]}" stroke="{ice}" stroke-width="4"/>'
                f'<path d="M{wx:.0f} {base - h * .72:.0f} v28 M{wx - 14:.0f} {base - h * .72 + 14:.0f} h28" stroke="{ice}" stroke-width="3"/>')
    return out


def sprinkles(seed, n, cols):
    r = rng(seed)
    items = ""
    for _ in range(n):
        x, y, a, c = r.randint(20, 1900), r.randint(0, H), r.randint(0, 179), r.choice(cols)
        items += f'<rect x="{x - 8}" y="{y - 3}" width="16" height="6" rx="3" fill="{c}" transform="rotate({a} {x} {y})"/>'
    return tile(items)


def z5_candy_land(p):
    defs, s = sky(p, "#F4DEE5", "#FAEEDF", "#F7E5E6")
    far = an("drift", puff(280, 260, 320, 90, "#F3CFDB", 31), 28, 3) + an("drift", puff(900, 170, 260, 76, "#CBDCF0", 32), 33, 12) + an("drift", puff(1560, 290, 340, 96, "#E0D1EE", 33), 38, 20)
    far += an("drift", puff(1230, 430, 220, 60, "#F6D8D2", 34), 30, 7)
    gum = lambda x, b, w, h, c: (f'<path d="M{x - w / 2} {b} C{x - w / 2} {b - h * 1.3} {x + w / 2} {b - h * 1.3} {x + w / 2} {b}Z" fill="{c}" stroke="{darken(c, .08)}" stroke-width="3"/>'
                                 + "".join(f'<circle cx="{x + dx * w}" cy="{b - dy * h}" r="4" fill="#FFFFFF" opacity=".6"/>' for dx, dy in ((-.2, .4), (0, .7), (.2, .4), (-.32, .15), (.1, .2), (.32, .15), (0, .35))))
    far += (gum(200, 790, 380, 170, "#C9E0CC") + gum(620, 800, 300, 130, "#F0CFD6") + gum(1040, 790, 380, 190, "#D8CBE8") + gum(1430, 800, 320, 140, "#F2D5BE") + gum(1790, 790, 380, 180, "#C9E0CC"))
    far += hills(815, 12, 640, .9, "#D5E6D3", "#FBF4EA")
    far += cane(120, 880, 330) + cane(1870, 880, 300, "#9DBCA9") + cane(870, 850, 150, "#A9BEE0") + cane(1560, 850, 180)
    far += ginger(700, 870, 190, 150, 110) + ginger(1300, 870, 210, 170, 120, "#D2B398", "#BE9C80")
    for i, (x, b, h, r, c1, c2, dur, dl) in enumerate(((520, 880, 330, 78, "#F0BFCB", "#FFFFFF", 6.5, 0), (980, 880, 250, 60, "#B9D0EC", "#FFFFFF", 7.5, 3), (1450, 880, 340, 84, "#DCC9EC", "#F7E1C8", 7, 1), (1740, 890, 280, 66, "#BFE0CB", "#FFFFFF", 8, 5))):
        far += an("sway", lollipop(x, b, h, r, c1, c2), dur, dl, (x, b))
    far += an("twinkle", "".join(sparkle(x, y, r, "#FFFFFF", .95) for x, y, r in ((470, 480, 12), (1000, 560, 10), (1400, 450, 13), (760, 300, 11), (1700, 600, 10))), 2.8, .5)
    far += an("twinkle", "".join(sparkle(x, y, r, "#FFFFFF", .95) for x, y, r in ((560, 560, 10), (1500, 520, 12), (900, 420, 12), (240, 520, 11), (1230, 330, 10))), 3.7, 1.9)
    # chocolate river
    far += an("wave", shadow_card(wave_path(868, 10, 520, 0, bottom=1000), "#A89086", None, dy=-6, op=.1) + wline(890, 6, 380, 1, "#CDBBB1", 6, .55), 9, 0)
    far += an("wave", shadow_card(wave_path(925, 9, 440, 2, bottom=1000), "#9A8279", None, dy=-6, op=.1) + wline(950, 6, 320, 3, "#C2AEA3", 6, .5), 7, 3)
    near = hills(950, 6, 480, 1.1, "#FBF3EA", "#EADFD2", dy=-6)
    near += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="#FBF3EA" stroke-width="2"/>' for x, y, r, c in ((340, 962, 9, "#E8A9B4"), (840, 968, 8, "#A9D0BC"), (1240, 964, 9, "#A9C3E6"), (1700, 970, 8, "#EBD79C")))
    cols = ["#E6A5B9", "#A8D4BD", "#A5C3E6", "#EBD79C", "#BBA9DE"]
    near += an("fall", sprinkles(41, 16, cols), 22, 0) + an("fall", sprinkles(42, 10, cols), 14, 6)
    return defs, [("sky", s), ("far", far), ("near", near)]


MAPS = [
    ("d1", "Coral reef", "A sunlit reef of branching and brain corals in muted pink, peach and lilac, with anemones, pale sand and shafts of light from the surface.",
     "Two fish schools glide at different speeds, bubbles rise, light rays pulse, corals sway and waves of light drift.", d1_coral_reef, False),
    ("d2", "Sunken ship", "A tilted wooden wreck with broken masts, torn sail, portholes and barnacles, half buried in sand dunes between sage kelp.",
     "Bubbles rise, light shafts pulse, kelp sways, fish glide and a rope sways from the yard.", d2_shipwreck, False),
    ("d3", "Crystal cave", "A cavern of giant pastel crystals in lilac, aqua and rose under stalactites, with a pale floor and a still pool.",
     "Crystals twinkle in groups, drips fall into the pool, glow halos pulse and dust motes rise slowly.", d3_crystal_cave, True),
    ("d4", "Kelp forest", "Tall golden-green kelp strands in three depth layers, sun rays from above and a round sea otter floating by.",
     "Kelp sways from its roots, light rays pulse, the otter bobs, fish glide and bubbles rise.", d4_kelp_forest, False),
    ("d5", "Glow depths", "The deep sea lifted to indigo-teal-grey: bioluminescent jellyfish, glowing plankton, a far round angler fish and rock spires.",
     "Jellyfish bob and their halos pulse, plankton twinkles, bubbles rise and the angler's lure pulses.", d5_glow_depths, True),
    ("z1", "Cloud kingdom", "A fairy-tale castle with flag towers on cotton-wool clouds, a soft pastel rainbow, birds and a fan of sun rays.",
     "Clouds drift at different speeds, flags flutter, the rainbow pulses, birds glide and sparkles twinkle.", z1_cloud_kingdom, False),
    ("z2", "Floating isles", "Rocky islands with grass tops, little houses, trees, hanging roots and thin waterfalls float in a big soft sky.",
     "Islands bob at their own pace, waterfalls stream, clouds drift and birds glide.", z2_floating_isles, False),
    ("z3", "Moon base", "A toy lunar landscape of craters with a little rocket, a domed base with antennas and the Earth rising in a star field.",
     "Antenna lights pulse, stars twinkle in groups, the Earth glows, a satellite glides and dust motes rise.", z3_moon_base, True),
    ("z4", "Ringed planet", "A giant ringed planet in soft violet bands fills the sky, with two small moons, nebula clouds and a star field.",
     "Two moons orbit the planet, nebulae drift, stars twinkle and the planet halo pulses.", z4_ringed_planet, True),
    ("z5", "Candy land", "A pastel sweet-shop world of lollipop trees, iced gingerbread houses, candy canes, a chocolate river and cotton-candy clouds.",
     "Cotton-candy clouds drift, sprinkles fall, lollipops sway, the river slides and sugar sparkles twinkle.", z5_candy_land, False),
]
