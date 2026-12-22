# Nockdown asset candidates

Date: 2026-12-22

Purpose: shortlist free, legally reusable assets for a greybox / vertical-slice build of Nockdown (2D side-view physics archery, toy-theatre art direction, Godot 4.8).

**Nothing has been downloaded or installed.** This is web research only.

## Licence policy

- Accept first: CC0 / public domain.
- Acceptable: CC-BY 4.0 / CC-BY 3.0 (record the exact credit line), SIL OFL for fonts, MIT for code addons.
- Reject: CC-BY-NC, CC-BY-ND, "free for personal use", unclear or missing licence, ripped assets, anything from "The Archers 2" or other commercial games, AI-generated packs with unclear rights. Treat CC-BY-SA / GPL as reject unless reviewed (share-alike risk).

## Verification caveat (read first)

kenney.nl and opengameart.org page fetches returned HTTP 403 from this environment, and Freesound pages need login. Licences below marked **(search snippet)** come from search-result summaries of the actual source page, not a direct page read. **Re-check the licence field on each page at download time and save a screenshot or copy of the licence next to the asset.** Fonts and GUT/Phantom Camera were checked more directly (raw licence files / repo summaries).

## 1. Fonts

| Candidate | Source | Licence | Attribution | Use in Nockdown | Style fit |
|---|---|---|---|---|---|
| Bricolage Grotesque | Google Fonts; upstream repo github.com/ateliertriay/bricolage (OFL.txt read directly, copyright 2022 The Bricolage Grotesque Project Authors) | SIL OFL 1.1 | Not required in-game; keep the OFL.txt and copyright notice with the font files; do not sell the font alone | Display / titles, playbill headings | good |
| Inter | Google Fonts; upstream github.com/rsms/inter (LICENSE.txt read directly, copyright 2016 The Inter Project Authors) | SIL OFL 1.1 | Same: ship licence text with the files | UI text, numbers, buttons | good |

Note: fetching the Google Fonts licence tab returned only the page title, so OFL status is confirmed from the upstream repos' licence files. Download from the upstream GitHub releases or Google Fonts (static TTF for Godot; variable fonts also work in Godot 4).

## 2. 2D art kits

| Candidate | Source | Licence | Attribution | Use in Nockdown | Style fit |
|---|---|---|---|---|---|
| Kenney Physics Assets | opengameart.org/content/physics-assets (Kenney also hosts it) | CC0 (search snippet); PNG sprites, spritesheets, vectors included | Not required; "Kenney.nl" credit appreciated | Crates, planks, barrels-style blocks, physics props; vector files are recolourable | needs recolour (flat cartoon, but vectors help) |
| Kenney Particle Pack | kenney.nl/assets/particle-pack; also opengameart.org/content/particle-pack-80-sprites | CC0 on both (search snippet); 80 files, about 9.8 MB zip | Not required | Dust puffs, wood-chip stand-ins, splash/smoke sprites | good (white sprites, tint to palette) |
| Kenney UI Pack | opengameart.org/content/ui-pack (Kenney pack) | CC0 (search snippet) | Not required | Panels, buttons, sliders for menus | needs recolour (to paper/ink/brass) |
| Kenney Game Icons / Board Game Icons | kenney.nl/assets/board-game-icons (250 files, v1.1; also on kenney-assets.itch.io) | CC0 (search snippet) | Not required | Star ratings, arrow count, retry, settings icons | good (monochrome, tintable) |
| Kenney Pirate Pack | kenney.nl/assets/pirate-pack (about 190 files, 2D) | CC0 (search snippet) | Not required | Paper-harbour region: ships, props. Top-down view, so mostly reference | placeholder only (wrong viewpoint) |
| Kenney Shape Characters | opengameart.org/content/shape-characters; kenney-assets.itch.io/shape-characters | CC0 (search snippet); 100+ sprites | Not required | Round-head placeholder characters while peg figures are drawn | placeholder only (closest to peg look) |
| Kenney Puzzle Pack / Puzzle Pack 2 | not confirmed (no direct page found) | unverified | n/a | Possible block/prop sprites | unverified, skip until checked |
| OpenGameArt "2d wooden box" | opengameart.org/content/2d-wooden-box | CC0 (search snippet) | None | Crate placeholder | placeholder only |
| OpenGameArt "wooden boxes crates" | opengameart.org/content/wooden-boxes-crates | CC0-tagged (search snippet) | None | Crate placeholders | placeholder only |
| itch.io: Free RPG Animated Wooden Chest (robertoanta) | robertoanta.itch.io/free-rpg-wooden | CC0 with "no redistribution of the pack" note | None, but do not repackage | Probably not needed | not recommended (pixel art, odd terms) |
| itch.io pixel crate/barrel packs (krackselbubbel, havran, catkook) | itch.io pages | Licence not shown in results | unknown | n/a | REJECT until licence verified; also pixel-art, wrong style |
| Quaternius | quaternius.com | Mostly CC0, but 3D models | none | Not used (3D); only as reference | not applicable |
| CraftPix free section | craftpix.net | Not checked; its own licence, not CC0 | n/a | Not used | skip: licence not verified, redistribution limits likely |

