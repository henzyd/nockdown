"""Builds the Heroes and Progression boards (10 and 11) of the design canvas.

    python3 -I tools/art/build_progression_boards.py <output dir> <curves.json>

curves.json is the real numbers from the game code (tests/unit/test_progression_balance.gd's
simulation and DifficultyCurve): the charts show what the game does, not a sketch of it."""
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from characters import *
from heroes import HEROES, hero

OUT = pathlib.Path(sys.argv[1])
DATA = json.load(open(sys.argv[2]))
LV = DATA["levels"]
W = 1440
FONT_D = "font-family: 'Bricolage Grotesque', sans-serif"
HEAD = '''<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&amp;family=Inter:wght@400;500;600&amp;display=swap" rel="stylesheet">
<style>
body{margin:0}
</style>'''

# ---- mirror of the game's formulas (ProgressionConfig defaults), for hero value and the advisor example
C = dict(bite=.04, shove=.012, speed=.006, sight=.03, hearts=.17, helm=.0133, red_cap=.5, sw=.15, fw=.2)
HERO_DATA = json.load(open(pathlib.Path(__file__).resolve().parents[2] / "data/progression/heroes.json"))["heroes"]


def power(b=0, h=0, v=0, q=0, bonus=None, matches=0):
    bonus = bonus or {}
    bite = (1 + C["bite"] * b) * (1 + bonus.get("bite", 0))
    shove = (1 + C["shove"] * b) * (1 + bonus.get("shove", 0))
    speed = (1 + C["speed"] * b) * (1 + bonus.get("speed", 0))
    sight = (1 + C["sight"] * b) * (1 + bonus.get("sight", 0))
    focus = 1 + bonus.get("focus", 0)
    hearts = 3 + C["hearts"] * v + bonus.get("hearts", 0)
    red = min(C["red_cap"], C["helm"] * h + bonus.get("reduction", 0))
    off = bite * (0.5 + 0.5 * shove) * math.sqrt(speed)
    de = (hearts / 3) / (1 - red)
    util = 1 + C["sw"] * (sight - 1) + C["fw"] * (focus - 1)
    return 100 * off ** .6 * de ** .4 * util * (1 + .03 * q) * (1 + .06 * min(3, matches))


def price(t):
    return round(90 * 1.19 ** (t - 1) / 5) * 5


def coin(size=18):
    return (f'<svg aria-hidden="true" viewBox="0 0 20 20" width="{size}" height="{size}" style="display: inline-block; vertical-align: -3px">'
            f'<circle cx="10" cy="10" r="8.5" fill="{BRASS}" stroke="{darken(BRASS,.4)}" stroke-width="1.5"/><circle cx="10" cy="10" r="4.5" fill="none" stroke="{darken(BRASS,.3)}" stroke-width="1.5"/></svg>')


def fmt(n):
    return f"{n:,}"


