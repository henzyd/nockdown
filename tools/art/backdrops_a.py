"""Backdrop set A for Nockdown: ten more painted-card scenes (play-room, bay, music box, aurora,
shooting stars, rooftops, cathedral square, canal city, windmill town, castle hill).

Same rules as backdrops.py: 1920 x 1080, muted, cut-paper cards with soft shadows, quiet looping motion.
Each function returns (defs, [("sky", ...), ("far", ...), ("near", ...)])."""
import math

from backdrops import *
from characters import *


# ---------------------------------------------------------------- small shared helpers

def rrect(x, y, w, h, r):
    return (f"M{x+r} {y} H{x+w-r} A{r} {r} 0 0 1 {x+w} {y+r} V{y+h-r} A{r} {r} 0 0 1 {x+w-r} {y+h} "
            f"H{x+r} A{r} {r} 0 0 1 {x} {y+h-r} V{y+r} A{r} {r} 0 0 1 {x+r} {y}Z")


def card(x, y, w, h, fill, edge=None, r=0, sw=3, dy=10, op=0.13):
    d = rrect(x, y, w, h, r) if r else f"M{x} {y} H{x+w} V{y+h} H{x}Z"
    return shadow_card(d, fill, edge, sw, dy, op)


def lina(gid, stops, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def rise(inner, dur, delay=0.0):
    """Things that float up forever: two copies, the second one a screen below (mirror of snowfall)."""
    return an("fall rev", f'<g>{inner}</g><g transform="translate(0 {-H})">{inner}</g>', dur, delay)


def smoke(x, y, s=1.0, col="#F4EFE6", op=0.55, dur=7.0, delay=0.0):
    blobs = ((0, 0, 9), (7, -24, 12), (1, -52, 15), (-8, -84, 19), (4, -122, 23))
    inner = "".join(f'<circle cx="{x+dx*s:.0f}" cy="{y+dy*s:.0f}" r="{r*s:.0f}" fill="{col}" opacity="{op*(1-i*.17):.2f}"/>'
                    for i, (dx, dy, r) in enumerate(blobs))
    return an("flag", inner, dur, delay, (x, y))


def bird(x, y, s=1.0, col="#74808F"):
    return (f'<path d="M{x-16*s} {y} q{8*s} {-11*s} {16*s} 0 q{8*s} {-11*s} {16*s} 0" fill="none" stroke="{col}" '
            f'stroke-width="3" stroke-linecap="round"/>')


def note(x, y, s, col):
    sw = max(2, 3 * s)
    return (f'<ellipse cx="{x}" cy="{y}" rx="{10*s:.1f}" ry="{7.5*s:.1f}" transform="rotate(-20 {x} {y})" fill="{col}"/>'
            f'<path d="M{x+9*s:.1f} {y} V{y-44*s:.1f} q{16*s:.1f} {8*s:.1f} {10*s:.1f} {26*s:.1f}" fill="none" stroke="{col}" '
            f'stroke-width="{sw:.1f}" stroke-linecap="round"/>')


def note2(x, y, s, col):
    sw = max(2, 3 * s)
    x2, y2 = x + 34 * s, y - 9 * s
    return (f'<ellipse cx="{x}" cy="{y}" rx="{10*s:.1f}" ry="{7.5*s:.1f}" transform="rotate(-20 {x} {y})" fill="{col}"/>'
            f'<ellipse cx="{x2:.1f}" cy="{y2:.1f}" rx="{10*s:.1f}" ry="{7.5*s:.1f}" transform="rotate(-20 {x2:.1f} {y2:.1f})" fill="{col}"/>'
            f'<path d="M{x+9*s:.1f} {y} V{y-42*s:.1f} L{x2+9*s:.1f} {y2-42*s:.1f} V{y2:.1f}" fill="none" stroke="{col}" '
            f'stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{x+9*s:.1f} {y-42*s:.1f} L{x2+9*s:.1f} {y2-42*s:.1f}" stroke="{col}" stroke-width="{sw*2:.1f}"/>')


# ---------------------------------------------------------------- 1. TOY SHELF

def block(x, y, s, col, sym):
    """Alphabet block (painted symbols instead of letters): lit top, shaded side, symbol on the face."""
    t = s * .24
    lt = lighten(col, .55)
    cx, cy = x + s / 2, y + s / 2
    if sym == "o":
        g = f'<circle cx="{cx}" cy="{cy}" r="{s*.24:.1f}" fill="none" stroke="{lt}" stroke-width="{s*.08:.1f}"/>'
    elif sym == "t":
        g = f'<path d="M{cx} {cy-s*.26:.1f} L{cx+s*.27:.1f} {cy+s*.2:.1f} H{cx-s*.27:.1f}Z" fill="{lt}"/>'
    elif sym == "s":
        g = sparkle(cx, cy, s * .32, lt)
    elif sym == "x":
        g = (f'<path d="M{cx-s*.2:.1f} {cy-s*.2:.1f} L{cx+s*.2:.1f} {cy+s*.2:.1f} M{cx+s*.2:.1f} {cy-s*.2:.1f} L{cx-s*.2:.1f} {cy+s*.2:.1f}" '
             f'stroke="{lt}" stroke-width="{s*.09:.1f}" stroke-linecap="round"/>')
    else:
        g = f'<path d="M{cx} {cy-s*.27:.1f} L{cx+s*.22:.1f} {cy} L{cx} {cy+s*.27:.1f} L{cx-s*.22:.1f} {cy}Z" fill="{lt}"/>'
    return (f'<path d="M{x} {y} L{x+t:.1f} {y-t:.1f} H{x+s+t:.1f} L{x+s} {y}Z" fill="{lighten(col,.35)}"/>'
            f'<path d="M{x+s} {y} L{x+s+t:.1f} {y-t:.1f} V{y+s-t:.1f} L{x+s} {y+s}Z" fill="{darken(col,.18)}"/>'
            f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{col}" stroke="{darken(col,.22)}" stroke-width="2.5" stroke-linejoin="round"/>{g}')


BLOCK_COLS = ["#C98C7A", "#8FB0AA", "#D8C07A", "#A9B3D6"]
BLOCK_SYMS = ["o", "t", "s", "x", "d"]


def shelf(x0, x1, y):
    out = shadow_card(f"M{x0} {y} H{x1} V{y+30} H{x0}Z", "#C9A57A", "#A6825A", 3, dy=12, op=.16)
    out += f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="9" fill="#E0C49C"/>'
    for bx in range(x0 + 50, x1 - 60, 380):
        out += f'<path d="M{bx} {y+30} V{y+70} Q{bx+26} {y+62} {bx+46} {y+30}Z" fill="#B58F65" stroke="#A6825A" stroke-width="3"/>'
    return out


def teddy(x, y):
    """Little tan bear sitting with its feet at (x, y)."""
    c, d, l = "#CBA77C", "#A8855C", "#E4CCA8"
    return (f'<ellipse cx="{x}" cy="{y-42}" rx="46" ry="50" fill="{c}" stroke="{d}" stroke-width="3"/>'
            f'<ellipse cx="{x}" cy="{y-38}" rx="26" ry="32" fill="{l}"/>'
            f'<ellipse cx="{x-40}" cy="{y-18}" rx="20" ry="13" fill="{c}" stroke="{d}" stroke-width="3"/>'
            f'<ellipse cx="{x+40}" cy="{y-18}" rx="20" ry="13" fill="{c}" stroke="{d}" stroke-width="3"/>'
            f'<circle cx="{x-24}" cy="{y-112}" r="13" fill="{c}" stroke="{d}" stroke-width="3"/>'
            f'<circle cx="{x+24}" cy="{y-112}" r="13" fill="{c}" stroke="{d}" stroke-width="3"/>'
            f'<circle cx="{x}" cy="{y-92}" r="36" fill="{c}" stroke="{d}" stroke-width="3"/>'
            f'<ellipse cx="{x}" cy="{y-82}" rx="17" ry="13" fill="{l}"/>'
            f'<ellipse cx="{x}" cy="{y-86}" rx="6" ry="4.5" fill="#7A5C48"/>'
            f'<circle cx="{x-13}" cy="{y-99}" r="3.4" fill="#6B5444"/><circle cx="{x+13}" cy="{y-99}" r="3.4" fill="#6B5444"/>'
            f'<path d="M{x-24} {y-62} q24 12 48 0" stroke="#B9707A" stroke-width="5" fill="none" stroke-linecap="round" opacity=".7"/>')


def toy_train():
    """Wind-up train, local coords: rails at y = 0, front of the engine to the right (x 0..356)."""
    out = ""
    for x0, col in ((0, "#D8C07A"), (112, "#A9B3D6")):
        out += (f'<rect x="{x0}" y="-56" width="100" height="40" rx="5" fill="{col}" stroke="{darken(col,.25)}" stroke-width="3"/>'
                f'<path d="M{x0+25} -56 V-16 M{x0+50} -56 V-16 M{x0+75} -56 V-16" stroke="{darken(col,.15)}" stroke-width="2"/>'
                f'<rect x="{x0+12}" y="-84" width="30" height="28" fill="#C98C7A" stroke="{darken("#C98C7A",.25)}" stroke-width="2.5"/>'
                f'<rect x="{x0+52}" y="-76" width="34" height="20" fill="#8FB0AA" stroke="{darken("#8FB0AA",.25)}" stroke-width="2.5"/>'
                f'<path d="M{x0+100} -32 H{x0+112}" stroke="#7A6A58" stroke-width="5"/>')
    out += (f'<rect x="248" y="-62" width="92" height="38" rx="12" fill="#8FB0AA" stroke="{darken("#8FB0AA",.28)}" stroke-width="3"/>'
            f'<path d="M280 -62 V-24 M312 -62 V-24" stroke="{darken("#8FB0AA",.2)}" stroke-width="3"/>'
            f'<rect x="224" y="-94" width="48" height="70" rx="4" fill="#C98C7A" stroke="{darken("#C98C7A",.28)}" stroke-width="3"/>'
            f'<rect x="216" y="-104" width="64" height="12" rx="3" fill="#7B8F94"/>'
            f'<rect x="232" y="-82" width="28" height="22" rx="3" fill="#EAE3CE"/>'
            f'<path d="M314 -62 L317 -90 H335 L338 -62Z" fill="#7B8F94"/><rect x="312" y="-96" width="28" height="8" rx="3" fill="#6C7F85"/>'
            f'<circle cx="287" cy="-66" r="9" fill="{BRASS_DIM}"/>'
            f'<rect x="340" y="-50" width="8" height="18" rx="2" fill="#78808C"/><path d="M340 -24 L356 -10 H340Z" fill="#78808C"/>')
    for cx in (26, 78, 138, 190, 248, 300):
        out += f'<circle cx="{cx}" cy="-13" r="13" fill="#7C838E" stroke="#5F6670" stroke-width="2"/><circle cx="{cx}" cy="-13" r="4" fill="#D8D2C0"/>'
    out += ('<circle cx="326" cy="-112" r="8" fill="#F4EFE6" opacity=".6"/><circle cx="334" cy="-130" r="11" fill="#F4EFE6" opacity=".45"/>'
            '<circle cx="326" cy="-152" r="13" fill="#F4EFE6" opacity=".3"/>')
    return out


def rocking_horse():
    """Local coords: bottom of the rocker at (0, 0), facing right."""
    body, edge, mane = "#B8987A", "#97785A", "#8D6F55"
    return (f'<path d="M-190 -35 Q0 35 190 -35" fill="none" stroke="{edge}" stroke-width="22" stroke-linecap="round"/>'
            f'<path d="M-190 -35 Q0 35 190 -35" fill="none" stroke="{body}" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M-112 -190 L-68 -190 L-92 -22 L-128 -22Z" fill="{body}" stroke="{edge}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M66 -190 L112 -190 L140 -22 L104 -22Z" fill="{body}" stroke="{edge}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M-132 -230 Q-112 -274 -20 -266 Q92 -272 132 -242 Q152 -202 120 -172 Q0 -148 -122 -174 Q-152 -202 -132 -230Z" fill="{body}" stroke="{edge}" stroke-width="4"/>'
            f'<path d="M-130 -228 Q-176 -214 -170 -146 Q-160 -186 -134 -204Z" fill="{mane}"/>'
            f'<path d="M78 -258 Q112 -302 112 -352 Q112 -394 150 -406 L206 -392 Q234 -384 228 -360 Q216 -338 188 -344 L172 -330 Q166 -300 152 -254Z" fill="{body}" stroke="{edge}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M84 -258 Q96 -302 100 -352 Q98 -394 126 -406 L136 -394 Q120 -380 122 -350 Q120 -296 106 -254Z" fill="{mane}"/>'
            f'<path d="M130 -400 L140 -438 L158 -406Z" fill="{body}" stroke="{edge}" stroke-width="3" stroke-linejoin="round"/>'
            f'<path d="M-44 -266 Q0 -280 46 -266 L40 -236 Q0 -226 -40 -236Z" fill="#C98C7A" stroke="{darken("#C98C7A",.25)}" stroke-width="3"/>'
            f'<circle cx="178" cy="-372" r="6" fill="#6B5A48"/><circle cx="180" cy="-374" r="2" fill="#F4EBD8"/>'
            f'<path d="M214 -366 Q196 -352 176 -356" fill="none" stroke="{edge}" stroke-width="3"/>'
            f'<path d="M206 -362 Q120 -330 34 -270" fill="none" stroke="{mane}" stroke-width="3"/>')


def w5_toy_shelf(p):
    defs, s = sky(p, "#E6DEC4", "#DDD3B6")
    defs += (f'<pattern id="{p}dots" width="64" height="72" patternUnits="userSpaceOnUse"><circle cx="32" cy="36" r="6" fill="#C9D1B2"/>'
             f'<circle cx="32" cy="36" r="2.4" fill="#E7EBD8"/></pattern>')
    far = ""
    for i in range(16):
        x = i * 120
        far += f'<rect x="{x}" y="0" width="120" height="{TABLE}" fill="{"#E9E1C8" if i % 2 == 0 else "#DDE3CD"}"/>'
        if i % 2:
            far += f'<rect x="{x}" y="0" width="120" height="{TABLE}" fill="url(#{p}dots)"/>'
        far += f'<path d="M{x} 0 V{TABLE}" stroke="#D2CAAA" stroke-width="2"/>'
    far += an("pulse", '<path d="M0 0 H380 L1120 880 H520Z" fill="#FFF6DC" opacity="0.16"/>', 9)
    # wainscot
    far += shadow_card(f"M0 800 H{W} V{TABLE+20} H0Z", "#CFB58E", "#AD916A", 4, dy=-8, op=.12)
    far += f'<rect x="0" y="800" width="{W}" height="10" fill="#E3CDA6"/>'
    far += "".join(f'<rect x="{i*240+34}" y="842" width="172" height="110" rx="6" fill="#D6BE98" stroke="#B89C74" stroke-width="3"/>' for i in range(8))
    # pictures
    far += (card(206, 398, 150, 104, "#DCC8A4", "#B59C74", 6, 4, 8)
            + f'<rect x="222" y="414" width="118" height="72" fill="#CFE0DC"/><circle cx="262" cy="446" r="14" fill="#E3CF92"/>'
            + f'<path d="M222 486 Q262 448 300 470 Q320 458 340 474 V486Z" fill="#A9BDA2"/>')
    far += (card(1456, 392, 150, 104, "#DCC8A4", "#B59C74", 6, 4, 8)
            + f'<rect x="1472" y="408" width="118" height="72" fill="#E4CFC6"/>' + sparkle(1531, 444, 24, "#F2E7C8") + sparkle(1566, 466, 9, "#F2E7C8"))
    # upper-left shelf: pyramid, ball, teddy
    far += shelf(80, 760, 300)
    for row, (n, y) in enumerate(((3, 222), (2, 144), (1, 66))):
        for k in range(n):
            x0 = 130 + 41 * row + k * 82
            far += block(x0, y, 78, BLOCK_COLS[(row + k) % 4], BLOCK_SYMS[(row * 2 + k) % 5])
    far += (f'<circle cx="468" cy="264" r="36" fill="#C98C7A" stroke="{darken("#C98C7A",.25)}" stroke-width="3"/>'
            f'<path d="M434 252 Q468 272 502 252 M434 276 Q468 296 502 276" stroke="#EFE2C6" stroke-width="7" fill="none"/>')
    far += teddy(620, 300)
    # upper-right shelf: wobbly tower, top, small pyramid
    far += shelf(1170, 1850, 280)
    for i, dx in enumerate((0, 6, -4, 5, -2)):
        far += block(1220 + dx, 280 - 70 * (i + 1), 70, BLOCK_COLS[(i + 1) % 4], BLOCK_SYMS[(i * 3) % 5])
    far += (f'<path d="M1424 280 L1402 236 Q1424 220 1446 236Z" fill="#8FB0AA" stroke="{darken("#8FB0AA",.25)}" stroke-width="3"/>'
            f'<path d="M1402 236 H1446 M1424 228 V210" stroke="{darken("#8FB0AA",.25)}" stroke-width="5" stroke-linecap="round"/><circle cx="1424" cy="206" r="7" fill="#D8C07A"/>')
    for k, x0 in enumerate((1520, 1598)):
        far += block(x0, 208, 72, BLOCK_COLS[(k + 2) % 4], BLOCK_SYMS[(k + 1) % 5])
    far += block(1559, 136, 72, BLOCK_COLS[1], "s")
    # mobile
    pend = ""
    moon = lambda x, y: f'<path d="M{x} {y-36} a36 36 0 1 0 36 36 a28 28 0 1 1 -36 -36Z" fill="#D8C07A" stroke="{darken("#D8C07A",.25)}" stroke-width="2.5"/>'
    for i, (x, y0, shp) in enumerate(((830, 194, moon(812, 232)), (960, 250, cloud(948, 296, .5, "#F4EFE6")),
                                      (1090, 178, sparkle(1090, 224, 40, "#D9A5A0")))):
        pend += an("swing", f'<path d="M{x} 106 V{y0}" stroke="#9C8460" stroke-width="3"/>{shp}', 4.2 + i * 1.1, i * 1.4, (x, 106))
    mob = (f'<path d="M960 0 V98" stroke="#9C8460" stroke-width="4"/><path d="M830 106 H1090" stroke="#9C8460" stroke-width="7" stroke-linecap="round"/>'
           f'<circle cx="960" cy="102" r="10" fill="{BRASS_DIM}"/>' + pend)
    far += an("sway", mob, 8, 2, (960, 0))
    # train on the rail shelf
    far += shelf(-20, W + 20, 546).replace(f'y="546"', 'y="546"')
    far += f'<rect x="-20" y="538" width="{W+40}" height="8" fill="#8E8C94"/>' + "".join(f'<rect x="{x}" y="544" width="14" height="4" fill="#8E7A5E"/>' for x in range(0, W, 46))
    far += an("glide", f'<g transform="translate(0 538)">{toy_train()}</g>', 62, 24)
    # rocking horse
    far += an("sway", f'<g transform="translate(760 925) scale(.8)">{rocking_horse()}</g>', 3.6, 0, (760, 925))
    near = (shadow_card(f"M0 915 H{W} V{TABLE+10} H0Z", "#C0A072", "#8E6E48", 4, dy=-8, op=.12)
            + "".join(f'<path d="M{x} 915 v{TABLE-905}" stroke="#A98A5E" stroke-width="3" opacity=".6"/>' for x in range(120, W, 240)))
    near += block(52, 868, 46, "#C98C7A", "s") + block(112, 876, 38, "#8FB0AA", "o") + block(1798, 872, 42, "#D8C07A", "t") + block(1856, 880, 36, "#A9B3D6", "x")
    near += an("bob", motes(31, 14, 120, 1500, 120, 880, "#FFF6DC", .8), 9) + an("twinkle", motes(32, 10, 120, 1500, 120, 880, "#FFF6DC", .8), 4.5, 1)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- 2. WHALE BAY

def h5_whale_bay(p):
    defs, s = sky(p, "#CFE4EA", "#F4EBD6", "#E2EEEA")
    defs += rad(p + "sun", [(0, "#FFF3C9", .85), (1, "#FFF3C9", 0)])
    far = an("pulse", f'<circle cx="430" cy="330" r="250" fill="url(#{p}sun)"/>', 6) + '<circle cx="430" cy="330" r="64" fill="#F6E4B0"/>'
    far += an("drift", cloud(900, 220, 1.0, "#F7F6EE"), 30, 4) + an("drift", cloud(1500, 180, .8, "#F7F6EE"), 36, 18)
    # headlands and lighthouse
    far += shadow_card("M0 712 Q140 650 320 676 Q470 698 600 712 V740 H0Z", "#C6D8D2", "#A9C0BA", 3, dy=8)
    far += shadow_card("M1480 722 Q1560 664 1650 676 Q1740 640 1920 690 V740 H1480Z", "#BCD0C8", "#9DB4AB", 3, dy=8)
    lx = lambda y: 1688 + 12 * (676 - y) / 156
    tower = f"M1688 676 L1700 520 H1724 L1736 676Z"
    far += shadow_card(tower, "#F1EBDA", "#C4B7A0", 3, dy=8)
    for y0 in (560, 612):
        far += f'<path d="M{lx(y0):.0f} {y0} H{3424-lx(y0):.0f} L{3424-lx(y0+30):.0f} {y0+30} H{lx(y0+30):.0f}Z" fill="#C9A39A" opacity=".7"/>'
    far += (f'<rect x="1690" y="516" width="44" height="8" fill="#C4B7A0"/><rect x="1698" y="492" width="28" height="24" fill="#F6EBC4" stroke="#C4B7A0" stroke-width="3"/>'
            f'<path d="M1692 492 L1712 468 L1732 492Z" fill="#C9A39A"/>'
            + an("pulse", '<circle cx="1712" cy="504" r="34" fill="#FFF3C9" opacity=".5"/>', 3.5))
    # whale (shifted left so its tail stays clear of the archer's crates)
    whale = (f'<g transform="translate(-90 0)">'
             '<path d="M1030 720 C1040 640 1070 590 1100 560 L1124 574 C1104 610 1090 660 1096 720Z" fill="#8FA5B8" stroke="#6F879A" stroke-width="4" stroke-linejoin="round"/>'
             '<path d="M1100 560 C1070 550 1040 520 1030 490 C1060 500 1090 510 1112 530 C1134 506 1164 496 1196 492 C1186 524 1160 550 1124 574Z" fill="#8FA5B8" stroke="#6F879A" stroke-width="4" stroke-linejoin="round"/>'
             '<path d="M570 700 C568 625 628 548 740 528 C850 508 960 540 1030 640 C1050 668 1060 690 1062 720 L570 720Z" fill="#8FA5B8" stroke="#6F879A" stroke-width="4" stroke-linejoin="round"/>'
             '<path d="M700 540 C800 520 920 548 985 610" fill="none" stroke="#B2C5D2" stroke-width="10" stroke-linecap="round" opacity=".7"/>'
             '<path d="M930 574 Q955 528 988 560 Q968 574 962 600Z" fill="#8FA5B8" stroke="#6F879A" stroke-width="3" stroke-linejoin="round"/>'
             '<path d="M574 664 Q640 700 720 676 L722 720 L570 720Z" fill="#DCE6E8"/>'
             '<path d="M574 664 Q640 700 720 676" fill="none" stroke="#5F7588" stroke-width="3.5" stroke-linecap="round"/>'
             '<circle cx="708" cy="650" r="20" fill="#E7B9B0" opacity=".6"/>'
             '<circle cx="672" cy="616" r="10" fill="#4F6275"/><circle cx="676" cy="612" r="3" fill="#F4F8F8"/>'
             '<path d="M662 596 Q674 588 688 596" fill="none" stroke="#5F7588" stroke-width="3" stroke-linecap="round"/>')
    spout_stem = an("bob", '<path d="M792 534 Q790 482 796 430 L806 430 Q812 482 808 534Z" fill="#F5FAFA" stroke="#B8D2D8" stroke-width="2.5"/>', 3.4, 0.4)
    drops = ('<path d="M801 430 Q770 405 748 448 M801 430 Q832 405 854 448" fill="none" stroke="#B8D2D8" stroke-width="15" stroke-linecap="round"/>'
             '<path d="M801 430 Q770 405 748 448 M801 430 Q832 405 854 448" fill="none" stroke="#F5FAFA" stroke-width="10" stroke-linecap="round"/>'
             + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#F5FAFA" stroke="#B8D2D8" stroke-width="2"/>'
                       for x, y, r in ((801, 406, 9), (772, 416, 6), (830, 416, 6), (742, 466, 7), (860, 466, 7), (801, 380, 6))))
    spout = spout_stem + an("bob", drops, 3.4, 1.9)
    whale += spout + "</g>"
    far += an("bob", whale, 7.5, 2)
    far += (an("bob", sailboat(396, 694, .62, "#C98C7A", "#F7F1DC"), 4.8, 1) + an("bob", sailboat(1330, 698, .9, "#8FB0AA", "#F7F1DC"), 5.6, 3)
            + an("bob", sailboat(1790, 700, .55, "#D8C07A", "#F7F1DC"), 5, 0) + sailboat(1540, 688, .38, "#A9B3D6", "#F7F1DC"))
    far += an("glide", bird(560, 300, 1, "#6F8A90") + bird(620, 270, .8, "#6F8A90"), 56, 14) + an("glide", bird(1000, 380, .9, "#6F8A90"), 72, 44)
    near = waves(702, ["#B7D8E0", "#ABD0DA", "#9FC8D2", "#94C0CA"], 12, 260, 1)
    foam = "".join(f'<path d="M{x-22} 708 a22 16 0 0 1 44 0Z" fill="#F4F9F9" opacity=".85"/>' for x in range(470, 1000, 54))
    near += foam
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- 3. MUSIC BOX

def c5_music_box(p):
    defs, s = sky(p, "#C6B0B3", "#B8A2A8")
    defs += (f'<pattern id="{p}quilt" width="120" height="120" patternUnits="userSpaceOnUse">'
             f'<path d="M0 0 L120 120 M120 0 L0 120" stroke="#A58A93" stroke-width="3"/>'
             f'<circle cx="60" cy="60" r="7" fill="{BRASS_DIM}" opacity=".8"/><circle cx="0" cy="0" r="7" fill="{BRASS_DIM}" opacity=".8"/>'
             f'<circle cx="120" cy="0" r="7" fill="{BRASS_DIM}" opacity=".8"/><circle cx="0" cy="120" r="7" fill="{BRASS_DIM}" opacity=".8"/>'
             f'<circle cx="120" cy="120" r="7" fill="{BRASS_DIM}" opacity=".8"/></pattern>')
    defs += rad(p + "brass", [(0, "#D6C58F", 1), (1, "#B79F5E", 1)], .42, .36, .85)
    defs += rad(p + "glow", [(0, "#FBEBD0", .9), (1, "#FBEBD0", 0)])
    far = f'<rect width="{W}" height="{TABLE}" fill="#BEA7AD"/><rect width="{W}" height="{TABLE}" fill="url(#{p}quilt)"/>'
    # staff ribbon sliding across the velvet
    ry = lambda x, off: 250 + 38 * math.sin(x / 260.0) + off
    top = [(x, ry(x, -46)) for x in range(-60, W + 61, 30)]
    bot = [(x, ry(x, 46)) for x in range(-60, W + 61, 30)]
    d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in top) + " L" + " L".join(f"{x:.0f} {y:.0f}" for x, y in reversed(bot)) + "Z"
    rib = shadow_card(d, "#E4D5C2", "#C4B096", 3, dy=10, op=.12)
    for off in (-24, -12, 0, 12, 24):
        rib += '<path d="M' + " L".join(f"{x:.0f} {ry(x, off):.1f}" for x in range(-60, W + 61, 30)) + '" fill="none" stroke="#A8958E" stroke-width="2" opacity=".7"/>'
    offs = (24, 12, 0, -12, 12, 0, 24, -12, 0, 12)
    for k, x in enumerate(range(70, W + 60, 190)):
        rib += (note2 if k % 3 == 2 else note)(x, ry(x, offs[k % len(offs)]), .6, "#8D7A83")
    far += an("wave", rib, 12, 3)
    # the cylinder, seen end-on: a huge brass drum with pins, turning slowly
    cx, cy, R = 960, 650, 400
    far += f'<circle cx="{cx}" cy="{cy+16}" r="{R+40}" fill="{INK}" opacity=".12"/><circle cx="{cx+16}" cy="{cy+10}" r="{R+14}" fill="#A38E50"/>'
    face = f'<circle cx="{cx}" cy="{cy}" r="{R+10}" fill="url(#{p}brass)" stroke="#8E7942" stroke-width="5"/>'
    for rr in (372, 320, 268, 216, 164):
        face += f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="#A8924F" stroke-width="3" opacity=".8"/>'
    rg = rng(5)
    for rr in (346, 294, 242, 190):
        n = int(2 * math.pi * rr / 46)
        for k in range(n):
            if rg.random() < .55:
                a = 2 * math.pi * k / n
                px, py = cx + rr * math.cos(a), cy + rr * math.sin(a)
                face += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="7" fill="#A58E52"/><circle cx="{px-2:.0f}" cy="{py-2:.0f}" r="2.5" fill="#E2D5A6"/>'
    for k in range(72):
        if rg.random() < .25:
            continue
        a = 2 * math.pi * k / 72
        c, sn = math.cos(a), math.sin(a)
        face += (f'<path d="M{cx+(R+8)*c:.0f} {cy+(R+8)*sn:.0f} L{cx+(R+26)*c:.0f} {cy+(R+26)*sn:.0f}" stroke="#A58E52" stroke-width="6" stroke-linecap="round"/>'
                 f'<circle cx="{cx+(R+27)*c:.0f}" cy="{cy+(R+27)*sn:.0f}" r="4" fill="#BBA566"/>')
    face += (f'<circle cx="{cx}" cy="{cy}" r="74" fill="#B9A262" stroke="#8E7942" stroke-width="5"/><circle cx="{cx}" cy="{cy}" r="46" fill="#A58E52"/>'
             + "".join(f'<circle cx="{cx+60*math.cos(k*math.pi/3):.0f}" cy="{cy+60*math.sin(k*math.pi/3):.0f}" r="6" fill="#8E7942"/>' for k in range(6))
             + f'<circle cx="{cx}" cy="{cy}" r="20" fill="#C8B578" stroke="#8E7942" stroke-width="3"/>')
    far += an("spin", face, 150, 0, (cx, cy))
    # steel comb
    comb = shadow_card("M770 96 H1150 V166 H770Z", "#AEB4BE", "#8A909C", 3, dy=8)
    for i in range(26):
        x = 782 + i * 14.4
        tip = cy - math.sqrt(max((R + 24) ** 2 - (x - cx) ** 2, 0))
        comb += f'<path d="M{x:.1f} 166 H{x+9:.1f} V{tip:.1f} H{x:.1f}Z" fill="#B7BCC6" stroke="#8A909C" stroke-width="1.5"/>'
    comb += "".join(f'<circle cx="{x}" cy="131" r="7" fill="#8A909C"/><path d="M{x-4} 131 h8" stroke="#C9CDD4" stroke-width="2"/>' for x in (800, 960, 1120))
    far += comb
    far += an("twinkle", sparkle(760, 560, 16, "#EADFB5", .8) + sparkle(1180, 470, 12, "#EADFB5", .8) + sparkle(1010, 800, 14, "#EADFB5", .8), 5, 1)
    # lid
    far += card(-10, -10, W + 20, 76, "#A98D6C", "#8A7150", 0, 4, 12, .16) + f'<rect x="0" y="56" width="{W}" height="6" fill="{BRASS_DIM}"/>'
    far += "".join(f'<rect x="{x}" y="16" width="64" height="34" rx="4" fill="{BRASS_DIM}" stroke="#8E7942" stroke-width="3"/><circle cx="{x+14}" cy="33" r="4" fill="#8E7942"/><circle cx="{x+50}" cy="33" r="4" fill="#8E7942"/>' for x in (300, 1556))
    # little stage with the ballerina
    far += shadow_card("M1440 730 V500 A130 130 0 0 1 1700 500 V730Z", "#E3D6BF", "#B19C7A", 4, dy=12)
    far += '<path d="M1462 730 V500 A108 108 0 0 1 1678 500 V730Z" fill="#C2A9AE"/>'
    far += an("pulse", f'<circle cx="1570" cy="570" r="120" fill="url(#{p}glow)"/>', 5, 1)
    far += f'<ellipse cx="1570" cy="716" rx="92" ry="18" fill="{BRASS_DIM}" stroke="#8E7942" stroke-width="3"/><ellipse cx="1570" cy="712" rx="80" ry="12" fill="#D8C99A"/>'
    dc = "#7A6470"
    bal = (f'<path d="M-50 -62 Q0 -90 50 -62 Q22 -52 0 -54 Q-22 -52 -50 -62Z" fill="{dc}"/><path d="M-36 -62 Q0 -80 36 -62" fill="none" stroke="#B49CA6" stroke-width="3"/>'
           f'<path d="M0 -62 V-4" stroke="{dc}" stroke-width="7" stroke-linecap="round"/><path d="M0 -62 L22 -40 L6 -32" fill="none" stroke="{dc}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
           f'<path d="M0 -62 V-104" stroke="{dc}" stroke-width="11" stroke-linecap="round"/><circle cx="0" cy="-122" r="11" fill="{dc}"/><circle cx="-9" cy="-134" r="6" fill="{dc}"/>'
           f'<path d="M-4 -100 Q-34 -122 -6 -152 M4 -100 Q34 -122 6 -152" fill="none" stroke="{dc}" stroke-width="5" stroke-linecap="round"/>')
    far += an("swing", f'<g transform="translate(1570 710)">{bal}</g>', 5.5, 1, (1570, 710))
    # floating notes
    r2 = rng(8)
    ga, gb = "", ""
    for i in range(9):
        x, y, sc = r2.randint(120, 1820), r2.randint(90, 1000), r2.choice([.9, 1.1, 1.4])
        ga += (note2 if i % 3 == 0 else note)(x, y, sc, "#E4D5BE")
    for i in range(8):
        x, y, sc = r2.randint(120, 1820), r2.randint(90, 1000), r2.choice([.8, 1.0, 1.3])
        gb += (note2 if i % 4 == 0 else note)(x, y, sc, "#E0CBC2")
    far += rise(ga, 52, 12) + rise(gb, 74, 40)
    near = (shadow_card(f"M0 906 H{W} V{TABLE+10} H0Z", "#B49470", "#8A6C48", 4, dy=-8, op=.14)
            + f'<rect x="0" y="924" width="{W}" height="5" fill="{BRASS_DIM}"/>'
            + "".join(f'<path d="M{x} 952 l16 -12 l16 12 l-16 12Z" fill="{"#9E7E5A" if k%2 else "#C7AA80"}"/>' for k, x in enumerate(range(10, W, 40))))
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- 4. NORTHERN LIGHTS

