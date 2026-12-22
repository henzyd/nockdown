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
│   │   └── stage.*               plays one stage file (main scene for now)
│   ├── stages/                   StageData, StageCatalog, StageValidator, StageBuilder
│   ├── meta/                     PlayerProgress; later economy, gear (pure, no Nodes)
│   ├── ui/                       screens/, components/, theme/, shaders/
│   ├── audio/                    sound bank and players
│   └── platform/                 ads/, analytics/ facades
├── tools/                        headless stage tools (M1)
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

Planned when needed: `Audio`, `Haptics`,
`Router` (screen navigation), following Sandveyor's versions.

---

## 4. The shot, end to end

1. Touch down on the right two-thirds of the screen → drawing starts.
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
| `arrowheads` | Optional ids carried (Blunt is always added; at most 2 specials). Missing: the default loadout in `data/config/arrowheads.tres` |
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

Dev shortcut: `godot --path . -- --stage=w01_s003` opens a given stage.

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
| `PlayerHurtbox` | view | `Area2D` on the drawn player that catches enemy arrows |
| `EnemyConfig` | config | `data/config/enemies.tres`, loaded as `Config.enemies` |
| `ArrowheadSpec`, `ArrowheadSet` | config | `data/config/arrowheads.tres` (`Config.arrowheads`): weight, bite, uses per stage, colour |
| `Quiver` | model | Arrowheads carried into one stage, uses left, selection; a new Quiver per stage is the refill |
| `ArrowheadBar`, `ArrowheadSlot` | UI | The selector column on the left edge |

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
(`{ "version": 1, "stages": { id: { "stars": [clear, no_hits, trick], "attempts", "best_arrows" } } }`),
atomic writes via a `.tmp` file, a flush at the end of any frame with changes and on app
pause or close, and a corrupt or too-new file moved aside to `save.json.bad`. Headless runs
keep progress in memory only.

