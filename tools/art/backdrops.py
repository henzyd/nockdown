"""Nockdown backdrop drafts: 20 painted-card scenes (5 regions x 4) for the design canvas.

Everything is drawn in game coordinates (1920 x 1080). The tabletop top edge is y = 980, the
perch is x 200..380 from y 820, so the playfield is roughly y 150..980. Each backdrop returns
layers (sky card, far cards, near cards); shared layers (tabletop, actors) are added
by `compose`. Backdrops stay low-contrast and muted so figures and brass glints read."""
import math
import random

from characters import (INK, WALNUT, MAPLE, MAPLE_LIGHT, RED, RED_DARK, TEAL, BRASS, PAPER, STEEL,
                        darken, lighten, player, archer, dummy)

W, H, TABLE = 1920, 1080, 980
BRASS_DIM = "#C4AA68"   # backdrop brass: duller than the glint brass, which stays the only bright warm colour


def rng(seed):
    return random.Random(seed)


def shadow_card(d, fill, edge=None, sw=3, dy=10, op=0.13, extra=""):
    e = f' stroke="{edge}" stroke-width="{sw}" stroke-linejoin="round"' if edge else ""
    return (f'<path d="{d}" transform="translate(0 {dy})" fill="{INK}" opacity="{op}"/>'
            f'<path d="{d}" fill="{fill}"{e}{extra}/>')


def wave_path(y, amp, wl, phase=0.0, x0=-40, x1=W + 40, bottom=1000, step=16):
    pts = []
    x = x0
    while x <= x1:
        pts.append((x, y + amp * math.sin((x / wl) * 2 * math.pi + phase)))
        x += step
    return "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + f" L{x1} {bottom} L{x0} {bottom}Z"


def hills(y, amp, wl, phase, fill, edge=None, seed=0, dy=10):
    r = rng(seed)
    d = wave_path(y, amp, wl, phase)
    return shadow_card(d, fill, edge, dy=dy)


def lin(gid, stops, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def rad(gid, stops, cx=.5, cy=.5, r=.5):
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'


def sky(p, top, bottom, mid=None):
    stops = [(0, top)] + ([(0.55, mid)] if mid else []) + [(1, bottom)]
    return lin(p + "sky", stops), f'<rect width="{W}" height="{H}" fill="url(#{p}sky)"/>'


def an(kind, inner, dur=6.0, delay=0.0, origin=None, extra=""):
    """Wrap markup in an ambient CSS animation (classes live in build_backdrops.py's stylesheet).
    Negative delay = already running at a phase, so nothing starts hidden or in sync."""
    o = f"transform-origin: {origin[0]}px {origin[1]}px; " if origin else ""
    return f'<g class="an {kind}" style="{o}animation-duration: {dur}s; animation-delay: -{delay}s;{extra}">{inner}</g>'


def snowfall(seed, n=24, color="#FFFFFF"):
    """Three layers of flakes that fall forever: each layer is two copies, one a screen above."""
    out = ""
    for li, (size, dur, op) in enumerate(((2.5, 28, .7), (3.5, 19, .85), (5, 13, .9))):
        r = rng(seed + li)
        flakes = "".join(f'<circle cx="{r.randint(0, W)}" cy="{r.randint(0, H)}" r="{size + r.random() * 1.2:.1f}" fill="{color}" opacity="{op}"/>' for _ in range(n))
        out += an("fall", f'<g>{flakes}</g><g transform="translate(0 {-H})">{flakes}</g>', dur, delay=li * 4)
    return out


def motes(seed, n, x0, x1, y0, y1, color, op=0.7):
    r = rng(seed)
    return "".join(f'<circle cx="{r.randint(x0, x1)}" cy="{r.randint(y0, y1)}" r="{r.choice([2, 3, 4])}" fill="{color}" opacity="{op}"/>' for _ in range(n))


def sparkle(x, y, r, fill, op=1.0):
    k = r * 0.22
    return (f'<path d="M{x} {y-r} L{x+k} {y-k} L{x+r} {y} L{x+k} {y+k} L{x} {y+r} L{x-k} {y+k} L{x-r} {y} L{x-k} {y-k}Z" '
            f'fill="{fill}" opacity="{op}"/>')


def snow(seed, n, y0, y1, color="#FFFFFF", op=0.8):
    r = rng(seed)
    return "".join(f'<circle cx="{r.randint(0, W)}" cy="{r.randint(y0, y1)}" r="{r.choice([2, 3, 3, 4, 5])}" fill="{color}" opacity="{op}"/>'
                   for _ in range(n))


def cloud(x, y, s, fill, shadow=True):
    d = (f"M{x-120*s} {y} a{50*s} {50*s} 0 0 1 {60*s} {-44*s} a{70*s} {70*s} 0 0 1 {130*s} {-18*s} "
         f"a{55*s} {55*s} 0 0 1 {98*s} {62*s} Z")
    return shadow_card(d, fill, dy=8, op=0.10) if shadow else f'<path d="{d}" fill="{fill}"/>'


def gear(cx, cy, r, teeth, fill, stroke, rot=0.0, spokes=6):
    pts = []
    for i in range(teeth):
        a0 = 2 * math.pi * i / teeth + rot
        da = 2 * math.pi / teeth
        for f, rr in ((0.0, r * 0.86), (0.16, r), (0.5, r), (0.66, r * 0.86)):
            a = a0 + f * da
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"
    out = f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="4" stroke-linejoin="round"/>'
    out += f'<circle cx="{cx}" cy="{cy}" r="{r*0.64:.0f}" fill="none" stroke="{stroke}" stroke-width="{max(3, r*0.07):.0f}"/>'
    for i in range(spokes):
        a = rot + 2 * math.pi * i / spokes
        out += (f'<line x1="{cx}" y1="{cy}" x2="{cx + r*0.64*math.cos(a):.0f}" y2="{cy + r*0.64*math.sin(a):.0f}" '
                f'stroke="{stroke}" stroke-width="{max(3, r*0.07):.0f}"/>')
    out += f'<circle cx="{cx}" cy="{cy}" r="{r*0.16:.0f}" fill="{stroke}"/>'
    return out


def pine(x, y, h, fill, snow_fill="#F7FAFC", edge=None):
    w = h * 0.34
    out = f'<rect x="{x-h*0.04}" y="{y-h*0.12}" width="{h*0.08}" height="{h*0.12}" fill="{WALNUT}" opacity="0.7"/>'
    for i in range(3):
        top = y - h * (0.30 + 0.26 * i) - h * 0.28 * (1 if i == 2 else 0.9)
        base = y - h * (0.12 + 0.26 * i)
        ww = w * (1 - 0.22 * i)
        out += f'<path d="M{x} {top:.0f} L{x+ww:.0f} {base:.0f} L{x-ww:.0f} {base:.0f}Z" fill="{fill}"/>'
        out += (f'<path d="M{x} {top:.0f} L{x+ww*0.55:.0f} {top+(base-top)*0.55:.0f} Q{x} {top+(base-top)*0.45:.0f} {x-ww*0.55:.0f} {top+(base-top)*0.55:.0f}Z" '
                f'fill="{snow_fill}"/>')
    return out


def stripes_tent(x, base, w, h, c1, c2, roof_h):
    out = ""
    n = 8
    for i in range(n):
        xa, xb = x - w / 2 + w * i / n, x - w / 2 + w * (i + 1) / n
        out += f'<path d="M{x} {base-h-roof_h} L{xb:.0f} {base-h} L{xa:.0f} {base-h}Z" fill="{c1 if i % 2 == 0 else c2}"/>'
        out += f'<rect x="{xa:.0f}" y="{base-h}" width="{w/n+0.5:.0f}" height="{h}" fill="{c1 if i % 2 == 0 else c2}"/>'
    out += f'<rect x="{x-w*0.14:.0f}" y="{base-h*0.62:.0f}" width="{w*0.28:.0f}" height="{h*0.62:.0f}" fill="{INK}" opacity="0.18"/>'
    return f'<path d="M{x-w/2} {base} h{w} v{-h} L{x} {base-h-roof_h} L{x-w/2} {base-h}Z" transform="translate(0 10)" fill="{INK}" opacity="0.12"/>' + out


def balloon(x, y, r, c1, c2, basket="#9C7A52"):
    d = f"M{x} {y-r} C{x+r*1.25} {y-r} {x+r*0.95} {y+r*0.55} {x+r*0.22} {y+r*1.15} L{x-r*0.22} {y+r*1.15} C{x-r*0.95} {y+r*0.55} {x-r*1.25} {y-r} {x} {y-r}Z"
    out = f'<path d="{d}" fill="{c1}"/>'
    out += f'<path d="M{x} {y-r} C{x+r*0.55} {y-r*0.6} {x+r*0.45} {y+r*0.6} {x+r*0.1} {y+r*1.15} L{x-r*0.1} {y+r*1.15} C{x-r*0.45} {y+r*0.6} {x-r*0.55} {y-r*0.6} {x} {y-r}Z" fill="{c2}"/>'
    out += (f'<path d="{d}" fill="none" stroke="{darken(c1, .3)}" stroke-width="2.5"/>'
            f'<path d="M{x-r*0.2} {y+r*1.15} L{x-r*0.16} {y+r*1.5} M{x+r*0.2} {y+r*1.15} L{x+r*0.16} {y+r*1.5}" stroke="{darken(c1,.4)}" stroke-width="2"/>'
            f'<rect x="{x-r*0.2}" y="{y+r*1.5}" width="{r*0.4}" height="{r*0.28}" rx="3" fill="{basket}" stroke="{darken(basket,.4)}" stroke-width="2"/>')
    return out


# ---------------------------------------------------------------- WORKSHOP BENCH

def w1_pegboard(p):
    defs, s = sky(p, "#EBD9B5", "#E2CCA2")
    defs += (f'<pattern id="{p}holes" width="56" height="56" patternUnits="userSpaceOnUse"><circle cx="28" cy="28" r="4" fill="#C5A573" opacity="0.7"/></pattern>')
    far = f'<rect x="0" y="0" width="{W}" height="{TABLE}" fill="#E3CDA2"/><rect x="0" y="0" width="{W}" height="{TABLE}" fill="url(#{p}holes)"/>'
    ol, ol2 = "#BF9C68", "#CDAE7B"

    def tool(g, x, y, rot=0):
        return f'<g transform="translate({x} {y}) rotate({rot})" fill="#EEDDBA" stroke="{ol}" stroke-width="6" stroke-linejoin="round">{g}</g>'
    hammer = '<rect x="-10" y="-20" width="20" height="230" rx="9"/><rect x="-62" y="-66" width="124" height="52" rx="10"/>'
    saw = '<path d="M-20 0 H220 L260 40 L-20 40Z"/><path d="M-20 40 H260" /><path d="M-60 -8 H-8 V48 H-60 Q-80 20 -60 -8Z"/>'
    wrench = '<rect x="-14" y="0" width="28" height="190" rx="12"/><path d="M-44 -10 a44 44 0 1 1 88 0 v26 h-26 v-24 h-36 v24 h-26Z"/>'
    pliers = '<path d="M-6 0 L-34 190 H-8 L6 40 L20 190 H46 L18 0Z"/><path d="M-6 0 Q6 -60 18 0Z"/>'
    ruler = '<rect x="0" y="0" width="360" height="54" rx="6"/>' + "".join(f'<path d="M{24+i*28} 0 v{26 if i%2==0 else 16}" stroke="{ol2}" stroke-width="4"/>' for i in range(12))
    tools = (an("sway", tool(hammer, 250, 300, 14), 5, 1, (250, 250)) + tool(saw, 470, 250, 0) + tool(wrench, 760, 270, -10) + tool(pliers, 140, 560, 6)
             + tool(ruler, 420, 560, -4) + an("sway", tool(hammer, 1440, 300, -16), 6, 3, (1440, 250)) + tool(wrench, 1680, 250, 12) + tool(saw, 1380, 560, 4)
             + tool(pliers, 1800, 540, -8) + tool(ruler, 1090, 200, 3))
    far += tools
    far += "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="{BRASS_DIM}" stroke="{darken(BRASS_DIM,.3)}" stroke-width="2"/>'
                   for x, y in [(250, 250), (470, 210), (760, 230), (1440, 250), (1680, 215), (1090, 170)])
    near = (shadow_card(f"M0 900 H{W} V{TABLE+10} H0Z", "#B98A55", WALNUT, 4, dy=-8, op=0.12)
            + f'<path d="M0 930 H{W}" stroke="{darken("#B98A55",.25)}" stroke-width="3"/>'
            + an("bob", motes(21, 16, 300, 1700, 150, 880, "#FFF6DC", .8), 9) + an("twinkle", motes(22, 10, 300, 1700, 150, 880, "#FFF6DC", .8), 4, 1))
    return defs, [("sky", s), ("far", far), ("near", near)]