Take-away: no CC0 kit matches "carved toy-theatre wood" well. Kenney vectors can be recoloured, but stage, backdrops, curtains, ropes and peg figures will be mostly custom (see Gaps).

## 3. Sound effects

| Candidate | Source | Licence | Attribution | Use in Nockdown | Style fit |
|---|---|---|---|---|---|
| Kenney Impact Sounds | kenney.nl/assets/impact-sounds; Godot Asset Library port exists | CC0 (search snippet, third-party also say about 130 files) | Not required | Wood knocks, thuds, clatters, crate hits (pick the wood/plate variants) | good |
| Kenney Interface Sounds | kenney.nl/assets/interface-sounds; github.com/Calinou/kenney-interface-sounds | CC0 per README and Asset Library; GitHub sidebar says "other", so check LICENSE.txt | Not required | Menu clicks, confirmations (100 sounds) | good |
| Kenney UI Audio | kenney.nl/assets/ui-audio; Godot asset 796 | CC0 (search snippet); 50 files | Not required | Button and toggle clicks | good |
| Kenney RPG Audio | kenney.nl/assets/rpg-audio | CC0, 50 OGG files (search snippet); contents not confirmed to include bow/rope | Not required | Cloth, wood, footsteps, door/knock-type foley | good (verify contents) |
| Kenney Music Jingles | kenney.nl/assets/music-jingles | CC0, 85 files (search snippet) | Not required | Win/lose stingers, level-complete jingles | good |
| OpenGameArt "Fantasy Sound Effects (Tinysized SFX)" | opengameart.org/content/fantasy-sound-effects-tinysized-sfx | CC0 (search snippet); 96 files, 44.1 kHz 16-bit; includes arrow, quiver, water drops | None | Arrow whoosh / quiver candidates, water drops | good |
| OpenGameArt "6 short water splashes" | opengameart.org/content/6-short-water-splashes | CC0 (search snippet) | None | Splash into the paper harbour | good |
| OpenGameArt "Water Splash and sand footsteps" | opengameart.org/content/water-splash-and-sand-footsteps | CC0; author politely asks for an itch.io page reference (not a licence term) | Optional | Splash alternates | good |
| OpenGameArt "well done" (applause) | opengameart.org/content/well-done | CC0 (search snippet) | None | Crowd applause on win | good |
| OpenGameArt wood cracks/hits collection (35 sounds) | search result lpc.opengameart.org/comment/106621; find the parent page before use | CC0 (search snippet) | None | Wood crack, break, plank snaps | good (confirm pack page) |
| OpenGameArt "cc0 sounds library" | opengameart.org/content/cc0-sounds-library | CC0 per title; not opened | None | General fallback | unverified |
| Freesound.org | freesound.org (filter Licence = Creative Commons 0) | Per-sound; many CC-BY or CC-BY-NC | CC0 only: none | Bow creak/twang, rope snap, crowd ambience, specific wood knocks | good; **no specific CC0 sound pages confirmed** (Freesound requires login; search found e.g. freesound.org/s/89391 which is CC-BY 4.0, not CC0) |
| Sonniss GDC Game Audio Bundles | sonniss.com/gdc-bundle-license (licence text not read directly) | Royalty-free, commercial use allowed per third-party summaries; no attribution; do not resell or redistribute the raw files | None reported | Higher-quality bow, rope, ambience, crowd | good quality; **verify official licence text before use** |
| OpenGameArt "Arrow hit twang" | opengameart.org (arrow twang page) | CC-BY-SA 3.0 / GPL (search snippet) | n/a | n/a | REJECT (share-alike) |
| OpenGameArt "water splashes" (Michel Baradari) | opengameart.org/content/water-splashes | CC-BY 3.0 | Credit author per page | n/a | Acceptable fallback only if CC0 splashes are not enough |

