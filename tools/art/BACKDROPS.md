# Writing a Nockdown backdrop

A backdrop is one Python function that returns SVG markup for a painted-card scene. They are
drawn as design drafts for the canvas now and exported as sprites for Godot later, so keep
them plain SVG: shapes, gradients, no filters, no `<image>`, no fonts, no external references.

Look at `backdrops.py` first: it has 20 finished examples (`w1_pegboard` … `m4_backstage`) and
every helper below. Copy their level of finish and their style.

## The function

```python
def n1_pyramids(p):          # p = unique id prefix for gradients, e.g. "n1d"
    defs, s = sky(p, "#F2D9B0", "#F8EBCF")     # sky() returns (defs_markup, sky_rect_markup)
    defs += rad(p + "sun", [(0, "#FFF1C9", .9, ), ...])   # extra gradients: append to defs
    far = "..."              # the painted scene (SVG markup string)
    near = "..."             # a lip of foreground card / waves / hills just behind the table
    return defs, [("sky", s), ("far", far), ("near", near)]
```

* Always return `(defs, [("sky", ...), ("far", ...), ("near", ...)])`, in that order.
* Gradient and pattern ids must start with `p` (the prefix) so 100+ copies on one page never clash.
* Never draw the tabletop or any figure: `compose()` adds the wooden tabletop (y 980..1080), the
  player on a perch, an archer on a crate stack and a dummy on top of your near layer.
* A module exposes `MAPS = [(key, name, note, motion, fn, pool), ...]` in the order given to you:
  `key` short id (e.g. "n1"), `name` 2–3 words, `note` one sentence about the picture,
  `motion` one sentence about what moves, `fn` the function, `pool` True for night scenes
  (puts a soft pool of light on the table under the cast so teal/red figures keep their edge).

## Canvas and the cast (game coordinates, viewBox 0 0 1920 1080)

* Table top edge y = 980; the wooden deck covers y 980..1080, so anything below y 980 is hidden.
* Perch: x 200..380 from y 820 down; the player stands on it at x 326 (head about y 690).
* Crate stack: x 1105..1195, y 800..980; an archer stands on it (head about y 690, hood tip y 657).
* Training dummy: x 1620, standing on the table (head about y 860..880 is its top, so it is short).
* So the cast lives in roughly x 200..1700, y 650..980. The playfield above it (y 150..650) is
  where arrows fly: keep it calm.

## Readability rules (these are requirements, a scene that breaks them gets redone)

1. Backdrops are low-contrast and muted: soft, slightly greyed colours; the strongest values and
   saturation belong to the figures (teal player, curtain-red enemies, maple dummy).