def curtain(gid, x0, x1, ytop, ybot, amp, wl, ph):
    xs = list(range(x0, x1 + 1, 40))
    top = [(x, ytop + amp * math.sin(x / wl * 2 * math.pi + ph)) for x in xs]
    bot = [(x, ybot + amp * .8 * math.sin(x / (wl * .8) * 2 * math.pi + ph * 1.3 + 1)) for x in xs]
    d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in top) + " L" + " L".join(f"{x:.0f} {y:.0f}" for x, y in reversed(bot)) + "Z"
    out = f'<path d="{d}" fill="url(#{gid})"/>'
    for i in range(0, len(xs), 2):
        out += f'<path d="M{top[i][0]} {top[i][1]+30:.0f} L{bot[i][0]} {bot[i][1]-10:.0f}" stroke="#FFFFFF" stroke-width="7" opacity=".09"/>'
    return out


def star_field(seed, n, y0, y1, big=0):
    r = rng(seed)
    out = ""
    for i in range(n):
        x, y = r.randint(30, 1890), r.randint(y0, y1)
        if i < big:
            out += sparkle(x, y, r.choice([8, 10, 13]), "#E6E1C4", .9)
        else:
            out += f'<circle cx="{x}" cy="{y}" r="{r.choice([2, 2.5, 3.2])}" fill="#E6E1C4" opacity=".8"/>'
    return out


