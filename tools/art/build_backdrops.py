"""Lays the 60 backdrops out as boards 8..8d of the design canvas and writes canvas.json entries.

    python3 -I tools/art/build_backdrops.py <output dir>

Writes <out>/project/Backdrops.dc.html (overview and rules) and Backdrops1..4.dc.html (15 maps each,
animated), plus <out>/boards.json (frame sizes for canvas.json) and <out>/preview*.html."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from backdrop_css import CSS
from backdrops import svg, w1_pegboard
from catalog import chapters, stage_range, STAGES_PER_MAP

OUT = pathlib.Path(sys.argv[1])
W = 1440
FONT_D = "font-family: 'Bricolage Grotesque', sans-serif"
# Frame heights, measured in a browser (the boards are tall pages; keep under 8000).
HEIGHTS = {"Backdrops": 4300, "Backdrops1": 3000, "Backdrops2": 3000, "Backdrops3": 3000, "Backdrops4": 3000}

CH = chapters()
NUMBERED = []  # (number, chapter index, map tuple)
for ci, ch in enumerate(CH):
    for m in ch["maps"]:
        NUMBERED.append((len(NUMBERED) + 1, ci, m))
TOTAL = len(NUMBERED)


def label_for(num, name, note):
    return f"Map {num}, {name}: {note}"


def stages_text(num):
    a, b = stage_range(num)
    return f"Stages {a}–{b}"


def layer_strip():
    steps = [("Sky card", "Flat or gradient paper at the very back. Never moves.", ["sky"], False),
             ("Far cards", "The painted scene: low contrast, with its own gentle motion.", ["sky", "far"], False),
             ("Near cards", "A lip of foreground card, waves or falling snow in front of the scene.", ["sky", "far", "near"], False),
             ("Tabletop", "The wooden deck every figure stands on (gameplay surface, shared by all maps).", ["tabletop"], False),
             ("In play", "With the cast: player, archer on crates, dummy.", None, True)]
    cells = []
    for i, (name, note, only, actors) in enumerate(steps):
        s = svg(f"ls{i}", w1_pegboard, f"Layer {i+1}: {name}", with_actors=actors, only=only)
        cells.append(f'<div style="display: flex; flex-direction: column; gap: 8px">'
                     f'<div class="still" style="background: #FFFDF8; border-radius: 10px; overflow: hidden; border: 1px solid #D8CDBB">{s}</div>'
                     f'<p style="margin: 0; font-size: 15px; font-weight: 600">{i+1}. {name}</p>'
                     f'<p style="margin: 0; font-size: 13px; line-height: 1.4; color: #3A3F4E">{note}</p></div>')
    return "".join(cells)


def overview():
    rows = []
    for ci, ch in enumerate(CH):
        thumbs = ""
        for num, c, (key, name, note, motion, fn, pool) in NUMBERED:
            if c != ci:
                continue
            s = svg(key + "o", fn, label_for(num, name, note), with_actors=True, pool=pool)
            thumbs += (f'<div style="display: flex; flex-direction: column; gap: 6px">'
                       f'<div class="still" style="border-radius: 8px; overflow: hidden; border: 1px solid #1E223033">{s}</div>'
                       f'<p style="margin: 0; font-size: 13px; font-weight: 600; line-height: 1.25">{num} · {name}</p></div>')
        rows.append(f'<div style="display: grid; grid-template-columns: 112px repeat(5, minmax(0, 1fr)); gap: 14px; align-items: start">'
                    f'<div style="display: flex; gap: 10px; align-items: center; padding-top: 4px"><div style="width: 12px; height: 40px; border-radius: 4px; background: {ch["color"]}; flex: none"></div>'
                    f'<p style="margin: 0; font-size: 14px; font-weight: 600; line-height: 1.25">{ci+1}. {ch["name"]}</p></div>{thumbs}</div>')
    return "".join(rows)


def rule_chips():
    last = TOTAL
    items = [(1, "Stages 1–10"), (2, "11–20"), (3, "21–30"), (None, "…"), (last - 1, f"{(last-2)*10+1}–{(last-1)*10}"),
             (last, f"{(last-1)*10+1}–{last*10}"), (1, f"{last*10+1}–{last*10+10}")]
    chips = ""
    for k, (n, rng_text) in enumerate(items):
        if n is None:
            chips += '<p style="margin: 0; font-size: 28px; color: #3A3F4E; align-self: center">…</p>'
            continue
        name = next(m[1] for num, _, m in NUMBERED if num == n)
        again = k == len(items) - 1
        bg = "#2B3A67" if again else "#FFFDF8"
        fg = "#F3ECDF" if again else "#1E2230"
        sub = "#E9C98A" if again else "#9A3517"
        chips += (f'<div style="flex: 1; min-width: 0; background: {bg}; color: {fg}; border-radius: 12px; padding: 14px 14px 16px; display: flex; flex-direction: column; gap: 4px">'
                  f'<p style="margin: 0; font-size: 12px; font-weight: 600; letter-spacing: 0.04em; color: {sub}">{rng_text}</p>'
                  f'<p style="margin: 0; font-size: 15px; font-weight: 600; line-height: 1.25">Map {n}</p>'
                  f'<p style="margin: 0; font-size: 13px; line-height: 1.3">{name}{" again" if again else ""}</p></div>')
    return chips


def detail_sections(ci_list):
    out = []
    for ci in ci_list:
        ch = CH[ci]
        cards = ""
        for num, c, (key, name, note, motion, fn, pool) in NUMBERED:
            if c != ci:
                continue
            s = svg(key + "d", fn, label_for(num, name, note), with_actors=True, pool=pool)
            cards += (f'<div style="background: #FFFDF8; border-radius: 14px; overflow: hidden; display: flex; flex-direction: column">'
                      f'{s}<div style="padding: 14px 18px 18px; display: flex; flex-direction: column; gap: 4px">'
                      f'<div style="display: flex; justify-content: space-between; align-items: baseline; gap: 10px"><h3 style="margin: 0; font-size: 17px; font-weight: 600">{num} · {name}</h3>'
                      f'<p style="margin: 0; font-size: 12px; font-weight: 600; color: #9A3517; white-space: nowrap">{stages_text(num)}</p></div>'
                      f'<p style="margin: 0; font-size: 13px; line-height: 1.45; color: #3A3F4E">{note}</p>'
                      f'<p style="margin: 0; font-size: 13px; line-height: 1.45; color: #3A3F4E"><strong>Moves:</strong> {motion}</p></div></div>')
        out.append(f'<section style="display: flex; flex-direction: column; gap: 16px">'
                   f'<div style="display: flex; gap: 14px; align-items: center"><div style="width: 16px; height: 52px; border-radius: 5px; background: {ch["color"]}; flex: none"></div>'
                   f'<div style="display: flex; flex-direction: column; gap: 3px"><h2 style="margin: 0; {FONT_D}; font-size: 32px; font-weight: 700">Chapter {ci+1} · {ch["name"]}</h2>'
                   f'<p style="margin: 0; font-size: 15px; line-height: 1.45; color: #3A3F4E; max-width: 1000px">{ch["blurb"]}</p></div></div>'
                   f'<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 22px">{cards}</div></section>')
    return "".join(out)


HEAD = '''<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&amp;family=Inter:wght@400;500;600&amp;display=swap" rel="stylesheet">
<style>
body{margin:0}
__CSS__
</style>'''.replace("__CSS__", CSS)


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


def page(kicker, title, intro, body, height):
    return f'''<div style="width: {W}px; min-height: {height}px; box-sizing: border-box; padding: 72px 88px; background: #F3ECDF; color: #1E2230; font-family: Inter, sans-serif; display: flex; flex-direction: column; gap: 52px">
<header style="display: flex; flex-direction: column; gap: 12px">
<p style="margin: 0; font-size: 14px; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; color: #9A3517">{kicker}</p>
<h1 style="margin: 0; {FONT_D}; font-size: 64px; line-height: 1.02; font-weight: 800; letter-spacing: -0.02em">{title}</h1>
<p style="margin: 0; font-size: 18px; line-height: 1.6; max-width: 1040px; color: #3A3F4E">{intro}</p>
</header>
{body}
</div>'''


def overview_page(height):
    body = f'''
<section style="background: #2B3A67; border-radius: 18px; padding: 30px 32px 32px; display: flex; flex-direction: column; gap: 18px">
<p style="margin: 0; font-size: 14px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: #E9C98A">All {TOTAL} in play order (the pictures here are still: the next four boards move)</p>
<div style="background: #F3ECDF; border-radius: 12px; padding: 22px; display: flex; flex-direction: column; gap: 20px">
{overview()}
</div>
</section>

<section style="display: flex; flex-direction: column; gap: 20px">
<h2 style="margin: 0; {FONT_D}; font-size: 34px; font-weight: 700">The map rule: a new map every {STAGES_PER_MAP} stages</h2>
<div style="display: flex; gap: 12px; align-items: stretch">{rule_chips()}</div>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px">
<section style="background: #FFFDF8; border-radius: 18px; padding: 30px; display: flex; flex-direction: column; gap: 12px">
<h2 style="margin: 0; {FONT_D}; font-size: 28px; font-weight: 700">How the map is picked</h2>
<ul style="margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 8px; font-size: 15px; line-height: 1.5">
<li>Map number = (stage − 1) ÷ {STAGES_PER_MAP}, rounded down, then wrapped over the {TOTAL} maps, plus 1.</li>
<li>Fixed order, never shuffled: the player always meets the maps in the sequence shown here.</li>
<li>After map {TOTAL} (stages {(TOTAL-1)*10+1}–{TOTAL*10}) it starts again at map 1, and so on forever.</li>
<li>The stage file no longer names a backdrop. Gameplay rules (ice, water, moving gears) stay in the stage file, so a look and a mechanic can pair freely.</li>
<li>Reaching a new map is a moment: the old backdrop slides away and the new one drifts in.</li>
</ul>
</section>
<section style="background: #FFFDF8; border-radius: 18px; padding: 30px; display: flex; flex-direction: column; gap: 12px">
<h2 style="margin: 0; {FONT_D}; font-size: 28px; font-weight: 700">Readability rules</h2>
<ul style="margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 8px; font-size: 15px; line-height: 1.5">
<li>Backdrops stay low-contrast and muted; the strongest values and saturation belong to the figures.</li>
<li>The playfield, from y 150 to the table at y 980, holds no solid dark shape and no bright small detail.</li>
<li>Bright warm gold is only the wind-up glint. Backdrops use a duller brass and soft glows, so the glint is always the warmest thing on screen.</li>
<li>Night, cave and deep-sea scenes are lifted to mid-tone, with a pool of light under the cast so teal and red keep their edge.</li>
<li>Every map is original cut-paper art: no real flags, logos or brands, only generic landmarks.</li>
</ul>
</section>
</div>
</section>

<section style="display: flex; flex-direction: column; gap: 20px">
<h2 style="margin: 0; {FONT_D}; font-size: 34px; font-weight: 700">How a backdrop is built</h2>
<div style="display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 14px">
{layer_strip()}
</div>
<section style="background: #FFFDF8; border-radius: 18px; padding: 30px; display: flex; flex-direction: column; gap: 12px">
<h2 style="margin: 0; {FONT_D}; font-size: 28px; font-weight: 700">Build notes</h2>
<ul style="margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 8px; font-size: 15px; line-height: 1.5">
<li>Each backdrop is three cards (sky, far, near) exported as SVG at 2×, like the character parts. Motion lives on the far and near cards only and never touches the playfield.</li>
<li>Motion is ambient and loops forever: turning gears, falling snow, swaying lamps, twinkling lights, sliding waves. It freezes when the player turns on Reduce motion.</li>
<li>The tabletop is shared by all {TOTAL} and is the stage set the placeholder surface will be replaced with. There are no curtains: the backdrop runs edge to edge.</li>
<li>Gameplay never depends on the picture: platforms and crates are drawn on top by the stage.</li>
</ul>
</section>
</section>

<section style="background: #FFFDF8; border-radius: 18px; padding: 30px; display: flex; flex-direction: column; gap: 10px">
<h2 style="margin: 0; {FONT_D}; font-size: 28px; font-weight: 700">To approve</h2>
<p style="margin: 0; font-size: 16px; line-height: 1.6; max-width: 1000px">Tell me the numbers to keep, redo or swap (for example "keep 1–30, redo 37, swap 52 for something icy"). The next four boards show every map large and moving. Once approved I export each backdrop as three layers into <strong>assets/sprites/backdrops/</strong>, add the map rule to the stage loader, and wire the maps in.</p>
</section>'''
    return page("Board 8 · draft for review", f"Backgrounds: {TOTAL} painted card backdrops",
                f"Twelve chapters of five maps. A new map every {STAGES_PER_MAP} stages, always in this order; after map {TOTAL} the order starts again at map 1. Every picture is drawn at the game's 1920 × 1080 with the real cast on it (you on the perch, a peg archer on a crate stack, a training dummy on the table), so you can judge whether the figures still read.",
                body, height)


def detail_page(name, lo, hi, ci_list, height):
    body = detail_sections(ci_list)
    return page(f"Board 8{'abcd'[int(name[-1]) - 1]} · maps {lo}–{hi}", f"Maps {lo}–{hi}",
                "Each map loops its motion quietly behind the action. Stage ranges are for the first pass through the maps.", body, height)


boards = {}
boards["Backdrops"] = (overview_page(HEIGHTS["Backdrops"]), "8 · Backgrounds: overview and rules", "Nockdown backgrounds overview")
groups = [(1, [0, 1, 2]), (2, [3, 4, 5]), (3, [6, 7, 8]), (4, [9, 10, 11])]
for idx, cis in groups:
    nums = [n for n, c, _ in NUMBERED if c in cis]
    if not nums:
        continue
    lo, hi = min(nums), max(nums)
    name = f"Backdrops{idx}"
    boards[name] = (detail_page(name, lo, hi, cis, HEIGHTS[name]),
                    f"8{'abcd'[idx-1]} · Backgrounds: maps {lo}–{hi}", f"Nockdown backgrounds {lo} to {hi}")

(OUT / "project").mkdir(parents=True, exist_ok=True)
meta = {}
for name, (inner, title, doc_title) in boards.items():
    (OUT / "project" / f"{name}.dc.html").write_text(wrap(inner, doc_title, HEIGHTS[name]))
    (OUT / f"preview_{name}.html").write_text(f'<!doctype html><html><head><meta charset="utf-8">{HEAD}</head><body>{inner}</body></html>')
    meta[name] = {"title": title, "h": HEIGHTS[name]}
(OUT / "boards.json").write_text(json.dumps(meta, indent=2))
print("ok", {k: (OUT / "project" / f"{k}.dc.html").stat().st_size for k in boards}, "maps:", TOTAL)