def w2_window(p):
    defs, s = sky(p, "#EBD7B0", "#E1C99C")
    planks = "".join(f'<rect x="{i*120}" y="0" width="118" height="{TABLE}" fill="{"#E6D0A6" if i%2 else "#E0C99D"}"/><path d="M{i*120+118} 0 V{TABLE}" stroke="#C9AB7A" stroke-width="3"/>' for i in range(17))
    defs += (lin(p + "win", [(0, "#D6E8EA"), (1, "#EEF1E2")])
             + rad(p + "sun", [(0, "#FFF6D8", .95), (1, "#FFF6D8", 0)], .5, .5, .5))
    far = planks
    # window
    far += shadow_card("M800 150 H1300 V650 H800Z", "#BE905C", darken("#BE905C", .3), 5, dy=14)
    far += f'<rect x="830" y="180" width="440" height="440" fill="url(#{p}win)"/>'
    far += f'<circle cx="1160" cy="260" r="180" fill="url(#{p}sun)"/>'
    far += f'<path d="M830 400 H1270 M1050 180 V620" stroke="#BE905C" stroke-width="14"/>'
    far += f'<rect x="780" y="650" width="540" height="26" rx="4" fill="#C79A64" stroke="{darken("#BE905C",.3)}" stroke-width="4"/>'
    far += an("pulse", f'<path d="M830 180 L1270 620 H1500 L1040 180Z" fill="#FFF8DD" opacity="0.28"/>', 6)
    far += an("pulse", f'<path d="M1090 180 L1270 360 L1270 470 L1150 180Z" fill="#FFF8DD" opacity="0.2"/>', 8, 3)
    # shelf with tins (left) and jars (right)
    colors = ["#C98C7A", "#8FB0AA", "#D8C07A", "#A8B7C7"]
    far += shadow_card("M80 430 H620 V458 H80Z", "#C79A64", darken("#BE905C", .3), 4, dy=8)
    for i in range(6):
        c = colors[i % 4]
        far += (f'<rect x="{110+i*84}" y="{350-(i%3)*10}" width="62" height="{80+(i%3)*10}" rx="6" fill="{c}" stroke="{darken(c,.3)}" stroke-width="3"/>'
                f'<rect x="{110+i*84}" y="{372-(i%3)*10}" width="62" height="12" fill="{lighten(c,.45)}"/>')
    far += shadow_card("M1480 520 H1860 V548 H1480Z", "#C79A64", darken("#BE905C", .3), 4, dy=8)
    for i in range(4):
        far += (f'<rect x="{1510+i*86}" y="{438-(i%2)*14}" width="60" height="{82+(i%2)*14}" rx="14" fill="#E9E2CB" opacity="0.85" stroke="#B9AE8C" stroke-width="3"/>'
                f'<rect x="{1516+i*86}" y="{428-(i%2)*14}" width="48" height="14" rx="4" fill="#B8956A"/>')
    far += an("bob", motes(2, 22, 700, 1500, 200, 900, "#FFF8DD"), 8) + an("twinkle", motes(3, 16, 700, 1500, 200, 900, "#FFF8DD"), 3.5, 1)
    near = shadow_card(f"M0 920 H{W} V{TABLE+10} H0Z", "#B98A55", WALNUT, 4, dy=-8, op=0.12)
    return defs, [("sky", s), ("far", far), ("near", near)]