def snow_house(x, base, w, h, rh, wall):
    """Village house: returns (body, glowing windows, chimney mouth)."""
    bh = base - h
    out = f'<ellipse cx="{x+w/2}" cy="{base}" rx="{w/2+16}" ry="13" fill="#C3CCE6"/>'
    out += shadow_card(f"M{x} {base} V{bh} H{x+w} V{base}Z", wall, None, dy=7, op=.16)
    cxp = x + w * .72
    cy = bh - rh * (1 - abs(.72 - .5) * 2) + 4
    out += f'<rect x="{cxp-9:.0f}" y="{cy-34:.0f}" width="18" height="42" fill="{darken(wall,.2)}"/><rect x="{cxp-12:.0f}" y="{cy-40:.0f}" width="24" height="10" rx="4" fill="#D3DBEF"/>'
    out += shadow_card(f"M{x-12} {bh} L{x+w/2} {bh-rh} L{x+w+12} {bh}Z", "#D6DDF0", None, dy=6, op=.14)
    out += f'<path d="M{x+4} {bh} L{x+w/2} {bh-rh+22} L{x+w-4} {bh}Z" fill="{darken("#9AA6CC",.12)}"/>'
    out += f'<rect x="{x+w*.56:.0f}" y="{base-34}" width="20" height="34" rx="3" fill="{darken(wall,.3)}"/>'
    win = ""
    for k in (0, 1):
        wx = x + w * (.14 + .3 * k) if k == 0 else x + w * .26
        if k == 1:
            continue
        win += (f'<circle cx="{wx+10:.0f}" cy="{base-h*.5:.0f}" r="26" fill="#F0DFB4" opacity=".2"/>'
                f'<rect x="{wx:.0f}" y="{base-h*.62:.0f}" width="20" height="26" rx="3" fill="#EBDCB0" opacity=".92"/>')
    if w > 110:
        win += f'<rect x="{x+w*.8-6:.0f}" y="{base-h*.62:.0f}" width="16" height="22" rx="3" fill="#EBDCB0" opacity=".92"/>'
    return out, win, (cxp, cy - 40)


