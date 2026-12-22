"""Nockdown peg-figure drafts: one source of geometry for the design board and,
later, the game's SVG parts. Figure space: x centred on 0, y up from the base at 0
(SVG y is negative upward). Enemies face left (-x), the player faces right."""
import math

INK = "#1E2230"; WALNUT = "#6B4226"; MAPLE = "#C98A4B"; MAPLE_LIGHT = "#E2B47E"
SKIN = "#E8C49A"; SKIN_DARK = "#C99E70"; RED = "#C8401F"; RED_DARK = "#8E2A12"
TEAL = "#17706E"; TEAL_DARK = "#0D4D4B"; BRASS = "#D9A441"; STEEL = "#8C8F99"; PAPER = "#FFFDF8"

def grad(gid, light, base, dark):
    return (f'<linearGradient id="{gid}" x1="0" x2="1" y1="0" y2="0">'
            f'<stop offset="0" stop-color="{light}"/><stop offset="0.38" stop-color="{base}"/>'
            f'<stop offset="1" stop-color="{dark}"/></linearGradient>')

def rgrad(gid, light, base, dark):
    return (f'<radialGradient id="{gid}" cx="0.36" cy="0.32" r="0.75">'
            f'<stop offset="0" stop-color="{light}"/><stop offset="0.55" stop-color="{base}"/>'
            f'<stop offset="1" stop-color="{dark}"/></radialGradient>')

def lighten(hexc, f):
    c = [int(hexc[i:i+2], 16) for i in (1, 3, 5)]
    c = [round(v + (255 - v) * f) for v in c]
    return "#%02X%02X%02X" % tuple(c)

