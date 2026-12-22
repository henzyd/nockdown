"""Nockdown special arrowheads: data and icon drawings for the design board
(and later the selector and store). Icons: a walnut shaft from the left, the
head on the right, in a 120 x 60 box."""

INK = "#1E2230"; WALNUT = "#6B4226"; MAPLE = "#C98A4B"; RED = "#C8401F"; TEAL = "#17706E"
BRASS = "#D9A441"; BRASS_DARK = "#8A6420"; STEEL = "#8C8F99"; STEEL_DARK = "#555A66"
PAPER = "#FFFDF8"; NIGHT = "#2B3A67"

def shaft(x1=78):
    return (f'<line x1="8" y1="30" x2="{x1}" y2="30" stroke="{WALNUT}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M6 22 L18 30 L6 38 Z" fill="{PAPER}" stroke="{WALNUT}" stroke-width="1.5"/>')

def blade(points, fill, edge):
    return f'<path d="{points}" fill="{fill}" stroke="{edge}" stroke-width="2" stroke-linejoin="round"/>'

ICONS = {
 "blunt": lambda: shaft(80) + f'<circle cx="88" cy="30" r="11" fill="{INK}"/>',
 "broadhead": lambda: shaft() + blade("M76 16 L112 30 L76 44 L82 30 Z", RED, "#8E2A12"),
 "hook_line": lambda: shaft(80) + f'<path d="M80 30 H98 Q110 30 110 20 Q110 10 100 12" fill="none" stroke="{BRASS}" stroke-width="5" stroke-linecap="round"/>'
     + f'<path d="M22 30 q6 -10 12 0 q6 10 12 0 q6 -10 12 0" fill="none" stroke="{MAPLE}" stroke-width="2.5"/>',
 "splitter": lambda: f'<line x1="8" y1="30" x2="64" y2="30" stroke="{WALNUT}" stroke-width="5" stroke-linecap="round"/><path d="M6 22 L18 30 L6 38 Z" fill="{PAPER}" stroke="{WALNUT}" stroke-width="1.5"/>'
     + "".join(f'<line x1="64" y1="30" x2="96" y2="{30+d}" stroke="{WALNUT}" stroke-width="3.5"/>' + blade(f"M94 {30+d-6} L110 {30+d*1.15} L94 {30+d+6} Z", TEAL, "#0D4D4B") for d in (-16, 0, 16)),
 "spring": lambda: shaft(72) + f'<path d="M72 30 l4 -10 l6 20 l6 -20 l6 20 l6 -20 l4 10" fill="none" stroke="{BRASS}" stroke-width="3.5" stroke-linejoin="round"/>' + f'<circle cx="108" cy="30" r="5" fill="{BRASS}" stroke="{BRASS_DARK}" stroke-width="1.5"/>',
 "tack": lambda: shaft(84) + f'<line x1="96" y1="30" x2="114" y2="30" stroke="{STEEL_DARK}" stroke-width="3"/>' + f'<ellipse cx="90" cy="30" rx="6" ry="16" fill="{BRASS}" stroke="{BRASS_DARK}" stroke-width="2"/>',
 "mallet": lambda: shaft(82) + f'<rect x="84" y="12" width="28" height="36" rx="7" fill="{MAPLE}" stroke="{WALNUT}" stroke-width="2.5"/>' + f'<path d="M90 12 V48 M106 12 V48" stroke="{WALNUT}" stroke-width="1.5" opacity="0.6"/>',
 "drill": lambda: shaft(76) + blade("M76 18 L114 30 L76 42 Z", STEEL, STEEL_DARK) + f'<path d="M80 22 L88 40 M88 21 L96 38 M96 24 L103 35" stroke="{STEEL_DARK}" stroke-width="2"/>',
 "saw": lambda: shaft(80) + f'<path d="M80 12 A18 18 0 0 1 80 48 Z" fill="{STEEL}" stroke="{STEEL_DARK}" stroke-width="2"/>'
     + "".join(f'<path d="M{80+17*__import__("math").cos(a)} {30+17*__import__("math").sin(a)} l{5*__import__("math").cos(a+0.6)} {5*__import__("math").sin(a+0.6)}" stroke="{STEEL_DARK}" stroke-width="3" stroke-linecap="round"/>' for a in (-1.2, -0.6, 0, 0.6, 1.2)),
 "balloon": lambda: shaft(88) + blade("M86 24 L100 30 L86 36 Z", INK, INK) + f'<path d="M70 30 Q66 16 74 10" fill="none" stroke="{INK}" stroke-width="1.5"/>' + f'<ellipse cx="78" cy="2" rx="12" ry="14" fill="{NIGHT}" stroke="#1A2444" stroke-width="2" transform="translate(0 4)"/>' + f'<ellipse cx="74" cy="0" rx="3" ry="5" fill="{PAPER}" opacity="0.5"/>',
 "magnet": lambda: shaft(78) + f'<path d="M80 14 H96 A16 16 0 0 1 96 46 H80 V38 H96 A8 8 0 0 0 96 22 H80 Z" fill="{RED}" stroke="#8E2A12" stroke-width="2" transform="translate(4 0)"/>' + f'<rect x="84" y="14" width="8" height="8" fill="{STEEL}"/><rect x="84" y="38" width="8" height="8" fill="{STEEL}"/>',
 "popper": lambda: shaft(76) + blade("M76 30 L110 14 L110 46 Z", BRASS, BRASS_DARK) + f'<path d="M110 14 L110 46" stroke="{RED}" stroke-width="4"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{c}"/>' for x, y, c in [(116, 12, RED), (118, 30, TEAL), (115, 48, BRASS_DARK), (113, 22, NIGHT)]),
 "ink": lambda: shaft(78) + f'<path d="M80 30 C88 18 98 14 112 30 C98 46 88 42 80 30 Z" fill="{NIGHT}" stroke="#1A2444" stroke-width="2"/>' + f'<circle cx="104" cy="42" r="3" fill="{NIGHT}"/><circle cx="110" cy="46" r="2" fill="{NIGHT}"/>',
 "feather": lambda: shaft(70) + f'<path d="M70 30 C82 10 104 12 114 22 C104 26 92 30 70 30 Z M70 30 C84 42 102 42 112 36 C100 34 90 32 70 30 Z" fill="{PAPER}" stroke="{STEEL_DARK}" stroke-width="1.5"/>' + f'<line x1="70" y1="30" x2="112" y2="28" stroke="{STEEL_DARK}" stroke-width="1.2"/>',
 "bolas": lambda: shaft(70) + f'<path d="M70 30 Q90 6 104 14 M70 30 Q90 54 104 46" fill="none" stroke="{MAPLE}" stroke-width="2.5"/>' + f'<circle cx="106" cy="14" r="8" fill="{STEEL}" stroke="{STEEL_DARK}" stroke-width="2"/><circle cx="106" cy="46" r="8" fill="{STEEL}" stroke="{STEEL_DARK}" stroke-width="2"/>',
 "anchor": lambda: shaft(78) + f'<path d="M80 22 H100 Q114 22 114 30 Q114 38 100 38 H80 Z" fill="{STEEL_DARK}" stroke="{INK}" stroke-width="2"/>' + f'<circle cx="86" cy="30" r="3" fill="{STEEL}"/>',
}

