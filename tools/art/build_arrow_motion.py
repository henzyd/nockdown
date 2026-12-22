"""Animated boards for the Special arrows page: for each arrowhead a launch, a
hit and an after-effect scene, drawn from the approved peg figures.
Usage: python3 -I tools/art/build_arrow_motion.py <out dir>
Writes project/ArrowMotion1..4.dc.html, project/ArrowStatuses.dc.html and preview_*.html."""
import sys, math, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import characters as ch
from arrowheads import HEADS, MOTION, STATUSES, ICONS, icon_svg, INK, WALNUT, MAPLE, RED, TEAL, BRASS, BRASS_DARK, STEEL, STEEL_DARK, PAPER, NIGHT

OUT = pathlib.Path(sys.argv[1])
FONT = "font-family: 'Bricolage Grotesque', sans-serif"
DUR = 3.2
KF: list[str] = []
_uid = [0]

def uid(p="u"):
    _uid[0] += 1
    return f"{p}{_uid[0]}"

def kf(frames):
    name = uid("k")
    KF.append(f"@keyframes {name}{{" + "".join(f"{p:.1f}%{{{c}}}" for p, c in frames) + "}")
    return name

def an(name, dur=DUR, timing="linear"):
    return f'class="an" style="animation: {name} {dur}s {timing} infinite"'

def tr(x, y, a=0.0, s=None, extra=""):
    t = f"transform: translate({x:.1f}px, {y:.1f}px) rotate({a:.1f}deg)"
    if s is not None:
        t += f" scale({s[0]:.3f}, {s[1]:.3f})" if isinstance(s, tuple) else f" scale({s:.3f})"
    return t + extra

# ---------- figures ----------
def figure(kind, x, y, s, eyes="dots", inner_attr="", extra="", shield=True):
    p = uid("f")
    if kind == "archer":
        f, g = ch.archer(p, eyes=eyes)
    elif kind == "shield":
        f, g = ch.shield(p)
        if not shield:
            f, g = ch.Fig(p, ch.RED, slim=1.12), None
            g = f.base() + f.body() + f.belt() + f.collar() + f.neck() + f.head(cy=-100) + \
                f'<path d="M-18 -104 V-122 Q0 -128 18 -122 V-104 Z" fill="{STEEL}" stroke="{INK}" stroke-width="2.5"/>'
    elif kind == "runner":
        f, g = ch.runner(p)
    elif kind == "player":
        f, g = ch.player(p)
    else:
        f, g = ch.dummy(p)
    return (f'<defs>{"".join(f.defs)}</defs><g transform="translate({x} {y}) scale({s})">'
            f'<g {inner_attr}>{g}{extra}</g></g>')

def crate(x, y, w=60, h=50, iron=False, attr=""):
    fill = "#A7713D" if iron else MAPLE
    bands = (f'<line x1="{x}" y1="{y+h*0.28}" x2="{x+w}" y2="{y+h*0.28}" stroke="{INK}" stroke-width="3"/>'
             f'<line x1="{x}" y1="{y+h*0.72}" x2="{x+w}" y2="{y+h*0.72}" stroke="{INK}" stroke-width="3"/>') if iron else ""
    return (f'<g {attr}><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{WALNUT}" stroke-width="2.5"/>'
            f'<line x1="{x+5}" y1="{y+5}" x2="{x+w-5}" y2="{y+h-5}" stroke="{WALNUT}" stroke-width="1.8"/>{bands}</g>')

def floor(y=180, w=360):
    return f'<rect x="0" y="{y}" width="{w}" height="{210-y}" fill="{MAPLE}"/><rect x="0" y="{y}" width="{w}" height="3" fill="{WALNUT}"/>'

def arrow(hid, extra=""):
    """An arrow drawn with its tip at (0,0), pointing +x."""
    return f'<g transform="translate(-41 -10.8) scale(0.36)">{ICONS[hid]()}</g>{extra}'

# ---------- motion helpers ----------
def arc_points(p0, p1, g, n=16):
    vx = (p1[0] - p0[0]); vy = (p1[1] - p0[1]) - 0.5 * g
    pts = []
    for i in range(n + 1):
        t = i / n
        x = p0[0] + vx * t; y = p0[1] + vy * t + 0.5 * g * t * t
        a = math.degrees(math.atan2(vy + g * t, vx))
        pts.append((x, y, a))
    return pts

def flight(pts, t0, t1, hold_to=88.0, start_visible=True, wobble=0.0, sway=0.0):
    """Keyframes moving a tip-anchored arrow along pts between t0% and t1%."""
    fr = [(0, tr(*pts[0]) + f"; opacity: {1 if start_visible else 0}")]
    if t0 > 0:
        fr.append((t0, tr(*pts[0]) + "; opacity: 1"))
    n = len(pts) - 1
    for i, (x, y, a) in enumerate(pts):
        pct = t0 + (t1 - t0) * i / n
        if sway:
            y += sway * math.sin(i / n * math.pi * 3)
        if wobble:
            a += wobble * math.sin(i * 1.7)
        fr.append((pct, tr(x, y, a) + "; opacity: 1"))
    fr.append((hold_to, tr(*pts[-1]) + "; opacity: 1"))
    fr.append((min(hold_to + 4, 99), tr(*pts[-1]) + "; opacity: 0"))
    fr.append((100, tr(*pts[0]) + f"; opacity: {1 if start_visible else 0}"))
    return fr