2. No solid dark mass and no small bright high-contrast detail in the playfield. Dark scenes
   (night, caves) are lifted to mid-tone (about #2B3A67..#5A6AA0 or similar) and set `pool=True`.
3. The brightest warm colour on screen is reserved for the archer's wind-up glint (#D9A441). Use
   dull brass (`BRASS_DIM` = #C4AA68) and soft cream/yellow glows, never a saturated gold or orange
   dot. Fire/lava scenes use muted red-ember and soft peach, never a hot yellow-white blob.
4. Do not repeat the teal of the player (#17706E) or curtain red (#C8401F) as strong shapes
   right behind where figures stand. Muted, greyed versions are fine.
5. Original art only. No real logos, flags, brands, characters or copyrighted designs. Generic
   landmarks (a pyramid, a pagoda, a windmill) are fine as simple shapes.
6. Toy-theatre look: scenery is cut paper / painted card. Layer shapes with `shadow_card()`
   (a soft offset shadow under each card) so the cards read as separate sheets in depth.

## Motion (every backdrop must move a little, quietly)

Ambient CSS animation that loops forever, built with `an(kind, inner, dur, delay, origin)`:

| kind | what it does | notes |
|---|---|---|
| `spin` / `spin rev` | rotates 360° linear | give `origin=(cx, cy)`; dur in seconds (bigger = slower) |
| `tick` | rotates 360° in 60 steps | a second hand: dur 60, origin = pivot |
| `sway` | ±3° | lamps, ropes, hanging things; origin = where it hangs from |
| `swing` | ±9° | pendulums; origin = pivot |
| `flag` | ±10° | small flags / bunting; origin = attach point |
| `flutter` | ±1.2° | paper sheets; origin near the pin |
| `sweep` | ±6° | light beams; origin = the lamp |
| `bob` | up and down 12 px | boats, balloons, floating things |
| `wave` | side to side ±26 px | water layers |
| `drift` | side to side ±60 px | clouds, fog, smoke |
| `glide` | crosses the whole screen left to right, linear | birds, shooting stars (dur 40..70) |
| `twinkle` | opacity .25 ↔ 1 | stars, lights, windows |
| `pulse` | opacity .5 ↔ 1 | glows, halos |
| `fall rev` | the same, but RISES forever | bubbles, embers, sparks, spores, rising smoke |
| `fall` | falls 1080 px, linear, forever | use `snowfall(seed)` for snow; for ash / leaves / petals build your own two-copy layer like `snowfall` does (second copy translated by `-H`) |
| `march` | dashed line stroke-dashoffset | put `class="an march"` on a path with `stroke-dasharray="8 10"` |

Rules for animation:
* Wrap the element in `an(...)` at the top level of your `far` or `near` string, never inside a
  `<g transform=...>` of your own: `origin` is in viewBox coordinates (the 1920×1080 space), so the
  group you wrap should draw its content in those absolute coordinates.
* Use a negative delay (the `delay` argument) so the scene is already mid-motion on load, and vary
  durations and delays between neighbours so nothing moves in lockstep.
* Keep it ambient: no more than about 12–14 separate animations per backdrop; sprinkle groups of
  stars/flakes/fireflies inside one `an()` wrapper instead of animating each one (twinkle two or
  three groups with different delays). Nothing may start hidden.
* Never animate anything over the cast area in a way that hides it. Big moving things stay in the
  sky or the far distance. Snow, ash, petals and similar should be drawn in `near`, so they fall in
  front of the scenery.

## Helpers in `backdrops.py` (import with `from backdrops import *`)

`W, H, TABLE` (1920, 1080, 980) · `rng(seed)` · `shadow_card(d, fill, edge=None, sw=3, dy=10, op=.13)`
· `wave_path(y, amp, wl, phase)` · `hills(y, amp, wl, phase, fill, edge=None, dy=10)` (a rolling hill card
down to y 1000) · `lin(id, stops, x2=0, y2=1)` / `rad(id, [(offset, colour, opacity)...], cx, cy, r)` ·
`sky(p, top, bottom, mid=None)` · `an(...)` · `snowfall(seed)` · `motes(seed, n, x0, x1, y0, y1, color)` ·
`sparkle(x, y, r, fill, op)` · `cloud(x, y, scale, fill, shadow=True)` · `gear(cx, cy, r, teeth, fill, stroke, rot)` ·
`pine(x, base_y, height, fill, snow_fill)` · `stripes_tent(...)` · `balloon(x, y, r, c1, c2)` ·
`waves(ybase, [colours], amp, wl, seed)` (animated water bands) · `sailboat`, `gull`, `bunting` · colour
constants `INK, WALNUT, MAPLE, MAPLE_LIGHT, RED, RED_DARK, TEAL, BRASS, PAPER, STEEL, BRASS_DIM` and
`darken(hex, f)`, `lighten(hex, f)`. Add your own small helpers in your module (palm tree, volcano,
pagoda ...); do not edit `backdrops.py`.

## Check your work

```bash
python3 -I tools/art/preview_maps.py backdrops_a /tmp/maps_a      # your module name, any output dir
cd /tmp/maps_a && python3 -m http.server 8801                      # leave it running in the background
```
Open `http://localhost:8801/preview.html` in the browser pane, scroll through every map, and check:
the scene reads as what its name says; figures (player at left on the perch, archer on the crates,
dummy at right) stay clearly readable; nothing harsh or bright sits behind them; layers look like cut
cards with soft shadows; the motion works (wait a few seconds and compare two screenshots); no shape is
clipped awkwardly or floats in mid-air; nothing is left unfinished. Fix what is wrong, once or twice,
then stop. Stop the http server when you are done.