# name, id, cost (0 = free), uses per stage, region where it's first sold, what it does, best against
HEADS = [
 ("Broadhead", "broadhead", 0, 3, "Workshop", "Double damage, less shove.", "Archers you can't push off"),
 ("Hook-line", "hook_line", 0, 2, "Workshop", "Trails a line: the hit figure or crate is yanked toward you.", "Anything near an edge"),
 ("Splitter", "splitter", 0, 2, "Workshop", "Splits into three at the top of its arc.", "Groups and tall stacks"),
 ("Spring", "spring", 200, 3, "Workshop", "Bounces once off any surface, keeping its speed.", "Targets behind cover"),
 ("Tack", "tack", 250, 2, "Workshop", "Pins what it hits for 4 s: no shooting, no walking.", "Archers mid wind-up, runners"),
 ("Mallet", "mallet", 300, 2, "Paper harbour", "Triple shove, no damage.", "Shield bearers, heavy stacks"),
 ("Feather", "feather", 350, 3, "Paper harbour", "Floats slowly; the preview shows the whole flight.", "Pinpoint lobs"),
 ("Saw", "saw", 400, 3, "Paper harbour", "Breaks any wooden crate or plank in one hit; cuts ropes.", "Rope bridges, crate towers"),
 ("Drill", "drill", 450, 2, "Clockwork tower", "Bores through the first thing it hits and flies on.", "Enemies lined up behind cover"),
 ("Ink", "ink", 500, 2, "Clockwork tower", "The hit enemy's next two shots fly wild.", "Lobbers, archers"),
 ("Balloon", "balloon", 550, 2, "Clockwork tower", "Lifts the target for 3 s, then drops it where it drifted.", "Figures on high perches"),
 ("Bolas", "bolas", 600, 2, "Snow fair", "Wraps the legs: trips for 4 s, topples a moving figure.", "Runners, stilt walkers"),
 ("Magnet", "magnet", 700, 2, "Snow fair", "Pulls metal to the hit: rips shields away, drags iron crates.", "Shield bearers, iron crates"),
 ("Popper", "popper", 800, 1, "Moonlit stage", "Bursts on impact: a ring of shove around it, no damage.", "Crowded shelves"),
 ("Anchor", "anchor", 900, 2, "Moonlit stage", "Drops steeply at double weight and crushes down through stacks.", "Enemies under shelves"),
]

