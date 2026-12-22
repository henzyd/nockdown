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
│   └── stages/                   stage files (M1)
├── src/
│   ├── autoload/config.gd        loads data/config/*.tres
│   ├── boot/                     loading screen work (later)
│   ├── gameplay/
│   │   ├── model/                PURE logic: ShotModel, FocusMeter
│   │   ├── config/               Resource classes for tunables (CombatConfig)
│   │   ├── view/                 physics bodies + drawing: Arrow, Crate, PegEnemy
│   │   ├── controller/           input and stage flow (M1)
│   │   └── sandbox_stage.*       greybox stage (PLACEHOLDER, main scene for now)
│   ├── stages/                   stage data, loader, validator (M1)
│   ├── meta/                     player state, economy, gear (pure, no Nodes)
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
| `Config` | `src/autoload/config.gd` | Loads `data/config/combat.tres` once for read-only use (`Config.combat.max_speed`) |

Planned when needed: `SaveService` (cloud-save-ready player state), `Audio`, `Haptics`,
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
