class_name Surface
extends StaticBody2D
## A fixed stage surface: the tabletop, the player's perch or a shelf.
# PLACEHOLDER: flat colour blocks until the stage-set art lands (docs/ROADMAP.md M1).

const FILL := {"tabletop": Color("#C98A4B"), "perch": Color("#C98A4B"), "shelf": Color("#6B4226")}
const EDGE := Color("#6B4226")

var kind: String
var size: Vector2


func _init(p_kind: String, rect: Rect2) -> void:
	kind = p_kind
	size = rect.size
	position = rect.position
	collision_layer = PhysicsLayers.WORLD
	collision_mask = 0
	var shape := RectangleShape2D.new()
	shape.size = size
	var col := CollisionShape2D.new()
	col.shape = shape
	col.position = size / 2.0
	add_child(col)


func _draw() -> void:
	var rect := Rect2(Vector2.ZERO, size)
	draw_rect(rect, FILL.get(kind, EDGE))
	if kind == "perch":
		draw_rect(rect, EDGE, false, 4.0)