def darken(hexc, f):
    c = [int(hexc[i:i+2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(round(v * (1 - f)) for v in c)

class Fig:
    """Builds one figure's SVG group. p = unique id prefix."""
    def __init__(self, p, coat, slim=1.0, face=-1):
        self.p, self.coat, self.slim, self.face = p, coat, slim, face
        self.defs = [grad(p+"coat", lighten(coat, .28), coat, darken(coat, .35)),
                     grad(p+"wood", MAPLE_LIGHT, MAPLE, darken(MAPLE, .3)),
                     rgrad(p+"head", "#F6DDB9", SKIN, SKIN_DARK)]
        self.parts = {}

    def base(self):
        w = 27 * self.slim
        return (f'<path d="M{-w} 0 Q{-w-1} -9 {-w*0.62:.1f} -15 H{w*0.62:.1f} Q{w+1} -9 {w} 0 Z" '
                f'fill="url(#{self.p}wood)" stroke="{WALNUT}" stroke-width="2.5" stroke-linejoin="round"/>'
                f'<path d="M{-w*0.62:.1f} -15 H{w*0.62:.1f}" stroke="{darken(MAPLE,.35)}" stroke-width="2"/>')

    def legs(self):  # runner: two short peg feet in mid-stride
        return (f'<rect x="-15" y="-24" width="11" height="24" rx="5.5" fill="url(#{self.p}wood)" stroke="{WALNUT}" stroke-width="2.5" transform="rotate(14 -9 -12)"/>'
                f'<rect x="3" y="-24" width="11" height="24" rx="5.5" fill="url(#{self.p}wood)" stroke="{WALNUT}" stroke-width="2.5" transform="rotate(-12 9 -12)"/>')

    def body(self, bottom=-15, top=-80):
        b = 17 * self.slim; t = 12.5 * self.slim; m = 19.5 * self.slim
        return (f'<path d="M{-b} {bottom} C{-m} {bottom-24} {-t-3} {top+16} {-t} {top} H{t} C{t+3} {top+16} {m} {bottom-24} {b} {bottom} Z" '
                f'fill="url(#{self.p}coat)" stroke="{darken(self.coat,.45)}" stroke-width="2.5" stroke-linejoin="round"/>')

    def collar(self, y=-74, color=None):
        t = 13.5 * self.slim
        c = color or BRASS
        return f'<rect x="{-t}" y="{y}" width="{2*t}" height="6" rx="3" fill="{c}" stroke="{darken(c,.4)}" stroke-width="1.5"/>'

    def belt(self, y=-42, color=None):
        w = 18.5 * self.slim
        c = color or darken(self.coat, .5)
        return (f'<rect x="{-w}" y="{y}" width="{2*w}" height="6" fill="{c}"/>'
                f'<rect x="{-4 + 3*self.face}" y="{y-1}" width="8" height="8" rx="1.5" fill="none" stroke="{BRASS}" stroke-width="2"/>')

    def neck(self, y=-86):
        return f'<rect x="-8" y="{y}" width="16" height="8" rx="3" fill="{SKIN_DARK}" stroke="{WALNUT}" stroke-width="2"/>'

    def head(self, cy=-103, r=17, eyes="dots"):
        f = self.face
        out = f'<circle cx="0" cy="{cy}" r="{r}" fill="url(#{self.p}head)" stroke="{WALNUT}" stroke-width="2.5"/>'
        ex1, ex2, ey = 2 + 7 * f - 3, 2 + 7 * f + 7, cy + 1
        ex1, ex2 = (min(ex1, ex2), max(ex1, ex2))
        if eyes == "dots":
            out += f'<circle cx="{ex1}" cy="{ey}" r="2.3" fill="{INK}"/><circle cx="{ex2}" cy="{ey}" r="2.3" fill="{INK}"/>'
            out += f'<circle cx="{(ex1+ex2)/2 + 2*f - 0.5}" cy="{ey+7}" r="2.2" fill="#E59A7E" opacity="0.7"/>'
        elif eyes == "sleepy":
            for ex in (ex1, ex2):
                out += f'<path d="M{ex-2.5} {ey} q2.5 2 5 0" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>'
        elif eyes == "x":
            for ex in (ex1, ex2):
                out += (f'<path d="M{ex-2.5} {ey-2.5} l5 5 M{ex+2.5} {ey-2.5} l-5 5" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>')
        elif eyes == "spiral":
            for ex in (ex1, ex2):
                out += f'<path d="M{ex} {ey} m-0.8 0 a0.8 0.8 0 1 1 1.6 0 a1.8 1.8 0 1 1 -3.6 0 a2.8 2.8 0 1 1 5.6 0" fill="none" stroke="{INK}" stroke-width="1.3"/>'
        return out

    def svg(self, body_svg, vb="-48 -150 96 156", w=96, h=156, extra_style="", label=""):
        aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
        return (f'<svg {aria} viewBox="{vb}" width="{w}" height="{h}" style="display: block; overflow: visible{extra_style}">'
                f'<defs>{"".join(self.defs)}</defs>{body_svg}</svg>')

def bow(x, y_top, y_bot, face, drawn=0.0, color=WALNUT):
    """A bow held at x; it bulges toward `face`. drawn 0..1 pulls the string back."""
    bulge = 16 * face
    mid = (y_top + y_bot) / 2
    sx = x - face * 14 * drawn
    return (f'<path d="M{x} {y_top} Q{x+bulge*1.8} {mid} {x} {y_bot}" fill="none" stroke="{color}" stroke-width="4.5" stroke-linecap="round"/>'
            f'<path d="M{x} {y_top} L{sx} {mid} L{x} {y_bot}" fill="none" stroke="{PAPER}" stroke-width="1.4"/>')

def arm(x0, y0, x1, y1, coat):
    return f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="{darken(coat,.45)}" stroke-width="11" stroke-linecap="round"/><line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="{coat}" stroke-width="7" stroke-linecap="round"/><circle cx="{x1}" cy="{y1}" r="5" fill="{SKIN}" stroke="{WALNUT}" stroke-width="2"/>'

# ---------- the five figures ----------
# Each *_parts function returns (Fig, parts): an ordered dict of part name -> SVG
# fragment, in draw order (back to front). The board joins them; export_parts.py
# writes each one as its own file. Keep the joined order equal to the old single group.

def player_parts(p, drawn=0.0, eyes="dots"):
    f = Fig(p, TEAL, face=1)
    quiver = (f'<rect x="-24" y="-82" width="12" height="40" rx="3" fill="{WALNUT}" transform="rotate(-14 -18 -62)"/>'
              f'<path d="M-30 -88 l-4 -10 M-26 -89 l-2 -11 M-22 -88 l1 -10" stroke="{PAPER}" stroke-width="3" stroke-linecap="round" transform="rotate(-14 -18 -62)"/>')
    cap = (f'<path d="M-17 -106 Q-16 -124 2 -124 Q17 -123 18 -108 Z" fill="{TEAL}" stroke="{TEAL_DARK}" stroke-width="2.5" stroke-linejoin="round"/>'
           f'<path d="M-19 -106 H22 Q24 -103 20 -102 H-19 Z" fill="{TEAL_DARK}"/>'
           f'<path d="M-12 -118 Q-30 -136 -34 -122 Q-26 -124 -14 -114 Z" fill="{BRASS}" stroke="{darken(BRASS,.4)}" stroke-width="1.5"/>')
    return f, {"quiver": quiver, "base": f.base(), "body": f.body() + f.belt() + f.collar(),
               "head": f.neck() + f.head(eyes=eyes), "hat": cap,
               "arm_bow": arm(6, -66, 24, -58, TEAL) + bow(26, -88, -28, 1, drawn)}

def dummy_parts(p, eyes="sleepy"):
    f = Fig(p, MAPLE_LIGHT, slim=1.05)
    target = (f'<circle cx="-2" cy="-50" r="13" fill="{PAPER}" stroke="{RED}" stroke-width="4"/>'
              f'<circle cx="-2" cy="-50" r="5" fill="{RED}"/>')
    patch = f'<path d="M6 -116 l10 4 M8 -120 l2 12 M13 -119 l-1 11" stroke="{WALNUT}" stroke-width="1.6" stroke-linecap="round"/>'
    return f, {"base": f.base(), "body": f.body() + target + f.collar(color=WALNUT),
               "head": f.neck() + f.head(eyes=eyes) + patch}

def archer_parts(p, drawn=0.0, eyes="dots"):
    f = Fig(p, RED)
    hood = (f'<path d="M-18 -100 Q-20 -122 -2 -124 Q12 -126 24 -142 Q22 -122 19 -100 Q12 -112 0 -112 Q-12 -112 -18 -100 Z" '
            f'fill="{RED_DARK}" stroke="{darken(RED_DARK,.4)}" stroke-width="2.5" stroke-linejoin="round"/>')
    cape = f'<path d="M14 -82 Q30 -60 24 -36 Q16 -50 10 -60 Z" fill="{RED_DARK}"/>'
    return f, {"cape": cape, "base": f.base(), "body": f.body() + f.belt() + f.collar(),
               "head": f.neck() + f.head(eyes=eyes), "hat": hood,
               "arm_bow": arm(-6, -66, -24, -58, RED) + bow(-26, -88, -28, -1, drawn)}

def shield_parts(p, eyes="dots"):
    f = Fig(p, RED, slim=1.12)
    helm = (f'<path d="M-18 -104 V-122 Q0 -128 18 -122 V-104 Z" fill="{STEEL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<rect x="-21" y="-108" width="42" height="6" rx="2" fill="{BRASS}" stroke="{darken(BRASS,.4)}" stroke-width="1.5"/>'
            f'<rect x="-3" y="-128" width="6" height="8" rx="2" fill="{BRASS}"/>')
    board = (f'<circle cx="-20" cy="-46" r="25" fill="url(#{p}wood)" stroke="{WALNUT}" stroke-width="3"/>'
             f'<circle cx="-20" cy="-46" r="25" fill="none" stroke="{STEEL}" stroke-width="5" opacity="0.9"/>'
             f'<path d="M-20 -71 V-21 M-45 -46 H5" stroke="{RED}" stroke-width="5" opacity="0.85"/>'
             f'<circle cx="-20" cy="-46" r="6" fill="{BRASS}" stroke="{darken(BRASS,.4)}" stroke-width="1.5"/>')
    return f, {"base": f.base(), "body": f.body() + f.belt() + f.collar(),
               "head": f.neck() + f.head(cy=-100, eyes=eyes), "hat": helm, "shield": board}

def runner_parts(p, eyes="dots"):
    """Parts are unrotated; the whole figure leans by RUNNER_LEAN (see export_parts.py)."""
    f = Fig(p, RED, slim=0.82)
    band = (f'<rect x="-17" y="-114" width="34" height="6" rx="2" fill="{BRASS}" stroke="{darken(BRASS,.4)}" stroke-width="1.5"/>'
            f'<path d="M15 -112 Q30 -118 40 -108 Q30 -110 22 -106 Z M15 -110 Q28 -102 38 -96 Q26 -100 18 -105 Z" fill="{BRASS}" stroke="{darken(BRASS,.4)}" stroke-width="1.2"/>')
    return f, {"legs": f.legs(), "body": f.body(bottom=-20) + f.belt(y=-44) + f.collar(),
               "head": f.neck() + f.head(eyes=eyes), "hat": band}

RUNNER_LEAN = "rotate(-6 0 -20)"

def glint_svg(glint):
    """The archer's brass wind-up glint, drawn near the bow (not a sprite part)."""
    r = 7 + 9 * glint
    return (f'<g transform="translate(-30 -96)"><path d="M0 {-r} L{r*0.22} {-r*0.22} L{r} 0 L{r*0.22} {r*0.22} L0 {r} L{-r*0.22} {r*0.22} L{-r} 0 L{-r*0.22} {-r*0.22} Z" fill="{BRASS}" stroke="{PAPER}" stroke-width="1.5"/>'
            f'<circle r="3" fill="{PAPER}"/></g>')

# Whole figures, as the design board draws them: (Fig, one SVG group).
def player(p, drawn=0.0):
    f, parts = player_parts(p, drawn)
    return f, "".join(parts.values())

def dummy(p):
    f, parts = dummy_parts(p)
    return f, "".join(parts.values())

def archer(p, drawn=0.0, glint=0.0, eyes="dots"):
    f, parts = archer_parts(p, drawn, eyes)
    return f, "".join(parts.values()) + (glint_svg(glint) if glint > 0 else "")

def shield(p):
    f, parts = shield_parts(p)
    return f, "".join(parts.values())

def runner(p):
    f, parts = runner_parts(p)
    return f, f'<g transform="{RUNNER_LEAN}">{"".join(parts.values())}</g>'

FIGS = [("player", "You, the archer", "Teal coat, felt cap with a brass feather, quiver on the back. Faces right.", player),
        ("dummy", "Training dummy", "Unpainted maple with a target on its chest. Sleepy painted eyes. Stage 1 only.", dummy),
        ("archer", "Peg archer", "Pointed hood and short cape. The hood tip is its silhouette cue.", archer),
        ("shield", "Shield bearer", "Bucket helm with a brass rim, round banded shield. Wider and heavier.", shield),
        ("runner", "Runner", "Slim, two peg feet, headband with ribbon tails flying back. Leans forward.", runner)]
