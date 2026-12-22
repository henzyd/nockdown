class_name Arrow
extends RigidBody2D
## A loosed arrow. Real physics body, so a hit shoves what it touches.
# PLACEHOLDER: one arrowhead type (blunt-ish) and flat-shape art (docs/ROADMAP.md M1).

const SHAFT := Color("#6B4226")
const HEAD := Color("#1E2230")
const FLETCH := Color("#17706E")
const LIFETIME_SEC := 5.0

var _age := 0.0


func _init(p_mass := 1.5, p_gravity_scale := 1.0) -> void:
	mass = p_mass
	gravity_scale = p_gravity_scale
	continuous_cd = RigidBody2D.CCD_MODE_CAST_SHAPE
	contact_monitor = true
	max_contacts_reported = 2
	var shape := RectangleShape2D.new()
	shape.size = Vector2(70, 10)
	var col := CollisionShape2D.new()
	col.shape = shape
	add_child(col)


func _physics_process(delta: float) -> void:
	_age += delta
	if _age > LIFETIME_SEC:
		queue_free()
		return
	if get_contact_count() == 0 and linear_velocity.length() > 60.0:
		rotation = linear_velocity.angle()  # fly nose-first until it hits something


func _draw() -> void:
	draw_line(Vector2(-35, 0), Vector2(28, 0), SHAFT, 5.0)
	draw_colored_polygon(PackedVector2Array([Vector2(26, -8), Vector2(40, 0), Vector2(26, 8)]), HEAD)
	draw_colored_polygon(PackedVector2Array([Vector2(-36, -8), Vector2(-24, 0), Vector2(-36, 8)]), FLETCH)
