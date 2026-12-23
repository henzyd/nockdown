"""Writes docs/ARROWHEADS.md from tools/art/arrowheads.py (the single source
for arrowhead specs). Usage: python3 -I tools/art/write_arrowheads_doc.py"""
import sys, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from arrowheads import HEADS, MOTION, STATUSES

ROOT = HERE.parent.parent
IMPLEMENTED = {"blunt", "broadhead", "hook_line", "splitter", "spring", "tack", "mallet", "feather", "saw", "drill", "ink", "balloon", "bolas", "magnet", "popper", "anchor"}

def fmt_after(m):
    if not m["after"]:
        return "none"
    out = []
    for sid, secs in m["after"]:
        name = STATUSES[sid][0]
        out.append(f"{name} {secs:g} s" if secs else f"{name} (until used up)" if sid in ("inked", "flinch") else f"{name} (rest of stage)")
    return ", then ".join(out)

rows = [("Blunt", "blunt", 0, -1, "start")] + [(h[0], h[1], h[2], h[3], h[4]) for h in HEADS]
lines = []
lines.append("| Arrowhead | Price | Uses a stage | In the store from | Launch | Hit | After-effect | In game |")
lines.append("|---|---|---|---|---|---|---|---|")
for name, hid, cost, uses, region in rows:
    m = MOTION[hid]
    price = "always carried" if hid == "blunt" else ("free" if cost == 0 else f"{cost} coins")
    u = "unlimited" if uses < 0 else str(uses)
    sold = "start" if cost == 0 else region
    lines.append(f"| **{name}** (`{hid}`) | {price} | {u} | {sold} | {m['launch']} | {m['hit']} | {m['after_text']} | {'yes' if hid in IMPLEMENTED else 'designed'} |")
heads_table = "\n".join(lines)

slines = ["| Status | What the player sees | Numbers | Caused by |", "|---|---|---|---|"]
for sid, (name, sees, nums, _c) in STATUSES.items():
    by = [n for n, hid, *_ in rows if any(s == sid for s, _ in MOTION[hid]["after"])]
    slines.append(f"| **{name}** (`{sid}`) | {sees} | {nums} | {', '.join(by)} |")
status_table = "\n".join(slines)

