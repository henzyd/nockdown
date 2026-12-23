# Nockdown — Technical Architecture

Engine: **Godot 4.8**, GDScript (statically typed), Compatibility renderer, 2D, landscape.
Layout follows the sibling Sandveyor project so both repos work the same way.

---

## 1. Guiding decisions

| Decision | Why |
|---|---|
| **Shot maths and meters are pure models; physics bodies are the view** | `ShotModel` and `FocusMeter` run without a scene, so aiming, power and slow-mo are unit-tested. Godot Physics 2D owns the actual flight and collisions |
| **Physics decides knockdowns** | Arrows, props and enemies are `RigidBody2D`. Knockback, toppling stacks and falling debris come from the engine, not scripted animations. Rules on top (out of stage, toppled-and-held, crate hit counts) are thin and testable |
| **Time slow-mo via `Engine.time_scale`** | Focus draw slows the whole world, physics included. The meter is driven with real (unscaled) time measured from `Time.get_ticks_usec()` |
| **Base viewport 1920×1080, `canvas_items` stretch, `expand` aspect** | One layout for 16:9 to 21:9 landscape phones and tablets; HUD anchors to the edges |
| **Compatibility renderer** | Widest low-end Android reach; the flat toy-theatre look needs nothing more |
| **Data-driven stages (from M1)** | Stage layouts become files in `data/stages/`, loaded by `src/stages/`. The current sandbox builds its layout in code as a placeholder |
| **Facades for ads and analytics (later)** | Gameplay will call a facade; a null implementation runs on desktop so the game works without native plugins |

---

## 2. Folder layout

```
nockdown/
├── CLAUDE.md, README.md
├── project.godot, export_presets.cfg, .gutconfig.json
├── .gitattributes                Git LFS rules
├── addons/gut/                   unit testing
├── assets/                       ← binaries, tracked by LFS
│   ├── sprites/characters/       part SVGs per figure, imported at 2x (§7); made by tools/art/
│   ├── sprites/ textures/particles/ ui/icons/ audio/{sfx,music}/ fonts/
│   │                             copied in from the shared library ../assets as needed
│   ├── licenses/                 a copy of every third-party licence
│   ├── source/{vendor,previews}/ raw downloads (vendor/ is git-ignored)
│   └── CREDITS.md
├── data/
│   ├── config/combat.tres        shot, preview, focus and prop tunables
│   └── stages/                   index.json + one JSON file per stage (§6)
├── src/
│   ├── autoload/                 Config (data/config/*.tres), SaveService
│   ├── boot/                     loading screen work (later)
│   ├── gameplay/
│   │   ├── model/                PURE logic: ShotModel, FocusMeter
│   │   ├── config/               Resource classes for tunables (CombatConfig)
│   │   ├── view/                 physics bodies + drawing: Arrow, Crate, PegEnemy, Surface
│   │   ├── controller/           input and stage flow (M1)
│   │   └── stage.*               plays one level; Home goes back to the hub
│   ├── stages/                   StageData, StageCatalog, StageValidator, StageBuilder
│   ├── meta/                     PlayerProgress; later economy, gear (pure, no Nodes)
│   ├── ui/                       hub.tscn (main scene), screens/, components/, theme/, shaders/
│   ├── audio/                    sound bank and players
│   └── platform/                 ads/, analytics/ facades
├── tools/                        art/ (character SVG source and exporter), probe/ (stage reach probe)
├── tests/                        GUT: unit/, integration/, stages/, helpers/
└── docs/                         GDD, ARCHITECTURE, ROADMAP, research (.gdignore)
```

---

## 3. Autoloads

Keep this list short; anything else is a scene-local node.

| Autoload | Script | Job |
|---|---|---|
| `Config` | `src/autoload/config.gd` | Loads `data/config/combat.tres` and `enemies.tres` once for read-only use (`Config.combat.max_speed`) |
| `SaveService` | `src/autoload/save_service.gd` | Owns `PlayerProgress` (stars per stage) and keeps it in `user://save.json` (§8) |
| `Audio` | `src/autoload/audio.gd` | Plays cues from `data/config/sounds.tres` (§9): `Audio.play(&"loose")`, `Audio.play_music(&"music_workshop")` |

