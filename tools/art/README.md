# Character art source

`characters.py` draws Nockdown's peg figures as SVG from one set of shapes (base, body,
collar, belt, neck, head, hat, bow arm, shield). `build_board.py` lays them out as board 7
of the design canvas for review:

```bash
python3 -I tools/art/build_board.py /tmp/nockdown-board
```

It writes `project/Characters.dc.html` (the canvas board) and `preview.html` (open in a
browser).

## Game parts

`export_parts.py` writes one SVG per part per figure into `assets/sprites/characters/<figure>/`
(default; or pass another folder), from the same shapes:

```bash
python3 -I tools/art/export_parts.py
```

- Figures: `player`, `dummy`, `archer`, `shield`, `runner`.
- Parts: `base` (runner: `legs`), `body`, `head_dots`, `head_sleepy`, `head_spiral`, `head_x`,
  `hat` (not the dummy), plus `quiver` and `arm_bow` (player), `cape`, `arm_bow` and
  `arm_bow_drawn` (archer; the player has `arm_bow_drawn` too), `shield` (shield bearer).
- Every part uses the viewBox `-56 -148 112 154` in figure space (origin = centre of the base
  bottom, y up negative), so stacked parts line up. Gradients are inside each file.
- The runner's lean (`RUNNER_LEAN` in `characters.py`) is baked into each of its parts.
- Godot imports them at 2x: after re-exporting, run the editor or
  `godot --headless --path . --import`. New files need `svg/scale=2.0` in their `.import`
  (existing ones keep it).
- `src/gameplay/view/peg_figure_art.gd` (`PegFigureArt`) stacks the parts in game; keep its
  `ORIGIN`, the part lists and the glint position in step with this folder.

## Heroes and boards

- `heroes.py`: the eight purchasable heroes (the player figure with another hat and accessory).
- `backdrops.py` (helpers and the first 20 maps), `backdrops_a.py` to `backdrops_d.py` (the other 40), `catalog.py` (the 60 in order),
  `backdrop_css.py` (their animation), `preview_maps.py` (one module in a browser), `build_backdrops.py` (boards 8 to 8d). How to write a map: `BACKDROPS.md`.
- `build_progression_boards.py <out> <curves.json>`: boards 15 (Heroes) and 16 (Progression), from real numbers exported by the balance simulation.

Edit shapes only in `characters.py`; `build_board.py` and the exporter both read it.

## Special arrows

`arrowheads.py` is the single source for the 16 arrowheads (Blunt and 15 specials): prices,
uses, icons, the launch, hit and after-effect of each, and the shared statuses. From it:

```bash
python3 -I tools/art/write_arrowheads_doc.py          # docs/ARROWHEADS.md
python3 -I tools/art/build_arrow_board.py /tmp/arrows  # canvas board: the fifteen
python3 -I tools/art/build_arrow_motion.py /tmp/arrows # canvas boards: statuses and the animations
```

The animations are CSS keyframes inside each board; they stop on a representative frame
when the viewer has Reduce Motion on.

