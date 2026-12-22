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

def icon_svg(hid, w=120, h=60, label=""):
    aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'<svg {aria} viewBox="0 0 124 60" width="{w}" height="{h}" style="display: block; overflow: visible">{ICONS[hid]()}</svg>'