def s5_northern_lights(p):
    defs, s = sky(p, "#2F3F78", "#6677AA", "#46568F")
    defs += lina(p + "ag", [(0, "#8FD4B4", 0), (.45, "#72D2A8", .6), (.85, "#8CE0B8", .85), (1, "#9AD9BE", 0)])
    defs += lina(p + "av", [(0, "#A794D4", 0), (.45, "#A08CD0", .4), (.85, "#B3A0DC", .6), (1, "#B3A0DC", 0)])
    defs += lina(p + "at", [(0, "#86BEDA", 0), (.5, "#7FB6D6", .32), (.9, "#94C6E2", .5), (1, "#94C6E2", 0)])
    far = (an("twinkle", star_field(61, 30, 30, 560, 10), 3.2, 0) + an("twinkle", star_field(62, 30, 30, 560, 10), 4.1, 1.5)
           + an("twinkle", star_field(63, 26, 30, 520, 8), 5, 3))
    far += an("drift", curtain(p + "at", -120, 2040, 70, 330, 40, 900, 1.0), 26, 4)
    far += an("pulse", curtain(p + "av", -120, 2040, 150, 470, 55, 720, 2.2), 11, 6)
    far += an("pulse", an("drift", curtain(p + "ag", -120, 2040, 120, 400, 60, 800, 0), 30, 20), 8, 1)
    # far ridge with tiny pines
    far += shadow_card("M0 650 Q130 560 300 610 Q420 520 560 600 Q700 540 860 610 Q1020 560 1180 620 Q1360 540 1520 610 Q1700 560 1920 620 V1000 H0Z", "#6D7CAE", None, dy=8, op=.14)
    far += "".join(pine(x, 700 + (x % 3) * 6, 70 + (x % 4) * 10, "#556B92", "#B7C2E0") for x in range(60, 1900, 95))
    far += hills(712, 18, 560, .5, "#8794C3", dy=10)
    houses = [(430, 792, 118, 74, 66, "#8A82AC"), (572, 802, 150, 96, 78, "#7C88B2"), (746, 788, 104, 66, 58, "#9A8AA8"),
              (1300, 794, 140, 84, 70, "#7C88B2"), (1472, 802, 118, 76, 62, "#8A82AC"), (1786, 792, 126, 88, 70, "#9A8AA8")]
    wins_a, wins_b, smokes = "", "", ""
    for i, (x, base, w, h, rh, wall) in enumerate(houses):
        body, win, mouth = snow_house(x, base, w, h, rh, wall)
        far += body
        if i < 3:
            wins_a += win
        else:
            wins_b += win
        if i in (1, 4):
            smokes += smoke(mouth[0], mouth[1], .8, "#E3E8F5", .5, 7 + i, i * 1.7)
    far += "".join(pine(x, 800, h, "#566F8E", "#C9D3EA") for x, h in ((340, 170), (905, 140), (1230, 190), (1700, 160), (1900, 150)))
    far += an("twinkle", wins_a, 3.4, 0) + an("twinkle", wins_b, 4.3, 1.6) + smokes
    near = (hills(850, 14, 440, 1.1, "#A9B5D8", "#C4CDE6", dy=-6)
            + pine(86, 890, 320, "#4F6A88", "#CBD5EB") + pine(1852, 890, 340, "#4F6A88", "#CBD5EB") + snowfall(41))
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- 5. SHOOTING STARS

def band(cx, cy, r, d1, d2, col, op):
    w1 = math.sqrt(max(r * r - d1 * d1, 0))
    w2 = math.sqrt(max(r * r - d2 * d2, 0))
    return (f'<path d="M{cx-w1:.1f} {cy+d1:.1f} H{cx+w1:.1f} A{r} {r} 0 0 1 {cx+w2:.1f} {cy+d2:.1f} H{cx-w2:.1f} '
            f'A{r} {r} 0 0 1 {cx-w1:.1f} {cy+d1:.1f}Z" fill="{col}" opacity="{op}"/>')


def meteor(p, x, y, L, ang):
    return (f'<g transform="translate({x} {y}) rotate({ang})"><path d="M0 0 L{L} -3.5 L{L} 3.5Z" fill="url(#{p}mt)"/>'
            f'<circle cx="{L}" cy="0" r="4.5" fill="#FFF3D2" opacity=".95"/></g>')


def m5_shooting_stars(p):
    defs, s = sky(p, "#223166", "#6E7BB0", "#43538F")
    defs += rad(p + "halo", [(0, "#C9B9E0", .5), (1, "#C9B9E0", 0)])
    defs += rad(p + "pl", [(0, "#BBAED2", 1), (1, "#82789F", 1)], .36, .3, .85)
    defs += lina(p + "mt", [(0, "#F3EBD2", 0), (1, "#F3EBD2", .9)], 1, 0)
    far = f'<g opacity=".8">{star_field(71, 70, 20, 700)}</g>'
    far += (an("twinkle", star_field(72, 22, 20, 640, 22), 3.1, 0) + an("twinkle", star_field(73, 22, 20, 640, 22), 4.2, 1.3)
            + an("twinkle", star_field(74, 22, 20, 640, 22), 5.3, 2.6))
    far += (an("glide", meteor(p, 60, 150, 150, 8), 58, 24) + an("glide", meteor(p, 200, 280, 110, 7), 72, 40)
            + an("glide", meteor(p, 120, 400, 170, 9), 86, 60) + an("glide", meteor(p, 20, 80, 120, 7), 66, 14))
    pcx, pcy, R = 1340, 740, 300
    far += an("pulse", f'<circle cx="{pcx}" cy="{pcy}" r="560" fill="url(#{p}halo)"/>', 7)
    rot = f'rotate(-11 {pcx} {pcy})'
    far += (f'<g transform="{rot}"><ellipse cx="{pcx}" cy="{pcy}" rx="540" ry="105" fill="none" stroke="#D6CBE2" stroke-width="40" opacity=".5"/>'
            f'<ellipse cx="{pcx}" cy="{pcy}" rx="468" ry="92" fill="none" stroke="#E8E0EE" stroke-width="6" opacity=".45"/></g>')
    far += f'<circle cx="{pcx}" cy="{pcy}" r="{R}" fill="url(#{p}pl)" stroke="#756B97" stroke-width="3"/>'
    for d1, d2, c, o in ((-250, -214, "#8E83B8", .6), (-170, -118, "#CDB6C8", .5), (-60, 8, "#7D73A8", .6), (58, 108, "#C6B3CF", .5), (160, 214, "#8277AE", .6)):
        far += band(pcx, pcy, R, d1, d2, c, o)
    far += (f'<g transform="{rot}"><path d="M{pcx-540} {pcy} A540 105 0 0 0 {pcx+540} {pcy}" fill="none" stroke="#D6CBE2" stroke-width="40" opacity=".55"/>'
            f'<path d="M{pcx-468} {pcy} A468 92 0 0 0 {pcx+468} {pcy}" fill="none" stroke="#E8E0EE" stroke-width="6" opacity=".5"/></g>')
    far += shadow_card("M0 826 L140 764 L260 806 L420 734 L560 796 L720 764 L900 816 L1100 776 L1300 806 L1500 770 L1700 806 L1920 774 V1000 H0Z", "#56659C", None, dy=8, op=.14)
    near = hills(872, 14, 520, .6, "#4A5A92", dy=-6)
    near += (f'<path d="M486 868 a34 34 0 0 1 68 0Z" fill="#7A87B8"/><rect x="478" y="866" width="84" height="12" rx="3" fill="#6B78AA"/>'
             + an("pulse", '<path d="M518 836 h8 v26 h-8Z" fill="#EBDDB0" opacity=".7"/>', 4))
    near += hills(932, 10, 400, 2, "#3F4D80", dy=-6)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- 6. ROOFTOP CHIMNEYS

