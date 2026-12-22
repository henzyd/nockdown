"""The ordered catalog of backdrops: 12 chapters x 5 maps = 60. Map n dresses levels
(n-1)*10+1 .. n*10 and the order wraps: level 601 uses map 1 again (docs: Board 8)."""
import importlib

from backdrops import REGIONS, MOTION

STAGES_PER_MAP = 10
MODULES = ("backdrops_a", "backdrops_b", "backdrops_c", "backdrops_d")

# New chapters, in play order after the five original regions: (key prefix, name, chip colour, blurb)
NEW_CHAPTERS = [
    ("y", "City", "#8A7FA0", "Rooftops, squares, canals, windmills and a castle: the old world as a stack of painted cards."),
    ("n", "Countries", "#C08A5E", "Famous places as toy-theatre sets: pyramids, blossom and a mountain, alps, savanna, island. Generic landmarks only, no flags or logos."),
    ("f", "Forest", "#7FA583", "Mist, maples, mushrooms, birch and treehouses. Greens stay soft so teal and red still pop."),
    ("j", "Jungle", "#6F9A78", "Waterfalls, temple ruins, canopy, swamp and bamboo in moss and sage, never deep green."),
    ("v", "Volcano", "#B07A66", "Ash, lava and embers in muted rose and brown. No hot yellow: that colour belongs to the archer's glint."),
    ("d", "Deep", "#7FB2B8", "A toy aquarium: light aqua and sand, reefs, wrecks, crystals and glowing depths."),
    ("z", "Dreamland", "#B898BC", "Cloud castles, floating isles, the moon, a ringed planet and a candy world."),
]


def _extras():
    out = {}
    for name in MODULES:
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError:
            continue
        for key, mname, note, motion, fn, pool in mod.MAPS:
            out[key] = (key, mname, note, motion, fn, pool)
    return out


def chapters():
    """List of dicts: name, color, blurb, maps [(key, name, note, motion, fn, pool)]."""
    extras = _extras()
    out = []
    for rname, color, blurb, items in REGIONS:
        maps = [(key, name, note, MOTION[key], fn, pool) for key, name, stages, note, fn, pool in items]
        prefix = items[0][0][0]
        if prefix + "5" in extras:
            maps.append(extras[prefix + "5"])
        out.append({"name": rname, "color": color, "blurb": blurb, "maps": maps})
    for prefix, name, color, blurb in NEW_CHAPTERS:
        maps = [extras[k] for k in sorted(extras) if k[0] == prefix and k[1:].isdigit()]
        out.append({"name": name, "color": color, "blurb": blurb, "maps": maps})
    return out


def stage_range(number):
    """Levels covered by map `number` (1-based) on its first pass."""
    return (number - 1) * STAGES_PER_MAP + 1, number * STAGES_PER_MAP
