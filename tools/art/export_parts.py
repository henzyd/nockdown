"""Export the peg figures as one SVG per part: assets/sprites/characters/<figure>/<part>.svg.

    python3 -I tools/art/export_parts.py [output dir]      (default: assets/sprites/characters)

Every part of every figure shares one viewBox in figure space (origin = centre of the base
bottom, y up is negative), so stacked at the same position the parts line up. Godot imports
the SVGs at 2x (svg/scale=2.0 in the .import files) and the game draws them at node scale 0.5.
The geometry lives in characters.py (also used by build_board.py): change the art there.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from characters import (archer_parts, dummy_parts, player_parts, runner_parts, shield_parts,
                        RUNNER_LEAN)

# Figure-space viewBox shared by every part: x, y, width, height. Keep in sync with
# PegFigureArt.ORIGIN / SIZE in src/gameplay/view/peg_figure_art.gd.
VIEWBOX = (-56, -148, 112, 154)
EYES = ("dots", "sleepy", "spiral", "x")


def _wrap(figure, svg):
    return f'<g transform="{RUNNER_LEAN}">{svg}</g>' if figure == "runner" else svg


def figure_files(figure):
    """Returns {part file name: (Fig, svg fragment)} for one figure."""
    out = {}
    if figure == "player":
        f, parts = player_parts("p")
        _, drawn = player_parts("p", drawn=1.0)
        extra = {"arm_bow_drawn": drawn["arm_bow"]}
    elif figure == "dummy":
        f, parts = dummy_parts("p")
        extra = {}
    elif figure == "archer":
        f, parts = archer_parts("p")
        _, drawn = archer_parts("p", drawn=1.0)
        extra = {"arm_bow_drawn": drawn["arm_bow"]}
    elif figure == "shield":
        f, parts = shield_parts("p")
        extra = {}
    else:
        f, parts = runner_parts("p")
        extra = {}
    for name, svg in {**parts, **extra}.items():
        if name != "head":
            out[name] = svg
    for eyes in EYES:  # head variants: neck, head, painted face
        maker = {"player": player_parts, "dummy": dummy_parts, "archer": archer_parts,
                 "shield": shield_parts, "runner": runner_parts}[figure]
        out["head_" + eyes] = maker("p", eyes=eyes)[1]["head"]
    return f, {k: _wrap(figure, v) for k, v in out.items()}


def svg_document(fig, fragment):
    x, y, w, h = VIEWBOX
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w}" height="{h}">'
            f'<defs>{"".join(fig.defs)}</defs>{fragment}</svg>\n')


def main():
    root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2] / "assets/sprites/characters"
    count = 0
    for figure in ("player", "dummy", "archer", "shield", "runner"):
        fig, files = figure_files(figure)
        folder = root / figure
        folder.mkdir(parents=True, exist_ok=True)
        for name, fragment in files.items():
            (folder / f"{name}.svg").write_text(svg_document(fig, fragment))
            count += 1
    print(f"wrote {count} part files to {root}")


if __name__ == "__main__":
    main()
