class_name PegEnemy
extends RigidBody2D
## A wooden peg-figure enemy. It is out of the fight when it falls off the
## stage or stays toppled (docs/GDD.md §3.2).
# PLACEHOLDER: drawn as flat shapes until the peg-figure art lands; no
# health or shooting yet (docs/ROADMAP.md M1).

signal knocked_down(enemy: PegEnemy)

const BODY := Color("#C8401F")
const BODY_EDGE := Color("#7A2410")
const HEAD := Color("#E8C49A")
const EDGE := Color("#6B4226")
const TOPPLE_ANGLE := 1.1  # radians from upright
const TOPPLE_HOLD_SEC := 0.6

var fall_y: float = 1200.0
var is_down := false
var _toppled_for := 0.0


func _init(p_fall_y := 1200.0) -> void:
	fall_y = p_fall_y
	mass = 1.0
	var shape := CapsuleShape2D.new()
	shape.radius = 24.0
	shape.height = 110.0
	var col := CollisionShape2D.new()
	col.shape = shape
	add_child(col)
	physics_material_override = PhysicsMaterial.new()
	physics_material_override.friction = 0.9
	center_of_mass_mode = RigidBody2D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector2(0, 20)  # heavy base, wobbly top


func _physics_process(delta: float) -> void:
	if is_down:
		return
	if global_position.y > fall_y:
		_go_down()
		return
	if absf(wrapf(rotation, -PI, PI)) > TOPPLE_ANGLE:
		_toppled_for += delta
		if _toppled_for >= TOPPLE_HOLD_SEC:
			_go_down()
	else:
		_toppled_for = 0.0


func _go_down() -> void:
	is_down = true
	modulate = Color(1, 1, 1, 0.55)
	knocked_down.emit(self)


func _draw() -> void:
	draw_rect(Rect2(-22, -18, 44, 74), BODY)
	draw_rect(Rect2(-22, -18, 44, 74), BODY_EDGE, false, 4.0)
	draw_circle(Vector2(0, -38), 20.0, HEAD)
	draw_arc(Vector2(0, -38), 20.0, 0.0, TAU, 32, EDGE, 4.0)
