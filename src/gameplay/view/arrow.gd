class_name Arrow
extends RigidBody2D
## A loosed arrow, the player's or an enemy's. Real physics body, so a hit
## shoves what it touches; it deals damage once per body. A special head
## (ArrowheadSpec) changes its weight, speed and gravity, may split, bounce or
## bore on in flight, and hands each hit to ArrowEffects (docs/ARROWHEADS.md).
# PLACEHOLDER: flat-shape art (docs/ROADMAP.md M1).

const SHAFT := Color("#6B4226")
const HEAD := Color("#1E2230")
const FLETCH := Color("#17706E")
const ENEMY_FLETCH := Color("#C8401F")
const ROPE := Color("#C98A4B")
const LIFETIME_SEC := 5.0
const TIP_OFFSET := 35.0
## How long a Hook-line's rope stays drawn to what it caught.
const ROPE_SEC := 2.0

var from_enemy := false
## Damage multiplier from the arrowhead (Blunt 1).
var bite := 1.0
## Arrowhead id, for trick shots that name one.
var arrowhead_id: StringName = &"blunt"
var head_color := HEAD
var spec: ArrowheadSpec
## Where it was loosed from (the bow), for Hook-line and Magnet pulls.
var origin := Vector2.ZERO
## The figure a Hook-line caught, while its rope is drawn.
var hooked: PegEnemy
## Set once the arrow has dealt its damage (or been blocked).
var spent := false
## Velocity before this physics step, i.e. at the moment of impact.
var last_velocity := Vector2.ZERO
var _age := 0.0
var _bounces_left := 0
var _passes_left := 0
var _split_done := false
var _rope_left := 0.0
var _hit_bodies: Array[Node] = []
## Velocity at the moment of the latest contact (the deferred hit handling runs
## after the next physics step has already slowed the arrow).
var _impact_velocity := Vector2.ZERO


func _init(p_mass := 1.5, p_gravity_scale := 1.0, p_from_enemy := false) -> void:
	mass = p_mass
	gravity_scale = p_gravity_scale
	from_enemy = p_from_enemy
	collision_layer = PhysicsLayers.ENEMY_ARROWS if from_enemy else PhysicsLayers.PLAYER_ARROWS
	collision_mask = PhysicsLayers.ENEMY_ARROW_MASK if from_enemy else PhysicsLayers.PLAYER_ARROW_MASK
	# No air drag: flight must follow ShotModel exactly, or the aim preview and
	# enemy aim (both pure ballistics) land short of where arrows really go.
	linear_damp_mode = RigidBody2D.DAMP_MODE_REPLACE
	linear_damp = 0.0
	continuous_cd = RigidBody2D.CCD_MODE_CAST_SHAPE
	contact_monitor = true
	max_contacts_reported = 2
	body_entered.connect(_on_body_entered)
	var shape := RectangleShape2D.new()
	shape.size = Vector2(70, 10)
	var col := CollisionShape2D.new()
	col.shape = shape
	add_child(col)


## Applies an arrowhead: weight (shove), bite (damage), gravity and behaviour.
func set_arrowhead(p_spec: ArrowheadSpec) -> void:
	spec = p_spec
	mass *= spec.mass_multiplier
	bite = spec.bite_multiplier
	gravity_scale *= spec.gravity_multiplier
	arrowhead_id = spec.id
	head_color = spec.head_color
	match spec.behaviour:
		&"bounce":
			_bounces_left = int(spec.effect_power)
			physics_material_override = PhysicsMaterial.new()
			physics_material_override.bounce = 0.9
			physics_material_override.friction = 0.0
		&"pierce", &"heavy":
			_passes_left = int(spec.effect_power)
	queue_redraw()


## Sets it flying from `from` with the drag's velocity; the head's speed
## multiplier applies here, as in the aim preview (stage.gd).
func launch(from: Vector2, velocity: Vector2) -> void:
	origin = from
	position = from
	var v := velocity * (spec.speed_multiplier if spec else 1.0)
	rotation = v.angle()
	linear_velocity = v


func tip_position() -> Vector2:
	var direction := last_velocity.normalized() if last_velocity != Vector2.ZERO else Vector2.RIGHT.rotated(rotation)
	return global_position + direction * TIP_OFFSET


func _physics_process(delta: float) -> void:
	_age += delta
	if _age > LIFETIME_SEC:
		queue_free()
		return
	if spec and spec.behaviour == &"split" and not _split_done and not spent \
			and last_velocity.y < 0.0 and linear_velocity.y >= 0.0:
		_split()
	last_velocity = linear_velocity
	if get_contact_count() == 0 and linear_velocity.length() > 60.0:
		rotation = linear_velocity.angle()  # fly nose-first until it hits something
	if _rope_left > 0.0:
		_rope_left -= delta
		if _rope_left <= 0.0:
			hooked = null
	queue_redraw()