def w3_lamp(p):
    defs, s = sky(p, "#CDB088", "#B99870")
    defs += rad(p + "glow", [(0, "#FFE9B0", .75), (0.5, "#F5D690", .3), (1, "#F5D690", 0)], .5, .0, .9)
    far = f'<rect x="0" y="0" width="{W}" height="{TABLE}" fill="#C9AC84"/>'
    far += "".join(f'<path d="M{i*100} 0 V{TABLE}" stroke="#B89A70" stroke-width="3"/>' for i in range(20))
    far += an("pulse", f'<ellipse cx="960" cy="150" rx="900" ry="820" fill="url(#{p}glow)"/>', 3.2)
    far += an("sway", f'<path d="M960 0 V190" stroke="{WALNUT}" stroke-width="5"/><path d="M880 280 L920 190 H1000 L1040 280Z" fill="{BRASS_DIM}" stroke="{darken(BRASS_DIM,.4)}" stroke-width="4"/><ellipse cx="960" cy="284" rx="64" ry="14" fill="#FFF0C2" opacity="0.9"/>', 7, 2, (960, 0))
    # shelf + jars of nails
    far += shadow_card("M100 600 H700 V630 H100Z", "#B98A55", darken("#B98A55", .3), 4, dy=8)
    for i in range(5):
        far += (f'<rect x="{130+i*110}" y="{500-(i%2)*16}" width="76" height="{100+(i%2)*16}" rx="12" fill="#E8DDBE" opacity="0.8" stroke="#A8916A" stroke-width="3"/>'
                f'<path d="M{150+i*110} {590-(i%2)*10} l8 -34 l8 34 l8 -30 l8 30" fill="none" stroke="#8C7550" stroke-width="3"/>'
                f'<rect x="{136+i*110}" y="{490-(i%2)*16}" width="64" height="14" rx="4" fill="#9C7A52"/>')
    # wall clock + calendar
    far += (f'<circle cx="1450" cy="360" r="110" fill="#E9DDBD" stroke="#9C7A52" stroke-width="10"/>'
            + "".join(f'<path d="M{1450+88*math.sin(math.radians(a)):.0f} {360-88*math.cos(math.radians(a)):.0f} L{1450+100*math.sin(math.radians(a)):.0f} {360-100*math.cos(math.radians(a)):.0f}" stroke="#7A6240" stroke-width="5"/>' for a in range(0, 360, 30))
            + '<path d="M1450 360 L1450 290 M1450 360 L1500 380" stroke="#6B4F2E" stroke-width="8" stroke-linecap="round"/><circle cx="1450" cy="360" r="8" fill="#6B4F2E"/>'
            + an("tick", f'<path d="M1450 380 V268" stroke="{RED}" stroke-width="3" opacity="0.7"/>', 60, 0, (1450, 360)))
    far += shadow_card("M1640 240 H1800 V470 H1640Z", "#EDE2C4", "#A8916A", 3, dy=8) + f'<rect x="1640" y="240" width="160" height="50" fill="{RED}" opacity="0.55"/>'
    far += "".join(f'<rect x="{1660+(i%4)*34}" y="{312+(i//4)*34}" width="24" height="24" rx="3" fill="#C9B995"/>' for i in range(16))
    near = shadow_card(f"M0 930 H{W} V{TABLE+10} H0Z", "#A87C4C", WALNUT, 4, dy=-8, op=0.14)
    return defs, [("sky", s), ("far", far), ("near", near)]


