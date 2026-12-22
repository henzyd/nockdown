class_name ArcherEnemy
extends PegEnemy
## A peg archer: shoots back at the player after a visible glint and a
## 0.6 s wind-up (docs/GDD.md §3.2). Stun or a topple cancels the wind-up.

## Where the archer aims (the player's hurtbox centre), in global coordinates.
var target := Vector2.ZERO
var brain: ArcherBrain
var rng := RandomNumberGenerator.new()


func _init(p_fall_y: float, p_config: EnemyConfig, p_target: Vector2, p_seed := 0) -> void:
	super(p_fall_y, p_config.archer_health, p_config)
	kind = "archer"
	target = p_target
	brain = ArcherBrain.new(p_config)
	rng.seed = p_seed


func bow_position() -> Vector2:
	return to_global(Vector2(-34, -20))


func _physics_process(delta: float) -> void:
	super(delta)
	match brain.tick(delta, can_act()):
		ArcherBrain.Event.GLINT:
			Audio.play(&"glint")
		ArcherBrain.Event.SHOOT:
			_loose()


func _update_art() -> void:
	super()
	art.set_windup(0.0 if is_down else brain.windup_ratio())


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
	Audio.play(&"enemy_loose", 0.9)
