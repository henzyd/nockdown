# Credits and third-party assets

Every third-party asset in the game is listed here with its source and licence
(CLAUDE.md). Assets made for Nockdown are listed too, so their origin is clear.

Rules: CC0 first; CC-BY and SIL OFL allowed with the credit recorded here; MIT for code.
Keep a copy of each CC-BY or OFL licence in `assets/licenses/`.

## Where third-party assets come from

Downloaded packs live in the shared library `../assets` (next to this repo), grouped by
source, already virus-scanned and licence-checked. Its `README.md` lists every pack and its
`MANIFEST.md` holds the download URLs and SHA-256 hashes.

To use one in Nockdown, copy only the files the game needs into this repo's `assets/`
(Godot can't load files outside the project), then add a row below with the library path it
came from.

## Fonts

| File | Asset | Author | Library path | Source | Licence | Added |
|---|---|---|---|---|---|---|
| `assets/fonts/bricolage_grotesque_variable.ttf` | Bricolage Grotesque, variable | The Bricolage Grotesque Project Authors | `google-fonts/bricolage-grotesque/` | [github.com/google/fonts/tree/main/ofl/bricolagegrotesque](https://github.com/google/fonts/tree/main/ofl/bricolagegrotesque) | SIL OFL 1.1, `assets/licenses/OFL_bricolage_grotesque.txt` | 2026-12-22 |
| `assets/fonts/inter_variable.ttf` | Inter, variable | The Inter Project Authors | `google-fonts/inter/` | [github.com/google/fonts/tree/main/ofl/inter](https://github.com/google/fonts/tree/main/ofl/inter) | SIL OFL 1.1, `assets/licenses/OFL_inter.txt` | 2026-12-22 |

## Audio

| File or folder | Pack | Author | Library path | Source | Licence | Added |
|---|---|---|---|---|---|---|
| `assets/audio/sfx/tinysized_sfx/` (9 files) | Fantasy Sound Effects (Tinysized SFX) | Vehicle | `opengameart/tinysized-sfx_vehicle/` | [opengameart.org/content/fantasy-sound-effects-tinysized-sfx](https://opengameart.org/content/fantasy-sound-effects-tinysized-sfx) | CC0 1.0 | 2026-12-22 |
| `assets/audio/sfx/kenney_impact_sounds/` (25 files) | Impact Sounds 1.0 | Kenney | `kenney/impact-sounds/` | [kenney.nl/assets/impact-sounds](https://kenney.nl/assets/impact-sounds) | CC0 1.0 | 2026-12-22 |
| `assets/audio/sfx/kenney_interface_sounds/` (5 files) | Interface Sounds | Kenney | `kenney/interface-sounds/` | [kenney.nl/assets/interface-sounds](https://kenney.nl/assets/interface-sounds) | CC0 1.0 | 2026-12-22 |
| `assets/audio/sfx/kenney_ui_audio/` (4 files) | UI Audio | Kenney | `kenney/ui-audio/` | [kenney.nl/assets/ui-audio](https://kenney.nl/assets/ui-audio) | CC0 1.0 | 2026-12-22 |
| `assets/audio/music/kenney_music_jingles/` (2 files) | Music Jingles (Pizzicato) | Kenney | `kenney/music-jingles/` | [kenney.nl/assets/music-jingles](https://kenney.nl/assets/music-jingles) | CC0 1.0 | 2026-12-22 |
| `assets/audio/sfx/oga/well_done.ogg` | "Well done" | qubodup | `opengameart/well-done_qubodup/` | [opengameart.org/content/well-done](https://opengameart.org/content/well-done) | CC0 on the page; credited in case the older CC-BY 3.0 label applies | 2026-12-22 |
| `assets/audio/music/happy_clappy_loop.ogg` | Happy Clappy Loop | OwlishMedia | `opengameart/happy-clappy-loop_owlishmedia/` | [opengameart.org/content/happy-clappy-loop](https://opengameart.org/content/happy-clappy-loop) | CC0 1.0 | 2026-12-22 |

## Sprites, textures and UI

| File or folder | Pack | Author | Library path | Source | Licence | Added |
|---|---|---|---|---|---|---|
| `assets/textures/particles/` (dirt, smoke, spark, star; scaled to 128 px) | Particle Pack | Kenney | `kenney/particle-pack/` | [kenney.nl/assets/particle-pack](https://kenney.nl/assets/particle-pack) | CC0 1.0 | 2026-12-22 |

## Code add-ons

| Folder | Add-on | Author | Source | Licence | Added |
|---|---|---|---|---|---|
| `addons/gut/` | GUT (Godot Unit Test) | bitwes and contributors | [github.com/bitwes/Gut](https://github.com/bitwes/Gut) | MIT, full text in `addons/gut/LICENSE.md` | 2026-12-22 |

## Original work

- `icon.svg`: drawn for Nockdown.
- Greybox shapes in `src/gameplay/view/*.gd` (crates, pegs, arrows): drawn in code for Nockdown.
