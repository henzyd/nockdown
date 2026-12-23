# Nockdown

> Pull, loose, topple.

Nockdown is a 2D physics archery game for **iOS and Android**, played in landscape.
You are a carved wooden archer on a tabletop toy theatre. Drag back to aim (time slows
while you draw), release to loose, and knock rival peg-figures off their perches, topple
the crates under them or cut the rope that holds them up.

**Status:** M1 vertical slice in progress. The game opens on the hub (Play, the shop's
Gear, Heroes and Arrows tabs, settings); levels have a pause menu. Ten hand-made Workshop
levels (`data/stages/`), then generated levels without end: drag-to-shoot, focus slow-mo,
breakable and sturdy crates, hit zones, three enemy types, 16 arrowheads picked in the level
briefing, gear, heroes and coins. Sound effects, Workshop music and hit particles. A result
panel with three stars (clear, no hits, the level's trick shot), all saved between sessions.
Run the GUT suite for the current test count. The design is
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

- Open `project.godot` in Godot and press **F5**. The hub opens; **Play** starts the next
  level. In a level, drag back on the screen (anywhere but a button) and release to loose.
  Time slows while you draw, until the brass focus bar runs out. The button in the top-right
  corner (or Esc / Android back) pauses. `-- --level=12` or `-- --stage=w01_s003` after the
  command below skips the hub and opens that level.
- From the command line:

  ```bash
  /Applications/Godot.app/Contents/MacOS/Godot --path .
  ```
- On Android: start an emulator or plug in a phone, then use **One-click Deploy** in the
  editor. The **Android** preset itself exports a store bundle (AAB), which a phone
  cannot install directly; see "Store builds" below.

### Store builds

Both presets are set up for the stores: **Android** builds a signed release AAB with
the Gradle build (target SDK 36, arm64 only, no permissions), and **iOS** writes an
Xcode project to `build/ios/` for Xcode to archive. The Gradle build needs the Android
build template, which is git-ignored (`/android/`); `--install-android-build-template`
installs it when missing. The release keystore comes from environment variables, never
from `export_presets.cfg`:

```bash
export GODOT_ANDROID_KEYSTORE_RELEASE_PATH=~/Documents/secret-files/android-signing/nockdown-upload.jks
export GODOT_ANDROID_KEYSTORE_RELEASE_USER=nockdown-upload
read -s GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD && export GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD
```

```bash
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --install-android-build-template --export-release "Android" build/android/nockdown.aab
```

```bash
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --export-release "iOS" build/ios/Nockdown.xcodeproj
```

The iOS export refuses to run until `application/app_store_team_id` is set in the iOS
preset. Raise `version/code` (Android) and `application/version` (iOS) by one for every
upload. Accounts, signing, store setup and listing text live outside this repo, in
`~/Documents/projects/prod-setup/nockdown/`.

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
