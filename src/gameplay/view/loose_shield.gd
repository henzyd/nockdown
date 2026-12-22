class_name LooseShield
extends RigidBody2D
## A shield torn off by a Magnet arrow: a light prop that tumbles away and
## fades after a few seconds.

const LIFETIME_SEC := 4.0
var _age := 0.0


func _init() -> void:
	mass = 0.4
	collision_layer = PhysicsLayers.PROPS
	collision_mask = PhysicsLayers.WORLD | PhysicsLayers.PROPS
	angular_velocity = -9.0
	var shape := CircleShape2D.new()
	shape.radius = 14.0
	var col := CollisionShape2D.new()
	col.shape = shape
	add_child(col)


func _physics_process(delta: float) -> void:
	_age += delta
	modulate.a = clampf((LIFETIME_SEC - _age) / 1.0, 0.0, 1.0)
	if _age > LIFETIME_SEC:
		queue_free()


func _draw() -> void:
	draw_circle(Vector2.ZERO, 15.0, Color("#C98A4B"))
	draw_arc(Vector2.ZERO, 15.0, 0.0, TAU, 24, Color("#8C8F99"), 4.0)
	draw_circle(Vector2.ZERO, 4.0, Color("#D9A441"))