def skyline(seed, base, x0, x1, wr, hr, rr, fill, edge=None, dy=10, op=.13):
    r = rng(seed)
    x = x0
    houses = []
    d = f"M{x0} {base+260}"
    while x < x1:
        w, wall, roof = r.randint(*wr), r.randint(*hr), r.randint(*rr)
        a = int(w * r.uniform(.32, .68))
        houses.append((x, w, wall, roof, a))
        d += f" L{x} {base-wall} L{x+a} {base-wall-roof} L{x+w} {base-wall}"
        x += w
    d += f" L{x} {base+260}Z"
    return shadow_card(d, fill, edge, dy=dy, op=op), houses


def roof_y(h, base, cx):
    x, w, wall, roof, a = h
    f = (cx - x) / a if cx <= x + a else (x + w - cx) / (w - a)
    return base - wall - roof * max(0, min(1, f))


def chimneys(houses, base, fill, seed, prob=.6, wr=(18, 26), hr=(34, 60)):
    r = rng(seed)
    out, tops = "", []
    for h in houses:
        if r.random() > prob:
            continue
        x, w = h[0], h[1]
        cx = x + w * (r.uniform(.15, .4) if r.random() < .5 else r.uniform(.6, .85))
        cw, ch = r.randint(*wr), r.randint(*hr)
        y = roof_y(h, base, cx)
        out += (f'<rect x="{cx-cw/2:.0f}" y="{y-ch:.0f}" width="{cw}" height="{ch+16}" fill="{fill}"/>'
                f'<rect x="{cx-cw/2-4:.0f}" y="{y-ch-7:.0f}" width="{cw+8}" height="9" rx="2" fill="{fill}"/>')
        tops.append((round(cx), round(y - ch - 7)))
    return out, tops


def lit_windows(houses, base, seed, prob=.55, col="#F2DDBA", w=14, h=20, op=.8):
    r = rng(seed)
    out = ""
    for (x, wd, wall, roof, a) in houses:
        if wall < 70 or r.random() > prob:
            continue
        for k in range(r.choice([1, 2])):
            out += f'<rect x="{x+wd*(.2+.36*k):.0f}" y="{base-wall*.55:.0f}" width="{w}" height="{h}" rx="3" fill="{col}" opacity="{op}"/>'
    return out


def church(x, base, fill, edge):
    out = shadow_card(f"M{x} {base} V{base-380} H{x+84} V{base}Z", fill, edge, dy=10, op=.14)
    out += shadow_card(f"M{x-10} {base-380} L{x+42} {base-545} L{x+94} {base-380}Z", darken(fill, .1), None, dy=8, op=.14)
    out += shadow_card(f"M{x+84} {base} V{base-170} L{x+210} {base-250} L{x+336} {base-170} V{base}Z", fill, edge, dy=10, op=.14)
    out += (f'<path d="M{x+42} {base-545} V{base-575} M{x+33} {base-562} H{x+51}" stroke="{darken(fill,.2)}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M{x+24} {base-400} V{base-440} A18 18 0 0 1 {x+60} {base-440} V{base-400}Z" fill="{darken(fill,.2)}"/>'
            f'<circle cx="{x+42}" cy="{base-300}" r="24" fill="#EFE3D0" stroke="{darken(fill,.2)}" stroke-width="4"/>'
            f'<path d="M{x+42} {base-300} V{base-316} M{x+42} {base-300} L{x+54} {base-294}" stroke="{darken(fill,.3)}" stroke-width="3" stroke-linecap="round"/>'
            f'<circle cx="{x+210}" cy="{base-190}" r="26" fill="none" stroke="{darken(fill,.2)}" stroke-width="5"/><circle cx="{x+210}" cy="{base-190}" r="14" fill="#C9B9CB"/>')
    return out