def path_d(pts):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y, _ in pts)

def path_len(pts):
    return sum(math.dist(pts[i][:2], pts[i + 1][:2]) for i in range(len(pts) - 1))

def fly(hid, pts, t0=12, t1=62, extra="", **kw):
    last = pts[-1]
    return f'<g transform="translate({last[0]:.1f} {last[1]:.1f}) rotate({last[2]:.1f})" {an(kf(flight(pts, t0, t1, **kw)))}>{arrow(hid, extra)}</g>'

def spin(child, cx=0, cy=0, dur=0.5):
    k = kf([(0, f"transform: rotate(0deg)"), (100, "transform: rotate(360deg)")])
    return f'<g transform="translate({cx} {cy})"><g {an(k, dur)}>{child}</g></g>'

def pop(frames_pct, x, y, child, s0=0.0, s1=1.0, fade=True):
    """Scale a child in at frames_pct=(start, peak, end)."""
    a, b, c = frames_pct
    k = kf([(0, tr(x, y, s=s0) + "; opacity: 0"), (a, tr(x, y, s=s0) + "; opacity: 0"), (a + 0.1, tr(x, y, s=s0) + "; opacity: 1"),
            (b, tr(x, y, s=s1) + "; opacity: 1"), (c, tr(x, y, s=s1) + f"; opacity: {0 if fade else 1}"), (100, tr(x, y, s=s0) + "; opacity: 0")])
    return f'<g transform="translate({x} {y}) scale({s1})" {an(k)}>{child}</g>'

def react(frames):
    """Keyframes for a figure's reaction, as (pct, x, y, angle[, sx, sy]) around its base."""
    out = []
    for f in frames:
        pct, x, y, a = f[:4]
        s = (f[4], f[5]) if len(f) > 4 else None
        out.append((pct, tr(x, y, a, s)))
    return an(kf(out))

def star_shape(r, fill=BRASS):
    pts = " ".join(f"{(r if i % 2 == 0 else r * 0.42) * math.cos(-math.pi/2 + i*math.pi/5):.1f},{(r if i % 2 == 0 else r * 0.42) * math.sin(-math.pi/2 + i*math.pi/5):.1f}" for i in range(10))
    return f'<polygon points="{pts}" fill="{fill}" stroke="{BRASS_DARK}" stroke-width="1.2"/>'

def svg(body, label):
    return f'<svg role="img" aria-label="{label}" viewBox="0 0 360 210" width="330" height="193" style="display: block; background: #F8F1E4; border-radius: 12px; overflow: hidden">{body}</svg>'

# ---------- the three scenes ----------
BOW = (66, 148)
TARGET_KIND = {"blunt": "dummy", "mallet": "shield", "magnet": "shield", "bolas": "runner"}

