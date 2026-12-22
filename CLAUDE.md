# Nockdown — Project Brief

Nockdown is a 2D physics archery game for Android and iOS, played in landscape.
You are a carved wooden archer on a tabletop toy theatre. Arrows hit hard enough to
shove: knock rival peg-figures off their perches, topple the crates under them, or cut
the rope that holds them up. Tagline: *Pull, loose, topple.*

This file is the standing brief for anyone (human or AI) working on the project.

| Doc | What it covers |
|---|---|
| [Design canvas](https://claude.ai/artifact/AKMW4wAq8Ffq9z8oxXee6a) | The approved visual design: 6 boards (overview, combat, look, screens, economy, props and gear). Source of truth for look and feel |
| [README.md](README.md) | Setup, running, tests, project layout |
| [docs/GDD.md](docs/GDD.md) | Game design in text: rules, controls, enemies, props, gear, economy |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Godot architecture, folder layout, autoloads, the shot end to end |
| [docs/PROGRESSION.md](docs/PROGRESSION.md) | Heroes, gear, difficulty curve, enemy boosts, coin rewards, upgrade advice, map rotation. Says "level" for what older docs call a stage |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Milestones with acceptance criteria |
| [docs/ARROWHEADS.md](docs/ARROWHEADS.md) | Every arrowhead: price, uses, launch, hit, after-effect, statuses, and how to change them |
| [docs/assets/asset-candidates.md](docs/assets/asset-candidates.md) | Licence-checked shortlist of public assets |
| `../assets/` (shared library) | Downloaded, virus-scanned packs shared by all the games, grouped by source; see its README.md and MANIFEST.md |
| [docs/replica-test/](docs/replica-test/) | Genre research notes from playing the reference game, plus `tools/aim.py` |

If the code and these docs disagree, flag it. Do not silently pick one.

## Identity and the reference game

The genre reference is physics archery duels. *The Archers 2* (BYV) was played for
research (docs/replica-test). It is a **genre reference only**. Do not reuse any of its:

- name, characters, stickman look, logo, UI layout or art style;
- level layouts, enemy or item designs and names, numbers or prices;
- copy, sounds or music.

Nockdown's own identity comes from: **knockdown physics** as the main win condition,
**focus draw** (time slows while aiming), **full-range power** with a short sight line,
**breakable and topple-able props**, **special arrowheads that refill every stage**,
and the **wooden toy-theatre** world.

## Tech stack (fixed — explain before adding anything)

| Area | Choice | Notes |
|---|---|---|
| Engine | **Godot 4.8 stable**, 2D | Renderer: **Compatibility** (GL ES 3) for low-end Android reach |
| Language | GDScript, statically typed | `class_name`, typed vars and arrays |
| Tests | **GUT** addon (`addons/gut`, MIT) | Run headless: `godot --headless --path . -s addons/gut/gut_cmdln.gd -gexit` |
| Physics | Godot Physics 2D | Arrows, crates and enemies are `RigidBody2D` |
| Assets | CC0 first; CC-BY and OFL allowed with credits in `assets/CREDITS.md` and licences in `assets/licenses/` | Copy what the game uses from the shared library `../assets`; new downloads are scanned in quarantine first |
| VCS | Git + Git LFS | `.gitattributes` routes images, audio and fonts to LFS |

## Engineering rules

1. **Model / view separation.** Rules and maths live in pure GDScript classes
   (`RefCounted`, no Nodes) under `src/gameplay/model/` and are unit-tested.
   Example: `ShotModel`, `FocusMeter`.
2. **Config is data.** Tunables live in `data/config/*.tres` (e.g. `combat.tres`,
   loaded by the `Config` autoload), never as magic numbers in scripts.
3. **Data-driven stages** (from milestone 1): stages become data files, not code.
   Stage files live in `data/stages/` (schema in docs/ARCHITECTURE.md §6) and are played by
   `src/gameplay/stage.tscn`.
4. **Small scripts.** Aim under ~300 lines; one responsibility each.
5. **Mobile first.** 60 fps on a mid-range 2021 Android phone. Touch targets ≥ 48 dp.
   Respect safe areas. Support 16:9 to 21:9 landscape (base viewport 1920×1080,
   `canvas_items` stretch, `expand` aspect).
6. **No silent placeholders.** Mark stand-ins `# PLACEHOLDER:` with a reason and
   track them in ROADMAP.
7. **Naming.** `snake_case` files and functions, `PascalCase` classes and nodes,
   `SCREAMING_SNAKE` constants, signals in past tense (`knocked_down`).
8. **Fair-play rules are requirements**, not tuning: no entry fees, no ads after a
   loss, no forced interstitials, paid currency buys looks only.

## How to work

- One milestone at a time (docs/ROADMAP.md). Each ends playable or testable.
- Run the GUT suite before any commit that touches `src/gameplay/`.
- `docs/` holds a `.gdignore` so Godot does not import research screenshots.
- The repo layout mirrors the sibling Sandveyor project (../sandveyor); keep them aligned.
- Subagents run on Sonnet with detailed briefs (keeps token use down).
