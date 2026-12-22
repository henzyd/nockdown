class_name Arrow
extends RigidBody2D
## A loosed arrow, the player's or an enemy's. Real physics body, so a hit
## shoves what it touches; it deals damage once, on its first hit.
# PLACEHOLDER: flat-shape art (docs/ROADMAP.md M1).

const SHAFT := Color("#6B4226")
const HEAD := Color("#1E2230")
const FLETCH := Color("#17706E")
const ENEMY_FLETCH := Color("#C8401F")
const LIFETIME_SEC := 5.0
const TIP_OFFSET := 35.0

var from_enemy := false
## Damage multiplier from the arrowhead (Blunt 1).
var bite := 1.0
## Arrowhead id, for trick shots that name one.
var arrowhead_id: StringName = &"blunt"
var head_color := HEAD
## Set once the arrow has dealt its damage (or been blocked).
var spent := false
## Velocity before this physics step, i.e. at the moment of impact.
var last_velocity := Vector2.ZERO
var _age := 0.0


func _init(p_mass := 1.5, p_gravity_scale := 1.0, p_from_enemy := false) -> void:
	mass = p_mass
	gravity_scale = p_gravity_scale
	from_enemy = p_from_enemy
	collision_layer = PhysicsLayers.ENEMY_ARROWS if from_enemy else PhysicsLayers.PLAYER_ARROWS
	collision_mask = PhysicsLayers.ENEMY_ARROW_MASK if from_enemy else PhysicsLayers.PLAYER_ARROW_MASK
	continuous_cd = RigidBody2D.CCD_MODE_CAST_SHAPE
	contact_monitor = true
	max_contacts_reported = 2
	body_entered.connect(_on_body_entered)
	var shape := RectangleShape2D.new()
	shape.size = Vector2(70, 10)
	var col := CollisionShape2D.new()
	col.shape = shape
	add_child(col)


## Applies an arrowhead: its weight (shove) and bite (damage).
func set_arrowhead(spec: ArrowheadSpec) -> void:
	mass *= spec.mass_multiplier
	bite = spec.bite_multiplier
	arrowhead_id = spec.id
	head_color = spec.head_color
	queue_redraw()


func tip_position() -> Vector2:
	var direction := last_velocity.normalized() if last_velocity != Vector2.ZERO else Vector2.RIGHT.rotated(rotation)
	return global_position + direction * TIP_OFFSET


func _physics_process(delta: float) -> void:
	_age += delta
	if _age > LIFETIME_SEC:
		queue_free()
		return
	last_velocity = linear_velocity
	if get_contact_count() == 0 and linear_velocity.length() > 60.0:
		rotation = linear_velocity.angle()  # fly nose-first until it hits something


func _on_body_entered(body: Node) -> void:
	# Hitting the world or a prop uses the arrow up; enemies mark it themselves
	# (and play their own hit).
	if body is PegEnemy or spent:
		return
	spent = true
	if body is Surface or body is Crate:
		Audio.play(&"hit_wood")
		Fx.splinters(get_parent(), tip_position(), last_velocity, Fx.MAPLE, 6)


func _draw() -> void:
	draw_line(Vector2(-35, 0), Vector2(28, 0), SHAFT, 5.0)
	draw_colored_polygon(PackedVector2Array([Vector2(26, -8), Vector2(40, 0), Vector2(26, 8)]), head_color)
	var fletch := ENEMY_FLETCH if from_enemy else FLETCH
	draw_colored_polygon(PackedVector2Array([Vector2(-36, -8), Vector2(-24, 0), Vector2(-36, 8)]), fletch)