def launch_scene(hid):
    kind = TARGET_KIND.get(hid, "archer")
    body = floor()
    body += figure("player", 50, 180, 0.5)
    body += crate(270, 130)
    body += figure(kind, 300, 130, 0.5)
    tgt = (290, 100)
    if hid == "blunt":
        body += fly(hid, arc_points(BOW, tgt, 420))
    elif hid == "broadhead":
        pts = arc_points(BOW, tgt, 120)
        body += fly(hid, pts, 15, 45, extra=f'<line x1="-90" y1="0" x2="-44" y2="0" stroke="{RED}" stroke-width="3" opacity="0.55"/>')
    elif hid == "hook_line":
        pts = arc_points(BOW, tgt, 380)
        L = path_len(pts)
        k = kf([(0, f"stroke-dashoffset: {L:.0f}"), (12, f"stroke-dashoffset: {L:.0f}"), (62, "stroke-dashoffset: 0"), (88, "stroke-dashoffset: 0"), (92, f"stroke-dashoffset: {L:.0f}"), (100, f"stroke-dashoffset: {L:.0f}")])
        body += f'<path d="{path_d(pts)}" fill="none" stroke="{MAPLE}" stroke-width="2.5" stroke-dasharray="{L:.0f}" stroke-dashoffset="0" {an(k)}/>'
        body += fly(hid, pts)
    elif hid == "splitter":
        apex = (175, 62)
        body += fly(hid, arc_points(BOW, apex, 160, 8), 12, 38, hold_to=38.5)
        body += pop((38, 44, 54), apex[0], apex[1], f'<circle r="16" fill="{TEAL}" opacity="0.35"/>')
        for dy in (-26, 0, 22):
            body += fly(hid, arc_points(apex, (tgt[0], tgt[1] + dy), 160, 8), 38, 62, start_visible=False)
    elif hid == "spring":
        body += crate(214, 130, 36, 50, iron=True)
        bounce = (200, 178)
        p1 = arc_points(BOW, bounce, 260, 10)
        p2 = arc_points(bounce, (tgt[0], tgt[1] - 8), 380, 10)
        body += fly(hid, p1 + p2[1:], 12, 66)
        body += pop((44, 48, 56), bounce[0], bounce[1] - 4, f'<path d="M-10 0 Q0 -12 10 0" fill="none" stroke="{BRASS}" stroke-width="3"/>')
    elif hid == "tack":
        body += fly(hid, arc_points(BOW, tgt, 420), extra=spin(star_shape(7), 4, 0, 0.6))
    elif hid == "mallet":
        body += fly(hid, arc_points(BOW, tgt, 300), 12, 70, wobble=9)
    elif hid == "feather":
        pts = arc_points(BOW, tgt, 330)
        body += f'<path d="{path_d(pts)}" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="2 9" stroke-linecap="round" opacity="0.45"/>'
        body += fly(hid, pts, 8, 84, hold_to=90, sway=7)
    elif hid == "saw":
        body += fly(hid, arc_points(BOW, (268, 152), 360), extra=spin(f'<circle r="7" fill="{STEEL}" stroke="{STEEL_DARK}" stroke-width="2" stroke-dasharray="3 2"/>', -6, 0, 0.35))
    elif hid == "drill":
        body += crate(214, 110, 40, 70)
        pts = arc_points(BOW, (380, 118), 60, 16)
        body += fly(hid, pts, 12, 58, extra=spin(f'<line x1="-14" y1="-4" x2="-14" y2="4" stroke="{STEEL_DARK}" stroke-width="2"/>', 0, 0, 0.2))
    elif hid == "ink":
        drops = "".join(f'<circle cx="{-46 - i*10}" cy="{2 + (i % 2) * 2}" r="{3.5 - i*0.8:.1f}" fill="{NIGHT}" opacity="{0.8 - i*0.2:.1f}"/>' for i in range(3))
        body += fly(hid, arc_points(BOW, (tgt[0], 86), 420), extra=drops)
    elif hid == "balloon":
        body += fly(hid, arc_points(BOW, tgt, 360))
    elif hid == "bolas":
        weights = f'<circle cx="0" cy="-9" r="4" fill="{STEEL}"/><circle cx="0" cy="9" r="4" fill="{STEEL}"/><line x1="0" y1="-9" x2="0" y2="9" stroke="{MAPLE}" stroke-width="1.5"/>'
        body += fly(hid, arc_points(BOW, (290, 122), 380), extra=spin(weights, -16, 0, 0.4))
    elif hid == "magnet":
        body += fly(hid, arc_points(BOW, (282, 108), 300) , extra=f'<path d="M6 -8 q4 8 0 16" fill="none" stroke="{STEEL_DARK}" stroke-width="1.5" opacity="0.7"/>')
    elif hid == "popper":
        spark = "".join(f'<circle cx="{4+3*i}" cy="{(-1)**i * 3}" r="1.6" fill="{c}"/>' for i, c in enumerate([RED, BRASS, TEAL]))
        body += fly(hid, arc_points(BOW, tgt, 420), extra=spark)
        body += pop((62, 70, 80), tgt[0], tgt[1], f'<circle r="34" fill="none" stroke="{BRASS}" stroke-width="4"/>', 0.2, 1.4)
    elif hid == "anchor":
        body += f'<rect x="250" y="56" width="110" height="10" fill="{WALNUT}"/>'
        pts = arc_points(BOW, (300, 52), 1300, 18)
        body += fly(hid, pts, 12, 58)
    return svg(body, f"{hid} launch")

