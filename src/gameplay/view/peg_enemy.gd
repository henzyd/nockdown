class_name PegEnemy
extends RigidBody2D
## A wooden peg-figure enemy. Arrows hurt it by hit zone (head, chest, legs)
## and shove it; it is out of the fight when its health runs out, it falls
## off the stage or it stays toppled (docs/GDD.md §3.2). The plain peg is a
## training dummy; ArcherEnemy, ShieldEnemy and RunnerEnemy extend it.
# PLACEHOLDER: drawn as flat shapes until the peg-figure art lands (docs/ROADMAP.md M1).

signal knocked_down(enemy: PegEnemy)
signal hit_taken(enemy: PegEnemy, zone: HitZones.Zone, damage: float, arrowhead_id: StringName)

const BODY := Color("#C8401F")
const BODY_EDGE := Color("#7A2410")
const HEAD := Color("#E8C49A")
const EDGE := Color("#6B4226")
const INK := Color("#1E2230")
const BRASS := Color("#D9A441")
const TOPPLE_ANGLE := 1.1  # radians from upright
const TOPPLE_HOLD_SEC := 0.6
## Tilt below which the figure counts as standing (it can shoot or walk).
const UPRIGHT_ANGLE := 0.45
const RADIUS := 24.0
const HEIGHT := 110.0  # capsule height, caps included

var fall_y: float = 1200.0
var is_down := false
## Cleared by the stage when it ends, so nobody keeps shooting.
var active := true
var has_shield := false
## Stage-file enemy type (dummy, archer, shield, runner); set by StageBuilder.
var kind := "dummy"
var health: EnemyHealth
var config: EnemyConfig
var _toppled_for := 0.0
var _flash := 0.0


func _init(p_fall_y := 1200.0, p_max_health := 3.0, p_config: EnemyConfig = null) -> void:
	fall_y = p_fall_y
	config = p_config if p_config != null else EnemyConfig.new()
	health = EnemyHealth.new(p_max_health)
	mass = 1.0
	collision_layer = PhysicsLayers.ENEMIES
	collision_mask = PhysicsLayers.ENEMY_MASK
	var shape := CapsuleShape2D.new()
	shape.radius = RADIUS
	shape.height = HEIGHT
	var col := CollisionShape2D.new()
	col.shape = shape
	add_child(col)
	physics_material_override = PhysicsMaterial.new()
	physics_material_override.friction = 0.9
	center_of_mass_mode = RigidBody2D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector2(0, 20)  # heavy base, wobbly top
	contact_monitor = true
	max_contacts_reported = 4
	body_entered.connect(_on_body_entered)


func is_upright() -> bool:
	return absf(wrapf(rotation, -PI, PI)) < UPRIGHT_ANGLE


## Standing, awake and in the fight: allowed to shoot or walk.
func can_act() -> bool:
	return active and not is_down and not health.is_stunned() and is_upright()


func _physics_process(delta: float) -> void:
	_flash = maxf(0.0, _flash - delta)
	health.tick(delta)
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
	queue_redraw()


func _on_body_entered(body: Node) -> void:
	if not body is Arrow:
		return
	var arrow := body as Arrow
	if arrow.from_enemy or arrow.spent or is_down:
		return
	arrow.spent = true
	var zone := HitZones.zone_for(to_local(arrow.tip_position()), has_shield)
	var damage := health.hit(zone, arrow.last_velocity.length(), config, arrow.bite)
	if zone == HitZones.Zone.CHEST:
		apply_central_impulse(arrow.last_velocity * arrow.mass * config.chest_shove_bonus)
	_flash = 0.15
	hit_taken.emit(self, zone, damage, arrow.arrowhead_id)
	if health.is_defeated():
		_go_down()


func _go_down() -> void:
	is_down = true
	modulate = Color(1, 1, 1, 0.55)
	knocked_down.emit(self)


func _draw() -> void:
	var body_color := BODY.lerp(Color.WHITE, 0.6) if _flash > 0.0 else BODY
	draw_rect(Rect2(-22, -18, 44, 74), body_color)
	draw_rect(Rect2(-22, -18, 44, 74), BODY_EDGE, false, 4.0)
	draw_circle(Vector2(0, -38), 20.0, HEAD)
	draw_arc(Vector2(0, -38), 20.0, 0.0, TAU, 32, EDGE, 4.0)
	if not is_down and health.health < health.max_health:
		draw_rect(Rect2(-26, -72, 52, 6), Color(INK, 0.25))
		draw_rect(Rect2(-26, -72, 52 * health.ratio(), 6), BODY)
	if health.is_stunned() and not is_down:
		var t := Time.get_ticks_msec() / 200.0
		for i in 3:
			var a := t + i * TAU / 3.0
			draw_circle(Vector2(cos(a) * 22.0, -66 + sin(a) * 5.0), 4.0, BRASS)