# Prices and unlock levels come from the progression store, the single source
# for them (data/progression/specials.json, decided 2026-12-22). The region
# column becomes "Level N" (the level at which the head reaches the store).
def _apply_store_prices():
    import json, pathlib
    path = pathlib.Path(__file__).resolve().parents[2] / "data" / "progression" / "specials.json"
    if not path.exists():
        return
    store = {s["id"]: s for s in json.loads(path.read_text())["specials"]}
    for i, h in enumerate(HEADS):
        s = store.get(h[1])
        if s is None:
            raise SystemExit(f"{h[1]} is missing from {path}")
        HEADS[i] = (h[0], h[1], int(s["price"]), h[3], f"level {int(s.get('unlock_level', 1))}", h[5], h[6])
    extra = set(store) - {h[1] for h in HEADS}
    if extra:
        raise SystemExit(f"specials.json has heads the spec doesn't: {sorted(extra)}")

_apply_store_prices()


def icon_svg(hid, w=120, h=60, label=""):
    aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'<svg {aria} viewBox="0 0 124 60" width="{w}" height="{h}" style="display: block; overflow: visible">{ICONS[hid]()}</svg>'

# ---------------------------------------------------------------------------
# Statuses: lasting effects on an enemy after a special arrow lands.
# Base archer timing (data/config/enemies.tres): wind-up 0.6 s, 4 s between shots.
# id: (name, what it does, numbers, colour)
STATUSES = {
 "slowed":   ("Slowed",   "Winds up and walks slower.", "Wind-up ×1.6 (0.6 → 1.0 s), time between shots ×1.6 (4 → 6.4 s), walking ×0.5", "#46679B"),
 "stunned":  ("Stunned",  "Can't shoot or walk; stars circle its head.", "No actions; an archer's wind-up is cancelled", "#7E5A12"),
 "pinned":   ("Pinned",   "Held fast where it stands.", "No shooting, no walking, can't be shoved off", WALNUT),
 "chipped":  ("Chipped",  "A crack shows; it takes more damage.", "Damage taken ×1.5", RED),
 "held":     ("Held",     "A taut line holds it toward you.", "Can't walk away; leans toward you", "#80522A"),
 "flinch":   ("Flinching","Its next shot comes late.", "Next shot delayed +1 s per hit", "#56616F"),
 "tickled":  ("Tickled",  "Laughing too hard to aim.", "Can't shoot", "#A8492E"),
 "inked":    ("Inked",    "Ink in its eyes: its next shots fly wild.", "Next 2 shots ±20° off target", NIGHT),
 "lifted":   ("Lifted",   "Floats up on a balloon, then drops.", "Rises ~120 px, drifts with the shove, can't act; falls when it pops", NIGHT),
 "tangled":  ("Tangled",  "Legs wrapped: no walking; a moving figure topples.", "No walking; a runner or moving figure falls over", "#80522A"),
 "disarmed": ("Disarmed", "Its shield is gone.", "No shield for the rest of the stage", STEEL_DARK),
 "squashed": ("Squashed", "Flattened by a heavy hit.", "Height ×0.7, walking ×0.5, wind-up ×1.3", STEEL_DARK),
}

