"""The eight purchasable heroes: the approved player peg figure with a different hat or accessory
each (the coat stays teal: you are always teal). Used by build_progression_boards.py for the
design canvas; export to game parts later, like characters.py."""
from characters import *

STEEL_L = "#B9BCC6"; LEATHER = "#8A5A33"; LEATHER_D = "#5E3A1C"; OLIVE = "#8A7A45"; CHARCOAL = "#4C505C"

def _plume(color):
    return f'<path d="M2 -126 Q-8 -142 8 -150 Q3 -138 8 -124 Z" fill="{color}" stroke="{darken(color,.4)}" stroke-width="1.5" stroke-linejoin="round"/>'

def hat_pip():
    return player_parts("x")[1]["hat"]

def hat_rook():
    return (f'<path d="M-18 -104 Q-19 -130 0 -130 Q19 -130 18 -104 Z" fill="{STEEL_L}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<rect x="-20" y="-108" width="40" height="6" rx="2" fill="{BRASS}" stroke="{darken(BRASS,.4)}" stroke-width="1.5"/>'
            f'<rect x="9" y="-106" width="5" height="18" rx="2" fill="{STEEL_L}" stroke="{INK}" stroke-width="1.8"/>' + _plume(TEAL))

def hat_juniper():
    return (f'<ellipse cx="0" cy="-106" rx="30" ry="6" fill="{OLIVE}" stroke="{darken(OLIVE,.45)}" stroke-width="2.5"/>'
            f'<path d="M-14 -107 Q-13 -126 1 -126 Q15 -126 14 -107 Z" fill="{OLIVE}" stroke="{darken(OLIVE,.45)}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<path d="M-12 -112 H13" stroke="{darken(OLIVE,.4)}" stroke-width="4"/>'
            f'<path d="M-6 -118 Q-34 -140 -44 -116 Q-30 -124 -10 -112 Z" fill="{PAPER}" stroke="{STEEL}" stroke-width="1.5"/>')

def hat_wing():
    return (f'<path d="M-18 -101 Q-20 -127 0 -127 Q20 -127 18 -101 Q10 -108 0 -108 Q-10 -108 -18 -101 Z" fill="{LEATHER}" stroke="{LEATHER_D}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<path d="M-17 -108 H17" stroke="{LEATHER_D}" stroke-width="3"/>'
            f'<circle cx="-5" cy="-114" r="7" fill="#D9E8EA" stroke="{STEEL}" stroke-width="3"/><circle cx="9" cy="-114" r="7" fill="#D9E8EA" stroke="{STEEL}" stroke-width="3"/>'
            f'<path d="M2 -114 H2" stroke="{STEEL}" stroke-width="3"/><path d="M-12 -114 Q-18 -112 -18 -104 M16 -114 Q19 -110 18 -104" fill="none" stroke="{LEATHER_D}" stroke-width="2.5"/>')

def hat_anvil():
    return (f'<path d="M-18 -104 Q-14 -119 4 -118 Q22 -117 22 -105 Z" fill="{CHARCOAL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<path d="M14 -105 H27 Q27 -102 22 -102 H14 Z" fill="{INK}"/>')

def hat_bell():
    return (f'<path d="M-17 -104 Q-18 -118 -8 -124 Q-26 -138 -38 -122 Q-28 -126 -22 -118 Q-26 -112 -17 -104 Z" fill="{TEAL_DARK}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="M17 -104 Q18 -118 8 -124 Q26 -142 40 -128 Q30 -128 24 -120 Q28 -112 17 -104 Z" fill="{TEAL}" stroke="{TEAL_DARK}" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="M-18 -104 H18 Q16 -112 0 -112 Q-16 -112 -18 -104 Z" fill="{BRASS}" stroke="{darken(BRASS,.4)}" stroke-width="1.5"/>'
            f'<circle cx="-38" cy="-121" r="5" fill="{BRASS}" stroke="{darken(BRASS,.4)}" stroke-width="1.5"/><circle cx="40" cy="-127" r="5" fill="{BRASS}" stroke="{darken(BRASS,.4)}" stroke-width="1.5"/>')

def hat_marquis():
    return (f'<ellipse cx="0" cy="-105" rx="25" ry="5" fill="{INK}"/>'
            f'<rect x="-14" y="-138" width="28" height="34" rx="3" fill="{INK}"/>'
            f'<rect x="-14" y="-114" width="28" height="7" fill="{BRASS}" stroke="{darken(BRASS,.4)}" stroke-width="1"/>'
            f'<circle cx="10" cy="-100" r="6.5" fill="none" stroke="{BRASS}" stroke-width="2"/><path d="M14 -95 Q20 -80 14 -68" fill="none" stroke="{BRASS}" stroke-width="1.2"/>')

def hat_starling():
    return (f'<path d="M-16 -104 L-16 -123 L-8 -114 L0 -128 L8 -114 L16 -123 L16 -104 Z" fill="{BRASS}" stroke="{darken(BRASS,.4)}" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="M0 -123 L2 -118 L7 -118 L3 -115 L5 -110 L0 -113 L-5 -110 L-3 -115 L-7 -118 L-2 -118 Z" fill="{PAPER}" stroke="{darken(BRASS,.4)}" stroke-width="1"/>'
            f'<circle cx="-12" cy="-109" r="2" fill="{RED}" opacity="0.8"/><circle cx="12" cy="-109" r="2" fill="{TEAL_DARK}"/>')

APRON = (f'<path d="M-13 -62 H13 L15 -16 H-15 Z" fill="{LEATHER}" stroke="{LEATHER_D}" stroke-width="2" stroke-linejoin="round"/>'
         f'<path d="M-9 -62 L-5 -76 M9 -62 L5 -76" stroke="{LEATHER_D}" stroke-width="2.5"/>')
SCARF = f'<path d="M-14 -78 Q0 -70 14 -78 L18 -66 Q0 -60 -16 -66 Z" fill="{BRASS}" stroke="{darken(BRASS,.4)}" stroke-width="1.5"/>'

HEROES = [
    ("pip", hat_pip, ""), ("rook", hat_rook, ""), ("juniper", hat_juniper, ""), ("wing", hat_wing, SCARF),
    ("anvil", hat_anvil, APRON), ("bell", hat_bell, ""), ("marquis", hat_marquis, ""), ("starling", hat_starling, ""),
]

def hero(prefix, key):
    """(Fig, svg group) for one hero, facing right, in figure space."""
    maker, extra = next((h[1], h[2]) for h in HEROES if h[0] == key)
    f, parts = player_parts(prefix + key)
    parts["hat"] = maker()
    order = ["quiver", "base", "body"]
    body = "".join(parts[k] for k in order) + extra + parts["head"] + parts["hat"] + parts["arm_bow"]
    return f, body