Gap: no verified CC0 bow creak/twang or rope snap. Best leads are Sonniss bundles, Freesound CC0 filter, and the Tinysized SFX arrow sounds.

## 4. Music

| Candidate | Source | Licence | Attribution | Use in Nockdown | Style fit |
|---|---|---|---|---|---|
| Kenney Music Jingles | kenney.nl/assets/music-jingles | CC0 (see above) | None | Stingers | good for stingers, not loops |
| OGA "Happy Clappy Loop" (OwlishMedia) | opengameart.org/content/happy-clappy-loop | CC0 (search snippet) | None | Workshop bench / menu loop (upbeat piano) | good |
| OGA "Loop Town" (Fupi) | opengameart.org (search "loop town") | CC0 (search snippet); piano, bass, drums, harp | None | Harbour / fair loop | good |
| OGA "Magic Town" (controllerhead) | opengameart.org/content/magic-town | CC0 (search snippet) | None | Moonlit stage / whimsical | good |
| OGA "Flowerbed Fields [Loop]" (Zane Little) | opengameart.org/content/flowerbed-fields-loop | CC0 (search snippet) | None | Chiptune cheerful loop | placeholder only (chiptune) |
| OGA "Two Simple Game Music Loops" (qubodup) | opengameart.org (search by title) | CC0 (search snippet) | None | Menu / level loops | placeholder only |
| Kevin MacLeod, incompetech.com | incompetech.com/music/royalty-free/faq.html (read directly) | CC-BY 4.0 | Required. Format: `"Title" Kevin MacLeod (incompetech.com)`, then `Licensed under Creative Commons: By Attribution 4.0`, then `https://creativecommons.org/licenses/by/4.0/`. Show in credits screen; keep a copy of the track page as proof | Large catalogue of whimsical/theatrical tracks | good; choose CC-BY and accept credits |
| FreePD.com | freepd.com | Public domain claimed, but the site says hosting and maintenance have ceased and no licence statement was found | n/a | n/a | DOUBT: do not rely on it; if a track is wanted, find a mirror with clear PD/CC0 statement |
| OGA "Bubble Gum Groovin'" and soundimage wacky loop | opengameart.org | CC-BY (search snippet) | Credit per page | n/a | Acceptable if attribution is given |

## 5. Godot addons and tools

| Candidate | Source | Licence | Attribution | Use in Nockdown | Style fit |
|---|---|---|---|---|---|
| GUT (Godot Unit Test) | github.com/bitwes/Gut (licence at addons/gut/LICENSE.md) | MIT | Keep licence file | Unit tests (already planned); 9.x targets Godot 4.x, check branch for 4.8 | n/a |
| Phantom Camera | github.com/ramokz/phantom-camera; Godot Asset Library | MIT | Keep licence file | Camera follow of arrow, shake, zoom to targets | n/a |
| GDNative-Ropesim (mphe) | Godot asset 2334; github.com/mphe/GDNative-Ropesim | MIT (per search); GDExtension C++, Godot 4.2+ | Keep licence | Verlet rope visuals | caution: binary extension on Android, check build support |
| godot-pixel-rope (Donitzo) | github.com/Donitzo/godot-pixel-rope | MIT (per search); GDScript | Keep licence | Rope visual reference | pixel look, reference only |
| Rope2D (TheOddDucky) | Godot Asset Library | MIT (per search); built from RigidBody2D chains | Keep licence | Physics rope bridge reference | reference; we likely write our own with PinJoint2D |
| Kenney asset ports (Calinou / Lopano) | Godot Asset Library assets 793, 794, 795, 796, 1837, 1839 | CC0 | None | Convenient copies of Kenney audio | check each README |

No ready-made trajectory helper was verified; a simple GDScript parabola preview is trivial to write.

## 6. Tools for our own art (mention only)

- Inkscape (GPL tool, output is ours) for vector peg figures, props, backdrops.
- Godot's own Polygon2D / Line2D / Curve for greybox shapes and rope visuals.
- Kenney also offers its own free tools and the Shape pack as reference; licences not checked here.

## Recommended starter set (download in this order)

