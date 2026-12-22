class_name ArcherEnemy
extends PegEnemy
## A peg archer: shoots back at the player after a visible glint and a
## 0.6 s wind-up (docs/GDD.md §3.2). Stun or a topple cancels the wind-up.
# PLACEHOLDER: flat-shape bow and glint (docs/ROADMAP.md M1).

## Where the archer aims (the player's hurtbox centre), in global coordinates.
var target := Vector2.ZERO
var brain: ArcherBrain
var rng := RandomNumberGenerator.new()


func _init(p_fall_y: float, p_config: EnemyConfig, p_target: Vector2, p_seed := 0) -> void:
	super(p_fall_y, p_config.archer_health, p_config)
	target = p_target
	brain = ArcherBrain.new(p_config)
	rng.seed = p_seed


func bow_position() -> Vector2:
	return to_global(Vector2(-34, -20))


func _physics_process(delta: float) -> void:
	super(delta)
	if brain.tick(delta, can_act()) == ArcherBrain.Event.SHOOT:
		_loose()


func _loose() -> void:
	var origin := bow_position()
	var gravity: float = ProjectSettings.get_setting("physics/2d/default_gravity")
	var velocity := ShotModel.solve_launch(origin, target, config.archer_shot_speed, gravity)
	if velocity == Vector2.ZERO:
		velocity = ShotModel.solve_launch(origin, target, config.archer_shot_speed, gravity, true)
	if velocity == Vector2.ZERO:
		return  # out of reach this time; try again after the cooldown
	velocity = velocity.rotated(rng.randf_range(-config.archer_aim_error_rad, config.archer_aim_error_rad))
	var arrow := Arrow.new(Config.combat.arrow_mass, 1.0, true)
	arrow.position = origin
	arrow.rotation = velocity.angle()
	arrow.linear_velocity = velocity
	get_parent().add_child(arrow)


func _draw() -> void:
	super()
	draw_arc(Vector2(-34, -20), 30.0, PI - 1.1, PI + 1.1, 14, EDGE, 5.0)
	var windup := brain.windup_ratio()
	if windup > 0.0 and not is_down:
		var r := 6.0 + 10.0 * windup
		var c := Vector2(-40, -48)
		draw_line(c - Vector2(r, 0), c + Vector2(r, 0), BRASS, 4.0)
		draw_line(c - Vector2(0, r), c + Vector2(0, r), BRASS, 4.0)
		draw_circle(c, 4.0 + 2.0 * windup, Color.WHITE)
