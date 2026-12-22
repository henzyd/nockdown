# Nockdown

> Pull, loose, topple.

Nockdown is a 2D physics archery game for **iOS and Android**, played in landscape.
You are a carved wooden archer on a tabletop toy theatre. Drag back to aim (time slows
while you draw), release to loose, and knock rival peg-figures off their perches, topple
the crates under them or cut the rope that holds them up.

**Status:** M1 vertical slice in progress. Ten Workshop stages are playable on desktop
(data files in `data/stages/`): drag-to-shoot, focus slow-mo, breakable and sturdy crates,
hit zones, and three enemy types (peg archer, shield bearer, runner) plus training
dummies. Blunt and Broadhead arrowheads with a selector. Sound effects, Workshop music and
hit particles. Player health; a result panel with
three stars (clear, no hits, the stage's trick shot) saved between sessions. 102 passing tests. The design is
on the [design canvas](https://claude.ai/artifact/AKMW4wAq8Ffq9z8oxXee6a); see
[docs/ROADMAP.md](docs/ROADMAP.md).

---

## Documentation

| Doc | Contents |
|---|---|
| [CLAUDE.md](CLAUDE.md) | Project brief: identity, reference-game rules, tech stack, engineering rules |
| [docs/GDD.md](docs/GDD.md) | Game Design Document: rules, controls, enemies, props, gear, economy, look |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Godot architecture, folder layout, autoloads, stage data plan |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Milestones, placeholders, open decisions |
| [docs/assets/asset-candidates.md](docs/assets/asset-candidates.md) | Licence-checked shortlist of public assets |
| [docs/replica-test/](docs/replica-test/) | Genre research from playing the reference game |

---

## Tech stack

| Area | Choice |
|---|---|
| Engine and language | Godot 4.8, GDScript (statically typed), Compatibility renderer, 2D |
| Physics | Godot Physics 2D (`RigidBody2D` arrows, props and enemies) |
| Tests | GUT (Godot Unit Test) |
| Art and UI | Own vector art (Inkscape / Godot shapes), Kenney (CC0) placeholders |
| Audio | Kenney and OpenGameArt (CC0); credits in `assets/CREDITS.md` |
| Native builds | Android Studio, Xcode |
| Live ops (later) | Rewarded ads and analytics via native plugins |
| Version control | Git + Git LFS |

---

## Getting started

### 1. Prerequisites

| Requirement | Version | Install guide |
|---|---|---|
| Godot | 4.8 stable | [godotengine.org/download](https://godotengine.org/download) |
| Godot export templates | 4.8 (must match the editor exactly) | [Exporting projects](https://docs.godotengine.org/en/stable/tutorials/export/exporting_projects.html) |
| Git LFS | 3.x | [Installing Git LFS](https://docs.github.com/en/repositories/working-with-files/managing-large-files/installing-git-large-file-storage) |
| Java JDK (Android builds) | OpenJDK 17 | [Exporting for Android](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_android.html) |
| Android SDK + NDK | via Android Studio | [Exporting for Android](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_android.html) |
| Xcode (iOS builds, macOS only) | latest | [Exporting for iOS](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_ios.html) |

### 2. Clone

```bash
git lfs install
git clone <repo-url> nockdown
cd nockdown
git lfs pull
```

Binary assets (images, audio, fonts) are stored in **Git LFS**; see
[.gitattributes](.gitattributes).

### 3. One-time Godot editor setup

Open **Editor → Editor Settings → Export → Android** and set the **Java SDK Path**
(JDK 17 home) and **Android SDK Path** (e.g. `~/Library/Android/sdk`).

### 4. Run

- Open `project.godot` in Godot and press **F5**. The greybox sandbox opens: drag back on
  the screen (anywhere but a button) and release to loose. Time slows while you draw,
  until the brass focus bar runs out. Knock all three pegs down, then tap to reset.
- From the command line:

  ```bash
  /Applications/Godot.app/Contents/MacOS/Godot --path .
  ```
- On Android: start an emulator or plug in a phone, then use **One-click Deploy** in the
  editor, or export the **Android** preset to `build/android/nockdown-debug.apk` and
  install it:

  ```bash
  ~/Library/Android/sdk/platform-tools/adb install -r build/android/nockdown-debug.apk
  ```

### 5. Run the tests

```bash
godot --headless --path . -s addons/gut/gut_cmdln.gd
```

On macOS, if `godot` isn't on your PATH, use `/Applications/Godot.app/Contents/MacOS/Godot`.
You can also open the **GUT** panel in the editor and click **Run All**.

---

## Project layout

```
addons/        third-party Godot add-ons (GUT)
assets/        sprites, textures, audio, fonts (Git LFS), UI icons; credits in assets/CREDITS.md
data/          config resources (combat.tres) and, from M1, stage files
src/           game code: autoload/, gameplay/{model,view,controller,config}/, stages/, meta/, ui/, platform/
tools/         stage tooling (from M1)
tests/         GUT unit, integration and stage tests
docs/          design, technical and research docs (ignored by Godot's importer)
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for details.

---

## Conventions

- Rules and maths live in pure GDScript classes with no Nodes, so they are unit-testable.
  Scenes only simulate physics, render and animate.
- Tunables are data in `data/config/*.tres`, not numbers in scripts.
- Run the GUT suite before committing changes to `src/gameplay/`.
- Third-party assets come from the shared library `../assets` (scanned, licence-checked,
  grouped by source). Copy only what the game uses, credit it in `assets/CREDITS.md`, and put
  CC-BY or OFL licence texts in `assets/licenses/`.

---

## Licence

To be decided. All rights reserved until a licence is chosen.
