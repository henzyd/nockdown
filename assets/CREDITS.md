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

## Audio

| File or folder | Pack | Author | Library path | Source | Licence | Added |
|---|---|---|---|---|---|---|

## Sprites, textures and UI

| File or folder | Pack | Author | Library path | Source | Licence | Added |
|---|---|---|---|---|---|---|

## Code add-ons

| Folder | Add-on | Author | Source | Licence | Added |
|---|---|---|---|---|---|
| `addons/gut/` | GUT (Godot Unit Test) | bitwes and contributors | [github.com/bitwes/Gut](https://github.com/bitwes/Gut) | MIT, full text in `addons/gut/LICENSE.md` | 2026-12-22 |

## Original work

- `icon.svg`: drawn for Nockdown.
- Greybox shapes in `src/gameplay/view/*.gd` (crates, pegs, arrows): drawn in code for Nockdown.