Planned when needed: `Haptics`,
`Router` (screen navigation), following Sandveyor's versions.

---

## 4. The shot, end to end

1. Touch down anywhere except on a button → drawing starts.
2. Each frame: `FocusMeter.tick(real_dt, drawing)` returns the world time scale; the
   stage sets `Engine.time_scale`.
3. While drawing: `ShotModel.launch_velocity(drag, viewport_width, config)` and
   `ShotModel.preview_points(...)` draw the short sight line.
4. Release → an `Arrow` (`RigidBody2D`, continuous collision) spawns at the bow with
   that velocity. Collisions shove crates and enemies.
5. `Crate` counts arrow hits and breaks at `crate_hits_to_break`; `PegEnemy` emits
   `knocked_down` when it falls below the stage or stays toppled.

---

## 5. Performance budgets (targets)

- 60 fps on a mid-range 2021 Android phone; never below 30 fps on low-end.
- At most ~40 active rigid bodies per stage; arrows despawn after 5 s.
- Draw calls under ~100.

---

## 6. Stage files

One JSON file per stage in `data/stages/`, named after its id (`w01_s001.json` = Workshop
bench, stage 1). `data/stages/index.json` lists the play order. Coordinates are pixels in the
1920×1080 base viewport, y down.

```json
{
  "schema": 1,
  "id": "w01_s001",
  "name": "First topple",
  "region": "workshop",
  "fall_y": 1150,
  "player": { "bow": [300, 760] },
  "statics": [ { "kind": "tabletop", "rect": [-200, 980, 2320, 60] } ],
  "props": [ { "type": "crate", "pos": [1180, 935] }, { "type": "iron_crate", "pos": [1420, 935] } ],
  "enemies": [ { "type": "peg", "pos": [1180, 744] } ],
  "trick": { "type": "arrows_at_most", "count": 4, "text": "Clear with four arrows or fewer" },
  "meta": { "hint": "Shove them off their perch" }
}
```

| Field | Meaning |
|---|---|
| `arrowheads` | Optional ids carried (Blunt is always added; at most 3 specials). Missing: the default loadout in `data/config/arrowheads.tres` |
| `fall_y` | Anything below this line is out of the stage |
| `player.bow` | Where arrows leave the bow; must be in the left third |
| `statics[]` | Fixed surfaces: `kind` is `tabletop`, `perch` or `shelf`; `rect` is `[x, y, w, h]` from the top-left |
| `props[]` | `crate` (breaks after `hits`, default `combat.crate_hits_to_break`) or `iron_crate` (never breaks). `pos` is the centre; optional `size` (default 110×90) |
| `enemies[]` | `dummy`, `archer`, `shield` or `runner`. `pos` is the centre of the 48×110 capsule. Runners also need `patrol: [min_x, max_x]` |
| `trick` | The trick-shot star: `type` is `multi_knock` (`count`), `windup_hit`, `zone_hit` (`zone`, optional `enemy`) or `arrows_at_most` (`count`); `text` is shown on the result panel. The validator checks it fits the stage |
| `meta` | `hint` (one short line, shown in the HUD and on the defeat panel) |

Loading: `StageCatalog.load_stage(id)` → `StageData` (parse errors collected, never a crash) →
`StageValidator.validate()` → `StageBuilder.build()` adds the nodes. The validator checks the
schema, 1 to 5 enemies, the bow in the left third, enemies (and runner patrols) at least 300 px right of it, every
body on screen and above `fall_y`, and no body overlapping a surface or another body (touching
is fine). `tests/stages/test_shipped_stages.gd` runs every listed stage through all of that,
then checks that no enemy falls over in the first 1.5 s and that every archer can hit the player.

