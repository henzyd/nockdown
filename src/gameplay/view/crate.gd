class_name Crate
extends RigidBody2D
## A stackable wooden crate prop. It topples when shoved (it is a physics
## body), cracks with each arrow hit and breaks at `hits_to_break`.
## `hits_to_break` <= 0 means a sturdy, unbreakable crate (docs/GDD.md §3.3).
# PLACEHOLDER: drawn as flat shapes until the crate art lands, and breaking
# just removes it (no debris yet) (docs/ROADMAP.md M1).

signal broken(crate: Crate)

const FILL := Color("#C98A4B")
const STURDY_FILL := Color("#A7713D")
const EDGE := Color("#6B4226")

var size := Vector2(110, 90)
var hits_to_break := 3
var hits := 0


func _init(p_size := Vector2(110, 90), p_mass := 2.0, p_hits_to_break := 3) -> void:
	size = p_size
	mass = p_mass
	hits_to_break = p_hits_to_break
	var shape := RectangleShape2D.new()
	shape.size = size
	var col := CollisionShape2D.new()
	col.shape = shape
	add_child(col)
	physics_material_override = PhysicsMaterial.new()
	physics_material_override.friction = 0.8
	contact_monitor = true
	max_contacts_reported = 4
	collision_layer = PhysicsLayers.PROPS
	collision_mask = PhysicsLayers.PROP_MASK
	body_entered.connect(_on_body_entered)


## Breaks at once, whatever its hits (Saw, Anchor). Sturdy crates don't break.
func break_now() -> void:
	if hits_to_break <= 0 or is_queued_for_deletion():
		return
	hits = hits_to_break
	Audio.play(&"crate_break")
	Fx.crate_burst(get_parent(), global_position)
	broken.emit(self)
	queue_free()


func _on_body_entered(body: Node) -> void:
	if body is Arrow and not (body as Arrow).from_enemy and hits_to_break > 0:
		hits += 1
		queue_redraw()
		if hits >= hits_to_break:
			Audio.play(&"crate_break")
			Fx.crate_burst(get_parent(), global_position)
			broken.emit(self)
			queue_free()
		else:
			Audio.play(&"crate_crack")


func _draw() -> void:
	var r := Rect2(-size / 2.0, size)
	draw_rect(r, FILL if hits_to_break > 0 else STURDY_FILL)
	draw_rect(r, EDGE, false, 4.0)
	draw_line(r.position + Vector2(8, 8), r.end - Vector2(8, 8), EDGE, 3.0)
	if hits_to_break <= 0:  # iron bands mark a sturdy crate
		draw_line(Vector2(r.position.x, -size.y * 0.25), Vector2(r.end.x, -size.y * 0.25), Color("#1E2230"), 6.0)
		draw_line(Vector2(r.position.x, size.y * 0.25), Vector2(r.end.x, size.y * 0.25), Color("#1E2230"), 6.0)
	for i in hits:  # one crack per hit taken
		var x := -size.x * 0.3 + i * size.x * 0.25
		draw_polyline(PackedVector2Array([Vector2(x, -size.y / 2), Vector2(x + 10, -10), Vector2(x - 6, 6), Vector2(x + 8, size.y / 2)]), Color("#1E2230"), 3.0)