1. Bricolage Grotesque (OFL 1.1): display font, decided already.
2. Inter (OFL 1.1): UI font.
3. GUT (MIT): tests for physics/gameplay logic.
4. Kenney Impact Sounds (CC0): wood knocks and clatters; core feel of the game.
5. Kenney Interface Sounds + UI Audio (CC0): menu feedback.
6. Kenney Particle Pack (CC0): dust and splash sprites, tintable to palette.
7. Kenney Physics Assets (CC0): crate/plank placeholders; vectors recolour to maple/walnut.
8. Kenney Shape Characters (CC0): placeholder characters until peg figures exist.
9. Fantasy Sound Effects Tinysized (CC0): arrow and water-drop sounds.
10. 6 short water splashes (CC0): splash.
11. "well done" applause (CC0): win feedback.
12. Kenney Music Jingles (CC0): win/lose stingers.
13. Happy Clappy Loop and Magic Town (CC0): first music loops.
14. Phantom Camera (MIT): camera work once arrow-follow is needed.
15. Kenney Board Game Icons (CC0): HUD icons; tint to palette.

## Gaps (make ourselves)

- Peg-figure characters (player teal, enemies): build in Inkscape as layered SVG (head circle, rounded body, flat base), export PNG at 2x; or Polygon2D/draw in Godot for the greybox.
- Toy-theatre backdrops per region and parallax cards: flat painted-card shapes (layered SVG or Godot ColorRect/Polygon2D with paper texture overlay).
- Curtains, stage floor, ropes, bridges, lanterns, brass hardware: simple vector shapes plus Line2D for ropes; carve texture from a procedural noise or hand-drawn grain.
- Bow creak/twang, rope snap, crowd/theatre ambience: not found as verified CC0; plan to check Sonniss bundles and Freesound CC0 filter, or record foley ourselves.
- Wood chips and splash particles: use Kenney particle sprites or Godot CPUParticles2D with small polygon textures.
- Region-specific music (snow fair, clockwork tower): choose from CC0 loops or Kevin MacLeod (CC-BY).

## Licence doubts

- Kenney and OpenGameArt pages could not be fetched directly (403): all CC0 claims there rely on search-result summaries. Re-verify on download.
- Calinou's kenney-interface-sounds GitHub shows "other" licence in the sidebar vs CC0 in the README; prefer Kenney's own download.
- Sonniss: official licence text not read; confirm redistribution rules (do not ship raw files as a library).
- FreePD: site reports it has ceased; no licence text seen.
- itch.io pixel packs: licences unknown, rejected.
- Freesound: no specific CC0 sound pages confirmed; check licence per sound.

## Sources checked

- https://raw.githubusercontent.com/ateliertriay/bricolage/main/OFL.txt
- https://raw.githubusercontent.com/rsms/inter/master/LICENSE.txt
- https://fonts.google.com/specimen/Bricolage+Grotesque/license (title only)
- https://fonts.google.com/specimen/Inter/license (title only)
- https://incompetech.com/music/royalty-free/faq.html
- https://freepd.com/
- https://kenney.nl/assets/particle-pack, /physics-assets, /impact-sounds, /ui-pack, /interface-sounds, /support (403; via search snippets only)
- https://opengameart.org/content/physics-assets (403; via search)
- https://opengameart.org/content/particle-pack-80-sprites
- https://kenney.nl/assets/pirate-pack, https://www.kenney.nl/assets/board-game-icons, https://kenney.nl/assets/rpg-audio, https://kenney.nl/assets/music-jingles
- https://github.com/Calinou/kenney-interface-sounds
- https://github.com/ramokz/phantom-camera
- https://github.com/bitwes/Gut
- https://godotengine.org/asset-library/asset/2334 (Ropesim)
- https://github.com/Donitzo/godot-pixel-rope
- https://opengameart.org/content/fantasy-sound-effects-tinysized-sfx
- https://opengameart.org/content/6-short-water-splashes
- https://opengameart.org/content/water-splash-and-sand-footsteps
- https://opengameart.org/content/well-done
- https://opengameart.org/content/happy-clappy-loop
- https://opengameart.org/content/magic-town
- https://opengameart.org/content/flowerbed-fields-loop
- https://opengameart.org/content/2d-wooden-box
- https://opengameart.org/content/wooden-boxes-crates
- https://robertoanta.itch.io/free-rpg-wooden
- https://www.sonniss.com/gdc-bundle-license (referenced; text not read)
