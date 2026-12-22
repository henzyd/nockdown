import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from characters import *

OUT = pathlib.Path(sys.argv[1])
W, H = 1440, 2160

def lineup_svg():
    xs = [150, 420, 690, 960, 1230]
    groups = []
    defs = []
    for i, (key, name, _, fn) in enumerate(FIGS):
        f, g = fn("lu" + key)
        defs += f.defs
        groups.append(f'<g transform="translate({xs[i]} 360) scale(2)">{g}</g>')
    shelf = (f'<rect x="0" y="358" width="1264" height="30" fill="{MAPLE}"/><rect x="0" y="386" width="1264" height="12" fill="{WALNUT}"/>'
             + "".join(f'<ellipse cx="{x}" cy="361" rx="62" ry="6" fill="{INK}" opacity="0.18"/>' for x in xs))
    return (f'<svg role="img" aria-label="Line-up on a wooden shelf: the teal player archer with a feathered cap, a maple training dummy with a target, a red peg archer in a pointed hood, a red shield bearer with a bucket helm and round shield, and a slim red runner with a headband" '
            f'viewBox="0 0 1264 400" style="width: 100%; height: auto; display: block"><defs>{"".join(defs)}</defs>{shelf}{"".join(groups)}</svg>')

def silhouettes():
    cells = []
    for key, name, _, fn in FIGS:
        f, g = fn("si" + key)
        cells.append(f'<div style="display: flex; flex-direction: column; align-items: center; gap: 8px">'
                     + f.svg(g, w=62, h=101, extra_style="; filter: brightness(0); opacity: 0.88")
                     + f'<p style="margin: 0; font-size: 13px; line-height: 1.3; color: #3A3F4E; text-align: center; max-width: 70px">{name}</p></div>')
    return "".join(cells)

def states():
    rows = []
    def cell(title, note, svg):
        return (f'<div style="display: flex; flex-direction: column; align-items: center; gap: 6px; text-align: center">{svg}'
                f'<p style="margin: 0; font-size: 15px; font-weight: 600">{title}</p>'
                f'<p style="margin: 0; font-size: 13px; line-height: 1.4; color: #3A3F4E; max-width: 150px">{note}</p></div>')
    f, g = archer("stA")
    rows.append(cell("Idle", "Stands, bow lowered.", f.svg(g, w=120, h=195)))
    f, g = archer("stB", drawn=1.0, glint=1.0)
    rows.append(cell("Wind-up", "Brass glint, string drawn: 0.6 s to dodge or interrupt.", f.svg(g, w=120, h=195)))
    f, g = archer("stC")
    chips = "".join(f'<rect x="{x}" y="{y}" width="7" height="2.5" fill="{MAPLE}" transform="rotate({r} {x} {y})"/>'
                    for x, y, r in [(-34, -70, 30), (-40, -58, -20), (-30, -50, 60), (-44, -66, 10), (-36, -80, -40)])
    rows.append(cell("Hit", "Flashes pale, wood chips fly back from the impact.",
                     f.svg(f'<g style="filter: brightness(1.45) saturate(0.7)">{g}</g>{chips}', w=120, h=195)))
    f, g = archer("stD", eyes="spiral")
    stars = "".join(f'<path transform="translate({x} {y}) scale(0.5)" d="M0 -9 L2.6 -2.8 L9 -2.8 L3.8 1.2 L5.6 8 L0 4 L-5.6 8 L-3.8 1.2 L-9 -2.8 L-2.6 -2.8 Z" fill="{BRASS}" stroke="{darken(BRASS,.4)}" stroke-width="2"/>'
                    for x, y in [(-16, -138), (4, -146), (22, -136)])
    rows.append(cell("Stunned", "Leg hit: spiral eyes, stars circle the head for 2 s.", f.svg(g + stars, w=120, h=195)))
    f, g = archer("stE", eyes="x")
    rows.append(cell("Toppled", "Out of the fight: X eyes, fades to 55%.",
                     f.svg(f'<g transform="translate(40 0) rotate(-84 0 0)" opacity="0.6">{g}</g>', vb="-145 -199 180 234", w=150, h=195)))
    return "".join(rows)

def parts():
    f = Fig("pt", RED)
    gap = 26
    items = [
        ("Base", f.base(), 0, "Pivot: centre of the base. Mass sits low, so figures wobble before they fall."),
        ("Body and paint", f.body() + f.belt() + f.collar(), -gap, "One piece; coat colour is a tint, so one body serves every red enemy."),
        ("Head", f.neck() + f.head(), -2 * gap, "Joins at the neck. Eyes face the way the figure faces."),
        ("Hat", '<path d="M-18 -100 Q-20 -122 -2 -124 Q12 -126 24 -142 Q22 -122 19 -100 Q12 -112 0 -112 Q-12 -112 -18 -100 Z" fill="%s" stroke="%s" stroke-width="2.5"/>' % (RED_DARK, darken(RED_DARK, .4)), -3 * gap, "Swappable: the type's silhouette cue, and later cosmetic hats."),
    ]
    g = ""
    for name, svg, dy, _ in items:
        g += f'<g transform="translate(0 {dy})">{svg}</g>'
    g += f'<g transform="translate(-34 -10)">{arm(-6, -66, -24, -58, RED) + bow(-26, -88, -28, -1)}</g>'
    pivots = [(0, 0), (0, -15 - gap), (0, -86 - 2 * gap), (-40, -76)]
    for x, y in pivots:
        g += f'<circle cx="{x}" cy="{y}" r="4.5" fill="{PAPER}" stroke="{INK}" stroke-width="2"/><circle cx="{x}" cy="{y}" r="1.6" fill="{INK}"/>'
    svg = f.svg(g, vb="-80 -235 130 245", w=200, h=377, label="The peg archer pulled apart: base, body, head, hood and bow arm, with round markers on each joint")
    notes = "".join(f'<li><strong>{n}.</strong> {t}</li>' for n, _, _, t in items)
    notes += '<li><strong>Bow arm.</strong> Turns at the shoulder to aim; the string bends back on the wind-up.</li>'
    return svg, notes