def w4_blueprint(p):
    defs, s = sky(p, "#B8C7D6", "#A6B8CB")
    defs += (f'<pattern id="{p}grid" width="60" height="60" patternUnits="userSpaceOnUse"><path d="M60 0 H0 V60" fill="none" stroke="#8FA6BD" stroke-width="2"/></pattern>')
    far = f'<rect width="{W}" height="{TABLE}" fill="url(#{p}grid)"/>'

    def sheet_raw(x, y, w, h, rot, body):
        return (f'<g transform="rotate({rot} {x+w/2} {y+h/2})">'
                + shadow_card(f"M{x} {y} h{w} v{h} h{-w}Z", "#7F9BB8", "#6E8AA8", 3, dy=10, op=0.16)
                + f'<g transform="translate({x} {y})" fill="none" stroke="#DCE8F2" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{body}</g>'
                + f'<circle cx="{x+w/2}" cy="{y+14}" r="9" fill="{RED}" opacity="0.7"/></g>')
    n_sheet = [0]

    def sheet(x, y, w, h, rot, body):
        n_sheet[0] += 1
        return an("flutter", sheet_raw(x, y, w, h, rot, body), 4 + n_sheet[0] * 1.3, n_sheet[0] * 1.7, (x + w // 2, y + 12))
    crate = '<path d="M80 150 h160 v120 h-160z M80 150 l30 -34 h160 l-30 34 M240 150 l30 -34 v120 l-30 34 M96 170 l128 90"/>'
    arrow = '<path d="M60 130 H360 M320 100 L370 130 L320 160 M60 100 L120 130 L60 160 M110 60 H330 M110 200 H330" />'
    peg = '<circle cx="190" cy="80" r="40"/><path d="M150 130 Q130 260 120 300 H260 Q250 260 230 130Z M110 320 H270"/><path class="an march" style="animation-duration: 1.4s" d="M60 150 H120 M260 150 H320" stroke-dasharray="8 10"/>'
    gearp = '<circle cx="200" cy="190" r="90"/><circle cx="200" cy="190" r="34"/>' + "".join(f'<path d="M{200+90*math.cos(a):.0f} {190+90*math.sin(a):.0f} l{22*math.cos(a):.0f} {22*math.sin(a):.0f}"/>' for a in [i*math.pi/6 for i in range(12)])
    far += sheet(120, 150, 440, 380, -3, crate + '<path d="M40 330 H400 M40 350 H400"/>')
    far += sheet(660, 120, 400, 340, 2, arrow)
    far += sheet(1160, 190, 380, 400, -2, peg)
    far += sheet(1620, 110, 360, 340, 3, gearp)
    far += sheet(180, 600, 360, 250, 3, '<path d="M30 40 H330 M30 90 H260 M30 140 H300 M30 190 H200"/>')
    far += f'<rect x="500" y="850" width="560" height="56" rx="4" fill="#DCCFA8" stroke="#B9A670" stroke-width="3" transform="rotate(-2 780 878)"/>'
    far += "".join(f'<path d="M{522+i*30} 850 v{30 if i%5==0 else 18}" stroke="#8C7A48" stroke-width="3" transform="rotate(-2 780 878)"/>' for i in range(18))
    near = shadow_card(f"M0 920 H{W} V{TABLE+10} H0Z", "#9AAFC4", "#6E8AA8", 4, dy=-8, op=0.12)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- PAPER HARBOUR

def waves(ybase, cols, amp=14, wl=240, seed=0):
    out = ""
    for i, c in enumerate(cols):
        d = wave_path(ybase + i * 52, amp, wl + i * 40, phase=i * 1.7 + seed)
        out += an("wave", shadow_card(d, c, dy=-6, op=0.09), 7 + i * 1.5, delay=i * 2)
    return out


def sailboat(x, y, s, hull, sail):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M-60 0 H60 L40 28 H-40Z" fill="{hull}" stroke="{darken(hull,.3)}" stroke-width="3"/>'
            f'<path d="M0 -8 V-120 L50 -16Z" fill="{sail}" stroke="{darken(sail,.2)}" stroke-width="2"/>'
            f'<path d="M-6 -8 V-90 L-44 -16Z" fill="{lighten(sail,.3)}" stroke="{darken(sail,.2)}" stroke-width="2"/></g>')


def gull(x, y, s=1):
    return f'<path d="M{x-14*s} {y} q{7*s} {-10*s} {14*s} 0 q{7*s} {-10*s} {14*s} 0" fill="none" stroke="#6F8A90" stroke-width="3" stroke-linecap="round"/>'


def h1_morning(p):
    defs, s = sky(p, "#CBE6E4", "#F5E8CF", "#E3EFE0")
    defs += rad(p + "sun", [(0, "#FFF3C9", .9), (1, "#FFF3C9", 0)])
    far = an("pulse", f'<circle cx="1480" cy="430" r="240" fill="url(#{p}sun)"/>', 5) + f'<circle cx="1480" cy="430" r="96" fill="#F7E3A8"/>'
    far += an("drift", cloud(420, 250, 1.1, "#F7F5EA"), 24) + an("drift", cloud(1000, 190, .8, "#F7F5EA"), 30, 9) + an("drift", cloud(1700, 200, .7, "#F7F5EA"), 27, 15)
    far += hills(640, 10, 300, 0, "#BDDCD6")
    far += (an("bob", sailboat(760, 640, .9, "#C98C7A", "#F7F1DC"), 4.5) + an("bob", sailboat(1180, 630, .6, "#8FB0AA", "#F7F1DC"), 5.5, 2)
            + an("bob", sailboat(330, 650, .7, "#D8C07A", "#F7F1DC"), 5, 3))
    far += an("glide", gull(560, 330) + gull(620, 300, .8), 52, 12) + an("glide", gull(1280, 340, .9), 66, 40)
    near = waves(700, ["#C3E0DA", "#B6D9D3", "#A9D1CB", "#9DC9C3", "#92C0BB"], 12, 260)
    return defs, [("sky", s), ("far", far), ("near", near)]


def h2_lighthouse(p):
    defs, s = sky(p, "#D4E9EC", "#F0EFE0")
    defs += lin(p + "beam", [(0, "#FFF6CE"), (1, "#FFF6CE")], x2=1, y2=0)
    far = an("sweep", f'<path d="M1560 280 L-200 150 V400Z" fill="#FFF6CE" opacity="0.38"/>', 7, 0, (1560, 280))
    far += an("drift", cloud(300, 260, 1.0, "#F7F6EE"), 26) + an("drift", cloud(900, 340, .7, "#F7F6EE"), 32, 11)
    far += hills(700, 8, 280, .5, "#B9DAD6")
    tower = "M1470 780 L1510 360 H1610 L1650 780Z"
    far += shadow_card(tower, "#F4EEDC", darken("#C98C7A", .1), 4, dy=12)
    for i in range(4):
        y0 = 420 + i * 100
        far += (f'<path d="M{1510-(y0-360)*0.1:.0f} {y0} H{1610+(y0-360)*0.1:.0f} L{1610+(y0+50-360)*0.1:.0f} {y0+50} H{1510-(y0+50-360)*0.1:.0f}Z" fill="{RED}" opacity="0.5"/>')
    far += (f'<rect x="1500" y="320" width="120" height="40" fill="{BRASS_DIM}"/><rect x="1520" y="240" width="80" height="80" fill="#FFF3C9" stroke="{BRASS_DIM}" stroke-width="6"/>'
            f'<path d="M1500 240 L1560 180 L1620 240Z" fill="#B9625A"/><circle cx="1560" cy="280" r="20" fill="#FFF8DD"/>')
    far += an("pulse", f'<circle cx="1560" cy="280" r="60" fill="#FFF8DD" opacity="0.6"/>', 3.5)
    far += shadow_card("M1300 800 Q1450 700 1560 740 Q1700 690 1920 760 V1000 H1300Z", "#B7AD97", "#8E846F", 3, dy=10)
    far += an("glide", gull(700, 300) + gull(760, 270, .8), 58, 20) + an("glide", gull(1000, 250, .7), 70, 50)
    near = waves(790, ["#BCDCD7", "#AED3CE", "#A1CAC5", "#95C1BC"], 10, 220, 1)
    return defs, [("sky", s), ("far", far), ("near", near)]


def h3_dock(p):
    defs, s = sky(p, "#E8BFA4", "#F8E7C4", "#F4D3AE")
    defs += rad(p + "sun", [(0, "#FFE9B8", .9), (1, "#FFE9B8", 0)])
    far = an("pulse", f'<circle cx="960" cy="690" r="380" fill="url(#{p}sun)"/>', 6) + f'<circle cx="960" cy="690" r="120" fill="#F8D9A0"/>'
    far += an("drift", cloud(300, 300, 1.0, "#F7D9BE"), 28) + an("drift", cloud(1500, 260, .9, "#F7D9BE"), 34, 12)
    col = "#9DB2B1"

    def mast(x, h, sails):
        out = f'<path d="M{x} {700} V{700-h}" stroke="{col}" stroke-width="10"/>'
        out += f'<path d="M{x} {700-h} L{x-170} 700 M{x} {700-h} L{x+170} 700 M{x-60} {700-h*0.55} H{x+60}" stroke="{col}" stroke-width="3"/>'
        for i, (yy, ww) in enumerate(sails):
            out += f'<path d="M{x-ww} {700-h+yy} H{x+ww} L{x+ww*0.9} {700-h+yy+110} Q{x} {700-h+yy+140} {x-ww*0.9} {700-h+yy+110}Z" fill="#EBDDC6" stroke="{col}" stroke-width="3"/>'
        return out
    for hx, hs in ((360, 1.0), (700, .8), (1560, 1.1)):
        far += (f'<path d="M{hx-150*hs:.0f} 668 H{hx+150*hs:.0f} L{hx+110*hs:.0f} 722 H{hx-110*hs:.0f}Z" fill="#B6A292" stroke="#9A8878" stroke-width="3"/>')
    far += mast(360, 520, [(60, 110)]) + mast(700, 430, [(50, 90)]) + mast(1560, 560, [(60, 120), (230, 100)])
    # crane
    far += (f'<path d="M1180 700 V380 L1020 380 M1180 380 L1360 470 M1180 380 L1180 330 M1180 450 L1060 380 M1180 520 L1100 380" stroke="{col}" stroke-width="12" fill="none"/>'
            + an("swing", f'<path d="M1050 380 V520" stroke="{col}" stroke-width="3"/><rect x="1030" y="520" width="40" height="30" fill="#C98C7A" opacity="0.8"/>', 4.5, 0, (1050, 380)))
    near = waves(700, ["#C7D9D4", "#BBD0CC", "#AFC7C3", "#A4BEBA"], 10, 260, 2)
    near += (f'<path d="M0 840 H{W} V{TABLE+10} H0Z" fill="#B09A7C" opacity="0.0"/>')
    return defs, [("sky", s), ("far", far), ("near", near)]


def h4_fog(p):
    defs, s = sky(p, "#D4DFDE", "#EDF0EA")
    far = ""
    col = "#B3C4C4"

    def ship(x, y, sc, c):
        return (f'<g transform="translate({x} {y}) scale({sc})" fill="{c}"><path d="M-150 0 H150 L110 50 H-110Z"/>'
                f'<rect x="-10" y="-90" width="12" height="90"/><rect x="60" y="-60" width="10" height="60"/><path d="M2 -88 L70 -12 H2Z" opacity="0.8"/><rect x="-80" y="-34" width="60" height="34"/></g>')
    far += (an("bob", ship(560, 650, 1.5, "#B7C8C8"), 7) + an("bob", ship(1400, 660, 1.2, "#C0CFCE"), 8, 3) + an("bob", ship(1000, 640, .7, "#CBD7D6"), 6, 5))
    far += an("drift", cloud(1700, 260, 1.0, "#F2F5F1", shadow=False), 30) + an("drift", cloud(300, 220, 1.1, "#F2F5F1", shadow=False), 36, 14)
    lamp = lambda x: (f'<path d="M{x} 780 V460" stroke="{col}" stroke-width="10"/><circle cx="{x}" cy="440" r="26" fill="#F6EBC8" opacity="0.95"/>'
                      + an("pulse", f'<circle cx="{x}" cy="440" r="80" fill="#F6EBC8" opacity="0.28"/>', 3 + (x % 3), x % 5))
    far += lamp(180) + lamp(1760)
    far += "".join(f'<circle cx="{x}" cy="{y}" r="12" fill="{c}"/><rect x="{x-9}" y="{y+8}" width="18" height="20" fill="{c}" opacity="0.8"/>'
                   for x, y, c in [(820, 740, "#D3A79A"), (1180, 760, "#9DB8B8"), (330, 770, "#D3A79A")])
    near = (f'<path d="{wave_path(720, 10, 300, 0)}" fill="#C4D3D2" opacity="0.92"/>'
            + f'<path d="{wave_path(780, 10, 260, 1)}" fill="#B3C7C6" opacity="0.95"/>'
            + f'<path d="{wave_path(840, 10, 240, 2)}" fill="#A2BAB9"/>')
    fog = (an("drift", f'<rect x="-200" y="520" width="{W+400}" height="140" fill="#F2F5F1" opacity="0.38"/>', 22)
           + an("drift", f'<rect x="-200" y="700" width="{W+400}" height="110" fill="#F2F5F1" opacity="0.3"/>', 30, 11))
    return defs, [("sky", s), ("far", far + fog), ("near", near)]


# ---------------------------------------------------------------- CLOCKWORK TOWER

def c1_gears(p):
    defs, s = sky(p, "#E3D2A0", "#D6C08A")
    far = f'<rect width="{W}" height="{TABLE}" fill="#DDCB97"/>'
    spec = [(200, 260, 220, 16, "#CDB777", 0.0), (520, 380, 150, 12, "#D8C58A", 0.2), (900, 180, 190, 14, "#C9B272", 0.1),
            (1280, 330, 260, 18, "#D3BF82", 0.3), (1700, 170, 170, 13, "#C7B070", 0.15), (1740, 560, 200, 15, "#D8C58A", 0.1),
            (140, 700, 160, 12, "#D3BF82", 0.2), (760, 650, 130, 10, "#CDB777", 0.0), (1050, 770, 170, 13, "#C9B272", 0.4)]
    for cx, cy, r, t, c, rot in spec:
        far += an("spin" + (" rev" if cx % 3 else ""), f'<g transform="translate(0 10)" opacity="0.12">{gear(cx, cy, r, t, INK, INK, rot)}</g>' + gear(cx, cy, r, t, c, "#A8924F", rot), r * 0.35, 0, (cx, cy))
    near = (shadow_card(f"M0 900 H{W} V{TABLE+10} H0Z", "#B59C5E", "#8C7740", 4, dy=-8, op=0.14)
            + "".join(f'<circle cx="{x}" cy="940" r="8" fill="#D8C58A" stroke="#8C7740" stroke-width="2"/>' for x in range(60, W, 120)))
    return defs, [("sky", s), ("far", far), ("near", near)]


def c2_clock(p):
    defs, s = sky(p, "#DACA98", "#CDB985")
    far = "".join(f'<rect x="{i*160}" y="0" width="156" height="{TABLE}" fill="{"#D6C58F" if i%2 else "#D1BF88"}"/>' for i in range(13))
    far += "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="#BBA66A"/>' for x in range(78, W, 160) for y in (80, 420, 760))
    cx, cy, R = 960, 500, 440
    far += f'<circle cx="{cx}" cy="{cy+12}" r="{R+30}" fill="{INK}" opacity="0.13"/>'
    far += f'<circle cx="{cx}" cy="{cy}" r="{R+30}" fill="{BRASS_DIM}" stroke="#8C7740" stroke-width="5"/><circle cx="{cx}" cy="{cy}" r="{R}" fill="#F0E5C4" stroke="#8C7740" stroke-width="4"/>'
    for i in range(60):
        a = math.radians(i * 6)
        l = 40 if i % 5 == 0 else 14
        far += f'<path d="M{cx+(R-16)*math.sin(a):.0f} {cy-(R-16)*math.cos(a):.0f} L{cx+(R-16-l)*math.sin(a):.0f} {cy-(R-16-l)*math.cos(a):.0f}" stroke="#8C7A4A" stroke-width="{7 if i%5==0 else 3}" stroke-linecap="round"/>'
    for i in range(12):
        a = math.radians(i * 30)
        far += f'<circle cx="{cx+(R-96)*math.sin(a):.0f}" cy="{cy-(R-96)*math.cos(a):.0f}" r="{16 if i%3==0 else 10}" fill="#A9945A" opacity="0.8"/>'
    far += (an("spin", f'<path d="M{cx-14} {cy} L{cx-6} {cy-270} L{cx} {cy-300} L{cx+6} {cy-270} L{cx+14} {cy}Z" fill="#8C7A4A" transform="rotate(-62 {cx} {cy})"/>', 360, 0, (cx, cy))
            + f'<path d="M{cx-18} {cy} L{cx-8} {cy-190} L{cx} {cy-215} L{cx+8} {cy-190} L{cx+18} {cy}Z" fill="#8C7A4A" transform="rotate(54 {cx} {cy})"/>'
            + an("tick", f'<path d="M{cx} {cy+60} V{cy-330}" stroke="{RED}" stroke-width="4" opacity="0.55"/>', 60, 0, (cx, cy))
            +             f'<circle cx="{cx}" cy="{cy}" r="26" fill="{BRASS_DIM}" stroke="#8C7740" stroke-width="5"/>')
    near = shadow_card(f"M0 930 H{W} V{TABLE+10} H0Z", "#B59C5E", "#8C7740", 4, dy=-8, op=0.14)
    return defs, [("sky", s), ("far", far), ("near", near)]


def c3_pendulum(p):
    defs, s = sky(p, "#D6C79B", "#CBB988")
    far = f'<rect width="{W}" height="{TABLE}" fill="#D3C190"/>'
    defs += lin(p + "win", [(0, "#C5D3D8"), (1, "#E4E6D4")])
    for x in (360, 960, 1560):
        far += shadow_card(f"M{x-150} 880 V380 Q{x-150} 160 {x} 160 Q{x+150} 160 {x+150} 380 V880Z", "#B9A56E", "#8C7740", 5, dy=12)
        far += f'<path d="M{x-120} 880 V386 Q{x-120} 196 {x} 196 Q{x+120} 196 {x+120} 386 V880Z" fill="url(#{p}win)"/>'
        far += f'<path d="M{x} 196 V880 M{x-120} 520 H{x+120} M{x-120} 700 H{x+120}" stroke="#B9A56E" stroke-width="10"/>'
    for x, L, ph in ((660, 470, 0), (1260, 540, 0)):
        far += an("swing", (f'<path d="M{x} 0 V{L}" stroke="#8C7740" stroke-width="6"/>'
                f'<circle cx="{x}" cy="{L+60}" r="62" fill="{BRASS_DIM}" stroke="#8C7740" stroke-width="5"/><circle cx="{x}" cy="{L+60}" r="34" fill="#D8C58A" stroke="#8C7740" stroke-width="3"/>'), 4 + L / 300, x % 7, (x, 0))
    far += f'<rect x="0" y="0" width="{W}" height="56" fill="#BBA66A"/>' + "".join(f'<path d="M{i*40} 56 l20 22 l20 -22Z" fill="#BBA66A"/>' for i in range(49))
    near = shadow_card(f"M0 930 H{W} V{TABLE+10} H0Z", "#B59C5E", "#8C7740", 4, dy=-8, op=0.14)
    return defs, [("sky", s), ("far", far), ("near", near)]


def c4_rooftops(p):
    defs, s = sky(p, "#D4C2D8", "#F2D6B4", "#E5CBC9")
    defs += rad(p + "sun", [(0, "#FFE7B8", .85), (1, "#FFE7B8", 0)])
    far = f'<circle cx="1300" cy="660" r="330" fill="url(#{p}sun)"/>'
    far += an("drift", cloud(360, 300, 1.0, "#F1DDD3"), 28) + an("drift", cloud(1650, 340, .9, "#F1DDD3"), 34, 10) + an("drift", cloud(980, 220, .7, "#F1DDD3"), 31, 20)
    far += (an("spin", gear(1540, 500, 90, 12, "#C9B7B8", "#A99799", 0.1), 40, 0, (1540, 500)) + an("spin rev", gear(1690, 580, 60, 10, "#D2C0C0", "#A99799", .3), 27, 0, (1690, 580))
            + an("spin rev", gear(300, 470, 110, 14, "#C9B7B8", "#A99799"), 48, 0, (300, 470)))
    col, dark = "#BAA8AE", "#A8969C"
    # clock tower, right
    far += shadow_card("M1560 860 V420 H1700 V860Z", col, dark, 3, dy=10)
    far += shadow_card("M1540 420 L1630 250 L1720 420Z", dark, None, dy=8)
    far += f'<circle cx="1630" cy="500" r="42" fill="#EBDCCB" stroke="{dark}" stroke-width="5"/><path d="M1630 500 V470 M1630 500 L1652 508" stroke="{dark}" stroke-width="5" stroke-linecap="round"/>'
    # houses
    houses = [(60, 860, 230, 170, 120), (300, 860, 200, 130, 100), (800, 860, 260, 160, 130), (1100, 860, 220, 120, 100), (1740, 860, 200, 150, 110)]
    for x, y, w, h, rh in houses:
        far += shadow_card(f"M{x} {y} V{y-h} L{x+w/2} {y-h-rh} L{x+w} {y-h} V{y}Z", col, dark, 3, dy=8)
        far += f'<rect x="{x+w*0.66}" y="{y-h-rh*0.55}" width="26" height="{rh*0.55}" fill="{dark}"/>'
        for k in range(2):
            far += an("twinkle", f'<rect x="{x+w*0.18+k*w*0.4}" y="{y-h*0.7}" width="{w*0.18}" height="{h*0.3}" rx="3" fill="#F0DDBE" opacity="0.8"/>', 2.5 + (x % 5) * .6, k * 1.3 + x % 7)
    far += an("sway", f'<path d="M780 700 V500" stroke="{dark}" stroke-width="8"/><path d="M730 560 H830 M780 520 L850 540 L780 560Z" stroke="{dark}" stroke-width="5" fill="#C9B98C"/><circle cx="780" cy="494" r="12" fill="#C9B98C"/>', 6, 0, (780, 700))
    near = hills(870, 6, 400, 0, "#A8969C", dy=-6)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- SNOW FAIR

def bunting(y0, sag, cols, x0=0, x1=W):
    n = 14
    out = f'<path d="M{x0} {y0} Q{(x0+x1)/2} {y0+sag} {x1} {y0}" fill="none" stroke="#8A8F9C" stroke-width="3"/>'
    for i in range(1, n):
        t = i / n
        x = x0 + (x1 - x0) * t
        y = (1 - t) ** 2 * y0 + 2 * t * (1 - t) * (y0 + sag) + t * t * y0
        c = cols[i % len(cols)]
        out += an("flag", f'<path d="M{x-16:.0f} {y:.0f} L{x+16:.0f} {y:.0f} L{x:.0f} {y+34:.0f}Z" fill="{c}"/>', 2.5 + (i % 3) * .7, delay=i * .6, origin=(round(x), round(y)))
    return out


def s1_fair(p):
    defs, s = sky(p, "#D2E4F1", "#EEF5FA")
    far = an("drift", cloud(400, 240, 1.2, "#F7FAFC"), 30) + an("drift", cloud(1500, 200, 1.0, "#F7FAFC"), 36, 12)
    far += hills(620, 22, 520, 0, "#DCE8F1", seed=1)
    far += "".join(pine(x, 660 + (i % 3) * 14, 200 + (i % 2) * 50, "#9DB7B2") for i, x in enumerate((90, 230, 1760, 1850, 1450)))
    far += stripes_tent(560, 760, 280, 140, "#D9897A", "#F4EEE2", 110) + stripes_tent(1280, 770, 330, 150, "#8CB1AD", "#F4EEE2", 120)
    far += bunting(170, 90, ["#D9897A", "#8CB1AD", "#D8C07A", "#F4EEE2"])
    near = hills(800, 14, 420, 1.2, "#F1F6FA", "#C9D9E6", dy=-6) + snowfall(3)
    return defs, [("sky", s), ("far", far), ("near", near)]


def s2_wheel(p):
    defs, s = sky(p, "#C9DBEB", "#E6EFF6")
    far = hills(720, 16, 480, 0, "#D3E2EE")
    cx, cy, R = 1240, 470, 340
    far += (f'<path d="M{cx} {cy} L{cx-180} 800 M{cx} {cy} L{cx+180} 800 M{cx-120} 700 H{cx+120}" stroke="#97A7BA" stroke-width="16" fill="none" stroke-linecap="round"/>')
    wheel = f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#97A7BA" stroke-width="12"/><circle cx="{cx}" cy="{cy}" r="{R*0.6}" fill="none" stroke="#A8B7C8" stroke-width="6"/>'
    cols = ["#D9897A", "#8CB1AD", "#D8C07A"]
    for i in range(12):
        a = math.radians(i * 30)
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        wheel += f'<path d="M{cx} {cy} L{x:.0f} {y:.0f}" stroke="#A8B7C8" stroke-width="6"/>'
        wheel += an("spin rev", f'<path d="M{x:.0f} {y:.0f} v28" stroke="#97A7BA" stroke-width="3"/><rect x="{x-24:.0f}" y="{y+28:.0f}" width="48" height="40" rx="9" fill="{cols[i%3]}" stroke="{darken(cols[i%3],.3)}" stroke-width="3"/>', 120, 0, (round(x), round(y)))
    far += an("spin", wheel, 120, 0, (cx, cy)) + f'<circle cx="{cx}" cy="{cy}" r="26" fill="#8A99AE"/>'
    far += "".join(pine(x, 780, 190, "#9DB7B2") for x in (140, 300, 520, 1760))
    far += an("drift", cloud(380, 260, 1.0, "#F2F7FA"), 30)
    near = hills(820, 12, 360, .6, "#F1F6FA", "#C9D9E6", dy=-6) + snowfall(5)
    return defs, [("sky", s), ("far", far), ("near", near)]


def s3_pond(p):
    defs, s = sky(p, "#C0CDE4", "#F0DDE2", "#E1D6E4")
    far = f'<circle cx="1480" cy="270" r="84" fill="#FBF1DC"/>' + an("pulse", f'<circle cx="1480" cy="270" r="170" fill="#FBF1DC" opacity="0.2"/>', 6)
    far += hills(640, 18, 500, .4, "#D5DFEC")
    far += "".join(pine(x, 700 + (i % 2) * 18, 220 + (i % 3) * 30, "#98AAC0") for i, x in enumerate((100, 240, 380, 1560, 1700, 1840)))
    far += f'<ellipse cx="960" cy="860" rx="620" ry="86" fill="#DCE9F3" stroke="#BCCDDD" stroke-width="4"/><path d="M620 850 q60 -16 140 -4 M1050 876 q80 -14 150 2 M860 836 q40 -8 90 0" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" opacity="0.8"/>'
    for x in (560, 1360):
        far += f'<path d="M{x} 840 V560" stroke="#8D93A8" stroke-width="8"/><circle cx="{x}" cy="540" r="24" fill="#F6E5B8"/>' + an("pulse", f'<circle cx="{x}" cy="540" r="74" fill="#F6E5B8" opacity="0.28"/>', 2.6 + x % 3, x % 4)
    near = hills(900, 10, 380, 2, "#F1F6FA", "#C9D9E6", dy=-6) + snowfall(7)
    return defs, [("sky", s), ("far", far), ("near", near)]


def s4_stalls(p):
    defs, s = sky(p, "#B3C4DE", "#D6DEEE")
    far = f'<circle cx="320" cy="240" r="60" fill="#FBF1DC" opacity="0.9"/>' + hills(660, 14, 460, .2, "#C7D3E6")
    acols = [("#D9897A", "#F4EEE2"), ("#8CB1AD", "#F4EEE2"), ("#D8C07A", "#F4EEE2")]
    for i, x in enumerate((300, 760, 1220, 1680)):
        c1, c2 = acols[i % 3]
        far += shadow_card(f"M{x-170} 780 V560 H{x+170} V780Z", "#B7A48C", "#8E7C66", 3, dy=10)
        far += f'<rect x="{x-120}" y="610" width="240" height="120" rx="6" fill="#E4D3A6"/>'
        for k in range(8):
            far += f'<path d="M{x-190+k*47.5:.0f} 500 h47.5 l8 70 h-63.5Z" fill="{c1 if k%2==0 else c2}"/>'
        far += f'<path d="M{x-200} 500 Q{x} 468 {x+200} 500" fill="none" stroke="#F7FAFC" stroke-width="16" stroke-linecap="round"/>'
        far += f'<rect x="{x-160}" y="548" width="320" height="14" fill="#F7FAFC" opacity="0.9"/>'
    far += (f'<path d="M0 380 Q480 450 960 380 T1920 380" fill="none" stroke="#8A8F9C" stroke-width="3"/>'
            + "".join(an("twinkle", f'<circle cx="{x}" cy="{y}" r="11" fill="#FBEFC6"/><circle cx="{x}" cy="{y}" r="30" fill="#FBEFC6" opacity="0.25"/>', 1.6 + (i % 3) * .7, i * .55)
                      for i, (x, y) in enumerate([(160, 420), (400, 440), (640, 436), (880, 408), (1120, 408), (1360, 436), (1600, 440), (1840, 420)])))
    near = hills(860, 10, 380, 1.4, "#F1F6FA", "#C9D9E6", dy=-6) + snowfall(9)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- MOONLIT STAGE

def m1_moon(p):
    defs, s = sky(p, "#2F3F72", "#58679A")
    defs += rad(p + "halo", [(0, "#F3E7C2", .35), (1, "#F3E7C2", 0)])
    far = an("pulse", f'<circle cx="1300" cy="380" r="520" fill="url(#{p}halo)"/>', 7)
    far += shadow_card("M1300 80 a300 300 0 1 0 0.1 0Z", "#DCD3B4", None, dy=14, op=0.2)
    far += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#E1D3A8" opacity="0.8"/>' for x, y, r in [(1200, 300, 54), (1390, 440, 40), (1180, 480, 28), (1420, 290, 24)])
    r = rng(11)
    for i in range(16):
        x, y = r.randint(80, 1840), r.randint(60, 600)
        if 950 < x < 1650 and y < 700:
            continue
        far += f'<path d="M{x} 0 V{y-16}" stroke="#7F8DBA" stroke-width="2"/>' + an("twinkle", sparkle(x, y, r.choice([12, 16, 20]), "#E9D8A2", .9), 2 + (i % 4) * .6, i * .7)
    near = an("drift", cloud(260, 860, 1.5, "#6C7BAC"), 34) + an("drift", cloud(1000, 900, 1.8, "#6C7BAC"), 42, 15) + an("drift", cloud(1700, 870, 1.4, "#6C7BAC"), 38, 25)
    return defs, [("sky", s), ("far", far), ("near", near)]


def m2_spot(p):
    defs, s = sky(p, "#2B3A67", "#3A4A7E")
    far = f'<rect width="{W}" height="{TABLE}" fill="#2F3E6E"/>'
    far += "".join(an("sweep", f'<path d="M{x-40} -20 L{x2-200} {TABLE} H{x2+200} L{x+40} -20Z" fill="#F3E7C2" opacity="0.13"/>', 6 + i * 1.7, i * 2, (x, -20))
                   for i, (x, x2) in enumerate(((320, 1000), (1600, 900), (960, 1480))))
    far += "".join(f'<rect x="{x-50}" y="-10" width="100" height="40" rx="6" fill="#222F58"/><circle cx="{x}" cy="34" r="20" fill="#F3E7C2" opacity="0.9"/>' for x in (320, 960, 1600))
    # audience silhouettes
    far += f'<rect x="0" y="780" width="{W}" height="220" fill="#2D3B68"/>'
    for i in range(18):
        x = 60 + i * 108
        far += f'<rect x="{x-34}" y="{790+(i%2)*26}" width="68" height="110" rx="26" fill="#334170"/><circle cx="{x}" cy="{770+(i%2)*26}" r="30" fill="#334170"/>'
    near = f'<path d="M0 930 H{W} V{TABLE+10} H0Z" fill="#232F5A"/>'
    return defs, [("sky", s), ("far", far), ("near", near)]


def m3_balloons(p):
    defs, s = sky(p, "#2E3E72", "#7886B8", "#55649A")
    defs += rad(p + "hz", [(0, "#F0D9B0", .6), (1, "#F0D9B0", 0)], .5, 1.0, .8)
    far = f'<ellipse cx="960" cy="1000" rx="1100" ry="420" fill="url(#{p}hz)"/>'
    far += f'<path d="M260 150 a90 90 0 1 0 90 90 a70 70 0 1 1 -90 -90Z" fill="#F0E3BE"/>'
    r = rng(13)
    far += "".join(an("twinkle", sparkle(r.randint(60, 1860), r.randint(40, 520), r.choice([9, 12, 15]), "#E9D8A2", .85), 2 + (i % 4) * .6, i * .7) for i in range(18))
    far += (an("bob", balloon(1500, 330, 120, "#C98C7A", "#E7C8A6"), 7, 1) + an("bob", balloon(520, 420, 90, "#8FB0AA", "#D2E0D8"), 6, 3) + an("bob", balloon(1000, 250, 70, "#D8C07A", "#EEE2B8"), 5.5, 0))
    far += (an("bob", balloon(1750, 560, 50, "#A9B3D6", "#D6DCEC"), 5, 2) + an("bob", balloon(250, 640, 46, "#C98C7A", "#E7C8A6"), 6.5, 4) + an("bob", balloon(1220, 560, 40, "#8FB0AA", "#D2E0D8"), 4.5, 1))
    near = hills(860, 14, 520, .6, "#4C5B90", dy=-6) + hills(920, 10, 400, 2, "#3F4D80", dy=-6)
    return defs, [("sky", s), ("far", far), ("near", near)]


def m4_backstage(p):
    defs, s = sky(p, "#33416F", "#2B3866")
    far = f'<rect width="{W}" height="{TABLE}" fill="#34426F"/>'
    far += "".join(f'<path d="M{i*130} 0 V{TABLE}" stroke="#2A3764" stroke-width="3"/>' for i in range(16))
    far += f'<rect x="0" y="96" width="{W}" height="36" fill="#222E58"/>' + "".join(an("twinkle", f'<circle cx="{x}" cy="132" r="12" fill="#F3E7C2" opacity="0.9"/><circle cx="{x}" cy="132" r="34" fill="#F3E7C2" opacity="0.15"/>', 1.8 + (i % 3) * .6, i * .8) for i, x in enumerate(range(120, W, 240)))
    # painted flats leaning
    far += shadow_card("M180 360 H620 V960 H180Z", "#5E6DA0", "#8794C0", 4, dy=12)
    far += f'<path d="M180 720 H620 V960 H180Z" fill="#4C5B90"/><path d="M260 720 V560 L400 420 L540 560 V720Z" fill="#8794C0" opacity="0.7"/><circle cx="500" cy="450" r="34" fill="#EBDDB0" opacity="0.8"/>'
    far += shadow_card("M1280 400 H1740 V960 H1280Z", "#5E6DA0", "#8794C0", 4, dy=12)
    far += "".join(pine(x, 900, 300, "#7A8DB8", "#9AA7CA") for x in (1390, 1520, 1650))
    # ropes and sandbags
    for x, L in ((860, 560), (960, 640), (1060, 520)):
        far += an("sway", f'<path d="M{x} 132 V{L}" stroke="#A8957A" stroke-width="6"/><path d="M{x-24} {L} h48 l10 80 h-68Z" fill="#8E7B62" stroke="#6E5C46" stroke-width="3"/><path d="M{x-24} {L} q24 -20 48 0" fill="none" stroke="#6E5C46" stroke-width="3"/>', 5 + x % 3, x % 4, (x, 132))
    near = f'<path d="M0 930 H{W} V{TABLE+10} H0Z" fill="#222E58"/>'
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- shared layers

def tabletop(p):
    grain = "".join(f'<path d="M{x} {TABLE+14+(x%3)*12} h{90+(x%5)*20}" stroke="{darken(MAPLE,.18)}" stroke-width="2" opacity="0.5"/>' for x in range(30, W, 170))
    return (f'<rect x="0" y="{TABLE}" width="{W}" height="60" fill="{MAPLE}"/><rect x="0" y="{TABLE}" width="{W}" height="8" fill="{MAPLE_LIGHT}"/>{grain}'
            f'<rect x="0" y="{TABLE+60}" width="{W}" height="{H-TABLE-60}" fill="{WALNUT}"/>')


def crate(x, y, s=90):
    return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="3" fill="#B57A40" stroke="{WALNUT}" stroke-width="4"/>'
            f'<path d="M{x+8} {y+8} L{x+s-8} {y+s-8}" stroke="{WALNUT}" stroke-width="3" opacity="0.7"/>')