# Per arrowhead: what the launch, the hit and the after-effect look like and do.
# after = list of (status id, seconds or None for 'rest of stage' / 'shots')
MOTION = {
 "blunt":     {"launch": "Plain arc; the wooden knob wobbles slightly.",
               "hit": "Woody knock and a big shove; chips fly back.",
               "after": [], "after_text": "None: the shove is the effect. Knock it off its perch."},
 "broadhead": {"launch": "Flat, fast arc with a thin red streak behind it.",
               "hit": "Deep thunk, the figure flashes and a crack opens.",
               "after": [("chipped", 6)], "after_text": "Chipped for 6 s: the next hits do 1.5× damage."},
 "hook_line": {"launch": "A line pays out behind the arrow from your bow.",
               "hit": "The hook bites, the line snaps taut and yanks the target toward you.",
               "after": [("held", 2)], "after_text": "Held for 2 s: it can't walk away while the line is taut."},
 "splitter":  {"launch": "At the top of its arc it bursts into three with a puff of teal feathers.",
               "hit": "Three small hits spread across the target.",
               "after": [("flinch", None)], "after_text": "Flinching: each hit delays its next shot by 1 s."},
 "spring":    {"launch": "The coil compresses and twangs as it leaves the bow.",
               "hit": "Boing: it bounces off the floor or wall, then strikes.",
               "after": [("slowed", 4)], "after_text": "Dizzy, so Slowed for 4 s: it attacks less often."},
 "tack":      {"launch": "A brass glint spins at the tip.",
               "hit": "Thock: the target is tacked to the surface behind it.",
               "after": [("pinned", 4), ("slowed", 2)], "after_text": "Pinned for 4 s, then Slowed for 2 s while it works loose."},
 "mallet":    {"launch": "Heavy and slow to turn; a lower, wobbling arc.",
               "hit": "Bonk: a huge shove, stars burst.",
               "after": [("stunned", 1.5), ("slowed", 3)], "after_text": "Stunned for 1.5 s, then Slowed for 3 s."},
 "feather":   {"launch": "Drifts gently, swaying; the aim preview shows the whole flight.",
               "hit": "A soft tickle; the target giggles.",
               "after": [("tickled", 3)], "after_text": "Tickled for 3 s: laughing too hard to shoot."},
 "saw":       {"launch": "The blade spins in flight.",
               "hit": "Cuts straight through a crate, plank or rope.",
               "after": [], "after_text": "Whatever stood on the cut piece loses its footing and falls."},
 "drill":     {"launch": "Spins along its length on a flatter, faster line.",
               "hit": "Bores through the first thing it hits and flies on.",
               "after": [("chipped", 4)], "after_text": "Leaves a hole: figures it passes through are Chipped for 4 s; crates lose one hit."},
 "ink":       {"launch": "A wobbling ink drop trails behind.",
               "hit": "Splat: ink across the target's eyes.",
               "after": [("inked", None)], "after_text": "Inked: its next 2 shots fly wild, 20° off."},
 "balloon":   {"launch": "A small balloon trails on a string.",
               "hit": "The balloon ties on and inflates.",
               "after": [("lifted", 3)], "after_text": "Lifted for 3 s, then the balloon pops and it drops where it drifted."},
 "bolas":     {"launch": "Two weights whirl around the shaft.",
               "hit": "The cord wraps the legs.",
               "after": [("tangled", 4)], "after_text": "Tangled for 4 s: no walking, and a moving figure topples."},
 "magnet":    {"launch": "Curves slightly toward nearby metal.",
               "hit": "Clang: a shield or helm is torn away to the arrow.",
               "after": [("disarmed", None)], "after_text": "Disarmed for the rest of the stage; iron crates are dragged instead."},
 "popper":    {"launch": "A fuse sparkles at the tip.",
               "hit": "Pop: a ring of confetti shoves everything within 160 px.",
               "after": [("slowed", 3)], "after_text": "Everyone in the ring is startled, so Slowed for 3 s."},
 "anchor":    {"launch": "Drops steeply at double weight.",
               "hit": "Crushes down through stacks and shelves.",
               "after": [("squashed", 5)], "after_text": "Squashed for 5 s: shorter, slower to walk and to wind up."},
}

