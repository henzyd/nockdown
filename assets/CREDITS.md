# Credits and third-party assets

Every third-party asset in the game is listed here with its source and licence
(CLAUDE.md). Assets made for Nockdown are listed too, so their origin is clear.

Rules: CC0 first; CC-BY and SIL OFL allowed with the credit recorded here; MIT for code.
Keep a copy of each licence in `assets/licenses/` and next to the files. Check the
licence on the asset's own page at download time and record the date.

Every file below was downloaded on 2026-12-22 into quarantine, scanned with ClamAV 1.5.5
(signatures 28219) as an archive and again after unpacking, checked for executables and
unsafe paths, and only then copied here. Hashes of the original downloads are in
`docs/assets/download-manifest.md`.

## Fonts

| File | Asset | Author | Source | Licence | Added |
|---|---|---|---|---|---|
| `assets/fonts/bricolage_grotesque_variable.ttf` (from `BricolageGrotesque[opsz,wdth,wght].ttf`) | Bricolage Grotesque, variable | The Bricolage Grotesque Project Authors | [github.com/google/fonts/tree/main/ofl/bricolagegrotesque](https://github.com/google/fonts/tree/main/ofl/bricolagegrotesque) | SIL OFL 1.1, text in `assets/fonts/OFL_bricolage_grotesque.txt` | 2026-12-22 |
| `assets/fonts/inter_variable.ttf`, `inter_italic_variable.ttf` (from `Inter[opsz,wght].ttf`, `Inter-Italic[opsz,wght].ttf`) | Inter, variable | The Inter Project Authors | [github.com/google/fonts/tree/main/ofl/inter](https://github.com/google/fonts/tree/main/ofl/inter) | SIL OFL 1.1, text in `assets/fonts/OFL_inter.txt` | 2026-12-22 |

## Audio

WAV and MP3 sources were converted to Ogg Vorbis (oggenc, quality 5); file names kept.

| Folder | Pack (version) | Author | Source | Licence | Files | Planned use | Added |
|---|---|---|---|---|---|---|---|
| `assets/audio/sfx/tinysized_sfx/` | Fantasy Sound Effects (Tinysized SFX) | Vehicle (vehiclemusic.eu) | [opengameart.org/content/fantasy-sound-effects-tinysized-sfx](https://opengameart.org/content/fantasy-sound-effects-tinysized-sfx) | CC0 1.0 (page and included `readme.txt`) | 96 | Arrow, quiver, wood, whoosh and coin sounds | 2026-12-22 |
| `assets/audio/sfx/oga_applause/well_done.ogg` | "Well done" | qubodup | [opengameart.org/content/well-done](https://opengameart.org/content/well-done) | CC0 on the page; the file name says "CCBY3", so we credit the author in case the older CC-BY 3.0 applies | 1 | Applause on a stage clear | 2026-12-22 |
| `assets/audio/music/happy_clappy_loop.ogg` | Happy Clappy Loop | OwlishMedia | [opengameart.org/content/happy-clappy-loop](https://opengameart.org/content/happy-clappy-loop) | CC0 1.0 | 1 | Hub and Workshop-bench music | 2026-12-22 |
| `assets/audio/music/magic_town.ogg` | Magic Town | controllerhead | [opengameart.org/content/magic-town](https://opengameart.org/content/magic-town) | CC0 1.0 | 1 | Moonlit-stage music | 2026-12-22 |

Still needed: Kenney Impact Sounds, Interface Sounds, UI Audio and Music Jingles (kenney.nl
only serves them through its browser download button); water splashes (downloaded and
scanned clean, but it's a .7z archive and not unpacked yet).

## Sprites, textures and UI

| Folder | Pack | Author | Source | Licence | Planned use | Added |
|---|---|---|---|---|---|---|
| `assets/sprites/kenney_shape_characters/` | Shape Characters (1.0) | Kenney | [opengameart.org/content/shape-characters](https://opengameart.org/content/shape-characters) (Kenney's own mirror) | CC0 1.0, `License.txt` included | Placeholder characters until the peg figures exist. Kept PNG, spritesheets and SVG overview; dropped a Flash `.swf` preview and `.url` shortcuts | 2026-12-22 |

Still needed: Kenney Particle Pack, Physics Assets and Board Game Icons (browser download).

## Code add-ons

| Folder | Add-on | Author | Source | Licence | Added |
|---|---|---|---|---|---|
| `addons/gut/` | GUT (Godot Unit Test) | bitwes and contributors | [github.com/bitwes/Gut](https://github.com/bitwes/Gut) | MIT, full text in `addons/gut/LICENSE.md` | 2026-12-22 |

## Original work

- `icon.svg`: drawn for Nockdown.
- Greybox shapes in `src/gameplay/view/*.gd` (crates, pegs, arrows): drawn in code for Nockdown.
