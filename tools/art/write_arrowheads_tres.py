"""Writes data/config/arrowheads.tres from tools/art/arrowheads.py.
Usage: python3 -I tools/art/write_arrowheads_tres.py"""
import sys, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from arrowheads import HEADS, MOTION, PHYSICS, PREVIEW_FULL, HEAD_COLORS

ROOT = HERE.parent.parent
rows = [("Blunt", "blunt", 0, -1, "Workshop", "Big shove", "")] + [tuple(h) for h in HEADS]

def color(hexc):
    r, g, b = (int(hexc[i:i+2], 16) / 255 for i in (1, 3, 5))
    return f"Color({r:.3f}, {g:.3f}, {b:.3f}, 1)"

def blurb(hid):
    if hid == "blunt":
        return "Big shove"
    return next(h[5] for h in HEADS if h[1] == hid)

out = ['[gd_resource type="Resource" script_class="ArrowheadSet" load_steps=%d format=3]' % (len(rows) + 3), "",
       '[ext_resource type="Script" path="res://src/gameplay/config/arrowhead_spec.gd" id="1_spec"]',
       '[ext_resource type="Script" path="res://src/gameplay/config/arrowhead_set.gd" id="2_set"]', ""]
for name, hid, cost, uses, region, *_ in rows:
    w, bite, grav, speed, beh, power, radius, statuses = PHYSICS[hid]
    st = ", ".join(f'&"{k}": {float(v)}' for k, v in statuses.items())
    out += [f'[sub_resource type="Resource" id="Resource_{hid}"]', 'script = ExtResource("1_spec")',
            f'id = &"{hid}"', f'display_name = "{name}"', f'uses_per_stage = {uses}', f'price_coins = {cost}',
            f'mass_multiplier = {w}', f'bite_multiplier = {bite}', f'gravity_multiplier = {grav}', f'speed_multiplier = {speed}',
            f'preview_full = {"true" if hid in PREVIEW_FULL else "false"}', f'behaviour = &"{beh}"',
            f'effect_power = {float(power)}', f'effect_radius = {float(radius)}',
            f'statuses = Dictionary[StringName, float]({{{st}}})',
            f'head_color = {color(HEAD_COLORS[hid])}', f'blurb = "{blurb(hid)}"', ""]
ids = ", ".join(f'SubResource("Resource_{r[1]}")' for r in rows)
out += ["[resource]", 'script = ExtResource("2_set")',
        f'arrowheads = Array[ExtResource("1_spec")]([{ids}])',
        'default_loadout = Array[StringName]([&"blunt", &"broadhead", &"hook_line", &"splitter"])', ""]
(ROOT / "data" / "config" / "arrowheads.tres").write_text("\n".join(out))
print("wrote data/config/arrowheads.tres with", len(rows), "arrowheads")