def hit_scene(hid):
    kind = TARGET_KIND.get(hid, "archer")
    base = (210, 150)
    body = floor(196)
    crate_attr = ""
    if hid == "saw":
        kl = kf([(0, tr(0, 0)), (26, tr(0, 0)), (40, tr(-14, 0, -28)), (85, tr(-14, 0, -28)), (100, tr(0, 0))])
        kr = kf([(0, tr(0, 0)), (26, tr(0, 0)), (40, tr(14, 0, 28)), (85, tr(14, 0, 28)), (100, tr(0, 0))])
        # each half turns about its own bottom-centre, not the scene corner
        body += f'<g transform="translate(190 196)"><g {an(kl)}><rect x="-20" y="-46" width="40" height="46" fill="{MAPLE}" stroke="{WALNUT}" stroke-width="2.5"/></g></g>'
        body += f'<g transform="translate(230 196)"><g {an(kr)}><rect x="-20" y="-46" width="40" height="46" fill="{MAPLE}" stroke="{WALNUT}" stroke-width="2.5"/></g></g>'
    elif hid == "anchor":
        # squash about the crate's own bottom edge, so it flattens onto the floor
        ksq = kf([(0, "transform: scale(1, 1)"), (30, "transform: scale(1, 1)"), (36, "transform: scale(1, 0.5)"), (85, "transform: scale(1, 0.5)"), (100, "transform: scale(1, 1)")])
        body += f'<g transform="translate(210 196)"><g {an(ksq)}>' + crate(-40, -46, 80, 46) + '</g></g>'
    elif hid == "drill":
        body += crate(170, 150, 80, 46)
        body += pop((22, 24, 88), 182, 170, f'<circle r="7" fill="#3A2A1A"/>', 1, 1, fade=True)
    else:
        body += crate(170, 150, 80, 46)
    s = 0.62
    fig_extra = ""
    # the reaction of the figure, around its base
    R = {
     "blunt":     [(0, 0, 0, 0), (24, 0, 0, 0), (32, 22, 0, 16), (48, 10, 0, 6), (60, 0, 0, 0), (100, 0, 0, 0)],
     "broadhead": [(0, 0, 0, 0), (24, 0, 0, 0), (28, 6, 0, 4), (40, 0, 0, 0), (100, 0, 0, 0)],
     "hook_line": [(0, 0, 0, 0), (24, 0, 0, 0), (40, -48, 0, -18), (80, -48, 0, -18), (100, 0, 0, 0)],
     "splitter":  [(0, 0, 0, 0), (22, 0, 0, 0), (26, 4, 0, 3), (30, 0, 0, 0), (34, 5, 0, 4), (38, 0, 0, 0), (42, 4, 0, 3), (50, 0, 0, 0), (100, 0, 0, 0)],
     "spring":    [(0, 0, 0, 0), (44, 0, 0, 0), (50, 8, 0, 10), (58, -4, 0, -6), (66, 0, 0, 0), (100, 0, 0, 0)],
     "tack":      [(0, 0, 0, 0), (100, 0, 0, 0)],
     "mallet":    [(0, 0, 0, 0), (24, 0, 0, 0), (32, 42, 0, 34), (60, 30, 0, 24), (80, 30, 0, 24), (100, 0, 0, 0)],
     "feather":   [(0, 0, 0, 0), (44, 0, 0, 0), (48, 0, 0, -6), (52, 0, 0, 6), (56, 0, 0, -6), (60, 0, 0, 6), (64, 0, 0, -6), (68, 0, 0, 6), (72, 0, 0, 0), (100, 0, 0, 0)],
     "saw":       [(0, 0, 0, 0), (26, 0, 0, 0), (42, 0, 40, 30), (85, 0, 40, 30), (100, 0, 0, 0)],
     "drill":     [(0, 0, 0, 0), (24, 0, 0, 0), (30, 5, 0, 5), (40, 0, 0, 0), (100, 0, 0, 0)],
     "ink":       [(0, 0, 0, 0), (24, 0, 0, 0), (30, 4, 0, 6), (40, 0, 0, 0), (100, 0, 0, 0)],
     "balloon":   [(0, 0, 0, 0), (30, 0, 0, 0), (60, 0, -46, 0), (80, 0, -50, 2), (100, 0, 0, 0)],
     "bolas":     [(0, 0, 0, 0), (34, 0, 0, 0), (50, 0, 0, 0), (66, -10, 0, -80), (88, -10, 0, -80), (100, 0, 0, 0)],
     "magnet":    [(0, 0, 0, 0), (24, 0, 0, 0), (30, -6, 0, -6), (40, 0, 0, 0), (100, 0, 0, 0)],
     "popper":    [(0, 0, 0, 0), (24, 0, 0, 0), (32, 30, 0, 20), (50, 18, 0, 10), (70, 0, 0, 0), (100, 0, 0, 0)],
     "anchor":    [(0, 0, 0, 0), (30, 0, 0, 0), (36, 0, 23, 0, 1.0, 0.75), (85, 0, 23, 0, 1.0, 0.75), (100, 0, 0, 0)],
    }[hid]
    if hid == "broadhead":
        crack = f'<path d="M-4 -80 l6 10 l-5 8 l6 10" fill="none" stroke="{INK}" stroke-width="2.4" stroke-dasharray="40" {an(kf([(0, "stroke-dashoffset: 40"), (26, "stroke-dashoffset: 40"), (36, "stroke-dashoffset: 0"), (88, "stroke-dashoffset: 0"), (100, "stroke-dashoffset: 40")]))}/>'
        flash = f'<rect x="-26" y="-140" width="52" height="140" rx="20" fill="#FFFFFF" {an(kf([(0, "opacity: 0"), (24, "opacity: 0"), (26, "opacity: 0.7"), (34, "opacity: 0"), (100, "opacity: 0")]))}/>'
        fig_extra = crack + flash
    if hid == "ink":
        fig_extra = f'<g transform="translate(-8 -102)"><g {an(kf([(0, "transform: scale(0); opacity: 0"), (24, "transform: scale(0); opacity: 0"), (30, "transform: scale(1.2); opacity: 1"), (36, "transform: scale(1); opacity: 1"), (88, "transform: scale(1); opacity: 1"), (100, "transform: scale(0); opacity: 0")]))}><path d="M-14 0 q4 -10 12 -6 q8 -8 14 2 q8 2 2 10 q-4 8 -14 4 q-10 4 -14 -10 z" fill="{NIGHT}"/></g></g>'
    if hid == "tack":
        fig_extra = f'<g transform="translate(-24 -60)"><g {an(kf([(0, "opacity: 0"), (24, "opacity: 0"), (25, "opacity: 1"), (88, "opacity: 1"), (100, "opacity: 0")]))}><ellipse rx="5" ry="12" fill="{BRASS}" stroke="{BRASS_DARK}" stroke-width="2"/></g></g>'
    if hid == "magnet":
        k = kf([(0, tr(0, 0)), (24, tr(0, 0)), (40, tr(-150, -10, -90)), (85, tr(-150, -10, -90)), (100, tr(0, 0))])
        fig_extra = ""
    fig_inner = react([(p, x, y, a, *rest) for p, x, y, a, *rest in R])
    if hid == "magnet":
        # draw bearer without shield, plus a separate flying shield
        body += figure("shield", base[0], base[1], s, inner_attr=fig_inner, shield=False)
        body += f'<g transform="translate({base[0]} {base[1]}) scale({s})"><g {an(k)}><g transform="translate(-20 -46)"><circle r="25" fill="{MAPLE}" stroke="{WALNUT}" stroke-width="3"/><circle r="25" fill="none" stroke="{STEEL}" stroke-width="5"/><circle r="6" fill="{BRASS}"/></g></g></g>'
    else:
        body += figure(kind, base[0], base[1], s, inner_attr=fig_inner, extra=fig_extra, eyes="dots")
    # the incoming arrow(s)
    tip = (190, 116)
    if hid == "splitter":
        for i, dy in enumerate((-30, 0, 26)):
            body += fly(hid, arc_points((-30, 80 + dy), (tip[0], tip[1] + dy), 60, 8), 6 + 6 * i, 22 + 6 * i, start_visible=False)
    elif hid == "spring":
        pts = arc_points((-30, 120), (120, 194), 120, 8) + arc_points((120, 194), tip, 160, 8)[1:]
        body += fly(hid, pts, 10, 46, start_visible=False)
        body += pop((30, 33, 40), 120, 190, f'<path d="M-12 0 Q0 -14 12 0" fill="none" stroke="{BRASS}" stroke-width="3"/>')
    elif hid == "feather":
        body += fly(hid, arc_points((-30, 90), tip, 120, 12), 6, 44, start_visible=False, sway=8)
        body += pop((50, 56, 80), 250, 60, f'<text font-family="Inter, sans-serif" font-size="16" font-weight="700" fill="{INK}">hee hee</text>')
    elif hid == "saw":
        body += fly(hid, arc_points((-30, 170), (210, 172), 30, 8), 6, 26, start_visible=False, extra=spin(f'<circle r="7" fill="{STEEL}" stroke="{STEEL_DARK}" stroke-width="2" stroke-dasharray="3 2"/>', -6, 0, 0.3))
    elif hid == "drill":
        body += fly(hid, arc_points((-30, 172), (400, 172), 0, 10), 6, 40, start_visible=False, hold_to=41)
    elif hid == "anchor":
        body += fly(hid, arc_points((150, -30), (210, 60), 40, 6), 14, 30, start_visible=False)
    elif hid == "bolas":
        body += fly(hid, arc_points((-30, 140), (196, 142), 40, 8), 6, 32, start_visible=False)
        body += pop((32, 40, 88), 210, 140, f'<path d="M-16 -2 q16 -8 32 0 M-16 4 q16 8 32 0" fill="none" stroke="{MAPLE}" stroke-width="3"/>', 0.3, 1, fade=True)
    elif hid == "popper":
        body += figure("dummy", 300, 196, 0.5, inner_attr=react([(0, 0, 0, 0), (24, 0, 0, 0), (32, 20, 0, 18), (60, 10, 0, 8), (70, 0, 0, 0), (100, 0, 0, 0)]))
        body += fly(hid, arc_points((-30, 100), tip, 60, 8), 6, 24, start_visible=False)
        body += pop((24, 36, 48), 200, 116, f'<circle r="60" fill="none" stroke="{BRASS}" stroke-width="5"/>' + "".join(f'<rect x="{40*math.cos(a):.0f}" y="{40*math.sin(a):.0f}" width="5" height="5" fill="{c}"/>' for a, c in zip([0.3, 1.4, 2.6, 3.7, 4.8, 5.8], [RED, TEAL, BRASS, NIGHT, RED, TEAL])), 0.2, 1.3)
    else:
        start = (-30, 96)
        body += fly(hid, arc_points(start, tip, 60, 10), 6, 24, start_visible=False)
    if hid == "mallet":
        for i, (dx, dy) in enumerate([(-10, -28), (14, -36), (30, -20)]):
            body += pop((24, 30 + i * 2, 50), 226 + dx, 70 + dy, star_shape(8), 0.2, 1)
    if hid == "hook_line":
        body += f'<line x1="0" y1="96" x2="190" y2="116" stroke="{MAPLE}" stroke-width="2.5" {an(kf([(0, "opacity: 0"), (22, "opacity: 0"), (24, "opacity: 1"), (88, "opacity: 1"), (100, "opacity: 0")]))}/>'
    if hid == "balloon":
        body += pop((26, 44, 88), 214, 40, f'<line x1="0" y1="12" x2="0" y2="40" stroke="{INK}" stroke-width="1.5"/><ellipse rx="18" ry="22" cy="-8" fill="{NIGHT}" stroke="#1A2444" stroke-width="2"/>', 0.1, 1, fade=True)
    return svg(body, f"{hid} hit")