func _on_body_entered(body: Node) -> void:
	if from_enemy:
		if not body is PegEnemy:
			spent = true
		return
	if _hit_bodies.has(body):
		return
	_hit_bodies.append(body)
	_impact_velocity = last_velocity
	if _bounces_left > 0 and (body is Surface or body is Crate):
		_bounces_left -= 1
		Audio.play(&"spring_boing")
		_end_bounce.call_deferred()
		return
	if body is Surface or body is Crate:
		if not spent:
			Audio.play(&"hit_wood")
			Fx.splinters(get_parent(), tip_position(), last_velocity, Fx.MAPLE, 6)
		spent = true
	# Let the body handle its own hit (enemy damage) first, then the head's effect.
	_after_hit.call_deferred(body)


func _after_hit(body: Node) -> void:
	if not is_instance_valid(body) or not is_inside_tree():
		return
	ArrowEffects.on_hit(self, body)
	if hooked:
		_rope_left = ROPE_SEC
	var breaks_through := spec and spec.behaviour == &"heavy" and body is Crate
	if _passes_left > 0 and (spec.behaviour == &"pierce" or breaks_through):
		_passes_left -= 1
		if breaks_through:
			(body as Crate).break_now()  # a crate it bores through counts the hit itself
		add_collision_exception_with(body)
		linear_velocity = _impact_velocity * 0.85
		spent = false  # the next thing it reaches takes a full hit


func _end_bounce() -> void:
	if _bounces_left <= 0 and physics_material_override:
		physics_material_override.bounce = 0.0


## Splitter: at the top of its arc, two more arrows fan out beside this one.
func _split() -> void:
	_split_done = true
	Audio.play(&"splitter_burst")
	Fx.puff(get_parent(), global_position, FLETCH)
	for side in [-1.0, 1.0]:
		var twin := Arrow.new(mass, gravity_scale)
		twin.spec = spec
		twin.bite = bite
		twin.arrowhead_id = arrowhead_id
		twin.head_color = head_color
		twin._split_done = true
		twin.origin = origin
		twin.position = global_position
		var v := linear_velocity.rotated(deg_to_rad(spec.effect_power * side))
		twin.rotation = v.angle()
		twin.linear_velocity = v
		get_parent().add_child(twin)


func _draw() -> void:
	if hooked and is_instance_valid(hooked):
		draw_line(to_local(origin), to_local(hooked.global_position + Vector2(0, -50)), ROPE, 3.0)
	elif spec and spec.behaviour == &"hook" and not spent:
		draw_line(to_local(origin), Vector2(-35, 0).rotated(0), ROPE, 2.5)
	_draw_trail()
	draw_line(Vector2(-35, 0), Vector2(28, 0), SHAFT, 5.0)
	draw_colored_polygon(PackedVector2Array([Vector2(26, -8), Vector2(40, 0), Vector2(26, 8)]), head_color)
	var fletch := ENEMY_FLETCH if from_enemy else FLETCH
	draw_colored_polygon(PackedVector2Array([Vector2(-36, -8), Vector2(-24, 0), Vector2(-36, 8)]), fletch)


## The launch look of each head while it flies (docs/ARROWHEADS.md, Launch).
func _draw_trail() -> void:
	if spec == null or spent:
		return
	var t := _age
	match spec.id:
		&"broadhead":
			draw_line(Vector2(-90, 0), Vector2(-40, 0), Color(head_color, 0.45), 3.0)
		&"ink":
			for i in 3:
				draw_circle(Vector2(-48 - i * 11, sin(t * 18.0 + i) * 3.0), 4.0 - i, Color(head_color, 0.8 - i * 0.2))
		&"tack", &"popper":
			for i in 4:
				var a := t * 14.0 + i * PI / 2.0
				draw_line(Vector2(42, 0), Vector2(42, 0) + Vector2.from_angle(a) * 7.0, Color("#D9A441"), 2.0)
		&"saw":
			for i in 6:
				var a := t * 30.0 + i * TAU / 6.0
				draw_line(Vector2(34, 0), Vector2(34, 0) + Vector2.from_angle(a) * 9.0, Color("#555A66"), 2.0)
		&"bolas":
			var a := t * 20.0
			draw_circle(Vector2(20, 0) + Vector2.from_angle(a) * 12.0, 4.5, Color("#8C8F99"))
			draw_circle(Vector2(20, 0) - Vector2.from_angle(a) * 12.0, 4.5, Color("#8C8F99"))
		&"balloon":
			draw_line(Vector2(-30, 0), Vector2(-44, -22), Color("#1E2230"), 1.5)
			draw_circle(Vector2(-46, -32), 10.0, head_color)
		&"feather":
			draw_colored_polygon(PackedVector2Array([Vector2(24, 0), Vector2(40, -10), Vector2(44, 0), Vector2(40, 10)]), Color("#FFFDF8"))
		&"anchor", &"mallet":
			draw_rect(Rect2(24, -9, 16, 18), head_color)
		&"magnet":
			draw_arc(Vector2(34, 0), 8.0, -PI / 2.0, PI / 2.0, 10, head_color, 4.0)
