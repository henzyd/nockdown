class_name RunnerEnemy
extends PegEnemy
## A runner: walks back and forth along its patrol, which makes it a moving
## target. It keeps its balance while walking; any hit staggers it (free to
## topple) for a moment, and a leg hit trips it for the stun time.
# PLACEHOLDER: flat-shape figure, no walk animation (docs/ROADMAP.md M1).

## Seconds a hit leaves the runner off balance.
const STAGGER_SEC := 0.8

var patrol: RunnerPatrol
var _stagger := 0.0


func _init(p_fall_y: float, p_config: EnemyConfig, p_patrol_min_x: float, p_patrol_max_x: float) -> void:
	super(p_fall_y, p_config.runner_health, p_config)
	patrol = RunnerPatrol.new(p_patrol_min_x, p_patrol_max_x)
	mass = 0.8
	hit_taken.connect(func(_e: PegEnemy, _z: HitZones.Zone, _d: float, _a: StringName) -> void: _stagger = STAGGER_SEC)


func _physics_process(delta: float) -> void:
	super(delta)
	_stagger = maxf(0.0, _stagger - delta)
	var walking := can_act() and _stagger == 0.0 and get_contact_count() > 0
	lock_rotation = walking
	if walking:
		linear_velocity.x = patrol.step(global_position.x) * config.runner_speed


func _draw() -> void:
	super()
	# Leg stripes mark the runner.
	draw_line(Vector2(-10, 30), Vector2(-10, 54), BODY_EDGE, 5.0)
	draw_line(Vector2(10, 30), Vector2(10, 54), BODY_EDGE, 5.0)