def timing_bars(rows, y=40, x=170):
    """rows: list of (label, seconds per shot, colour). Bars fill over the shot period."""
    out = ""
    for i, (label, secs, col) in enumerate(rows):
        yy = y + i * 54
        k = kf([(0, "transform: scale(0, 1)"), (96, "transform: scale(1, 1)"), (100, "transform: scale(1, 1)")])
        flash = kf([(0, "opacity: 0"), (92, "opacity: 0"), (96, "opacity: 1"), (100, "opacity: 0")])
        out += (f'<text x="{x}" y="{yy}" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="{INK}">{label}</text>'
                f'<rect x="{x}" y="{yy+8}" width="150" height="12" rx="6" fill="#E6DCCB"/>'
                f'<g transform="translate({x} {yy+8})"><rect width="150" height="12" rx="6" fill="{col}" class="an" style="animation: {k} {secs}s linear infinite; transform-origin: 0px 0px"/></g>'
                f'<g transform="translate({x+162} {yy+14})"><g class="an" style="animation: {flash} {secs}s linear infinite">{star_shape(7, RED)}</g></g>'
                f'<text x="{x}" y="{yy+38}" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">a shot every {secs:g} s</text>')
    return out

def ring_timer(x, y, secs, label, col):
    L = 2 * math.pi * 22
    k = kf([(0, "stroke-dashoffset: 0"), (100, f"stroke-dashoffset: {L:.0f}")])
    return (f'<circle cx="{x}" cy="{y}" r="22" fill="none" stroke="#E6DCCB" stroke-width="6"/>'
            f'<circle cx="{x}" cy="{y}" r="22" fill="none" stroke="{col}" stroke-width="6" stroke-dasharray="{L:.0f}" transform="rotate(-90 {x} {y})" class="an" style="animation: {k} {secs}s linear infinite"/>'
            f'<text x="{x}" y="{y+5}" text-anchor="middle" font-family="Inter, sans-serif" font-size="13" font-weight="700" fill="{INK}">{label}</text>')

