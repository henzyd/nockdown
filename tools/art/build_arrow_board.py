"""Board 9 of the design canvas: the 15 special arrows. Usage:
python3 -I tools/art/build_arrow_board.py <out dir>  -> project/Arrows.dc.html + preview.html"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from arrowheads import *

OUT = pathlib.Path(sys.argv[1]); W, H = 1440, 2060
FONT = "font-family: 'Bricolage Grotesque', sans-serif"

def price_tag(cost):
    if cost == 0:
        return f'<span style="background: {TEAL}; color: {PAPER}; font-size: 13px; font-weight: 600; padding: 3px 10px; border-radius: 999px">Free</span>'
    return f'<span style="background: #F4E3B8; color: #5A3F10; font-size: 13px; font-weight: 600; padding: 3px 10px; border-radius: 999px">{cost} coins</span>'

def card(h):
    name, hid, cost, uses, region, does, best = h
    return (f'<div style="background: #FFFDF8; border-radius: 16px; padding: 18px; display: flex; flex-direction: column; gap: 8px">'
            f'<div style="display: flex; justify-content: space-between; align-items: center">{icon_svg(hid, 96, 48, label=name + " arrowhead")}{price_tag(cost)}</div>'
            f'<h3 style="margin: 4px 0 0; {FONT}; font-size: 22px; font-weight: 700">{name}</h3>'
            f'<p style="margin: 0; font-size: 15px; line-height: 1.45">{does}</p>'
            f'<p style="margin: 0; font-size: 13px; line-height: 1.45; color: #3A3F4E">{uses} {"use" if uses == 1 else "uses"} a stage · best against {best.lower()}</p>'
            f'<p style="margin: 0; font-size: 13px; color: #6A5A44">{"Yours from the start" if cost == 0 else "In the store from " + region}</p></div>')

def slot(hid, name, badge, selected=False, size=110):
    edge = TEAL if selected else WALNUT
    bw = 6 if selected else 3
    return (f'<div style="width: {size}px; height: {size}px; box-sizing: border-box; border: {bw}px solid {edge}; border-radius: 20px; background: {PAPER}; position: relative; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; padding-bottom: 8px; gap: 4px">'
            f'<span style="position: absolute; top: 6px; right: 6px; width: 28px; height: 28px; border-radius: 50%; background: {BRASS}; font-size: 15px; font-weight: 700; display: flex; align-items: center; justify-content: center">{badge}</span>'
            f'{icon_svg(hid, 66, 33)}<span style="font-size: 13px; font-weight: 700">{name}</span></div>')

loadout = ["broadhead", "hook_line", "splitter"]
names = {h[1]: h[0] for h in HEADS}; names["blunt"] = "Blunt"
row = slot("blunt", "Blunt", "∞", True) + "".join(slot(h, names[h], str(next(x[3] for x in HEADS if x[1] == h))) for h in loadout)

owned_tiles = "".join(
    f'<div style="width: 92px; display: flex; flex-direction: column; align-items: center; gap: 4px; opacity: {1 if c == 0 else 0.45}">{icon_svg(hid, 72, 36)}<span style="font-size: 12px; text-align: center">{n}{"" if c == 0 else " 🔒"}</span></div>'
    .replace(" 🔒", " · locked") for n, hid, c, *_ in HEADS)

inner = f'''<div style="width: {W}px; min-height: {H}px; box-sizing: border-box; padding: 72px 88px; background: #F3ECDF; color: #1E2230; font-family: Inter, sans-serif; display: flex; flex-direction: column; gap: 44px">

<header style="display: flex; flex-direction: column; gap: 12px">
<p style="margin: 0; font-size: 14px; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; color: #9A3517">Board 9 · draft for review</p>
<h1 style="margin: 0; {FONT}; font-size: 72px; line-height: 1; font-weight: 800; letter-spacing: -0.02em">Special arrows: 15 heads, 3 free</h1>
<p style="margin: 0; font-size: 18px; line-height: 1.6; max-width: 1060px; color: #3A3F4E">Blunt is always in your quiver. Before each stage you pick three specials; their uses refill every stage. Three specials are yours from the start, and the other twelve are sold in the store for coins you earn by playing. They are never sold for real money: tickets only buy looks, such as arrow trails.</p>
</header>

<section style="background: #2B3A67; border-radius: 18px; padding: 32px 40px; display: flex; gap: 40px; align-items: center">
<div style="display: flex; flex-direction: column; gap: 10px; flex: 1">
<p style="margin: 0; font-size: 14px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: #E9C98A">In a stage</p>
<p style="margin: 0; {FONT}; font-size: 30px; font-weight: 700; color: {PAPER}; line-height: 1.2">Blunt plus your three picks, in a small row in the top-right corner.</p>
<p style="margin: 0; font-size: 16px; line-height: 1.5; color: #D7DCEB">Each button is 110 px, the smallest that meets the 48 dp touch rule. Tap to switch; the badge counts uses left, and a spent special greys out and drops back to Blunt.</p>
</div>
<div style="display: flex; gap: 10px">{row}</div>
</section>

<section style="display: flex; flex-direction: column; gap: 16px">
<h2 style="margin: 0; {FONT}; font-size: 34px; font-weight: 700">All fifteen</h2>
<div style="display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 16px">
{"".join(card(h) for h in HEADS)}
</div>
</section>

<div style="display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); gap: 28px">
<section style="background: #FFFDF8; border-radius: 18px; padding: 30px; display: flex; flex-direction: column; gap: 16px">
<h2 style="margin: 0; {FONT}; font-size: 28px; font-weight: 700">Before a stage: pick three</h2>
<p style="margin: 0; font-size: 15px; line-height: 1.5; color: #3A3F4E">The stage card suggests a loadout that fits the stage; tap a head to swap it into a slot. Locked heads show where to buy them.</p>
<div style="display: flex; gap: 10px">{row}</div>
<div style="display: flex; flex-wrap: wrap; gap: 10px 4px">{owned_tiles}</div>
</section>
<section style="background: #FFFDF8; border-radius: 18px; padding: 30px; display: flex; flex-direction: column; gap: 16px">
<h2 style="margin: 0; {FONT}; font-size: 28px; font-weight: 700">The store</h2>
<div style="border: 3px solid {WALNUT}; border-radius: 18px; padding: 20px; display: flex; gap: 18px; align-items: center">
{icon_svg("spring", 120, 60, label="Spring arrowhead")}
<div style="display: flex; flex-direction: column; gap: 6px; flex: 1">
<h3 style="margin: 0; {FONT}; font-size: 24px; font-weight: 700">Spring</h3>
<p style="margin: 0; font-size: 14px; line-height: 1.45">Bounces once off any surface, keeping its speed. 3 uses a stage. In the store from level 5.</p>
<p style="margin: 0; font-size: 13px; color: #3A3F4E">A 10-second clip shows it in play before you buy.</p>
</div>
<button style="min-height: 56px; padding: 0 22px; border-radius: 16px; border: 3px solid #0D4D4B; background: {TEAL}; color: {PAPER}; font-size: 17px; font-weight: 700; font-family: Inter, sans-serif">Buy · {next(h[2] for h in HEADS if h[1] == "spring")} coins</button>
</div>
<ul style="margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 8px; font-size: 15px; line-height: 1.5">
<li>Coins only. A new head reaches the store every 5 levels, from level 5 to 60.</li>
<li>Coins also buy extra uses per stage (the GDD's arrowhead upgrades).</li>
<li>Prices run from 500 coins (Spring) to 4,800 (Anchor), set by the progression store to match coin income across the levels.</li>
</ul>
</section>
</div>

</div>'''

helmet = '''<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&amp;family=Inter:wght@400;500;600;700&amp;display=swap" rel="stylesheet">
<style>
body{margin:0}
</style>'''
board = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Nockdown special arrows</title>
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
(OUT / "project" / "Arrows.dc.html").write_text(board)
(OUT / "preview.html").write_text(f'<!doctype html><html><head><meta charset="utf-8">{helmet}</head><body>{inner}</body></html>')
print("ok", len(board))