def actors(p, pool=False):
    """Perch, a two-crate stack with an archer, and a dummy on the tabletop: the readability test."""
    defs, out = [], ""
    if pool:
        defs.append(rad(p + "pool", [(0, "#F3E7C2", .5), (1, "#F3E7C2", 0)]))
        out += "".join(f'<ellipse cx="{x}" cy="{TABLE+4}" rx="{rx}" ry="26" fill="url(#{p}pool)"/>' for x, rx in ((326, 220), (1150, 200), (1620, 180)))
    out += f'<rect x="200" y="820" width="180" height="{TABLE-820}" fill="#B57A40" stroke="{WALNUT}" stroke-width="4"/><rect x="200" y="820" width="180" height="10" fill="{MAPLE_LIGHT}"/>'
    out += crate(1105, 890) + crate(1105, 800)
    for i, (key, fn, x, y, extra) in enumerate((("pl", player, 326, 820, ""), ("ar", archer, 1150, 800, ""), ("du", dummy, 1620, TABLE, ""))):
        f, g = fn(p + key)
        defs += f.defs
        out += f'<g transform="translate({x} {y})">{g}</g>'
    return defs, out


def compose(p, fn, with_actors=True, only=None, pool=False):
    """Return one backdrop as SVG markup (a 1920x1080 viewBox) with prefix p."""
    defs, layers = fn(p)
    parts = dict(layers)
    parts["tabletop"] = tabletop(p)
    defs = [defs]
    body = ""
    order = [k for k, _ in layers] + ["tabletop"]
    if with_actors:
        ad, act = actors(p, pool)
        defs += ad
        parts["actors"] = act
        order.append("actors")
    for k in order:
        if only is None or k in only:
            body += f'<g>{parts[k]}</g>'
    return "".join(defs), body