**Screens.** The main scene is `src/ui/hub.tscn` (`HubScreen`): Play opens `stage.tscn` with
`queued_stage_id` set to the next level reached (`HubModel`). A level's `PauseControl` puts the
pause button in the top-right corner (the arrowhead row sits to its left) and opens
`PauseMenu` (Resume, Try again, Home, Sound and Music); the briefing and the result panel have
Home too. Home is `go_home()`, a scene change back to the hub.

Dev shortcut: `godot --path . -- --stage=w01_s003` (or `--level=12`) skips the hub once and
opens that level.

**Stage probe.** `tools/probe/stage_probe.tscn` builds a stage again and again, fires one arrow
per trial across a sweep of angles, speeds and carried arrowheads (enemies don't shoot back),
and prints, per enemy, how many shots hurt it and how many knocked it down, with an example
shot, plus the most enemies one arrow downed (for `multi_knock` tricks). About 2 s a stage:

```bash
godot --headless --fixed-fps 60 --path . res://tools/probe/stage_probe.tscn -- --stage=w01_s006
```

**Gate test notes.** The archer gate builds each stage with the aim error set to zero, so it
checks that nothing blocks an archer's path rather than testing the dice. It counts hits with
a plain signal connection: GUT's `watch_signals` hangs at teardown (the process spins and never
exits) when the watched object was freed during the test, as each stage's root is.

---

## 7. Enemies and hits

| Piece | Kind | Role |
|---|---|---|
| `HitZones` | model | Head / chest / legs / shield from the hit point in the figure's own frame |
| `EnemyHealth` | model | Health, damage by zone, trip stun |
| `ArcherBrain` | model | Wait → glint → wind-up → shoot → cool down; cancelled by stun or topple |
| `RunnerPatrol` | model | Turn at the patrol ends |
| `PlayerHealth` | model | Player health and hits taken (for the no-hits star) |
| `ShotModel.solve_launch` | model | Launch velocity that lands on a target at a fixed speed (enemy aim) |
| `PegEnemy` | view | Physics figure; scores arrow hits; topple and fall rules. Base for `ArcherEnemy`, `ShieldEnemy`, `RunnerEnemy` |
| `PegFigureArt` | view | The turned-wood art for one figure kind: stacked part sprites, `set_eyes`, `set_flash`, `set_windup`, `set_aim`, `set_down`. Child of every `PegEnemy` (base on the capsule bottom) and of the stage (the player) |
| `PlayerHurtbox` | view | `Area2D` on the drawn player that catches enemy arrows |
| `EnemyConfig` | config | `data/config/enemies.tres`, loaded as `Config.enemies` |
| `ArrowheadSpec`, `ArrowheadSet` | config | `data/config/arrowheads.tres` (`Config.arrowheads`): weight, bite, uses per stage, colour |
| `Quiver` | model | Arrowheads carried into one stage, uses left, selection; a new Quiver per stage is the refill |
| `ArrowheadBar`, `ArrowheadSlot` | UI | The selector: a compact row in the top-right corner |