def cards():
    out = []
    for key, name, desc, fn in FIGS:
        f, g = fn("cd" + key)
        out.append(f'<div style="background: #FFFDF8; border-radius: 14px; padding: 18px; display: flex; gap: 14px; align-items: center">'
                   + f.svg(g, w=72, h=117)
                   + f'<div style="display: flex; flex-direction: column; gap: 4px"><h3 style="margin: 0; font-size: 17px; font-weight: 600">{name}</h3>'
                   f'<p style="margin: 0; font-size: 14px; line-height: 1.45; color: #3A3F4E">{desc}</p></div></div>')
    return "".join(out)

part_svg, part_notes = parts()
inner = f'''<div style="width: {W}px; min-height: {H}px; box-sizing: border-box; padding: 72px 88px; background: #F3ECDF; color: #1E2230; font-family: Inter, sans-serif; display: flex; flex-direction: column; gap: 44px">

<header style="display: flex; flex-direction: column; gap: 12px">
<p style="margin: 0; font-size: 14px; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; color: #9A3517">Board 7 · draft for review</p>
<h1 style="margin: 0; font-family: 'Bricolage Grotesque', sans-serif; font-size: 72px; line-height: 1; font-weight: 800; letter-spacing: -0.02em">Characters: turned-wood peg figures</h1>
<p style="margin: 0; font-size: 18px; line-height: 1.6; max-width: 1000px; color: #3A3F4E">Every figure is a toy turned on a lathe: a weighted base, a tapered body painted in its side's colour, a round wooden head with painted eyes, and one hat that says who it is. You are teal; every enemy is curtain red with its own head shape, so they read apart without colour.</p>
</header>

<section style="background: #2B3A67; border-radius: 18px; padding: 36px 48px 28px; display: flex; flex-direction: column; gap: 14px">
<p style="margin: 0; font-size: 14px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: #E9C98A">The cast, at twice game size</p>
{lineup_svg()}
</section>

<div style="display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 16px">
{cards()}
</div>

<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.9fr); gap: 28px">
<section style="background: #FFFDF8; border-radius: 18px; padding: 30px; display: flex; flex-direction: column; gap: 18px">
<h2 style="margin: 0; font-family: 'Bricolage Grotesque', sans-serif; font-size: 28px; font-weight: 700">Silhouette test</h2>
<p style="margin: 0; font-size: 15px; line-height: 1.5; color: #3A3F4E">In black, each figure is still its own shape: cap and feather, round dummy, hood tip, helm and disc, ribbons.</p>
<div style="display: flex; gap: 4px; justify-content: space-between; align-items: flex-start">
{silhouettes()}
</div>
</section>
<section style="background: #FFFDF8; border-radius: 18px; padding: 30px; display: flex; flex-direction: column; gap: 18px">
<h2 style="margin: 0; font-family: 'Bricolage Grotesque', sans-serif; font-size: 28px; font-weight: 700">States, shown on the peg archer</h2>
<div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 8px">
{states()}
</div>
</section>
</div>

<div style="display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 28px">
<section style="background: #FFFDF8; border-radius: 18px; padding: 30px; display: flex; gap: 24px; align-items: center">
{part_svg}
<div style="display: flex; flex-direction: column; gap: 12px">
<h2 style="margin: 0; font-family: 'Bricolage Grotesque', sans-serif; font-size: 28px; font-weight: 700">Built from parts</h2>
<ul style="margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 8px; font-size: 15px; line-height: 1.5">{part_notes}</ul>
</div>
</section>
<section style="background: #FFFDF8; border-radius: 18px; padding: 30px; display: flex; flex-direction: column; gap: 12px">
<h2 style="margin: 0; font-family: 'Bricolage Grotesque', sans-serif; font-size: 28px; font-weight: 700">Rules for every figure</h2>
<ul style="margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 8px; font-size: 15px; line-height: 1.5">
<li>Light from the top left: highlight on the left of each turned part, shade on the right.</li>
<li>Walnut outlines, 2.5 px at game size. No black outlines and no stick limbs: arms are short turned pegs.</li>
<li>Faces are two painted dots and a blush, nothing more. Eyes change for stunned (spirals) and out (X).</li>
<li>At most four colours per figure besides wood: coat, a darker coat shade, brass, and one hat colour.</li>
<li>Game size: about 64 × 128 px inside the 48 × 110 px collision capsule; art exported at 2× for sharp phones.</li>
<li>Each part is its own SVG file, so figures can wobble, lose their hat on a head hit, and tumble apart when they fall.</li>
</ul>
</section>
</div>

</div>'''

helmet = '''<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&amp;family=Inter:wght@400;500;600&amp;display=swap" rel="stylesheet">
<style>
body{margin:0}
</style>'''

board = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Nockdown characters</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{helmet}
</helmet>
{inner}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''
(OUT / "project").mkdir(parents=True, exist_ok=True)
(OUT / "project" / "Characters.dc.html").write_text(board)
(OUT / "preview.html").write_text(f'<!doctype html><html><head><meta charset="utf-8">{helmet}</head><body>{inner}</body></html>')
print("ok", len(board))