def svg(p, fn, label, with_actors=True, only=None, pool=False, style="width: 100%; height: auto; display: block"):
    defs, body = compose(p, fn, with_actors, only, pool)
    return (f'<svg role="img" aria-label="{label}" viewBox="0 0 {W} {H}" style="{style}">'
            f'<defs>{defs}</defs>{body}</svg>')


REGIONS = [
    ("Workshop bench", "#C98A4B", "Cream card, pegboard and plank: the warm, familiar start. Tools and tins are painted outlines, never solid shapes.", [
        ("w1", "Pegboard wall", "Stages 1–5", "Tool outlines painted on a holed board. The tutorial look.", w1_pegboard, False),
        ("w2", "Window and sawdust", "Stages 6–10", "Afternoon light shafts, paint tins and jars on planks.", w2_window, False),
        ("w3", "Lamp-lit corner", "Stages 11–15", "A hanging lamp warms a darker wall: evening shift.", w3_lamp, False),
        ("w4", "Blueprint wall", "Stages 16–20", "Pinned plans of a crate, an arrow and a peg. Cool and quiet before the boss.", w4_blueprint, False)]),
    ("Paper harbour", "#17706E", "Cut-paper waves in layered teals, each wave a separate card. Sky stays pale so red enemies pop.", [
        ("h1", "Morning harbour", "Stages 1–5", "Sun, sailboats and gulls over stacked paper waves.", h1_morning, False),
        ("h2", "Lighthouse point", "Stages 6–10", "Striped lighthouse and a rock card; the beam is a pale wedge.", h2_lighthouse, False),
        ("h3", "Masts and cranes", "Stages 11–15", "Sunset dock: tall masts, rigging and a crane arm.", h3_dock, False),
        ("h4", "Harbour fog", "Stages 16–20", "Ships in mist and lamp glow. The lowest contrast of the set.", h4_fog, False)]),
    ("Clockwork tower", BRASS_DIM, "Dull brass, never the bright glint brass, so a wind-up still flashes warmest on screen.", [
        ("c1", "Gear wall", "Stages 1–5", "Interlocking gears in tonal brass; they turn slowly (far layer).", c1_gears, False),
        ("c2", "The great clock", "Stages 6–10", "A huge clock face behind the table; hands tick once a second.", c2_clock, False),
        ("c3", "Pendulum hall", "Stages 11–15", "Arched windows and swinging pendulum discs.", c3_pendulum, False),
        ("c4", "Rooftops at dusk", "Stages 16–20", "Lilac sky over tiled roofs and a weather vane. A cooler break from brass.", c4_rooftops, False)]),
    ("Snow fair", "#8FA9C4", "Pale blue and white with red, teal and mustard fair colours kept small and muted.", [
        ("s1", "Fair at noon", "Stages 1–5", "Striped tents, bunting and snow-capped pines.", s1_fair, False),
        ("s2", "Big wheel", "Stages 6–10", "A turning wheel with painted gondolas over the hills.", s2_wheel, False),
        ("s3", "Frozen pond", "Stages 11–15", "Lantern posts round an ice card; a pink dusk sky.", s3_pond, False),
        ("s4", "Gingerbread stalls", "Stages 16–20", "Lit stalls with awnings, string lights and a blue evening.", s4_stalls, False)]),
    ("Moonlit stage", "#2B3A67", "Night blues, but lifted to mid-tone so teal and red figures still read. A pool of light sits under the cast.", [
        ("m1", "Big paper moon", "Stages 1–5", "A cut-out moon, stars on strings and cloud cards.", m1_moon, True),
        ("m2", "Spotlights", "Stages 6–10", "Crossing beams over an audience of silhouettes.", m2_spot, True),
        ("m3", "Balloon night", "Stages 11–15", "Hot-air balloons drifting past a crescent moon.", m3_balloons, True),
        ("m4", "Backstage", "Stages 16–20", "Ropes, sandbags, painted flats and bulb strings.", m4_backstage, True)]),
]