# ---------------------------------------------------------------- charts
def line_chart(series, xmax, ymax, w=1264, h=360, xticks=(), yticks=(), xlabel="", ylabel="", log=False, ymin=0, annotations=()):
    """series: [(label, color, [(x, y)...], width, dash)]; returns inline SVG markup."""
    L, R, T, B = 64, 24, 20, 48
    pw, ph = w - L - R, h - T - B

    def X(x): return L + pw * x / xmax

    def Y(y):
        if log:
            return T + ph * (1 - (math.log10(max(y, ymin)) - math.log10(ymin)) / (math.log10(ymax) - math.log10(ymin)))
        return T + ph * (1 - (y - ymin) / (ymax - ymin))
    out = f'<svg role="img" aria-label="{ylabel} against {xlabel}" viewBox="0 0 {w} {h}" style="width: 100%; height: auto; display: block">'
    for yt in yticks:
        out += f'<path d="M{L} {Y(yt):.1f} H{w-R}" stroke="#D8CDBB" stroke-width="1"/><text x="{L-10}" y="{Y(yt)+4:.1f}" text-anchor="end" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">{yt:g}</text>'
    for xt in xticks:
        out += f'<path d="M{X(xt):.1f} {T} V{T+ph}" stroke="#E6DDCC" stroke-width="1"/><text x="{X(xt):.1f}" y="{T+ph+20}" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" fill="#3A3F4E">{xt}</text>'
    out += f'<text x="{L+pw/2}" y="{h-6}" text-anchor="middle" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="#3A3F4E">{xlabel}</text>'
    out += f'<text x="14" y="{T+ph/2}" text-anchor="middle" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="#3A3F4E" transform="rotate(-90 14 {T+ph/2})">{ylabel}</text>'
    for label, color, pts, sw, dash in series:
        d = "M" + " L".join(f"{X(x):.1f} {Y(y):.1f}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        out += f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round"{da}/>'
    for x, y, text, color, anchor in annotations:
        out += (f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="5" fill="{color}" stroke="{PAPER}" stroke-width="2"/>'
                f'<text x="{X(x)+(10 if anchor == "start" else -10):.1f}" y="{Y(y)-10:.1f}" text-anchor="{anchor}" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="#1E2230">{text}</text>')
    out += "</svg>"
    return out


def legend(items):
    return ('<div style="display: flex; gap: 22px; flex-wrap: wrap">' + "".join(
        f'<div style="display: flex; gap: 8px; align-items: center; font-size: 14px"><span style="width: 26px; height: 4px; background: {c}; border-radius: 2px; {"opacity: .7;" if dash else ""}"></span>{t}</div>'
        for t, c, dash in items) + "</div>")


def card(inner, pad=30, bg="#FFFDF8"):
    return f'<section style="background: {bg}; border-radius: 18px; padding: {pad}px; display: flex; flex-direction: column; gap: 14px">{inner}</section>'


def h2(t, size=30):
    return f'<h2 style="margin: 0; {FONT_D}; font-size: {size}px; font-weight: 700">{t}</h2>'


def p(t, size=15, color="#3A3F4E", extra=""):
    return f'<p style="margin: 0; font-size: {size}px; line-height: 1.55; color: {color}; {extra}">{t}</p>'


def ul(items):
    return ('<ul style="margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 8px; font-size: 15px; line-height: 1.5">'
            + "".join(f"<li>{i}</li>" for i in items) + "</ul>")


def page(kicker, title, intro, body, height):
    return f'''<div style="width: {W}px; min-height: {height}px; box-sizing: border-box; padding: 72px 88px; background: #F3ECDF; color: #1E2230; font-family: Inter, sans-serif; display: flex; flex-direction: column; gap: 44px">
<header style="display: flex; flex-direction: column; gap: 12px">
<p style="margin: 0; font-size: 14px; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; color: #9A3517">{kicker}</p>
<h1 style="margin: 0; {FONT_D}; font-size: 68px; line-height: 1.02; font-weight: 800; letter-spacing: -0.02em">{title}</h1>
<p style="margin: 0; font-size: 18px; line-height: 1.6; max-width: 1040px; color: #3A3F4E">{intro}</p>
</header>
{body}
</div>'''


def wrap(inner, title, height):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{HEAD}
</helmet>
{inner}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{height}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''


# ---------------------------------------------------------------- Heroes board
BONUS_TEXT = {"bite": "+{:.0f}% damage", "shove": "+{:.0f}% shove", "speed": "+{:.0f}% arrow speed", "sight": "+{:.0f}% sight line",
              "focus": "+{:.0f}% focus time", "reduction": "−{:.0f}% damage taken", "coin": "+{:.0f}% coins"}


def bonus_chips(b):
    out = []
    for k, v in b.items():
        t = f"+{int(v)} heart" if k == "hearts" else BONUS_TEXT[k].format(v * 100)
        out.append(f'<span style="background: #E4EFEE; color: #0D4D4B; border-radius: 999px; padding: 4px 12px; font-size: 13px; font-weight: 600">{t}</span>')
    return "".join(out) or '<span style="background: #EDE6D6; color: #3A3F4E; border-radius: 999px; padding: 4px 12px; font-size: 13px; font-weight: 600">No bonuses</span>'


def heroes_board():
    # lineup
    lineup, defs = "", []
    for i, h in enumerate(HERO_DATA):
        f, g = hero("lu", h["id"])
        defs += f.defs
        lineup += f'<g transform="translate({96 + i * 154} 340) scale(1.5)">{g}</g>'
    shelf = (f'<rect x="0" y="338" width="1264" height="28" fill="{MAPLE}"/><rect x="0" y="364" width="1264" height="12" fill="{WALNUT}"/>'
             + "".join(f'<ellipse cx="{96 + i * 154}" cy="341" rx="48" ry="6" fill="{INK}" opacity="0.18"/>' for i in range(8)))
    lineup_svg = (f'<svg role="img" aria-label="Line-up on a shelf of the eight heroes: Pip in a felt cap, Rook in a domed helm, Juniper in a ranger hat, Wing in a flying cap with goggles, Anvil in a smith\'s cap and apron, Bell in a jester cap, Marquis in a top hat and monocle, Starling in a brass crown" '
                  f'viewBox="0 0 1264 392" style="width: 100%; height: auto; display: block"><defs>{"".join(defs)}</defs>{shelf}{lineup}</svg>')
    cards = ""
    for h in HERO_DATA:
        f, g = hero("cd", h["id"])
        b = h["bonuses"]
        p0, p20, p40 = power(bonus=b) / power() - 1, power(20, 20, 20, bonus=b) / power(20, 20, 20) - 1, power(40, 40, 40, bonus=b) / power(40, 40, 40) - 1
        price_html = "Free, you start here" if h["price"] == 0 else f'{coin(20)} <strong>{fmt(h["price"])}</strong> coins'
        cards += (f'<div style="background: #FFFDF8; border-radius: 16px; padding: 20px; display: flex; flex-direction: column; gap: 12px">'
                  f'<div style="display: flex; gap: 16px; align-items: center">'
                  f'<div style="background: #F3ECDF; border-radius: 12px; padding: 8px 14px; flex: none">{f.svg(g, w=76, h=124)}</div>'
                  f'<div style="display: flex; flex-direction: column; gap: 4px"><h3 style="margin: 0; {FONT_D}; font-size: 28px; font-weight: 800">{h["name"]}</h3>'
                  f'<p style="margin: 0; font-size: 15px">{price_html}</p>'
                  f'<p style="margin: 0; font-size: 13px; color: #3A3F4E; line-height: 1.4">{h["look"].capitalize()}</p></div></div>'
                  f'<div style="display: flex; gap: 6px; flex-wrap: wrap">{bonus_chips(b)}</div>'
                  f'<p style="margin: 0; font-size: 14px; line-height: 1.45; color: #3A3F4E; font-style: italic">“{h["blurb"]}”</p>'
                  f'<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; border-top: 1px solid #E6DDCC; padding-top: 12px">'
                  + "".join(f'<div style="display: flex; flex-direction: column; gap: 2px"><span style="font-size: 18px; font-weight: 700">+{v*100:.0f}%</span><span style="font-size: 12px; color: #3A3F4E">Power at {lab}</span></div>'
                            for v, lab in ((p0, "gear 0"), (p20, "gear 20"), (p40, "gear 40")))
                  + '</div></div>')
    # value chart: hero power gain vs gear tier
    colors = ["#8C8F99", "#B9625A", "#7A8F4A", "#B88A3E", "#6B4226", "#8A6FA8", "#3E7F9B", "#C4AA68"]
    series = []
    for i, h in enumerate(HERO_DATA[1:], start=1):
        pts = [(t, (power(t, t, t, bonus=h["bonuses"]) / power(t, t, t) - 1) * 100) for t in range(0, 41)]
        series.append((h["name"], colors[i], pts, 3, None))
    chart = line_chart(series, 40, 20, h=340, xticks=range(0, 41, 5), yticks=(0, 4, 8, 12, 16, 20), xlabel="Gear tier (bow, helmet and vest all at this tier)", ylabel="Power gain from the hero, %")
    chips = legend([(h["name"], colors[i], False) for i, h in enumerate(HERO_DATA) if i > 0])
    stat_rows = "".join(
        f'<tr><td style="padding: 6px 12px 6px 0; font-weight: 600">{n}</td><td style="padding: 6px 12px 6px 0">{d}</td><td style="padding: 6px 0">{cap}</td></tr>'
        for n, d, cap in [("Damage", "Every arrow's bite", "+25%"), ("Shove", "Arrow weight, so knock-back", "+25%"), ("Arrow speed", "Flatter, faster shots", "+25%"),
                          ("Sight line", "How much of the flight the aim preview shows", "+50%"), ("Focus time", "Seconds of slow-motion aiming", "+50%"),
                          ("Hearts", "Extra health, whole hearts", "+2"), ("Damage taken", "Share of enemy damage removed", "−10%"), ("Coins", "Bonus on level rewards", "+15%")])
    body = f'''
<section style="background: #2B3A67; border-radius: 18px; padding: 32px 36px 28px; display: flex; flex-direction: column; gap: 14px">
<p style="margin: 0; font-size: 14px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: #E9C98A">The roster, at 1.5× game size: you are always teal, so a hero is told apart by hat and gear</p>
{lineup_svg}
</section>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px">{cards}</div>
{card(h2("What a hero is worth") + p("Heroes help most early, when the gear is thin, and fade to a few percent at the end. Gear stays the main road; a hero is a shortcut you save up for, never a requirement. The best hero (Starling) is worth about +18% Power at the start and about +9% at tier 40; Rook's heart is the best early buy at +14%. The kink near tier 35 is the helmet reaching the damage-reduction cap.") + chips + chart)}
<div style="display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); gap: 24px">
{card(h2("Rules") + ul(["Heroes cost coins and only coins. Tickets and real money never buy a hero or a stat: they buy looks.",
 "You own every hero you buy, but only the active one counts. Swap any time, between levels.",
 "Every bonus has a cap (table), so no hero can break the game and two heroes never stack.",
 "Hero bonuses add to gear, they do not replace it: Rook's heart is worth most early and least with a tier-40 vest.",
 "Hero art are the same peg figure as the player, with its own hat and one accessory: the hat is a swappable part, like the enemies' hats."]))}
{card(h2("Stats a hero can change") + f'<table style="border-collapse: collapse; font-size: 15px; width: 100%"><thead><tr style="text-align: left; border-bottom: 1px solid #E6DDCC"><th style="padding: 6px 12px 6px 0">Stat</th><th style="padding: 6px 12px 6px 0">What it does</th><th style="padding: 6px 0">Most one hero adds</th></tr></thead><tbody>{stat_rows}</tbody></table>')}
</div>'''
    return page("Board 15 · draft for review", "Heroes: eight archers you earn",
                "Each hero is a purchasable look with a small, capped stat bonus. They are bought with coins you earn by playing levels, one at a time as you climb: a reason to keep playing, and to keep saving.", body, 3230)


# ---------------------------------------------------------------- Progression board
def progression_board():
    thr = [(e["l"], e["threat"]) for e in LV]
    traj = {k: v["traj"] for k, v in DATA["sim"].items() if k != "none"}
    p09 = [(e["l"], e["power"]) for e in traj["0.9"]]
    p08 = [(e["l"], e["power"]) for e in traj["0.8"]]
    flat = [(1, 106), (600, 106)]
    chart1 = line_chart([("Level threat", RED, thr, 4, None), ("A player who never upgrades", "#8C8F99", flat, 3, "8 6"),
                         ("A typical player who upgrades (needs 11% over the threat)", TEAL, p09, 3, None),
                         ("A weaker player (needs 25% over)", "#8AA9A8", p08, 3, "2 5")],
                        600, 800, h=420, xticks=range(0, 601, 50), yticks=(0, 100, 200, 300, 400, 500, 600, 700, 800),
                        xlabel="Level", ylabel="Power (build) and Threat (level)",
                        annotations=[(13, 106, f"Wall at level {DATA['sim']['none']['first_wall']} without upgrades", "#8C8F99", "start"),
                                     (600, thr[-1][1], f"Level 600 threat {thr[-1][1]:.0f}", RED, "end")])
    leg1 = legend([("Level threat", RED, False), ("Never upgrades", "#8C8F99", True), ("Typical player", TEAL, False), ("Weaker player", "#8AA9A8", True)])
    # boosts chart
    boost = [("Enemy health ×", RED, [(e["l"], e["hp"]) for e in LV], 3, None), ("Weight ×", "#8A6FA8", [(e["l"], e["mass"]) for e in LV], 3, None),
             ("Damage ×", BRASS_DARK if False else "#B88A3E", [(e["l"], e["dmg"]) for e in LV], 3, None),
             ("Shots per minute ×", TEAL, [(e["l"], 4.0 / e["cd"]) for e in LV], 3, None)]
    chart2 = line_chart(boost, 600, 8, h=300, xticks=range(0, 601, 50), yticks=(0, 1, 2, 3, 4, 5, 6, 7, 8), xlabel="Level", ylabel="Multiplier on level 1")
    leg2 = legend([(a, b, False) for a, b, _, _, _ in boost])
    # boost table
    rows = ""
    for L in (1, 5, 10, 20, 30, 50, 75, 100, 200, 300, 600):
        e = LV[L - 1]
        rows += (f'<tr style="border-top: 1px solid #E6DDCC"><td style="padding: 8px 10px 8px 0; font-weight: 600">{L}</td><td>{e["hp"]:.2f}×</td><td>{e["mass"]:.2f}×</td><td>{e["dmg"]:.2f}×</td>'
                 f'<td>{e["cd"]:.2f} s</td><td>{e["fs"]:.2f} s</td><td>{e["aim"]:.3f}</td><td>{e["speed"]:.0f}</td><td>{e["run"]:.0f}</td><td>{e["total"]}</td><td>{e["screen"]}</td><td>{e["shooters"]}</td><td>{e["elite"]}</td><td style="font-weight: 600">{e["threat"]:.0f}</td></tr>')
    heads = ["Level", "Health", "Weight", "Damage", "Archer cooldown", "First shot", "Aim error", "Arrow px/s", "Runner px/s", "Enemies", "On screen", "Shooters", "Elites", "Threat"]
    table = (f'<table style="border-collapse: collapse; font-size: 14px; width: 100%; text-align: left"><thead><tr style="color: #3A3F4E; font-size: 12px; line-height: 1.2">'
             + "".join(f'<th style="padding: 0 10px 8px 0; font-weight: 600">{t}</th>' for t in heads) + f'</tr></thead><tbody>{rows}</tbody></table>')
    # wave diagrams
    def screen(n_total, waves, shooters, label, sub):
        wsz = []
        left = n_total
        for w_ in range(waves):
            s = min(left, waves and (5 if n_total >= 8 else 4 if n_total >= 6 else 3))
            wsz.append(s)
            left -= s
        cells = ""
        k = 0
        shooters_left = shooters
        for wi, s in enumerate(wsz):
            for j in range(s):
                x = 60 + (wi * 0) + j * 66 + (wi * 18)
                shooter = shooters_left > 0 and j < min(shooters, s)
                cells += (f'<g transform="translate({60 + j * 74} {70 + wi * 0})"></g>')
        # simple: draw each wave as a labelled screen
        out = ""
        for wi, s in enumerate(wsz):
            figs = ""
            sh = min(shooters, s)
            for j in range(s):
                x = 36 + j * (200 // max(1, s))
                is_shooter = j < sh
                figs += (f'<rect x="{x}" y="64" width="18" height="40" rx="9" fill="{RED}" stroke="{RED_DARK}" stroke-width="2"/><circle cx="{x+9}" cy="56" r="9" fill="{SKIN}" stroke="{WALNUT}" stroke-width="2"/>'
                         + (f'<circle cx="{x+9}" cy="38" r="5" fill="none" stroke="{BRASS}" stroke-width="2.5"/>' if is_shooter else ""))
            out += (f'<div style="display: flex; flex-direction: column; gap: 4px"><svg role="img" aria-label="Wave {wi+1}: {s} enemies, {sh} shooting" viewBox="0 0 280 126" style="width: 100%; height: auto; display: block; border-radius: 10px">'
                    f'<rect width="280" height="126" fill="#F6E7C9"/><rect y="104" width="280" height="22" fill="{MAPLE}"/><rect x="236" y="30" width="26" height="74" fill="{TEAL}" opacity="0.0"/>'
                    f'<rect x="8" y="64" width="16" height="40" rx="8" fill="{TEAL}"/><circle cx="16" cy="56" r="9" fill="{SKIN}" stroke="{WALNUT}" stroke-width="2"/>{figs}</svg>'
                    f'<p style="margin: 0; font-size: 12px; color: #3A3F4E">Wave {wi+1}: {s} on screen, {sh} shooting</p></div>')
        return (f'<div style="display: flex; flex-direction: column; gap: 10px"><div><p style="margin: 0; font-size: 16px; font-weight: 600">{label}</p><p style="margin: 0; font-size: 13px; color: #3A3F4E">{sub}</p></div>'
                f'<div style="display: grid; grid-template-columns: repeat({len(wsz)}, minmax(0, 1fr)); gap: 10px">{out}</div></div>')
    waves_row = ('<div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 24px">'
                 + screen(3, 1, 0, "Level 1", "3 enemies, 1 wave, training dummies")
                 + screen(6, 2, 2, "Level 30", "6 enemies: 4 + 2, two archers at most")
                 + screen(8, 2, 3, "Level 50", "8 enemies: 5 + 3, three shooters at most")
                 + screen(8, 2, 4, "Level 100+", "8 enemies: 5 + 3, never more than 4 shooting") + '</div>')
    # gear
    tiers = [(t, price(t)) for t in range(1, 41)]
    price_chart = line_chart([("Price of the next tier", RED, tiers, 3, None)], 40, 100000, h=280, xticks=range(0, 41, 5), yticks=(100, 1000, 10000, 100000),
                             xlabel="Gear tier bought", ylabel="Coins (log scale)", log=True, ymin=50,
                             annotations=[(1, 90, "Tier 1: 90", RED, "start"), (20, price(20), f"Tier 20: {fmt(price(20))}", RED, "end"), (40, price(40), f"Tier 40: {fmt(price(40))}", RED, "end")])
    slots = [("Bow", "Draw and aim", ["+4% damage per tier", "+1.2% shove", "+0.6% arrow speed", "+3% sight line"]),
             ("Helmet", "Fewer hits that hurt", ["−1.33% damage taken per tier", "Capped at −50% with a hero"]),
             ("Vest", "More hearts", ["+0.17 heart per tier", "Tier 40 gives nearly 10 hearts"]),
             ("Quiver", "More special arrows", ["+1 use of every special per tier", "+3% Power, 3 tiers", "800 · 2,400 · 6,000 coins"])]
    slot_cards = "".join(
        f'<div style="background: #F3ECDF; border-radius: 12px; padding: 16px; display: flex; flex-direction: column; gap: 6px"><h3 style="margin: 0; font-size: 18px; font-weight: 700">{n}</h3>'
        f'<p style="margin: 0; font-size: 13px; color: #3A3F4E">{d}</p>' + "".join(f'<p style="margin: 0; font-size: 14px">{x}</p>' for x in l) + '</div>' for n, d, l in slots)
    cost = lambda a, b_: fmt(sum(price(t) for t in range(a, b_ + 1)))
    # coins chart
    rew = {e["l"]: e["reward"] for e in LV}
    cost_levels = [(e["l"], price(min(e["tiers"]) + 1) / rew[e["l"]]) for e in traj["0.9"]]
    coin_chart = line_chart([("Levels of coins for the next gear tier", TEAL, cost_levels, 4, None)],
                            600, 14, h=320, xticks=range(0, 601, 50), yticks=(0, 2, 4, 6, 8, 10, 12, 14), xlabel="Level", ylabel="Levels of income per upgrade")
    r_rows = "".join(f'<tr style="border-top: 1px solid #E6DDCC"><td style="padding: 8px 10px 8px 0; font-weight: 600">{L}</td><td>{LV[L-1]["reward1"]}</td><td>{LV[L-1]["reward"]}</td><td>{round(LV[L-1]["reward"]*1.2*0+ (LV[L-1]["reward"]*1.4/1.2))}</td><td>{round(LV[L-1]["reward1"]*0.4)}</td></tr>'
                     for L in (1, 10, 20, 50, 100, 200, 300, 600))
    reward_table = (f'<table style="border-collapse: collapse; font-size: 14px; width: 100%; text-align: left"><thead><tr style="color: #3A3F4E; font-size: 12px"><th style="padding: 0 10px 8px 0">Level</th><th>1 star</th><th>2 stars</th><th>3 stars</th><th>Replay, 1 star</th></tr></thead><tbody>{r_rows}</tbody></table>')
    # specials
    sp = json.load(open(pathlib.Path(__file__).resolve().parents[2] / "data/progression/specials.json"))["specials"]
    tag_names = {"archer": "Archers", "shield": "Shield bearers", "runner": "Runners", "dummy": "Dummies", "stack": "Crate stacks", "high": "High perches", "iron": "Iron crates"}
    sp_rows = ""
    for s in sp:
        chips = "".join(f'<span style="background: #F3E0DA; color: #7A2410; border-radius: 999px; padding: 3px 10px; font-size: 12px; font-weight: 600">{tag_names[t]}</span>' for t in s["counters"])
        pr = "Free" if s["price"] == 0 else f'{coin(14)} {fmt(s["price"])}'
        sp_rows += (f'<tr style="border-top: 1px solid #E6DDCC"><td style="padding: 7px 10px 7px 0; font-weight: 600">{s["id"].replace("_", "-").capitalize()}</td>'
                    f'<td>{"From the start" if s["unlock_level"] == 1 else "Level " + str(s["unlock_level"])}</td><td>{pr}</td><td><div style="display: flex; gap: 6px; flex-wrap: wrap">{chips}</div></td></tr>')
    sp_table = (f'<table style="border-collapse: collapse; font-size: 14px; width: 100%; text-align: left"><thead><tr style="color: #3A3F4E; font-size: 12px"><th style="padding: 0 10px 8px 0">Arrow</th><th>Store opens</th><th>Price</th><th>Counters</th></tr></thead><tbody>{sp_rows}</tbody></table>')
    # rating bands
    bands = [("Wall", "under 0.8", "#C8401F", "#FFFDF8"), ("Hard", "0.8 to 1.0", "#E0A08A", "#1E2230"), ("Fair", "1.0 to 1.25", "#BFD9D4", "#1E2230"), ("Easy", "1.25 and up", "#17706E", "#FFFDF8")]
    band_html = "".join(f'<div style="flex: 1; background: {c}; color: {t}; padding: 16px 18px; display: flex; flex-direction: column; gap: 2px"><span style="font-size: 20px; font-weight: 700">{n}</span><span style="font-size: 13px">Power ÷ Threat {r}</span></div>' for n, r, c, t in bands)
    # mock panels
    t40 = LV[39]["threat"]
    p0 = power(matches=3)
    gains = {"Bow": power(1, 0, 0, matches=3) - p0, "Helmet": power(0, 1, 0, matches=3) - p0, "Vest": power(0, 0, 1, matches=3) - p0}
    best = max(gains, key=gains.get)
    rating40 = "Wall" if p0 / t40 < 0.8 else "Hard" if p0 / t40 < 1.0 else "Fair"
    mock_style = "background: #FFFDF8; border: 4px solid #6B4226; border-radius: 22px; padding: 28px 32px; display: flex; flex-direction: column; gap: 10px"
    mocks = f'''<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px">
<div style="{mock_style}"><p style="margin: 0; font-size: 12px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: #9A3517">Before the level</p>
<h3 style="margin: 0; {FONT_D}; font-size: 30px; font-weight: 800">Level 40 · Open Table</h3>
<div style="display: flex; gap: 8px; align-items: center"><span style="background: #C8401F; color: #FFFDF8; border-radius: 999px; padding: 4px 14px; font-size: 14px; font-weight: 700">{rating40}</span><span style="font-size: 15px">Your Power {p0:.0f} · level Threat {t40:.0f}</span></div>
<p style="margin: 0; font-size: 14px; line-height: 1.5">7 enemies in 2 waves: 3 archers, 2 shield bearers, 1 runner, 1 elite.</p>
<p style="margin: 0; font-size: 14px; line-height: 1.5"><strong>Bring:</strong> Mallet or Magnet for the shields, Tack for the archers. Each matching arrow adds +6% Power here.</p></div>
<div style="{mock_style}"><p style="margin: 0; font-size: 12px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: #9A3517">After a defeat</p>
<h3 style="margin: 0; {FONT_D}; font-size: 30px; font-weight: 800; color: #C8401F">Knocked out</h3>
<p style="margin: 0; font-size: 15px">Level 40 · Open Table</p>
<p style="margin: 0; font-size: 14px; line-height: 1.5">Tip: Shields block damage: lob over them, shoot the archers first.</p>
<p style="margin: 0; font-size: 14px; line-height: 1.5; background: #F3ECDF; border-radius: 10px; padding: 10px 14px">This level is {rating40} for your build. Best next buy: {best} tier 1 (+{gains[best]:.0f} Power, 90 coins), 60 more to go.</p>
<div style="margin-top: 6px; background: #C8401F; color: #FFFDF8; border-radius: 12px; padding: 12px; text-align: center; font-size: 16px; font-weight: 700">Try again</div></div>
<div style="{mock_style}"><p style="margin: 0; font-size: 12px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: #9A3517">After a clear</p>
<h3 style="margin: 0; {FONT_D}; font-size: 30px; font-weight: 800">Level clear!</h3>
<p style="margin: 0; font-size: 15px">Level 18 · Shelf And Floor</p>
<p style="margin: 0; font-size: 22px; letter-spacing: 0.2em; color: #D9A441">★ ★ ☆</p>
<p style="margin: 0; font-size: 16px; font-weight: 800">+{LV[17]["reward"]} coins · {LV[17]["reward"] + 340} in your purse</p>
<div style="margin-top: 6px; display: flex; gap: 10px"><div style="flex: 1; background: #F3ECDF; border-radius: 12px; padding: 12px; text-align: center; font-size: 15px; font-weight: 700">Replay</div><div style="flex: 1; background: #C8401F; color: #FFFDF8; border-radius: 12px; padding: 12px; text-align: center; font-size: 15px; font-weight: 700">Next level</div></div></div>
</div>'''
    s1, s9, s8 = DATA["sim"]["1.0"], DATA["sim"]["0.9"], DATA["sim"]["0.8"]
    pacing = ("<table style=\"border-collapse: collapse; font-size: 15px; width: 100%; text-align: left\"><thead><tr style=\"color: #3A3F4E; font-size: 12px\"><th style=\"padding: 0 10px 8px 0\">Player</th><th>Needs Power over threat of</th><th>Replays in 600 levels</th><th>Longest wait</th></tr></thead><tbody>"
              f"<tr style=\"border-top: 1px solid #E6DDCC\"><td style=\"padding: 8px 10px 8px 0; font-weight: 600\">Strong</td><td>0%</td><td>{s1['replays']}</td><td>{s1['longest']} replays</td></tr>"
              f"<tr style=\"border-top: 1px solid #E6DDCC\"><td style=\"padding: 8px 10px 8px 0; font-weight: 600\">Typical</td><td>11%</td><td>{s9['replays']}</td><td>{s9['longest']} replays</td></tr>"
              f"<tr style=\"border-top: 1px solid #E6DDCC\"><td style=\"padding: 8px 10px 8px 0; font-weight: 600\">Weaker</td><td>25%</td><td>{s8['replays']}</td><td>{s8['longest']} replays</td></tr>"
              f"<tr style=\"border-top: 1px solid #E6DDCC\"><td style=\"padding: 8px 10px 8px 0; font-weight: 600\">Never upgrades</td><td>0%</td><td colspan=\"2\">Stuck at level {DATA['sim']['none']['first_wall']}</td></tr></tbody></table>")
    body = f'''
{card(h2("One number: Power. One number: Threat.") + p("Everything the player owns (bow, helmet, vest, quiver, hero, and the special arrows they carry) collapses into <strong>Power</strong>. Every level has a <strong>Threat</strong> on the same scale. The ratio is the rating the player sees before a level starts. It predicts the fight; it never blocks it.") + f'<div style="display: flex; border-radius: 14px; overflow: hidden">{band_html}</div>' + p("A new player has Power 100. Gear to tier 40 reaches about 540; with the best hero, a full quiver and three matching arrows it reaches about 800."))}
{card(h2("Does the climb ask for upgrades?") + p("Real numbers from the game's own balance simulation: a player who always buys the best value, against the real prices, rewards and curves. The red line is what the level asks; the green line is what a sensible player has by then. Skip upgrades and the grey line hits the wall at level 13.") + leg1 + chart1)}
<div style="display: grid; grid-template-columns: minmax(0, 1fr); gap: 24px">
{card(h2("Enemies get tougher, not just more") + p("Every level adds boosts to every enemy: more health, more weight (harder to shove), harder hits, faster shots and better aim. A wind-up never drops under half a second, so a shot stays readable.") + leg2 + chart2)}
{card(h2("How the climb is paced") + pacing + p("The simulation also proves the first upgrade comes after two levels, that no level needs more than 15 replays for a typical player, and that gear keeps something to buy past level 500."))}
</div>
{card(h2("More enemies, never a crowded screen") + p("Enemies per level rise from 3 to 8, but never more than 5 stand on screen at once and never more than 4 shoot: the rest arrive as a second wave once the first is down. Archers in a wave start 0.8 s apart so they never fire together.") + waves_row)}
{card(h2("The numbers, level by level") + table)}
<div style="display: grid; grid-template-columns: minmax(0, 1fr); gap: 24px">
{card(h2("Gear: always a next step") + p("Bow, helmet and vest each have 40 tiers on one price curve (×1.19 each). Tiers 1 to 30 are the main road and cost 87,010 coins per slot; the master tiers 31 to 40 cost another 410,685 each, so there is always something to save for.") + f'<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px">{slot_cards}</div>' + price_chart + p(f"To tier 10: {cost(1,10)} coins. To tier 20: {cost(1,20)}. To tier 30: {cost(1,30)}. To tier 40: {cost(1,40)}. (Per slot.)"))}
{card(h2("Coins: an upgrade is always in reach") + p("A level pays 44 coins at the start and 3,900 at level 600 (a 3-star clear pays 40% more than 1 star; a replay pays 40% of the first clear). The line shows how many levels of income the cheapest next gear tier costs a typical player: under one level early, around two to five by level 150 to 300, about ten deep into the late game. So there is always a next upgrade in sight, and the late ones are a goal to save for.") + coin_chart + reward_table)}
</div>
{card(h2("Special arrows: the reason to shop mid-level") + p("Every level lists the enemy types it contains. A special arrow that counters one of them adds <strong>+6% effective Power</strong> on that level, up to three arrows for +18%. Twelve specials are bought with coins and the store opens them by level, so the shop grows with the player. The level briefing and the defeat panel name which arrow would help.") + sp_table)}
{card(h2("What the player sees") + p("Three moments carry the whole system: the level briefing (rating and advice before), the defeat panel (one line, only on Hard or Wall levels, never nagging), and the result panel (coins earned, so the next purchase is visible).") + mocks)}
{card(h2("Fair play and tuning") + ul(["Coins buy gear, heroes and arrows. They are earned, never sold. Tickets (paid) buy looks only. No level requires a purchase: a Wall can be cleared with skill, or by replaying earlier levels for coins.",
 "Every number lives in data/config/progression.tres. The balance simulation runs in the test suite: if a change makes the game stall or go slack, a test fails.",
 "Levels 1 to 10 are hand-made; every level after is generated from one of six arenas, seeded so a retry is the same level. Generated levels pass the same validator as hand-made ones.",
 "Looks (backdrops) follow the map rule on board 8 and never affect difficulty."]))}'''
    return page("Board 16 · draft for review", "Progression: stats, difficulty and coins",
                "How a player gets stronger, how the levels push back, and why the two meet. Built and tested in code first; this board shows the real numbers the game uses.", body, 6450)


(OUT / "project").mkdir(parents=True, exist_ok=True)
h = heroes_board()
pr = progression_board()
(OUT / "project" / "Heroes.dc.html").write_text(wrap(h, "Nockdown heroes", 3230))
(OUT / "project" / "Progression.dc.html").write_text(wrap(pr, "Nockdown progression", 6450))
(OUT / "preview_Heroes.html").write_text(f'<!doctype html><html><head><meta charset="utf-8">{HEAD}</head><body>{h}</body></html>')
(OUT / "preview_Progression.html").write_text(f'<!doctype html><html><head><meta charset="utf-8">{HEAD}</head><body>{pr}</body></html>')
print("ok", len(h), len(pr))
