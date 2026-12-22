class_name PegEnemy
extends RigidBody2D
## A wooden peg-figure enemy. Arrows hurt it by hit zone (head, chest, legs)
## and shove it; it is out of the fight when its health runs out, it falls
## off the stage or it stays toppled (docs/GDD.md §3.2). The plain peg is a
## training dummy; ArcherEnemy, ShieldEnemy and RunnerEnemy extend it.
## The body is a PegFigureArt (turned-wood sprites) standing with its base on the
## bottom of the collision capsule; health bar and stun stars are drawn above it.

signal knocked_down(enemy: PegEnemy)
signal hit_taken(enemy: PegEnemy, zone: HitZones.Zone, damage: float, arrowhead_id: StringName)

const BODY := Color("#C8401F")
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
## Elite enemies have more health and weigh more; their health bar has a brass rim.
var elite := false
## Stage-file enemy type (dummy, archer, shield, runner); set by StageBuilder.
var kind := "dummy"
var health: EnemyHealth
## Lasting effects of special arrows (docs/ARROWHEADS.md, Statuses).
var statuses: StatusEffects
var config: EnemyConfig
var _toppled_for := 0.0
var _flash := 0.0
var art: PegFigureArt
var _overlay: Node2D  # health bar and stun stars, drawn over the art


func _init(p_fall_y := 1200.0, p_max_health := 3.0, p_config: EnemyConfig = null) -> void:
	fall_y = p_fall_y
	config = p_config if p_config != null else EnemyConfig.new()
	health = EnemyHealth.new(p_max_health)
	statuses = StatusEffects.new(Config.statuses)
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


func _ready() -> void:
	art = PegFigureArt.new(kind)
	art.position = Vector2(0, HEIGHT / 2.0)  # base bottom = capsule bottom
	add_child(art)
	_overlay = Node2D.new()
	_overlay.draw.connect(_draw_overlay)
	add_child(_overlay)


func is_upright() -> bool:
	return absf(wrapf(rotation, -PI, PI)) < UPRIGHT_ANGLE


## Standing, awake and in the fight: allowed to shoot or walk.
func can_act() -> bool:
	return active and not is_down and not health.is_stunned() and is_upright() and not statuses.blocks_shooting()


func _physics_process(delta: float) -> void:
	_flash = maxf(0.0, _flash - delta)
	health.tick(delta)
	_tick_statuses(delta)
	_update_art()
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
	_overlay.queue_redraw()


func _on_body_entered(body: Node) -> void:
	if not body is Arrow:
		return
	var arrow := body as Arrow
	if arrow.from_enemy or arrow.spent or is_down:
		return
	arrow.spent = true
	var zone := HitZones.zone_for(to_local(arrow.tip_position()), has_shield)
	var damage := health.hit(zone, arrow.last_velocity.length(), config, arrow.bite * statuses.damage_taken_scale())
	if zone == HitZones.Zone.CHEST:
		apply_central_impulse(arrow.last_velocity * arrow.mass * config.chest_shove_bonus)
	_flash = 0.15
	_hit_effects(zone, arrow)
	hit_taken.emit(self, zone, damage, arrow.arrowhead_id)
	if health.is_defeated():
		_go_down()


## Gives this figure a status (from a special arrow). Seconds 0 = until used up
## or for the rest of the stage.
func add_status(id: StringName, seconds: float) -> void:
	if is_down:
		return
	statuses.apply(id, seconds)
	match id:
		&"stunned":
			health.stun_left = maxf(health.stun_left, seconds)
		&"pinned":
			freeze = true  # held fast: can't be shoved off
		&"lifted":
			gravity_scale = Config.statuses.lifted_gravity_scale
		&"disarmed":
			has_shield = false
			if art and art.layer("shield"):
				art.layer("shield").visible = false


func _tick_statuses(delta: float) -> void:
	statuses.tick(delta)
	if freeze and not statuses.has(&"pinned"):
		freeze = false
	if statuses.has(&"lifted"):
		linear_velocity.y = maxf(linear_velocity.y, -Config.statuses.lifted_max_rise)
		angular_velocity *= 0.9  # it hangs from the balloon rather than tumbling
	elif gravity_scale < 0.0:
		gravity_scale = 1.0  # the balloon pops: it drops where it drifted
		Audio.play(&"balloon_pop")
	if art:
		art.scale.y = statuses.height_scale()
		art.position.y = HEIGHT / 2.0


func _hit_effects(zone: HitZones.Zone, arrow: Arrow) -> void:
	var at := arrow.tip_position()
	if zone == HitZones.Zone.SHIELD:
		Audio.play(&"hit_shield")
		Fx.sparks(get_parent(), at, arrow.last_velocity)
		return
	Audio.play(&"hit_peg")
	Fx.splinters(get_parent(), at, arrow.last_velocity, BODY)
	if zone == HitZones.Zone.HEAD:
		Fx.twinkle(get_parent(), to_global(Vector2(0, -38)))


func _go_down() -> void:
	is_down = true
	modulate = Color(1, 1, 1, 0.55)
	art.set_down()
	_overlay.queue_redraw()
	Audio.play(&"knockdown")
	if global_position.y < fall_y:  # still on screen: a puff where it lies
		Fx.dust(get_parent(), global_position + Vector2(0, 30))
	knocked_down.emit(self)


## Hit flash, face and wind-up follow the enemy's state (a stunned peg sees spirals).
func _update_art() -> void:
	if is_down:
		return
	art.set_flash(_flash > 0.0)
	art.set_eyes(&"spiral" if health.is_stunned() else art.normal_eyes())


func _draw_overlay() -> void:
	if is_down:
		return
	var top := HEIGHT / 2.0 + art.top_y()  # hat tip, in this body's frame
	if elite or health.health < health.max_health:
		var y := top - 26.0  # above the stun stars
		_overlay.draw_rect(Rect2(-26, y, 52, 6), Color(INK, 0.25))
		_overlay.draw_rect(Rect2(-26, y, 52 * health.ratio(), 6), BODY)
		if elite:
			_overlay.draw_rect(Rect2(-28, y - 2, 56, 10), BRASS, false, 2.0)
	StatusDraw.draw(_overlay, statuses, top, HEIGHT / 2.0, Time.get_ticks_msec() / 1000.0)
	if health.is_stunned():
		var t := Time.get_ticks_msec() / 200.0
		for i in 3:
			var a := t + i * TAU / 3.0
			_overlay.draw_circle(Vector2(cos(a) * 22.0, top - 6.0 + sin(a) * 5.0), 4.0, BRASS)