**Character art.** `tools/art/characters.py` holds the shapes (also used by `build_board.py`
for the design canvas); `python3 -I tools/art/export_parts.py` writes
`assets/sprites/characters/<figure>/<part>.svg` for `player`, `dummy`, `archer`, `shield`,
`runner`: base (runner: `legs`), `body`, `head_dots|sleepy|spiral|x`, `hat` (not the dummy) and
extras (`quiver`, `cape`, `arm_bow`, `arm_bow_drawn`, `shield`). All parts of a figure share
one 112 × 154 viewBox whose origin is the centre of the base bottom (y up is negative), so they
line up when stacked at the same position. The `.import` files set `svg/scale=2.0`; sprites
draw at node scale 0.5 (`PegFigureArt.ORIGIN` and the exporter's `VIEWBOX` must match). A
`PegEnemy` stands the figure's base on the bottom of its collision capsule (local y +55); the
capsule, masses and hit zones are unchanged. Health bar and stun stars are drawn over the art.

Collision layers (`PhysicsLayers`, named in project.godot): world, props, enemies,
player arrows, enemy arrows, player. Enemy arrows skip enemies; player and enemy arrows
collide (a clash). Crates count hits from player arrows only.

---

## 8. Results and saving

At the end of a stage, `stage.gd` builds a `StageResult` (cleared, hits taken, trick
done, arrows) from `PlayerHealth` and `TrickTracker`, records it in
`SaveService.progress` (`PlayerProgress`, in `src/meta/`) and, 0.9 s later, shows
`ResultPanel` (`src/ui/screens/`), built in code from `UiTokens` and `UiStyle`.

`SaveService` (autoload) mirrors Sandveyor's: versioned JSON in `user://save.json`
(`{ "version": 3, "stages": { id: { "stars": [clear, no_hits, trick], "attempts", "best_arrows" } }, "highest_level": n, "build": { coins, tiers, quiver, heroes, hero, specials, equipped }, "settings": { sound, music } }`; older files load with a fresh build or both switches on),
atomic writes via a `.tmp` file, a flush at the end of any frame with changes and on app
pause or close, and a corrupt or too-new file moved aside to `save.json.bad`. Headless runs
keep progress in memory only.

---

## 9. Sound and hit effects

**Sound.** `data/config/sounds.tres` is a `SoundBank` (same shape as Sandveyor's): cue name →
stream, volume, and whether it is a jingle or music. Cues with several takes are
`AudioStreamRandomizer`s, so repeats vary. Code names cues, never files; swap a sound in
the inspector. `Audio` keeps a pool of 10 players, one jingle player and one looping music
player, and plays the same cue at most once per 50 ms (a collapsing stack doesn't fire
twenty thuds). The Sound and Music switches (`SoundSwitches`, in the pause menu and the hub's
settings) are saved in `PlayerProgress` and read by `Audio.apply`. `tests/unit/test_audio_and_fx.gd` scans `src/` for every `Audio.play(&"…")`
and fails if the bank lacks that cue.

| Moment | Cue |
|---|---|
| Start drawing / loose | `draw` / `loose` |
| Arrow hits a surface or crate | `hit_wood` |
| Crate cracks / breaks | `crate_crack` / `crate_break` |
| Arrow hits a peg / a shield | `hit_peg` / `hit_shield` |
| Peg knocked down | `knockdown` |
| Archer glint / shot | `glint` / `enemy_loose` |
| Player hit | `player_hurt` |
| Clear / defeat | `clear` / `defeat` (jingles), then `applause` after the stars |
| Star pops (rising pitch) | `star` |
| Buttons / arrowhead select | `ui_tap` / `select` |
| Workshop music | `music_workshop` |

**Hit effects.** `Fx` (`src/gameplay/fx/fx.gd`) spawns one-shot `CPUParticles2D` bursts that
free themselves: `splinters` (wood chips, against the arrow's direction), `dust` (where a
figure goes down), `sparks` (shield blocks), `twinkle` (head hits) and `crate_burst`. CPU
particles suit the Compatibility renderer; bursts stay small (6–14 particles, under 0.8 s).
Textures are Kenney Particle Pack images scaled to 128 px; splinters are a rectangle made
in code.

---

## 10. Progression and levels

Heroes, gear, power, difficulty, rewards and generated levels are specified in
[PROGRESSION.md](PROGRESSION.md). In short: `PlayerBuild` (in `PlayerProgress`) owns coins and
purchases and computes `PlayerStats`; `DifficultyCurve.at(level)` gives a `LevelDifficulty` that
`stage.gd` applies to every enemy (`boosted_config`, mass, elites, wave caps) and to the HUD
rating; levels after the hand-made ones come from `LevelGenerator` through `LevelCatalog`, and
`StageBuilder.spawn_wave` brings later waves in. `StageValidator` allows up to 8 enemies in
waves of at most 5.