def badge(x, y, sid):
    name, _, _, col = STATUSES[sid]
    return (f'<rect x="{x}" y="{y}" width="{len(name)*8+20}" height="22" rx="11" fill="{col}"/>'
            f'<text x="{x+10}" y="{y+15}" font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="{PAPER}">{name}</text>')

NORMAL = 4.6  # wind-up 0.6 + 4 s between shots
def after_scene(hid):
    m = MOTION[hid]
    kind = TARGET_KIND.get(hid, "archer")
    body = floor()
    s = 0.6
    fx, fy = 90, 180
    statuses = [sid for sid, _ in m["after"]]
    first = statuses[0] if statuses else None
    if hid == "blunt":
        body += crate(60, 130, 60, 50)
        body += figure("dummy", 90, 130, 0.5, inner_attr=react([(0, 0, 0, 0), (20, 0, 0, 0), (40, 30, 10, 40), (55, 60, 50, 85), (90, 60, 50, 85), (100, 0, 0, 0)]))
        body += f'<text x="180" y="70" font-family="Inter, sans-serif" font-size="14" font-weight="600" fill="{INK}">No status</text><text x="180" y="92" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">The shove is the effect:</text><text x="180" y="108" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">off the perch, out of the fight.</text>'
        return svg(body, "blunt after-effect")
    if hid == "saw":
        body += f'<g transform="translate(40 168) rotate(-20)"><rect width="34" height="26" fill="{MAPLE}" stroke="{WALNUT}" stroke-width="2.5"/></g><g transform="translate(110 162) rotate(18)"><rect width="34" height="26" fill="{MAPLE}" stroke="{WALNUT}" stroke-width="2.5"/></g>'
        body += figure("archer", 90, 176, 0.5, eyes="x", inner_attr=react([(0, 0, -50, 0), (30, 0, -50, 0), (50, 0, 0, -84), (100, 0, 0, -84)]))
        body += f'<text x="180" y="70" font-family="Inter, sans-serif" font-size="14" font-weight="600" fill="{INK}">Footing gone</text><text x="180" y="92" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">The cut crate falls apart</text><text x="180" y="108" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">and its archer falls with it.</text>'
        return svg(body, "saw after-effect")
    extra = ""
    inner = ""
    if first == "chipped":
        extra = f'<path d="M-4 -80 l6 10 l-5 8 l6 10" fill="none" stroke="{INK}" stroke-width="2.4"/>'
        body += ring_timer(300, 70, m["after"][0][1], f'{m["after"][0][1]:g} s', RED)
        body += f'<text x="180" y="64" font-family="Inter, sans-serif" font-size="14" font-weight="600" fill="{INK}">Damage ×1.5</text><text x="180" y="84" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">until the crack</text><text x="180" y="100" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">heals</text>'
        body += pop((20, 30, 60), 140, 60, f'<text font-family="Inter, sans-serif" font-size="18" font-weight="800" fill="{RED}">×1.5</text>', 0.4, 1)
    elif first == "held":
        inner = react([(0, 0, 0, -16), (25, 3, 0, -12), (50, 0, 0, -16), (75, 3, 0, -12), (100, 0, 0, -16)])
        body += f'<line x1="0" y1="110" x2="78" y2="128" stroke="{MAPLE}" stroke-width="3"/>'
        body += ring_timer(300, 70, 2, "2 s", MAPLE) + f'<text x="180" y="130" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">Can\'t walk away</text><text x="180" y="146" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">while the line is taut.</text>'
    elif first in ("slowed", "flinch", "squashed") or hid in ("tack", "mallet", "popper"):
        slow = {"slowed": round(0.6 * 1.6 + 4 * 1.6, 1), "flinch": 7.6, "squashed": round(0.6 * 1.3 + 4, 1)}
        label = {"spring": "Dizzy", "tack": "Then slowed", "mallet": "Then slowed", "popper": "Startled", "splitter": "Flinching ×3", "anchor": "Squashed"}.get(hid, "Slowed")
        secs = slow.get(first, slow["slowed"])
        if hid in ("tack", "mallet"):
            secs = slow["slowed"]
        body += timing_bars([("Normal", NORMAL, TEAL), (label, secs, STATUSES["slowed"][3] if first != "squashed" else STEEL_DARK)])
        if first == "squashed":
            inner = react([(0, 0, 0, 0, 1.0, 0.7), (100, 0, 0, 0, 1.0, 0.7)])
        else:
            # a slow clock over the head
            extra = f'<g transform="translate(0 -150)"><circle r="12" fill="{PAPER}" stroke="{STATUSES["slowed"][3]}" stroke-width="3"/><g class="an" style="animation: {kf([(0, "transform: rotate(0deg)"), (100, "transform: rotate(360deg)")])} 4s linear infinite"><line x1="0" y1="0" x2="0" y2="-8" stroke="{INK}" stroke-width="2"/></g></g>'
        if first == "pinned":
            extra += f'<ellipse cx="-24" cy="-60" rx="5" ry="12" fill="{BRASS}" stroke="{BRASS_DARK}" stroke-width="2"/>'
        if first == "stunned":
            for i in range(3):
                a = i * 2 * math.pi / 3
                extra += f'<g transform="translate({22*math.cos(a):.0f} {-160 + 6*math.sin(a):.0f})">{star_shape(6)}</g>'
        if hid == "popper":
            body += figure("dummy", 40, 180, 0.45)
    elif first == "tickled":
        inner = react([(p, 0, 0, a) for p, a in [(0, -5), (10, 5), (20, -5), (30, 5), (40, -5), (50, 5), (60, -5), (70, 5), (80, -5), (90, 5), (100, -5)]])
        body += pop((0, 20, 60), 150, 50, f'<text font-family="Inter, sans-serif" font-size="16" font-weight="700" fill="{INK}">ha ha</text>', 0.6, 1)
        body += ring_timer(300, 120, 3, "3 s", "#E59A7E") + f'<text x="180" y="70" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="{INK}">Can\'t shoot</text><text x="180" y="88" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">while it laughs</text>'
    elif first == "inked":
        extra = f'<path d="M-22 -104 q4 -10 12 -6 q8 -8 14 2 q8 2 2 10 q-4 8 -14 4 q-10 4 -14 -10 z" fill="{NIGHT}"/>'
        for i, bend in enumerate((-70, 60)):
            pts = arc_points((80, 120), (-20, 120 + bend), 80, 10)
            body += fly("blunt", pts, 20 + i * 30, 40 + i * 30, start_visible=False)
        body += f'<text x="180" y="64" font-family="Inter, sans-serif" font-size="14" font-weight="600" fill="{INK}">Next 2 shots</text><text x="180" y="84" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">fly 20° off target</text>'
    elif first == "lifted":
        inner = react([(0, 0, -40, 0), (20, 0, -56, 3), (40, 0, -44, -3), (60, 0, -58, 2), (70, 0, -58, 2), (80, 0, 0, 20), (100, 0, -40, 0)])
        extra = f'<g transform="translate(0 -190)"><line x1="0" y1="20" x2="0" y2="44" stroke="{INK}" stroke-width="2"/><g class="an" style="animation: {kf([(0, "transform: scale(1)"), (69, "transform: scale(1)"), (70, "transform: scale(0)"), (99, "transform: scale(0)"), (100, "transform: scale(1)")])} {DUR}s linear infinite"><ellipse rx="22" ry="27" fill="{NIGHT}"/></g></g>'
        body += ring_timer(300, 70, DUR, "3 s", NIGHT) + f'<text x="180" y="130" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">Floats, can\'t act,</text><text x="180" y="146" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">then the balloon pops.</text>'
    elif first == "tangled":
        kind = "runner"
        inner = react([(0, 0, 0, 0), (15, 0, -6, 0), (25, 0, 0, 0), (35, 0, -6, 0), (45, 0, 0, 0), (60, -6, 0, -84), (95, -6, 0, -84), (100, 0, 0, 0)])
        extra = f'<path d="M-14 -14 q14 -8 28 0 M-14 -6 q14 8 28 0" fill="none" stroke="{MAPLE}" stroke-width="3"/>'
        body += f'<text x="180" y="64" font-family="Inter, sans-serif" font-size="14" font-weight="600" fill="{INK}">No walking for 4 s</text><text x="180" y="84" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">Hops, then topples.</text>'
    elif first == "disarmed":
        body += f'<g transform="translate(150 168) rotate(80)"><circle r="15" fill="{MAPLE}" stroke="{STEEL}" stroke-width="4"/><circle r="4" fill="{BRASS}"/></g>'
        body += f'<text x="190" y="64" font-family="Inter, sans-serif" font-size="14" font-weight="600" fill="{INK}">No shield</text><text x="190" y="84" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">for the rest</text><text x="190" y="100" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">of the stage</text>'
    if first == "disarmed":
        body += figure("shield", fx, fy, s, shield=False)
    else:
        body += figure(kind, fx, fy, s, eyes="spiral" if first in ("stunned",) else "dots", inner_attr=inner, extra=extra)
    if statuses:
        x = 10
        for sid in statuses:
            body += badge(x, 10, sid)
            x += len(STATUSES[sid][0]) * 8 + 28
    return svg(body, f"{hid} after-effect")

