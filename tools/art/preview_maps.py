"""Preview the backdrops of one module, animated, in a browser.

    python3 -I tools/art/preview_maps.py backdrops_a <output dir>
    cd <output dir> && python3 -m http.server 8801      then open http://localhost:8801/preview.html

The module must define MAPS = [(key, name, note, motion, fn, pool), ...] (see tools/art/backdrops.py)."""
import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from backdrop_css import CSS
from backdrops import svg

mod = importlib.import_module(sys.argv[1])
out = pathlib.Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
cards = ""
for key, name, note, motion, fn, pool in mod.MAPS:
    s = svg(key, fn, f"{name}: {note}", with_actors=True, pool=pool, style="width: 960px; height: auto; display: block")
    cards += (f'<section style="margin: 0 0 28px"><h3 style="margin: 0 0 6px; font: 600 18px Inter, sans-serif">{key} · {name}</h3>{s}'
              f'<p style="margin: 6px 0 0; font: 14px Inter, sans-serif">{note}<br><b>Moves:</b> {motion}</p></section>')
(out / "preview.html").write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>body{{margin:24px;background:#F3ECDF}}{CSS}</style></head><body>{cards}</body></html>')
print("wrote", out / "preview.html", len(mod.MAPS), "maps")
