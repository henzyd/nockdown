class_name StatusDraw
extends RefCounted
## Draws what an enemy's statuses look like (docs/ARROWHEADS.md, After-effect):
## a row of small icons above its head plus marks on the figure itself, in the
## enemy's own (unrotated) frame. Called from PegEnemy's overlay.

const INK := Color("#1E2230")
const BRASS := Color("#D9A441")
const SLOW := Color("#46679B")
const NIGHT := Color("#2B3A67")
const MAPLE := Color("#C98A4B")
const RED := Color("#C8401F")
const PAPER := Color("#FFFDF8")


## `top`: y of the hat tip; `base`: y of the base bottom; `t`: seconds, for motion.
static func draw(c: Node2D, s: StatusEffects, top: float, base: float, t: float) -> void:
	var ids := s.active()
	if ids.is_empty():
		return
	# Marks on the figure.
	if ids.has(&"chipped"):
		c.draw_polyline(PackedVector2Array([Vector2(-4, base - 92), Vector2(2, base - 82), Vector2(-3, base - 74), Vector2(3, base - 64)]), INK, 2.4)
	if ids.has(&"pinned"):
		c.draw_set_transform(Vector2(-26, base - 60))
		c.draw_circle(Vector2.ZERO, 7.0, BRASS)
		c.draw_arc(Vector2.ZERO, 7.0, 0.0, TAU, 16, Color("#8A6420"), 2.0)
		c.draw_set_transform(Vector2.ZERO)
	if ids.has(&"inked"):
		for p in [Vector2(-10, base - 100), Vector2(-2, base - 104), Vector2(6, base - 99), Vector2(-4, base - 94)]:
			c.draw_circle(p, 6.0, NIGHT)
	if ids.has(&"tangled"):
		c.draw_arc(Vector2(0, base - 10), 16.0, PI * 0.1, PI * 0.9, 10, MAPLE, 3.0)
		c.draw_arc(Vector2(0, base - 18), 16.0, PI * 0.1, PI * 0.9, 10, MAPLE, 3.0)
	if ids.has(&"lifted"):
		c.draw_line(Vector2(0, top), Vector2(0, top - 26), INK, 1.5)
		c.draw_circle(Vector2(0, top - 44), 18.0, NIGHT)
		c.draw_circle(Vector2(-6, top - 50), 4.0, Color(PAPER, 0.5))
	if ids.has(&"tickled"):
		var bob := sin(t * 10.0) * 3.0
		c.draw_string(ThemeDB.fallback_font, Vector2(14, top + 4 + bob), "ha ha", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, INK)
	# Icons above the head, one per status.
	var icons := ids.duplicate()
	for skip in [&"chipped", &"pinned", &"inked", &"tangled", &"lifted", &"tickled", &"stunned"]:
		icons.erase(skip)
	var x := -float(icons.size() - 1) * 13.0
	var y := top - (66.0 if ids.has(&"lifted") else 40.0)
	for id in icons:
		_icon(c, id, Vector2(x, y), t)
		x += 26.0


static func _icon(c: Node2D, id: StringName, at: Vector2, t: float) -> void:
	match id:
		&"slowed":  # a clock whose hand turns slowly
			c.draw_circle(at, 10.0, PAPER)
			c.draw_arc(at, 10.0, 0.0, TAU, 20, SLOW, 3.0)
			c.draw_line(at, at + Vector2.from_angle(t * 1.5 - PI / 2.0) * 7.0, INK, 2.0)
		&"squashed":
			c.draw_rect(Rect2(at - Vector2(9, 4), Vector2(18, 8)), Color("#555A66"))
		&"held":
			c.draw_arc(at, 8.0, PI * 0.2, PI * 1.6, 12, MAPLE, 3.0)
		&"flinch":
			c.draw_string(ThemeDB.fallback_font, at + Vector2(-4, 7), "!", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, RED)
		&"disarmed":
			c.draw_arc(at, 8.0, 0.0, TAU, 16, Color("#8C8F99"), 3.0)
			c.draw_line(at + Vector2(-8, 8), at + Vector2(8, -8), RED, 2.5)