doc = f"""# Arrowheads

The spec for every arrowhead in Nockdown: what it costs, how many uses it has per stage,
and what its **launch**, **hit** and **after-effect** look like and do. The designs, effects
and animations on the canvas page were **approved on 2026-12-22**. Decisions: Blunt is always carried; the player picks **three specials**
before each stage; **15 specials**, of which Broadhead, Hook-line and Splitter are free and
the other twelve are bought in the store with **coins earned by playing**, never with real
money or tickets (CLAUDE.md fair-play rule). Uses refill every stage.

The visual version, with every launch, hit and after-effect animated, is the
**Special arrows** page of the [design canvas](https://claude.ai/artifact/AKMW4wAq8Ffq9z8oxXee6a#page-arrows).

> The two tables below are generated. Don't edit them here: change
> `tools/art/arrowheads.py` and run `python3 -I tools/art/write_arrowheads_doc.py`.

## The arrowheads

{heads_table}

Prices and unlock levels come from the progression store, `data/progression/specials.json`
(chosen 2026-12-22): a new special reaches the store every 5 levels, from level 5 to 60.
`tools/art/arrowheads.py` reads them from there, so change prices in that file only.

## Statuses

After-effects are built from a small shared set of statuses, so enemies react the same way
whichever arrow caused it. Base archer timing for comparison: wind-up 0.6 s, 4 s between
shots (`data/config/enemies.tres`).

{status_table}

Rules for statuses:

- A status shows on the figure (icon or pose) for as long as it lasts, so the player can
  read it at a glance; the HUD never has to explain it.
- The same status from a second hit refreshes its time; it doesn't stack.
- Stunned and Pinned cancel an archer's wind-up (it needs a full wind-up again).
- Statuses never affect the player. Bosses may resist some (to be set per boss).
- Out of the stage beats every status: a figure knocked off is out, whatever else is on it.

## Each one has three animations

| Moment | What it shows | Length |
|---|---|---|
| Launch | How the arrow leaves the bow and flies: its trail, spin or special path | the flight |
| Hit | The impact on the target: the reaction that tells you what this head does | ≤ 0.5 s |
| After-effect | The status, looping on the figure while it lasts (slowed figures move and wind up visibly slower) | the status time |

Animation is done in Godot with `AnimationPlayer`/tweens on the peg-figure parts
(`PegFigureArt`), CPU particles (`Fx`) and the sound bank (`data/config/sounds.tres`).
Each arrowhead gets its own launch sound and hit sound cue.

## How to change an arrowhead

| To change | Edit | Then |
|---|---|---|
| Price or unlock level | `data/progression/specials.json` | Regenerate this file, `arrowheads.tres` and the canvas boards (commands below) |
| Name, uses, launch/hit/after text, statuses | `tools/art/arrowheads.py` | `python3 -I tools/art/write_arrowheads_doc.py`, and rebuild the canvas page with `python3 -I tools/art/build_arrow_board.py` and `tools/art/build_arrow_motion.py` |
| Numbers used in play (uses, weight, bite) | `data/config/arrowheads.tres` | Keep it equal to the spec above; run the GUT tests |
| Status numbers in play | `data/config/enemies.tres` (statuses section, when statuses are built) | Update `STATUSES` in `arrowheads.py` to match |
| Icon art | `ICONS` in `tools/art/arrowheads.py` | Re-export the selector and store icons |
| Behaviour code | `src/gameplay/` (arrow and enemy views, `Quiver`, statuses model) | Add or update tests in `tests/` |

Adding a new arrowhead: add it to `HEADS`, `MOTION` and `ICONS` in
`tools/art/arrowheads.py`, give it an icon and three animations on the canvas page,
regenerate this file, then implement it with tests. Keep each special's job distinct: a new
head should counter something no other head counters.

## In the game today

All sixteen arrowheads and all twelve statuses are built (2026-12-22):

| Piece | Where |
|---|---|
| Numbers per head (weight, bite, gravity, speed, behaviour, statuses) | `data/config/arrowheads.tres`, generated by `python3 -I tools/art/write_arrowheads_tres.py` from `tools/art/arrowheads.py` |
| Status numbers | `data/config/statuses.tres` (`StatusConfig`) |
| In-flight behaviour, launch trails, splitting, bouncing, boring through | `src/gameplay/view/arrow.gd` |
| What a head does on a hit (hook, cut, magnet, burst, wrap, heavy, statuses) | `src/gameplay/arrow_effects.gd` |
| Statuses rules | `src/gameplay/model/status_effects.gd`; enemies use them in `peg_enemy.gd`, `archer_enemy.gd`, `runner_enemy.gd` |
| How statuses look on a figure | `src/gameplay/view/status_draw.gd` |
| Sounds | cues in `data/config/sounds.tres` (`spring_boing`, `hook_bite`, `saw_cut`, `magnet_clang`, `popper_pop`, ...) |
| Loadout picker (which three a level carries) | Rules: `src/meta/loadout_model.gd`, `PlayerBuild.equip_at` / `set_loadout`. Screen: `src/ui/components/loadout_picker.gd` and `loadout_tile.gd`, in the level briefing |
| Tests | `tests/unit/test_status_effects.gd`, `tests/integration/test_special_arrows.gd`, `tests/unit/test_loadout_model.gd`, `tests/integration/test_loadout_picker.gd` |

## Choosing what to carry

The level briefing has the loadout picker on its right: Blunt plus three slots, then every
special as a tile. A teal tick marks a head that counters something in the level. Tap a slot,
then an owned head to carry it there; a second tap on a slot you chose takes its head out.
**Suggest** carries the three owned heads that counter the most of the level. A head on sale
opens the shop's Arrows tab; a locked one says the level it reaches the shop. The choice is
saved with the build, and the level refills its quiver from it on **Start**.

Levels 1–5 are teaching levels: their files name the heads they hand out (Blunt only in
levels 1–4, Blunt and Broadhead in level 5, which teaches it), and the picker shows them
read-only. Picking starts at level 6, where a new player carries the three free heads
(Broadhead, Hook-line, Splitter). To try any heads on any level:
`godot --path . -- --stage=w01_s005 --arrows=hook_line,tack,popper`.
"""
(ROOT / "docs" / "ARROWHEADS.md").write_text(doc)
print("wrote docs/ARROWHEADS.md", len(doc))
