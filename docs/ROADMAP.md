# Nockdown — Roadmap

## M0 · Project setup ✅ (2026-12-22)

- Godot 4.8 project, Compatibility renderer, landscape 1920×1080 base viewport.
- `Config` autoload + `data/config/combat.tres`.
- `ShotModel` and `FocusMeter` with GUT tests (12 passing).
- Repo layout, README, ARCHITECTURE, CREDITS and Android export preset modelled on Sandveyor.
- Greybox sandbox stage: drag-to-shoot, focus slow-mo, crate tower, breakable and
  sturdy crates, three peg enemies, knockdown counter.

## M1 · Vertical slice

Acceptance: a stranger can install a build, finish 10 stages of the Workshop bench,
and understand knockdown without text.

- ✅ Stage data format (JSON, docs/ARCHITECTURE.md §6), loader, validator and builder; the
  sandbox is now stage `w01_s001`. Shipped-stage regression test.
- ✅ Enemies: peg archer (shoots back with wind-up), shield bearer, runner. Health,
  head/chest/leg hit zones, trip stun. Player health and defeat/retry (stars still to do).
  Stages w01_s002–s004 teach one enemy each.
- ✅ Arrowheads: Blunt and Broadhead (3 uses per stage), selector column, stage 5 teaches it.
- ✅ Player health, defeat and clear flow, three-star result: trick shots per stage, result
  panel, best stars saved (SaveService).
- Hub screen (Play, side modes greyed out), pause menu.
- First real art pass (own work): ✅ peg figures (player, dummy, archer, shield bearer, runner:
  part SVGs from `tools/art/`, `PegFigureArt`); crates, stage set and curtains still to do.
- ✅ Starter SFX, music, fonts and hit particles from the shared library (docs/ARCHITECTURE.md §9).

### Placeholders to replace in M1

- `src/gameplay/stage.gd`: HUD drawn in code (the player is a static `PegFigureArt`, not a body).
- `src/gameplay/view/surface.gd`: flat colour blocks for the tabletop, perch and shelves (stage set).
- `src/gameplay/view/crate.gd`, `arrow.gd`: flat-shape art; crates vanish on break.
- `RunnerEnemy`: no walk animation (the figure slides); no knock-down animation for any figure
  (it just tips over as a physics body).
- Curtains (the stage frame) are not drawn yet.
- `Audio`: Sound and Music switches exist but aren't saved or shown (settings screen).
- Sound picks were made by name, not by ear: clear jingle (Pizzicato 03), glint ping, draw
  and loose sounds need a listen and may be swapped in `data/config/sounds.tres`.

## M2 · Soft launch

3 regions × 20 stages with bosses, all 6 arrowheads, Workshop and gear, Gauntlet,
Daily trick shot, Duel, rewarded ads, cloud save, analytics.

## M3 · Global launch

Season 1, Supporter pack, cosmetics shop, regions 4 and 5.

## Store release requirements (Google Play + Apple App Store)

Nockdown ships on both stores. Track these from M1 so nothing blocks submission:

- **Builds:** Android preset exists (`export_presets.cfg`, arm64, AAB for Play upload);
  add an iOS preset once an Apple Developer team ID is set. 16 KB page-size support for
  Android 15+ devices (the reference game failed this check on our emulator).
- **Identity:** original name, art, UI and copy, so it doesn't fall under either store's
  copycat or impersonation rules (see CLAUDE.md reference-game rules).
- **Privacy:** privacy policy URL, Play Data safety form, Apple privacy labels; Google UMP
  consent (GDPR) and Apple ATT prompt before any ad or analytics SDK collects data.
- **Ratings:** IARC questionnaire (Play) and Apple age rating. Cartoon, no blood, so
  target the lowest band.
- **Purchases:** Play Billing and StoreKit for the Supporter pack, season pass and
  tickets; a restore-purchases button on iOS.
- **Store listing:** icon, screenshots for each device class, short and full
  descriptions, feature graphic (Play).

## Open decisions

- Stage data: JSON (like Sandveyor) or Godot resources.
- Ads and analytics SDKs on Godot (native plugins needed).
- Whether Duel takes turns or is simultaneous.
