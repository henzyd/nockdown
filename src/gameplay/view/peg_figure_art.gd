class_name PegFigureArt
extends Node2D
## The approved turned-wood art for one peg figure, stacked from part sprites
## (assets/sprites/characters/<kind>/<part>.svg, made by tools/art/export_parts.py).
## Origin = centre of the base bottom; y up is negative; art units are the SVG's
## units, so the node scale stays 1. The SVGs import at 2x, hence sprite scale 0.5.
## Owners place it so the base bottom sits on the surface (PegEnemy: capsule bottom).

const PART_PATH := "res://assets/sprites/characters/%s/%s.svg"
const SPRITE_SCALE := 0.5
## Figure-space top-left of the viewBox every part shares (tools/art/export_parts.py).
const ORIGIN := Vector2(-56.0, -148.0)
const EYES: Array[StringName] = [&"dots", &"sleepy", &"spiral", &"x"]
const FLASH_PALE := Color(1.5, 1.45, 1.4)
const BRASS := Color("#D9A441")
const PAPER := Color("#FFFDF8")

## Per kind: draw order back to front ("head" picks the eye variant), the eyes
## the figure normally wears, the figure-space y of its highest point, and the
## bow arm's pivot (the bow centre) where it has one.
const KINDS := {
	"player": {
		"order": ["quiver", "base", "body", "head", "hat", "arm_bow"],
		"eyes": &"dots", "top": -138.0, "bow": Vector2(26, -58),
	},
	"dummy": {
		"order": ["base", "body", "head"],
		"eyes": &"sleepy", "top": -120.0,
	},
	"archer": {
		"order": ["cape", "base", "body", "head", "hat", "arm_bow"],
		"eyes": &"dots", "top": -143.0, "bow": Vector2(-26, -58), "glint": Vector2(-30, -96),
	},
	"shield": {
		"order": ["base", "body", "head", "hat", "shield"],
		"eyes": &"dots", "top": -128.0,
	},
	"runner": {
		"order": ["legs", "body", "head", "hat"],
		"eyes": &"dots", "top": -120.0,
	},
}

var kind := "dummy"
var eyes: StringName = &"dots"
var windup := 0.0
var is_down := false
var _spec: Dictionary
var _layers: Dictionary = {}  # part name -> Sprite2D, in draw order
var _glint: Node2D


func _init(p_kind := "dummy") -> void:
	kind = p_kind if KINDS.has(p_kind) else "dummy"
	if kind != p_kind:
		push_error("PegFigureArt: unknown figure kind '%s'" % p_kind)
	_spec = KINDS[kind]
	eyes = _spec["eyes"]
	for part: String in _spec["order"]:
		_add_layer(part)
	if _spec.has("glint"):
		_glint = Node2D.new()  # last child: drawn over the sprites
		_glint.name = "Glint"
		_glint.draw.connect(_draw_glint)
		add_child(_glint)


## Part names in draw order (back to front).
func layer_names() -> PackedStringArray:
	return PackedStringArray(_layers.keys())


func layer(part: String) -> Sprite2D:
	return _layers.get(part) as Sprite2D


## Eyes the figure wears when nothing is happening to it.
func normal_eyes() -> StringName:
	return _spec["eyes"]


## Figure-space y of the highest point (hat tip), for health bars and stars.
func top_y() -> float:
	return _spec["top"]


## Swap the painted face: dots, sleepy, spiral (stunned) or x (out).
func set_eyes(variant: StringName) -> void:
	if variant == eyes or not EYES.has(variant):
		return
	eyes = variant
	(_layers["head"] as Sprite2D).texture = _texture("head_" + variant)


## Pale hit flash. The tint is a modulate, so it also works for other colours.
func set_flash(on: bool, tint := FLASH_PALE) -> void:
	modulate = tint if on else Color.WHITE


## Wind-up / draw, 0..1. Bow figures pull the string back while above 0 and the
## archer shows its brass glint, which grows with the ratio.
func set_windup(ratio: float) -> void:
	ratio = 0.0 if is_down else clampf(ratio, 0.0, 1.0)
	var was_drawn := windup > 0.0
	windup = ratio
	if (ratio > 0.0) != was_drawn and _layers.has("arm_bow"):
		(_layers["arm_bow"] as Sprite2D).texture = _texture("arm_bow_drawn" if ratio > 0.0 else "arm_bow")
	if _glint != null:
		_glint.queue_redraw()


## Rotate the bow arm about the bow centre (radians, 0 = level shot).
func set_aim(angle: float) -> void:
	if _layers.has("arm_bow"):
		(_layers["arm_bow"] as Sprite2D).rotation = angle


## Out of the fight: X eyes, no wind-up.
func set_down() -> void:
	set_windup(0.0)
	is_down = true
	set_eyes(&"x")


func _add_layer(part: String) -> void:
	var sprite := Sprite2D.new()
	sprite.name = part.capitalize().replace(" ", "")
	sprite.centered = false
	sprite.scale = Vector2.ONE * SPRITE_SCALE
	var texture_name := ("head_" + eyes) if part == "head" else part
	sprite.texture = _texture(texture_name)
	if part == "arm_bow" and _spec.has("bow"):
		var pivot: Vector2 = _spec["bow"]
		sprite.position = pivot
		sprite.offset = (ORIGIN - pivot) / SPRITE_SCALE
	else:
		sprite.offset = ORIGIN / SPRITE_SCALE
	add_child(sprite)
	_layers[part] = sprite


func _texture(part_file: String) -> Texture2D:
	return load(PART_PATH % [kind, part_file]) as Texture2D


func _draw_glint() -> void:
	if windup <= 0.0:
		return
	var r := 7.0 + 9.0 * windup
	var c: Vector2 = _spec["glint"]
	var points := PackedVector2Array()
	for p in [Vector2(0, -r), Vector2(0.22 * r, -0.22 * r), Vector2(r, 0), Vector2(0.22 * r, 0.22 * r),
			Vector2(0, r), Vector2(-0.22 * r, 0.22 * r), Vector2(-r, 0), Vector2(-0.22 * r, -0.22 * r)]:
		points.append(c + p)
	_glint.draw_colored_polygon(points, BRASS)
	var outline := points.duplicate()
	outline.append(points[0])
	_glint.draw_polyline(outline, PAPER, 1.5)
	_glint.draw_circle(c, 3.0, PAPER)