MOTION = {
    "w1": "Dust drifts in the light; two hanging tools sway on their hooks.",
    "w2": "Light shafts breathe; dust motes float and glint.",
    "w3": "The lamp swings and its glow flickers; the clock's second hand ticks.",
    "w4": "Pinned sheets flutter; dashed lines on the plan march.",
    "h1": "Paper waves slide, boats bob, gulls cross the sky, the sun glows, clouds drift.",
    "h2": "The lighthouse beam sweeps and its lamp pulses; waves slide; gulls fly past.",
    "h3": "The crane load swings; waves slide; the sun glows and clouds drift.",
    "h4": "Fog banks drift, ships bob, the lamps glow.",
    "c1": "Every gear turns, neighbours in opposite directions.",
    "c2": "The second hand ticks, the minute hand creeps.",
    "c3": "The pendulums swing.",
    "c4": "Gears turn, the vane sways, windows twinkle, clouds drift.",
    "s1": "Snow falls in three layers; bunting flags flutter; clouds drift.",
    "s2": "The wheel turns while its gondolas stay upright; snow falls.",
    "s3": "Snow falls; the lantern glows pulse; the moon halo breathes.",
    "s4": "String lights twinkle in turn; snow falls.",
    "m1": "Stars twinkle, the moon halo breathes, cloud cards drift.",
    "m2": "The three spotlight beams sweep the stage.",
    "m3": "Balloons bob at their own pace; stars twinkle.",
    "m4": "Bulbs twinkle; ropes and sandbags sway.",
}