# ---------------------------------------------------------------------------
# In-game numbers, exported to data/config/arrowheads.tres by
# tools/art/write_arrowheads_tres.py. weight/bite multiply CombatConfig.arrow_mass
# and EnemyConfig.arrow_bite; gravity/speed multiply the arrow's gravity and launch
# speed (the aim preview follows them). statuses: status id -> seconds (0 = until
# used up / rest of stage). power and radius are per-behaviour strengths.
PHYSICS = {
 #  id           weight bite  grav  speed behaviour  power  radius statuses
 "blunt":     (1.0,  1.0,  1.0,  1.0,  "",        0,     0,   {}),
 "broadhead": (0.6,  2.0,  1.0,  1.0,  "",        0,     0,   {"chipped": 6}),
 "hook_line": (0.8,  0.5,  1.0,  1.0,  "hook",    700,   0,   {"held": 2}),
 "splitter":  (0.6,  0.6,  1.0,  1.0,  "split",   9,     0,   {"flinch": 0}),
 "spring":    (1.0,  1.0,  1.0,  1.0,  "bounce",  1,     0,   {"slowed": 4}),
 "tack":      (0.7,  0.5,  1.0,  1.0,  "pin",     0,     0,   {"pinned": 4, "slowed": 6}),
 "mallet":    (3.0,  0.0,  1.25, 0.9,  "",        0,     0,   {"stunned": 1.5, "slowed": 4.5}),
 "feather":   (0.4,  0.3,  0.35, 0.65, "",        0,     0,   {"tickled": 3}),
 "saw":       (1.0,  1.0,  1.0,  1.0,  "cut",     0,     0,   {}),
 "drill":     (1.0,  1.2,  0.5,  1.1,  "pierce",  1,     0,   {"chipped": 4}),
 "ink":       (0.6,  0.5,  1.0,  1.0,  "",        0,     0,   {"inked": 0}),
 "balloon":   (0.6,  0.3,  1.0,  1.0,  "lift",    0,     0,   {"lifted": 3}),
 "bolas":     (0.8,  0.5,  1.0,  1.0,  "wrap",    0,     0,   {"tangled": 4}),
 "magnet":    (1.0,  0.5,  1.0,  1.0,  "magnet",  420,   0,   {"disarmed": 0}),
 "popper":    (0.6,  0.0,  1.0,  1.0,  "burst",   480,   160, {"slowed": 3}),
 "anchor":    (3.0,  1.5,  2.0,  1.0,  "heavy",   2,     0,   {"squashed": 5}),
}
PREVIEW_FULL = {"feather"}
HEAD_COLORS = {"blunt": "#1E2230", "broadhead": "#C8401F", "hook_line": "#D9A441", "splitter": "#17706E",
               "spring": "#D9A441", "tack": "#D9A441", "mallet": "#C98A4B", "feather": "#FFFDF8", "saw": "#8C8F99",
               "drill": "#8C8F99", "ink": "#2B3A67", "balloon": "#2B3A67", "bolas": "#8C8F99", "magnet": "#C8401F",
               "popper": "#D9A441", "anchor": "#555A66"}
