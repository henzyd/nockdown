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
- ✅ Progression (docs/PROGRESSION.md): levels (not stages) get harder with a threat curve, enemy boosts, waves capped at five on screen and four shooting, generated levels from 11, coin rewards, gear tiers, eight heroes, special-arrow store data, upgrade advice, map rotation rule. Tested, including a simulation of the whole climb. The **Shop** (Gear, Heroes and Arrows tabs) and the **level briefing** are built and tested (`ShopScreen`, `BriefingScreen`; reached from the briefing and the result panel). The hub reaches the shop outside a level. **Not yet built:** hero portraits in the shop (rows are text only, `# PLACEHOLDER:` in `shop_screen.gd`, until the hat parts are exported from `tools/art/heroes.py`) and the 60 backdrop maps (approved art still to come).
- ✅ Arrowheads: all 16 heads (Blunt plus 15 specials) and their 12 statuses, built to
  docs/ARROWHEADS.md; compact selector row in the top-right corner (Blunt plus up to 3
  specials); stage 5 teaches the Broadhead. Loadout picker in the level briefing (`LoadoutPicker`:
  tap a slot then a head, Suggest, ticks on heads that counter the level; teaching levels
  1–5 show their own heads read-only; picking starts at level 6). Bought in the shop's Arrows tab.
- ✅ Player health, defeat and clear flow, three-star result: trick shots per stage, result
  panel, best stars saved (SaveService).
- ✅ Hub screen (`HubScreen`, the main scene; approved Screens board): the archer and Change
  loadout, coin chip, settings (Sound, Music), one big Play for the next level, the side modes
  greyed out ("Coming soon", `# PLACEHOLDER:` until M2), and the shop's Gear, Heroes and Arrows
  tabs. Pause button in the level's top-right corner and pause menu (Resume, Try again, Home,
  Sound, Music); Home on the briefing and the result panel too. Sound and Music are saved.
- First real art pass (own work): ✅ peg figures (player, dummy, archer, shield bearer, runner:
  part SVGs from `tools/art/`, `PegFigureArt`); crates, stage set and curtains still to do.
- ✅ Starter SFX, music, fonts and hit particles from the shared library (docs/ARCHITECTURE.md §9).
- ✅ Ten Workshop stages (`w01_s001`–`w01_s010`): stages 6–10 mix the enemies already taught.
  `tools/probe/` fires a sweep of single shots at a stage and reports what each can reach;
  every enemy in all ten can be knocked down. The validator rejects archers out of range.
- ✅ Fixes from play-testing: a draw starts anywhere except on a button; the drag line is gone
  (the dotted aim stays); arrows fly without air drag so they follow the aim preview and enemy
  aim; a one-take sound in "no repeats" mode froze the game on the second knockdown.

### Placeholders to replace in M1

- `src/gameplay/stage.gd`: HUD drawn in code except the pause button (the player is a static `PegFigureArt`, not a body).
- `src/ui/screens/hub_screen.gd`: Gauntlet, Daily trick shot and Duel tiles are disabled until M2.
- `src/gameplay/view/surface.gd`: flat colour blocks for the tabletop, perch and shelves (stage set).
- `src/gameplay/view/crate.gd`, `arrow.gd`: flat-shape art; crates vanish on break.
- `RunnerEnemy`: no walk animation (the figure slides); no knock-down animation for any figure
  (it just tips over as a physics body).
- Curtains (the stage frame) are not drawn yet.
- Sound picks were made by name, not by ear: clear jingle (Pizzicato 03), glint ping, draw
  and loose sounds need a listen and may be swapped in `data/config/sounds.tres`.

## M2 · Soft launch

3 regions × 20 stages with bosses, all 6 arrowheads, Workshop and gear, Gauntlet,
Daily trick shot, Duel, rewarded ads, cloud save, analytics.

## M3 · Global launch

Season 1, Supporter pack, cosmetics shop, regions 4 and 5.

## Store release requirements (Google Play + Apple App Store)

Nockdown ships on both stores. Track these from M1 so nothing blocks submission:

- **Builds:** ✅ (2026-12-23) Android preset makes a release AAB with the Gradle build
  (target SDK 36, min SDK 24, arm64 only, no permissions; keystore from environment
  variables); both native libraries are 16 KB aligned. iOS preset writes an Xcode
  project (bundle `com.nockdown.game`, iOS 15+, iPhone and iPad, landscape,
  `ITSAppUsesNonExemptEncryption` false); it compiles unsigned. **Still open:** the Apple
  team ID in the iOS preset, the release upload key, and a real 1024 px icon (Godot
  scales the 128 px placeholder `icon.svg` for now). Setup notes for both stores:
  `~/Documents/projects/prod-setup/nockdown/`.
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