# ---------- boards ----------
ALL = [("Blunt", "blunt", 0, -1, "Workshop", "", "")] + list(HEADS)
GROUPS = [("ArrowMotion1", "Blunt and the free three", ALL[0:4]),
          ("ArrowMotion2", "Store, part 1", ALL[4:8]),
          ("ArrowMotion3", "Store, part 2", ALL[8:12]),
          ("ArrowMotion4", "Store, part 3", ALL[12:16])]

def row(h):
    name, hid, cost, uses, *_ = h
    m = MOTION[hid]
    price = "Always carried" if hid == "blunt" else ("Free" if cost == 0 else f"{cost} coins")
    cap = lambda t, s: f'<div style="display: flex; flex-direction: column; gap: 6px; min-width: 0"><p style="margin: 0; font-size: 13px; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; color: #9A3517">{t}</p>{s}<p style="margin: 0; font-size: 13px; line-height: 1.4; color: #3A3F4E">{m[{"Launch": "launch", "Hit": "hit", "After-effect": "after_text"}[t]]}</p></div>'
    return (f'<section style="background: #FFFDF8; border-radius: 18px; padding: 24px; display: grid; grid-template-columns: 220px repeat(3, 330px); gap: 22px; align-items: start">'
            f'<div style="display: flex; flex-direction: column; gap: 8px">{icon_svg(hid, 120, 60, label=name + " arrowhead")}'
            f'<h2 style="margin: 0; {FONT}; font-size: 30px; font-weight: 700">{name}</h2>'
            f'<p style="margin: 0; font-size: 14px; color: #3A3F4E">{price} · {"unlimited" if uses < 0 else str(uses) + (" use" if uses == 1 else " uses") + " a stage"}</p></div>'
            + cap("Launch", launch_scene(hid)) + cap("Hit", hit_scene(hid)) + cap("After-effect", after_scene(hid)) + '</section>')