def y1_rooftops(p):
    defs, s = sky(p, "#A89DC9", "#F2D3B8", "#D9BFD3")
    defs += rad(p + "sun", [(0, "#FFE2BC", .8), (1, "#FFE2BC", 0)])
    far = f'<circle cx="1440" cy="690" r="400" fill="url(#{p}sun)"/>'
    far += (an("drift", cloud(380, 250, 1.0, "#EBD0D4"), 30, 4) + an("drift", cloud(1060, 190, .8, "#EBD0D4"), 36, 16) + an("drift", cloud(1620, 300, .9, "#EBD0D4"), 33, 24))
    row1, h1 = skyline(1, 700, -30, 1950, (80, 130), (50, 120), (50, 100), "#D3C4D3")
    c1, _ = chimneys(h1, 700, "#C9B9CB", 11, .5)
    far += row1 + c1 + an("twinkle", lit_windows(h1, 700, 12, .5, w=12, h=16, op=.7), 4.4, 1)
    row2, h2 = skyline(2, 800, -30, 1950, (100, 170), (80, 150), (70, 120), "#B2A1B7")
    c2, t2 = chimneys(h2, 800, "#A696AC", 13, .6)
    far += row2 + c2 + church(700, 800, "#A99AB0", "#9A8BA2")
    win2 = lit_windows(h2, 800, 14, .5)
    far += an("twinkle", win2, 3.6, 0)
    row3, h3 = skyline(3, 905, -30, 1950, (120, 190), (60, 120), (70, 115), "#9686A2")
    c3, t3 = chimneys(h3, 905, "#8D7E9A", 15, .7, (22, 30), (40, 70))
    far += row3 + c3
    # smoke from three chimneys (pick spread-out ones)
    picks = [t for t in t3 if 380 < t[0] < 1700]
    smk = ""
    for i, (cx, cy) in enumerate(picks[::max(1, len(picks) // 3)][:3]):
        smk += smoke(cx, cy, .9, "#F4ECEE", .55, 7 + i * 1.4, i * 2.3)
    far += smk
    # washing line between two near roofs
    xa, xb = 560, 900
    ya = roof_y(next(h for h in h3 if h[0] <= xa < h[0] + h[1]), 905, xa) - 62
    yb = roof_y(next(h for h in h3 if h[0] <= xb < h[0] + h[1]), 905, xb) - 62
    far += (f'<path d="M{xa} {ya+62:.0f} V{ya:.0f} M{xb} {yb+62:.0f} V{yb:.0f}" stroke="#8E7F96" stroke-width="5"/>'
            f'<path d="M{xa} {ya:.0f} Q{(xa+xb)/2} {(ya+yb)/2+34:.0f} {xb} {yb:.0f}" fill="none" stroke="#7E7088" stroke-width="2.5"/>')

    def line_y(t):
        return (1 - t) ** 2 * ya + 2 * t * (1 - t) * ((ya + yb) / 2 + 34) + t * t * yb
    def cloth(t, kind, col, sw=True):
        x, y = xa + (xb - xa) * t, line_y(t)
        if kind == "shirt":
            g = f'<path d="M{x-14:.0f} {y:.0f} L{x-26:.0f} {y+10:.0f} L{x-18:.0f} {y+18:.0f} L{x-14:.0f} {y+15:.0f} V{y+46:.0f} H{x+14:.0f} V{y+15:.0f} L{x+18:.0f} {y+18:.0f} L{x+26:.0f} {y+10:.0f} L{x+14:.0f} {y:.0f}Z" fill="{col}"/>'
        elif kind == "sheet":
            g = f'<path d="M{x-24:.0f} {y:.0f} H{x+24:.0f} V{y+58:.0f} Q{x+12:.0f} {y+64:.0f} {x:.0f} {y+58:.0f} Q{x-12:.0f} {y+52:.0f} {x-24:.0f} {y+58:.0f}Z" fill="{col}"/>'
        else:
            g = f'<path d="M{x-8:.0f} {y:.0f} H{x+8:.0f} V{y+30:.0f} H{x+20:.0f} V{y+42:.0f} H{x-8:.0f}Z" fill="{col}"/>'
        return an("sway", g, 3.6 + t * 3, t * 7, (round(x), round(y))) if sw else g
    far += cloth(.18, "shirt", "#D9B2AA") + cloth(.38, "sheet", "#EFE6D6") + cloth(.64, "shirt", "#AEB4D2", True)
    far += cloth(.50, "sock", "#9FB5B0", False) + cloth(.84, "sock", "#D8C890", False)
    far += an("glide", bird(300, 330, 1, "#7C6E88") + bird(350, 310, .8, "#7C6E88"), 60, 18) + an("glide", bird(700, 420, .9, "#7C6E88"), 74, 50)
    near = hills(960, 8, 300, .4, "#9A8CA4", dy=-6)
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- town helpers (y2, y3)

def facade(x, base, w, h, col, kind, shutters=None, balcony=False, rows=None):
    """Tall narrow town house: gable (step / bell / tri), window grid, optional shutters and balcony."""
    dark = darken(col, .14)
    top = base - h
    if kind == "step":
        sw, sh = w / 6, 20
        left = [(x, top)]
        for i in range(3):
            left += [(x + i * sw, top - (i + 1) * sh), (x + (i + 1) * sw, top - (i + 1) * sh)]
        cx2 = 2 * x + w
        right = [(cx2 - px, py) for px, py in reversed(left)]
        d = f"M{x} {base} " + " ".join(f"L{px:.0f} {py:.0f}" for px, py in left + right) + f" L{x+w} {base}Z"
    elif kind == "bell":
        d = (f"M{x} {base} V{top} C{x} {top-26} {x+w*.28} {top-30} {x+w*.34} {top-52} C{x+w*.4} {top-80} {x+w*.6} {top-80} {x+w*.66} {top-52} "
             f"C{x+w*.72} {top-30} {x+w} {top-26} {x+w} {top} V{base}Z")
    else:
        d = f"M{x} {base} V{top} L{x+w/2} {top-w*.55:.0f} L{x+w} {top} V{base}Z"
    out = shadow_card(d, col, dark, 3, dy=9, op=.14)
    cols = 2 if w < 130 else 3
    rows = rows or max(2, int((h - 70) / 74))
    ww, wh = 17, 28
    for i in range(rows):
        wy = top + 24 + i * ((h - 96) / max(rows - 1, 1) if rows > 1 else 0)
        for k in range(cols):
            wx = x + w * (k + 1) / (cols + 1) - ww / 2
            if shutters:
                out += (f'<rect x="{wx-9:.0f}" y="{wy:.0f}" width="8" height="{wh}" fill="{shutters}"/><rect x="{wx+ww+1:.0f}" y="{wy:.0f}" width="8" height="{wh}" fill="{shutters}"/>')
            out += (f'<rect x="{wx-3:.0f}" y="{wy-3:.0f}" width="{ww+6}" height="{wh+6}" rx="3" fill="#EFE8D6"/>'
                    f'<rect x="{wx:.0f}" y="{wy:.0f}" width="{ww}" height="{wh}" rx="2" fill="#98A6B6"/>'
                    f'<path d="M{wx+ww/2:.0f} {wy:.0f} V{wy+wh}" stroke="#EFE8D6" stroke-width="2"/>')
        if balcony and i == 1:
            bx0, bx1 = x + w * .22, x + w * .78
            out += (f'<rect x="{bx0:.0f}" y="{wy+wh+4:.0f}" width="{bx1-bx0:.0f}" height="6" rx="2" fill="{darken(col,.3)}"/>'
                    f'<path d="M{bx0:.0f} {wy+wh-14:.0f} H{bx1:.0f}" stroke="{darken(col,.3)}" stroke-width="3"/>'
                    + "".join(f'<path d="M{bx:.0f} {wy+wh-14:.0f} V{wy+wh+4:.0f}" stroke="{darken(col,.3)}" stroke-width="2"/>' for bx in [bx0 + (bx1 - bx0) * q / 6 for q in range(7)]))
    out += f'<path d="M{x+w/2-11:.0f} {base} V{base-34} A11 11 0 0 1 {x+w/2+11:.0f} {base-34} V{base}Z" fill="{darken(col,.35)}"/>'
    return out


def flags_line(x0, y0, x1, y1, sag, cols, groups=3, per=3):
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2 + 2 * sag
    pt = lambda t: ((1 - t) ** 2 * x0 + 2 * t * (1 - t) * xm + t * t * x1, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * ym + t * t * y1)
    out = f'<path d="M{x0} {y0} Q{xm} {ym} {x1} {y1}" fill="none" stroke="#8A8F9C" stroke-width="3"/>'
    n = groups * per
    for g in range(groups):
        inner = ""
        for k in range(per):
            x, y = pt((g * per + k + .5) / n)
            inner += f'<path d="M{x-15:.0f} {y:.0f} L{x+15:.0f} {y:.0f} L{x:.0f} {y+34:.0f}Z" fill="{cols[(g*per+k) % len(cols)]}"/>'
        gx, gy = pt((g * per + per / 2) / n)
        out += an("flag", inner, 2.6 + g * .7, g * .9, (round(gx), round(gy)))
    return out


def lancet(x, y, w, h, fill):
    return f'<path d="M{x-w/2:.0f} {y+h} V{y+w*.9:.0f} Q{x-w/2:.0f} {y+w*.2:.0f} {x} {y} Q{x+w/2:.0f} {y+w*.2:.0f} {x+w/2:.0f} {y+w*.9:.0f} V{y+h}Z" fill="{fill}"/>'


# ---------------------------------------------------------------- 7. CATHEDRAL SQUARE

def cathedral(cx, base):
    st, st2, st3, roof = "#DAD1C1", "#C7BCAB", "#B8AD9C", "#8E99AA"
    out = ""
    for tx in (cx - 240, cx + 160):          # towers 640..800 and 1120..1280
        out += shadow_card(f"M{tx} {base} V330 H{tx+160} V{base}Z", st, st2, 4, dy=12)
        out += f'<rect x="{tx-10}" y="320" width="180" height="16" fill="{st2}"/>'
        out += "".join(f'<rect x="{tx-6+i*38:.0f}" y="302" width="22" height="18" fill="{st2}"/>' for i in range(5))
        out += shadow_card(f"M{tx-4} 302 L{tx+80} 110 L{tx+164} 302Z", roof, None, dy=10, op=.15)
        out += f'<path d="M{tx+80} 110 V80" stroke="{st3}" stroke-width="5"/>'
        out += lancet(tx + 40, 380, 28, 100, st3) + lancet(tx + 120, 380, 28, 100, st3)
        out += f'<path d="M{tx} 560 H{tx+160} M{tx} 700 H{tx+160}" stroke="{st2}" stroke-width="6"/>'
        out += lancet(tx + 80, 590, 24, 80, st3)
        out += f'<path d="M{tx-14} {base} V640 L{tx} 620 V{base}Z" fill="{st2}" stroke="{st3}" stroke-width="3" stroke-linejoin="round"/>'
        out += f'<path d="M{tx+174} {base} V640 L{tx+160} 620 V{base}Z" fill="{st2}" stroke="{st3}" stroke-width="3" stroke-linejoin="round"/>'
    out += shadow_card(f"M{cx-160} {base} V500 L{cx} 396 L{cx+160} 500 V{base}Z", st, st2, 4, dy=12)
    out += f'<path d="M{cx-160} 500 L{cx} 396 L{cx+160} 500" fill="none" stroke="{st3}" stroke-width="8"/><path d="M{cx} 396 V372 M{cx-8} 384 H{cx+8}" stroke="{st3}" stroke-width="5"/>'
    out += "".join(f'<path d="M{cx-150+i*30:.0f} 548 V522 A12 12 0 0 1 {cx-126+i*30:.0f} 522 V548Z" fill="{st3}"/>' for i in range(10))
    out += f'<path d="M{cx-160} 556 H{cx+160}" stroke="{st2}" stroke-width="6"/>'
    # rose window
    ry = 640
    out += (f'<circle cx="{cx}" cy="{ry}" r="90" fill="{st2}" stroke="{st3}" stroke-width="5"/><circle cx="{cx}" cy="{ry}" r="76" fill="#A9B8C6"/>'
            + "".join(f'<path d="M{cx} {ry} L{cx+76*math.cos(k*math.pi/6):.0f} {ry+76*math.sin(k*math.pi/6):.0f}" stroke="#E4DCCB" stroke-width="6"/>' for k in range(12))
            + "".join(f'<circle cx="{cx+52*math.cos(k*math.pi/6+.26):.0f}" cy="{ry+52*math.sin(k*math.pi/6+.26):.0f}" r="11" fill="{st2}" opacity=".6"/>' for k in range(12))
            + f'<circle cx="{cx}" cy="{ry}" r="30" fill="none" stroke="#E4DCCB" stroke-width="6"/><circle cx="{cx}" cy="{ry}" r="12" fill="{st2}"/>')
    # portals
    for px, pw, ph in ((cx, 90, 190), (cx - 112, 56, 120), (cx + 112, 56, 120)):
        out += (f'<path d="M{px-pw/2-12:.0f} {base} V{base-ph+30} Q{px-pw/2-12:.0f} {base-ph-10} {px} {base-ph-34} Q{px+pw/2+12:.0f} {base-ph-10} {px+pw/2+12:.0f} {base-ph+30} V{base}Z" fill="{st2}"/>'
                f'<path d="M{px-pw/2:.0f} {base} V{base-ph+30} Q{px-pw/2:.0f} {base-ph} {px} {base-ph-22} Q{px+pw/2:.0f} {base-ph} {px+pw/2:.0f} {base-ph+30} V{base}Z" fill="#9E9990"/>')
    return out


def y2_cathedral(p):
    defs, s = sky(p, "#D2DFE9", "#F5EDDC")
    defs += (f'<pattern id="{p}cob" width="56" height="34" patternUnits="userSpaceOnUse">'
             + "".join(f'<rect x="{x}" y="{y}" width="24" height="13" rx="5" fill="#E6DDC9" stroke="#C9BDA4" stroke-width="1.5"/>' for x, y in ((2, 2), (30, 2), (-12, 19), (16, 19), (44, 19)))
             + '</pattern>')
    far = an("drift", cloud(520, 230, 1.0, "#F9F6EC"), 30, 5) + an("drift", cloud(1560, 180, .85, "#F9F6EC"), 36, 20)
    base = 900
    left = ((0, 150, 400, "#D9B9A8", "step"), (150, 140, 320, "#B9C8BC", "bell"), (290, 170, 380, "#D8CBA6", "tri"), (460, 180, 300, "#AEBBCB", "step"))
    right = ((1280, 120, 340, "#CFB0AA", "bell"), (1500, 140, 360, "#B9C8BC", "step"), (1640, 150, 300, "#D8CBA6", "tri"), (1790, 130, 410, "#D9B9A8", "bell"))
    for i, (x, w, h, c, k) in enumerate(left + right):
        far += facade(x, base, w, h, c, k, shutters=["#A8B4A4", "#B89A98"][i % 2] if i % 3 != 1 else None, balcony=(i % 3 == 0))
    far += cathedral(960, base)
    # clock tower
    far += shadow_card(f"M1400 {base} V430 H1500 V{base}Z", "#CDB9A6", "#A99683", 4, dy=12)
    far += shadow_card("M1388 430 L1450 250 L1512 430Z", "#8E99AA", None, dy=10, op=.15) + '<path d="M1450 250 V222" stroke="#A99683" stroke-width="5"/>'
    far += f'<circle cx="1450" cy="490" r="36" fill="#EFE7D4" stroke="#9C8F7C" stroke-width="5"/>'
    far += "".join(f'<path d="M{1450+27*math.sin(k*math.pi/6):.0f} {490-27*math.cos(k*math.pi/6):.0f} L{1450+32*math.sin(k*math.pi/6):.0f} {490-32*math.cos(k*math.pi/6):.0f}" stroke="#8E8170" stroke-width="3"/>' for k in range(12))
    far += '<path d="M1450 490 L1450 470 M1450 490 L1466 496" stroke="#6E6354" stroke-width="5" stroke-linecap="round"/>' + an("spin", '<path d="M1450 490 V462" stroke="#6E6354" stroke-width="3" stroke-linecap="round"/>', 120, 30, (1450, 490))
    far += lancet(1425, 560, 26, 90, "#A99683") + lancet(1475, 560, 26, 90, "#A99683") + f'<path d="M1400 700 H1500" stroke="#A99683" stroke-width="6"/>'
    far += flags_line(150, 470, 640, 520, 60, ["#D9A79A", "#9DB8B0", "#D8C98A", "#B9B2D0"]) + flags_line(1280, 520, 1800, 470, 60, ["#B9B2D0", "#D8C98A", "#9DB8B0", "#D9A79A"])
    far += an("glide", bird(300, 360, 1, "#8A8A94") + bird(350, 345, .8, "#8A8A94") + bird(280, 335, .7, "#8A8A94"), 54, 16) + an("glide", bird(900, 230, .9, "#8A8A94"), 70, 44)
    sq = wave_path(868, 6, 700, 0.5)
    near = shadow_card(sq, "#DDD3BE", "#C4B89E", 3, dy=-6, op=.12) + f'<path d="{sq}" fill="url(#{p}cob)"/>'
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- 8. CANAL CITY

def ribbon(y, th, amp, wl, ph):
    xs = range(-60, W + 61, 20)
    top = " L".join(f"{x} {y+amp*math.sin(x/wl*2*math.pi+ph):.1f}" for x in xs)
    bot = " L".join(f"{x} {y+th+amp*math.sin(x/wl*2*math.pi+ph+.6):.1f}" for x in reversed(list(xs)))
    return f'M{top} L{bot}Z'


def canal_boat(x, y, s, hull, trim, awning=None):
    g = (f'<path d="M-84 -10 Q-70 20 -36 22 H40 Q74 20 90 -18 Q10 0 -84 -10Z" fill="{hull}" stroke="{darken(hull,.3)}" stroke-width="3" stroke-linejoin="round"/>'
         f'<path d="M-78 -8 Q10 -2 86 -16" fill="none" stroke="{trim}" stroke-width="5"/>'
         f'<path d="M90 -18 V-54" stroke="{darken(hull,.3)}" stroke-width="3"/><rect x="82" y="-70" width="16" height="18" rx="4" fill="#F0DFAA" stroke="#7C6E5E" stroke-width="2"/>')
    if awning:
        g += f'<path d="M-34 -8 Q0 -56 34 -8Z" fill="{awning}" stroke="{darken(awning,.25)}" stroke-width="2"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def y3_canal(p):
    defs, s = sky(p, "#B6B1D2", "#F0D2BA", "#D9C0D0")
    defs += rad(p + "sun", [(0, "#FFE4C0", .8), (1, "#FFE4C0", 0)])
    defs += (f'<pattern id="{p}brk" width="84" height="32" patternUnits="userSpaceOnUse"><rect width="84" height="32" fill="#B9AC98"/>'
             f'<path d="M0 0 H84 M0 16 H84 M20 0 V16 M62 0 V16 M0 16 V32 M42 16 V32 M84 16 V32" stroke="#A79A85" stroke-width="2.5" fill="none"/></pattern>')
    base = 700
    far = f'<circle cx="960" cy="560" r="520" fill="url(#{p}sun)"/>'
    far += an("drift", cloud(420, 230, 1.0, "#EBD3D6"), 32, 6) + an("drift", cloud(1500, 170, .8, "#EBD3D6"), 38, 22)
    r = rng(30)
    pal = ["#D9B9A8", "#B9C8BC", "#D8CBA6", "#AEBBCB", "#CFB0AA", "#C6B7CF", "#B8C9C4"]
    x, refl = -10, []
    while x < 1930:
        w, h = r.randint(108, 150), r.randint(250, 420)
        c = pal[r.randrange(len(pal))]
        far += facade(x, base, w, h, c, r.choice(["step", "bell", "tri", "step"]), shutters=r.choice(["#8FA89A", "#B28C90", "#8D9FB6"]), balcony=r.random() < .4)
        refl.append((x, w, c))
        x += w
    far += card(-10, 694, W + 20, 26, "#D0C5B3", "#B3A68F", 0, 3, 6, .14)
    far += f'<rect x="0" y="720" width="{W}" height="300" fill="#9DB7BF"/>'
    far += "".join(f'<rect x="{x+6}" y="722" width="{w-12}" height="170" fill="{lighten(c,.05)}" opacity=".32"/>' for x, w, c in refl)
    # bridges
    b1 = "M440 772 V626 Q720 560 1000 626 V772Z M540 772 H900 Q900 650 720 650 Q540 650 540 772Z"
    far += shadow_card(b1, "#C6B8A4", "#9C8E79", 4, dy=12)
    far += (f'<path d="M434 630 Q720 558 1006 630" fill="none" stroke="#B3A590" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M526 772 Q526 636 720 636 Q914 636 914 772" fill="none" stroke="#B9AB95" stroke-width="8"/>'
            + "".join(f'<path d="M{xa} {y} h{wa}" stroke="#BCAF9A" stroke-width="3"/>' for xa, wa in ((452, 56), (466, 56), (944, 40), (958, 40)) for y in (680, 712, 744)))
    b2 = "M1330 740 V652 Q1545 612 1760 652 V740Z M1410 740 H1680 Q1680 676 1545 676 Q1410 676 1410 740Z"
    far += shadow_card(b2, "#CDC2B0", "#A99D88", 3, dy=9)
    far += '<path d="M1326 656 Q1545 610 1764 656" fill="none" stroke="#C4B9A6" stroke-width="9" stroke-linecap="round"/>'
    # water bands
    bands = ""
    for i, (yy, th, am, wl) in enumerate(((742, 9, 6, 260), (782, 12, 7, 320), (826, 10, 6, 240), (868, 12, 7, 300))):
        bands += an("wave", f'<path d="{ribbon(yy, th, am, wl, i*1.4)}" fill="#EAF2F0" opacity=".5"/>', 7 + i * 1.5, i * 2.1)
    far += bands
    far += an("bob", canal_boat(640, 812, 1.0, "#9C8A78", "#D8C890"), 4.6, 1) + an("bob", canal_boat(1500, 818, .9, "#8FA5A0", "#D9A79A", "#D9A79A"), 5.4, 3)
    far += canal_boat(1020, 748, .45, "#A89A88", "#D8C890")
    # hanging lanterns
    lant, glows = "", ""
    for i, (lx, ly) in enumerate(((330, 500), (860, 470), (1290, 520), (1700, 480))):
        lant += an("sway", (f'<path d="M{lx-34} {ly-30} H{lx} V{ly}" fill="none" stroke="#7C6E5E" stroke-width="4"/>'
                            f'<rect x="{lx-10}" y="{ly}" width="20" height="30" rx="6" fill="#F0DFAA" stroke="#7C6E5E" stroke-width="3"/>'
                            f'<path d="M{lx-12} {ly} h24 l-4 -8 h-16Z" fill="#7C6E5E"/>'), 4 + i * .7, i * 1.3, (lx, ly - 30))
        glows += f'<circle cx="{lx}" cy="{ly+16}" r="42" fill="#F6E4B0" opacity=".3"/>'
    far += lant + an("pulse", glows, 3.6, 1)
    far += an("glide", bird(300, 330, 1, "#7C6E88") + bird(350, 312, .8, "#7C6E88"), 62, 20)
    near = (shadow_card(f"M0 892 H{W} V{TABLE+12} H0Z", "url(#%sbrk)" % p, None, dy=-8, op=.14)
            + f'<rect x="0" y="880" width="{W}" height="16" fill="#D3C8B4"/><rect x="0" y="880" width="{W}" height="4" fill="#E4DBC8"/>')
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- 9. WINDMILL TOWN

def windmill(cx, base, h, wb, L, body, cap, dur, delay):
    wt = wb * .55
    top = base - h
    out = f'<ellipse cx="{cx}" cy="{base}" rx="{wb*.7:.0f}" ry="10" fill="{INK}" opacity=".1"/>'
    out += shadow_card(f"M{cx-wb/2:.0f} {base} L{cx-wt/2:.0f} {top} H{cx+wt/2:.0f} L{cx+wb/2:.0f} {base}Z", body, darken(body, .18), 3, dy=10, op=.14)
    out += f'<path d="M{cx} {top} H{cx+wt/2:.0f} L{cx+wb/2:.0f} {base} H{cx}Z" fill="{darken(body,.12)}" opacity=".35"/>'
    gy = base - h * .34
    gw = (wt + (wb - wt) * (gy - top) / h) / 2 + 12
    out += (f'<rect x="{cx-gw:.0f}" y="{gy:.0f}" width="{2*gw:.0f}" height="9" rx="2" fill="{darken(body,.3)}"/>'
            f'<path d="M{cx-wb*.11:.0f} {base} V{base-h*.14:.0f} A{wb*.11:.0f} {wb*.11:.0f} 0 0 1 {cx+wb*.11:.0f} {base-h*.14:.0f} V{base}Z" fill="#7E706A"/>'
            f'<rect x="{cx-6}" y="{top+h*.3:.0f}" width="12" height="16" rx="3" fill="#8A97A8"/>')
    out += shadow_card(f"M{cx-wt/2-8:.0f} {top} Q{cx} {top-wt*.95:.0f} {cx+wt/2+8:.0f} {top}Z", cap, darken(cap, .2), 3, dy=6, op=.14)
    hy = top - 6
    sails = ""
    for k in range(4):
        a = 90 * k + 20
        bars = "".join(f'<path d="M{L*.2+L*.8*j/6:.0f} {-L*.02:.0f} V{L*.18:.0f}" stroke="#A8967A" stroke-width="2"/>' for j in range(1, 6))
        sails += (f'<g transform="translate({cx} {hy}) rotate({a})"><path d="M0 0 H{L}" stroke="#8E7C60" stroke-width="{max(4,L*.03):.0f}"/>'
                  f'<rect x="{L*.2:.0f}" y="{-L*.02:.0f}" width="{L*.8:.0f}" height="{L*.2:.0f}" fill="#EFE7D0" fill-opacity=".8" stroke="#8E7C60" stroke-width="3"/>'
                  f'<path d="M{L*.2:.0f} {L*.08:.0f} H{L}" stroke="#A8967A" stroke-width="2"/>{bars}</g>')
    sails += f'<circle cx="{cx}" cy="{hy}" r="10" fill="#8E7C60"/>'
    return out, an("spin", sails, dur, delay, (cx, hy))


def y4_windmills(p):
    defs, s = sky(p, "#CCE1EA", "#F3EEDA", "#E4EEE6")
    far = an("drift", cloud(360, 220, 1.1, "#F9F7EC"), 30, 6) + an("drift", cloud(1020, 160, .8, "#F9F7EC"), 36, 18) + an("drift", cloud(1620, 250, 1.0, "#F9F7EC"), 33, 26)
    far += f'<rect x="0" y="648" width="{W}" height="130" fill="#C2D2A6"/>'
    # tulip rows converging on the horizon
    fcols = ["#BFD0A2", "#D6B0AC", "#BFD0A2", "#D8C890", "#BFD0A2", "#B9B0CA", "#BFD0A2", "#EADFC6"]
    for j in range(-20, 20):
        xb0, xb1 = 960 + j * 100, 960 + (j + 1) * 100
        far += f'<path d="M{960+(xb0-960)*.33:.0f} 650 L{960+(xb1-960)*.33:.0f} 650 L{xb1} 772 L{xb0} 772Z" fill="{fcols[j % 8]}"/>'
    far += "".join(f'<circle cx="{x}" cy="{646-(i%3)*4}" r="{20+(i*7)%13}" fill="{"#A6BC93" if i%2 else "#9DB48C"}"/>' for i, x in enumerate(range(10, W, 64)))
    far += f'<rect x="0" y="656" width="{W}" height="8" fill="#B5C79A"/>'
    # farmhouses
    for hx in (240, 1320):
        far += (shadow_card(f"M{hx} 706 V676 H{hx+80} V706Z", "#E3D5BC", None, dy=6, op=.14) + shadow_card(f"M{hx-8} 676 L{hx+40} 640 L{hx+88} 676Z", "#B98C7A", None, dy=5, op=.14)
                + f'<rect x="{hx+58}" y="636" width="12" height="26" fill="#C9A898"/><rect x="{hx+16}" y="686" width="14" height="14" fill="#9AA8B4"/>')
    # church tower
    far += shadow_card("M1740 708 V440 H1824 V708Z", "#D4B8A4", "#B09A88", 3, dy=10)
    far += shadow_card("M1730 440 L1782 292 L1834 440Z", "#8E98A8", None, dy=8, op=.15) + '<path d="M1782 292 V268 M1774 280 H1790" stroke="#A89A8C" stroke-width="4"/>'
    far += lancet(1782, 470, 26, 70, "#A38F7E") + '<circle cx="1782" cy="580" r="22" fill="#EFE7D4" stroke="#A38F7E" stroke-width="4"/><path d="M1782 580 V566 M1782 580 L1792 585" stroke="#6E6354" stroke-width="3" stroke-linecap="round"/>'
    # windmills, far to near
    b3, s3 = windmill(1000, 692, 150, 90, 100, "#E6E0CE", "#9AA3AE", 40, 8)
    b2, s2 = windmill(1480, 754, 250, 150, 170, "#D9BFAE", "#8E96A8", 56, 22)
    b1, s1 = windmill(640, 768, 320, 190, 215, "#E2D6BC", "#A58A7C", 74, 40)
    far += b3 + s3 + b2 + s2 + b1 + s1
    far += an("glide", bird(300, 400, 1, "#7C8A96") + bird(350, 380, .8, "#7C8A96"), 60, 18) + an("glide", bird(900, 300, .9, "#7C8A96"), 74, 48)
    far += f'<rect x="0" y="758" width="{W}" height="20" fill="#A9BC8E"/>'
    near = waves(780, ["#B2CBD2", "#A5C1CA", "#9BB9C3"], 8, 300, 2)
    near += shadow_card("M0 894 Q480 878 960 894 T1920 894 V1000 H0Z", "#B9C99C", "#9DB083", 3, dy=-6, op=.12)
    near += "".join(f'<path d="M{x} 898 l-4 -16 M{x+8} 898 l2 -20 M{x+16} 898 l6 -14" stroke="#9DB083" stroke-width="3" stroke-linecap="round" fill="none"/>' for x in range(40, W, 140))
    return defs, [("sky", s), ("far", far), ("near", near)]


# ---------------------------------------------------------------- 10. CASTLE HILL

def cottage(x, base, w, h, rh, wall, roof):
    win = f'<rect x="{x+w*.2:.0f}" y="{base-h*.65:.0f}" width="12" height="15" rx="2" fill="#EBDCB0" opacity=".9"/>'
    body = (f'<ellipse cx="{x+w/2}" cy="{base+2}" rx="{w*.65:.0f}" ry="9" fill="#9DAD8A"/>'
            + shadow_card(f"M{x} {base} V{base-h} H{x+w} V{base}Z", wall, None, dy=5, op=.15)
            + f'<rect x="{x+w*.7-5:.0f}" y="{base-h-rh*.9:.0f}" width="10" height="24" fill="{darken(roof,.2)}"/>'
            + shadow_card(f"M{x-7} {base-h} L{x+w/2} {base-h-rh} L{x+w+7} {base-h}Z", roof, None, dy=4, op=.15)
            + f'<rect x="{x+w*.5:.0f}" y="{base-24}" width="14" height="24" rx="2" fill="{darken(wall,.3)}"/>')
    return body, win, (x + w * .7, base - h - rh * .9)


def y5_castle(p):
    defs, s = sky(p, "#A9A3CB", "#F0CFB8", "#D8BFCF")
    defs += rad(p + "glow", [(0, "#FFD8B8", .6), (1, "#FFD8B8", 0)])
    far = f'<circle cx="1250" cy="540" r="520" fill="url(#{p}glow)"/>'
    far += shadow_card("M0 660 L160 520 L320 610 L520 470 L720 620 L900 540 L1080 640 V1000 H0Z", "#BDB5D0", None, dy=8, op=.1)
    far += shadow_card("M700 700 L900 600 L1100 690 L1300 610 L1520 690 L1720 600 L1920 680 V1000 H700Z", "#AFA7C6", None, dy=8, op=.1)
    far += (an("drift", cloud(380, 220, 1.0, "#EBD3D6"), 32, 6) + an("drift", cloud(1000, 150, .8, "#EBD3D6"), 38, 18) + an("drift", cloud(1700, 250, .9, "#EBD3D6"), 35, 27))
    st, st2, roof1, roof2 = "#BEB6C9", "#A59DB4", "#8C92B3", "#B58F9F"
    # castle (drawn before the hill so the hill swallows its feet)
    c = shadow_card("M1000 640 V480 H1500 V640Z", st, st2, 3, dy=10)
    c += "".join(f'<rect x="{x}" y="462" width="20" height="20" fill="{st}" stroke="{st2}" stroke-width="2"/>' for x in range(1000, 1500, 40))
    for tx, tw, top, apex, rf in ((1000, 80, 390, 290, roof1), (1430, 80, 400, 305, roof2), (1110, 56, 430, 372, roof2)):
        c += shadow_card(f"M{tx} 640 V{top} H{tx+tw} V640Z", st, st2, 3, dy=9)
        c += f'<rect x="{tx-6}" y="{top}" width="{tw+12}" height="10" fill="{st2}"/>'
        c += shadow_card(f"M{tx-12} {top} L{tx+tw/2} {apex} L{tx+tw+12} {top}Z", rf, None, dy=6, op=.15)
    c += shadow_card("M1190 640 V300 H1320 V640Z", st, st2, 3, dy=10)
    c += f'<rect x="1182" y="300" width="146" height="12" fill="{st2}"/>' + shadow_card("M1178 300 L1255 170 L1332 300Z", roof2, None, dy=8, op=.15)
    c += f'<path d="M1255 170 V120" stroke="{st2}" stroke-width="5"/><rect x="1150" y="430" width="14" height="40" fill="{st2}"/><rect x="1146" y="424" width="22" height="9" rx="2" fill="{st2}"/>'
    c += '<path d="M1345 600 V548 A30 30 0 0 1 1405 548 V600Z" fill="#7F7A92"/>' + "".join(f'<path d="M{x} 520 V600" stroke="#6F6A82" stroke-width="3"/>' for x in (1360, 1375, 1390))
    arches = lambda pts: "".join(f'<path d="M{x} {y+h} V{y+w/2} A{w/2} {w/2} 0 0 1 {x+w} {y+w/2} V{y+h}Z" />' for x, y, w, h in pts)
    wa = [(1210, 350, 16, 28), (1244, 350, 16, 28), (1278, 350, 16, 28), (1226, 420, 16, 26), (1262, 420, 16, 26), (1032, 420, 16, 26)]
    wb = [(1462, 430, 16, 26), (1130, 470, 14, 24), (1060, 520, 14, 22), (1160, 520, 14, 22), (1450, 520, 14, 22)]
    c += an("twinkle", f'<g fill="#EBDCB0">{arches(wa)}</g>', 3.8, 0) + an("twinkle", f'<g fill="#EBDCB0">{arches(wb)}</g>', 4.6, 1.8)
    c += an("pulse", ''.join(f'<circle cx="{x}" cy="{y}" r="7" fill="#F2DDB0"/><circle cx="{x}" cy="{y}" r="22" fill="#F2DDB0" opacity=".25"/>' for x, y in ((1334, 538), (1416, 538))), 2.8)
    c += (an("flag", f'<path d="M1255 128 Q1320 138 1400 122 L1372 150 L1404 178 Q1330 168 1255 160Z" fill="#C99B90"/>', 3.2, 0, (1255, 128))
          + an("flag", f'<path d="M1040 252 Q1000 258 950 246 L968 270 L948 292 Q1000 286 1040 280Z" fill="#8FB0AA"/>', 2.8, 1.2, (1040, 252))
          + an("flag", f'<path d="M1470 268 Q1520 274 1572 262 L1556 286 L1576 308 Q1520 302 1470 296Z" fill="#D8C07A"/>', 3.5, 2, (1470, 268)))
    c += '<path d="M1040 290 V250 M1470 305 V266" stroke="#A59DB4" stroke-width="4"/>' + smoke(1157, 424, .8, "#F2E8EA", .5, 8, 2)
    far += c
    # hill, village, road
    far += shadow_card("M120 1000 Q420 880 700 770 Q880 690 1000 600 Q1250 540 1500 598 Q1700 650 1920 760 V1000Z", "#9CAB8E", "#8A9B7E", 3, dy=-4, op=.1)
    pts = [(1375, 604), (1290, 640), (1180, 668), (1060, 700), (1010, 742), (1100, 780), (1250, 806), (1140, 850), (900, 872), (760, 905), (840, 945), (1000, 990)]
    road = ""
    n = len(pts) - 1
    for i in range(n):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        wd = 12 + 36 * i / (n - 1)
        d = f"M{p1[0]} {p1[1]} C{c1[0]:.0f} {c1[1]:.0f} {c2[0]:.0f} {c2[1]:.0f} {p2[0]} {p2[1]}"
        road += f'<path d="{d}" fill="none" stroke="#B9AD94" stroke-width="{wd+6:.0f}" stroke-linecap="round" opacity=".55"/><path d="{d}" fill="none" stroke="#DDD1B7" stroke-width="{wd:.0f}" stroke-linecap="round"/>'
    far += road
    wins1, wins2, sm = "", "", ""
    for i, (x, base, w, h, rh, wall, roof) in enumerate(((1560, 815, 84, 54, 46, "#CDB8AE", "#9A8AA8"), (1660, 800, 96, 62, 52, "#D6C8B0", "#B58F9F"),
                                                       (1770, 792, 80, 56, 44, "#C6B8C6", "#8C92B3"), (1850, 778, 70, 50, 40, "#D6C8B0", "#9A8AA8"),
                                                       (480, 884, 96, 60, 50, "#D6C8B0", "#B58F9F"), (600, 876, 84, 54, 46, "#CDB8AE", "#8C92B3"), (700, 868, 76, 50, 42, "#C6B8C6", "#9A8AA8"))):
        b, wn, mouth = cottage(x, base, w, h, rh, wall, roof)
        far += b
        if i % 2 == 0:
            wins1 += wn
        else:
            wins2 += wn
        if i == 1:
            sm += smoke(mouth[0] + 5, mouth[1], .6, "#F2E8EA", .5, 8 + i, i)
    far += an("twinkle", wins1, 3.3, 0) + an("twinkle", wins2, 4.1, 1.5) + sm
    far += "".join(pine(x, y, h, "#7E9884", "#8FA793") for x, y, h in ((860, 760, 120), (940, 700, 100), (1420, 700, 110), (1520, 720, 100), (1300, 900, 150), (530, 925, 150)))
    far += an("glide", bird(300, 420, 1, "#7C6E88") + bird(350, 402, .8, "#7C6E88"), 62, 20)
    near = hills(910, 12, 420, .5, "#889882", dy=-6)
    return defs, [("sky", s), ("far", far), ("near", near)]



MAPS = [
    ("w5", "Toy shelf", "A children's play-room wall of striped paper with shelves of alphabet blocks, a rocking horse and a mobile.",
     "The mobile sways, the wind-up train glides along its shelf, dust motes float.", w5_toy_shelf, False),
    ("h5", "Whale bay", "A calm paper-cut bay with a big friendly whale surfacing, little sailboats and a far lighthouse.",
     "The spout rises and falls, waves slide, boats bob, gulls glide.", h5_whale_bay, False),
    ("c5", "Music box", "The inside of a giant music box: a huge pinned brass cylinder, a steel comb, a tiny ballerina on her stage.",
     "The cylinder turns slowly, the ballerina sways, the staff ribbon slides, notes float up.", c5_music_box, False),
    ("s5", "Northern lights", "A small snowy village with glowing windows under a wide, muted aurora of green and violet ribbons.",
     "The aurora ribbons drift and pulse, windows and stars twinkle, chimney smoke drifts, snow falls.", s5_northern_lights, True),
    ("m5", "Shooting stars", "A deep blue night with a huge soft ringed planet low on the horizon and thin meteor streaks.",
     "Meteors glide slowly across, stars twinkle in three groups, the planet's halo pulses.", m5_shooting_stars, True),
    ("y1", "Rooftop chimneys", "A dusk city of crowded pitched roofs and chimneys at three depths, a church spire and a washing line.",
     "Chimney smoke drifts, laundry sways, windows twinkle, clouds drift, birds glide.", y1_rooftops, False),
    ("y2", "Cathedral square", "A twin-tower gothic cathedral with a rose window between gabled town houses and a clock tower, on a pale cobbled square.",
     "The clock hand creeps, pigeons glide across, bunting flutters, clouds drift.", y2_cathedral, False),
    ("y3", "Canal city", "A canal town of tall narrow houses with shutters and balconies, arched stone bridges, boats and pale wavy reflections.",
     "The water slides, boats bob, lanterns sway and pulse, birds glide.", y3_canal, False),
    ("y4", "Windmill town", "Flat green land with striped tulip rows, three big windmills at different depths, a canal and a church tower.",
     "The windmill sails turn at different speeds, clouds drift, the canal slides, birds glide.", y4_windmills, False),
    ("y5", "Castle hill", "A stone castle with pointed towers and long banners on a hill, a winding road and a small village at the foot under a dusk sky.",
     "Banners flutter, windows and torches twinkle, smoke drifts, birds glide, clouds drift.", y5_castle, False),
]
