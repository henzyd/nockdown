# Arrowheads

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

| Arrowhead | Price | Uses a stage | In the store from | Launch | Hit | After-effect | In game |
|---|---|---|---|---|---|---|---|
| **Blunt** (`blunt`) | always carried | unlimited | start | Plain arc; the wooden knob wobbles slightly. | Woody knock and a big shove; chips fly back. | None: the shove is the effect. Knock it off its perch. | yes |
| **Broadhead** (`broadhead`) | free | 3 | start | Flat, fast arc with a thin red streak behind it. | Deep thunk, the figure flashes and a crack opens. | Chipped for 6 s: the next hits do 1.5× damage. | yes |
| **Hook-line** (`hook_line`) | free | 2 | start | A line pays out behind the arrow from your bow. | The hook bites, the line snaps taut and yanks the target toward you. | Held for 2 s: it can't walk away while the line is taut. | yes |
| **Splitter** (`splitter`) | free | 2 | start | At the top of its arc it bursts into three with a puff of teal feathers. | Three small hits spread across the target. | Flinching: each hit delays its next shot by 1 s. | yes |
| **Spring** (`spring`) | 500 coins | 3 | level 5 | The coil compresses and twangs as it leaves the bow. | Boing: it bounces off the floor or wall, then strikes. | Dizzy, so Slowed for 4 s: it attacks less often. | yes |
| **Tack** (`tack`) | 650 coins | 2 | level 10 | A brass glint spins at the tip. | Thock: the target is tacked to the surface behind it. | Pinned for 4 s, then Slowed for 2 s while it works loose. | yes |
| **Mallet** (`mallet`) | 800 coins | 2 | level 15 | Heavy and slow to turn; a lower, wobbling arc. | Bonk: a huge shove, stars burst. | Stunned for 1.5 s, then Slowed for 3 s. | yes |
| **Feather** (`feather`) | 1000 coins | 3 | level 20 | Drifts gently, swaying; the aim preview shows the whole flight. | A soft tickle; the target giggles. | Tickled for 3 s: laughing too hard to shoot. | yes |
| **Saw** (`saw`) | 1250 coins | 3 | level 25 | The blade spins in flight. | Cuts straight through a crate, plank or rope. | Whatever stood on the cut piece loses its footing and falls. | yes |
| **Drill** (`drill`) | 1500 coins | 2 | level 30 | Spins along its length on a flatter, faster line. | Bores through the first thing it hits and flies on. | Leaves a hole: figures it passes through are Chipped for 4 s; crates lose one hit. | yes |
| **Ink** (`ink`) | 1800 coins | 2 | level 35 | A wobbling ink drop trails behind. | Splat: ink across the target's eyes. | Inked: its next 2 shots fly wild, 20° off. | yes |
| **Balloon** (`balloon`) | 2200 coins | 2 | level 40 | A small balloon trails on a string. | The balloon ties on and inflates. | Lifted for 3 s, then the balloon pops and it drops where it drifted. | yes |
| **Bolas** (`bolas`) | 2600 coins | 2 | level 45 | Two weights whirl around the shaft. | The cord wraps the legs. | Tangled for 4 s: no walking, and a moving figure topples. | yes |
| **Magnet** (`magnet`) | 3200 coins | 2 | level 50 | Curves slightly toward nearby metal. | Clang: a shield or helm is torn away to the arrow. | Disarmed for the rest of the stage; iron crates are dragged instead. | yes |
| **Popper** (`popper`) | 3900 coins | 1 | level 55 | A fuse sparkles at the tip. | Pop: a ring of confetti shoves everything within 160 px. | Everyone in the ring is startled, so Slowed for 3 s. | yes |
| **Anchor** (`anchor`) | 4800 coins | 2 | level 60 | Drops steeply at double weight. | Crushes down through stacks and shelves. | Squashed for 5 s: shorter, slower to walk and to wind up. | yes |

Prices and unlock levels come from the progression store, `data/progression/specials.json`
(chosen 2026-12-22): a new special reaches the store every 5 levels, from level 5 to 60.
`tools/art/arrowheads.py` reads them from there, so change prices in that file only.

## Statuses

After-effects are built from a small shared set of statuses, so enemies react the same way
whichever arrow caused it. Base archer timing for comparison: wind-up 0.6 s, 4 s between
shots (`data/config/enemies.tres`).

| Status | What the player sees | Numbers | Caused by |
|---|---|---|---|
| **Slowed** (`slowed`) | Winds up and walks slower. | Wind-up ×1.6 (0.6 → 1.0 s), time between shots ×1.6 (4 → 6.4 s), walking ×0.5 | Spring, Tack, Mallet, Popper |
| **Stunned** (`stunned`) | Can't shoot or walk; stars circle its head. | No actions; an archer's wind-up is cancelled | Mallet |
| **Pinned** (`pinned`) | Held fast where it stands. | No shooting, no walking, can't be shoved off | Tack |
| **Chipped** (`chipped`) | A crack shows; it takes more damage. | Damage taken ×1.5 | Broadhead, Drill |
| **Held** (`held`) | A taut line holds it toward you. | Can't walk away; leans toward you | Hook-line |
| **Flinching** (`flinch`) | Its next shot comes late. | Next shot delayed +1 s per hit | Splitter |
| **Tickled** (`tickled`) | Laughing too hard to aim. | Can't shoot | Feather |
| **Inked** (`inked`) | Ink in its eyes: its next shots fly wild. | Next 2 shots ±20° off target | Ink |
| **Lifted** (`lifted`) | Floats up on a balloon, then drops. | Rises ~120 px, drifts with the shove, can't act; falls when it pops | Balloon |
| **Tangled** (`tangled`) | Legs wrapped: no walking; a moving figure topples. | No walking; a runner or moving figure falls over | Bolas |
| **Disarmed** (`disarmed`) | Its shield is gone. | No shield for the rest of the stage | Magnet |
| **Squashed** (`squashed`) | Flattened by a heavy hit. | Height ×0.7, walking ×0.5, wind-up ×1.3 | Anchor |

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