def board(fname, title, heads, W=1440):
    global KF
    KF = []
    rows = "".join(row(h) for h in heads)
    inner = (f'<div style="width: {W}px; box-sizing: border-box; padding: 56px 64px; background: #F3ECDF; color: #1E2230; font-family: Inter, sans-serif; display: flex; flex-direction: column; gap: 24px">'
             f'<header style="display: flex; flex-direction: column; gap: 8px"><p style="margin: 0; font-size: 14px; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; color: #9A3517">Special arrows in motion</p>'
             f'<h1 style="margin: 0; {FONT}; font-size: 52px; line-height: 1.05; font-weight: 800">{title}</h1>'
             f'<p style="margin: 0; font-size: 16px; line-height: 1.5; color: #3A3F4E; max-width: 1000px">Each arrow: how it launches, what its hit does, and the after-effect that lingers on the enemy. Slowed enemies wind up and shoot visibly less often (bars: a normal archer against an affected one).</p></header>'
             f'{rows}</div>')
    return inner

def write(fname, inner, H, title):
    css = "body{margin:0}\n.an{transform-box: view-box}\n" + "\n".join(KF) + "\n@media (prefers-reduced-motion: reduce){.an{animation: none !important}}"
    helmet = ('<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&amp;family=Inter:wght@400;500;600;700;800&amp;display=swap" rel="stylesheet">\n'
              f'<style>\n{css}\n</style>')
    page = (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>{title}</title>\n<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n<helmet>\n{helmet}\n</helmet>\n{inner}\n</x-dc>\n'
            f'<script type="text/x-dc" data-dc-script data-props=\'{{"$preview":{{"width":1440,"height":{H}}}}}\'>\nclass Component extends DCLogic {{\nrenderVals() {{\nreturn {{}};\n}}\n}}\n</script>\n</body>\n</html>\n')
    (OUT / "project").mkdir(parents=True, exist_ok=True)
    (OUT / "project" / f"{fname}.dc.html").write_text(page)
    (OUT / f"preview_{fname}.html").write_text(f'<!doctype html><html><head><meta charset="utf-8">{helmet}</head><body>{inner}</body></html>')

def statuses_board():
    global KF
    KF = []
    cards = ""
    for sid, (name, sees, nums, col) in STATUSES.items():
        by = [h[0] for h in ALL if any(s == sid for s, _ in MOTION[h[1]]["after"])]
        cards += (f'<div style="background: #FFFDF8; border-radius: 16px; padding: 18px; display: flex; flex-direction: column; gap: 8px">'
                  f'<span style="align-self: flex-start; background: {col}; color: {PAPER}; font-size: 14px; font-weight: 700; padding: 4px 12px; border-radius: 999px">{name}</span>'
                  f'<p style="margin: 0; font-size: 15px; line-height: 1.45">{sees}</p>'
                  f'<p style="margin: 0; font-size: 13px; line-height: 1.45; color: #3A3F4E">{nums}</p>'
                  f'<p style="margin: 0; font-size: 13px; color: #6A5A44">From: {", ".join(by)}</p></div>')
    inner = (f'<div style="width: 1440px; box-sizing: border-box; padding: 56px 64px; background: #F3ECDF; color: #1E2230; font-family: Inter, sans-serif; display: flex; flex-direction: column; gap: 24px">'
             f'<header style="display: flex; flex-direction: column; gap: 8px"><p style="margin: 0; font-size: 14px; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; color: #9A3517">Special arrows</p>'
             f'<h1 style="margin: 0; {FONT}; font-size: 52px; line-height: 1.05; font-weight: 800">Statuses: what lingers after a hit</h1>'
             f'<p style="margin: 0; font-size: 16px; line-height: 1.5; color: #3A3F4E; max-width: 1060px">Every after-effect is built from these twelve, so enemies react the same way whichever arrow caused it. A normal archer winds up for 0.6 s and waits 4 s between shots. Statuses show on the figure for as long as they last; a second hit refreshes the time and doesn\'t stack; statuses never affect the player.</p></header>'
             f'<div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px">{cards}</div></div>')
    return inner

if __name__ == "__main__":
    for fname, title, heads in GROUPS:
        write(fname, board(fname, title, heads), 1580, f"Nockdown arrows in motion: {title}")
    write("ArrowStatuses", statuses_board(), 820, "Nockdown arrow statuses")
    print("ok")
