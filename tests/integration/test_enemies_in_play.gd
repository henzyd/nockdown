extends GutTest
## Enemies in real physics: arrows hit by zone, shields block damage, enemy
## arrows pass through enemies and hurt the player, runners walk, and the
## stage ends on defeat.

const FLOOR_TOP := 980.0
const STAND_Y := FLOOR_TOP - PegEnemy.HEIGHT / 2.0 - 1.0

var root: Node2D
var config: EnemyConfig


func before_each() -> void:
	root = Node2D.new()
	add_child_autofree(root)
	root.add_child(Surface.new("tabletop", Rect2(-200, FLOOR_TOP, 2320, 60)))
	config = EnemyConfig.new()


func _fire(from: Vector2, velocity: Vector2, from_enemy := false) -> Arrow:
	var arrow := Arrow.new(1.5, 0.0, from_enemy)  # no gravity: a straight test shot
	arrow.position = from
	arrow.rotation = velocity.angle()
	arrow.linear_velocity = velocity
	root.add_child(arrow)
	return arrow


func _dummy(x: float) -> PegEnemy:
	var enemy := PegEnemy.new(1150.0, 3.0, config)
	enemy.position = Vector2(x, STAND_Y)
	root.add_child(enemy)
	return enemy


func test_head_shot_hurts_more_than_chest_shot() -> void:
	var head := _dummy(800)
	var chest := _dummy(1400)
	await wait_physics_frames(5)
	_fire(Vector2(600, STAND_Y - 38), Vector2(1200, 0))
	_fire(Vector2(1200, STAND_Y), Vector2(1200, 0))
	await wait_physics_frames(30)
	assert_eq(head.health.health, 3.0 - config.head_multiplier, "head: double damage")
	assert_eq(chest.health.health, 3.0 - config.chest_multiplier, "chest: normal damage")


func test_an_arrow_deals_damage_once() -> void:
	var enemy := _dummy(800)
	await wait_physics_frames(5)
	_fire(Vector2(600, STAND_Y), Vector2(1200, 0))
	await wait_physics_frames(90)  # the arrow drops and rests against the figure
	assert_eq(enemy.health.health, 3.0 - config.chest_multiplier)


func test_shield_blocks_damage_but_is_shoved() -> void:
	var shield := ShieldEnemy.new(1150.0, config)
	shield.position = Vector2(800, STAND_Y)
	root.add_child(shield)
	await wait_physics_frames(5)
	_fire(Vector2(600, STAND_Y), Vector2(1400, 0))
	await wait_physics_frames(20)
	assert_eq(shield.health.health, config.shield_health, "no damage through the shield")
	assert_gt(shield.position.x, 801.0, "still pushed back")


func test_enemy_arrows_pass_enemies_and_hit_the_player() -> void:
	var bow := Vector2(300, 760)
	var hurtbox := PlayerHurtbox.new(bow)
	root.add_child(hurtbox)
	var blocker := PegEnemy.new(1150.0, 3.0, config)
	blocker.gravity_scale = 0.0
	blocker.position = Vector2(800, PlayerHurtbox.target_for(bow).y)
	root.add_child(blocker)
	watch_signals(hurtbox)
	await wait_physics_frames(5)
	_fire(Vector2(1200, PlayerHurtbox.target_for(bow).y), Vector2(-1200, 0), true)
	await wait_physics_frames(60)
	assert_signal_emitted(hurtbox, "struck")
	assert_eq(blocker.health.health, 3.0, "enemy arrows never hurt enemies")


func test_archer_glints_then_hits_the_player() -> void:
	config.archer_first_shot_sec = 0.2
	config.archer_aim_error_rad = 0.0
	var bow := Vector2(300, 760)
	var hurtbox := PlayerHurtbox.new(bow)
	root.add_child(hurtbox)
	var archer := ArcherEnemy.new(1150.0, config, PlayerHurtbox.target_for(bow))
	archer.position = Vector2(1200, STAND_Y)
	root.add_child(archer)
	watch_signals(hurtbox)
	await wait_physics_frames(int((0.2 + config.archer_windup_sec) * 60.0) - 6)
	assert_gt(archer.brain.windup_ratio(), 0.0, "visible wind-up before the shot")
	await wait_physics_frames(150)
	assert_signal_emitted(hurtbox, "struck")


func test_stunned_archer_holds_fire() -> void:
	config.archer_first_shot_sec = 0.2
	var archer := ArcherEnemy.new(1150.0, config, Vector2(270, 760))
	archer.position = Vector2(1200, STAND_Y)
	root.add_child(archer)
	archer.health.stun_left = 5.0
	await wait_physics_frames(120)
	var arrows := root.get_children().filter(func(n: Node) -> bool: return n is Arrow)
	assert_eq(arrows.size(), 0)


func test_runner_walks_toward_the_player_first() -> void:
	var runner := RunnerEnemy.new(1150.0, config, 700.0, 1100.0)
	runner.position = Vector2(900, STAND_Y)
	root.add_child(runner)
	await wait_physics_frames(60)
	assert_lt(runner.position.x, 880.0)
	assert_false(runner.is_down)


func test_stage_ends_on_defeat() -> void:
	var scene: Node2D = load("res://src/gameplay/stage.tscn").instantiate()
	scene.stage_id = "w01_s002"
	add_child_autofree(scene)
	await wait_physics_frames(2)
	for i in scene.player.max_health:
		scene.player.take_hit(1)
	assert_eq(scene.outcome, scene.Outcome.DEFEATED)
	for enemy: PegEnemy in scene.enemies:
		assert_false(enemy.active, "enemies stop once the stage is over")


func test_broadhead_bites_harder_but_shoves_less() -> void:
	var blunt_target := _dummy(800)
	var broad_target := _dummy(1500)
	blunt_target.gravity_scale = 0.0
	broad_target.gravity_scale = 0.0
	await wait_physics_frames(5)
	var heads: ArrowheadSet = load("res://data/config/arrowheads.tres")
	var a := _fire(Vector2(600, STAND_Y), Vector2(1200, 0))
	a.set_arrowhead(heads.find(&"blunt"))
	var b := _fire(Vector2(1300, STAND_Y), Vector2(1200, 0))
	b.set_arrowhead(heads.find(&"broadhead"))
	await wait_physics_frames(20)
	assert_gt(3.0 - broad_target.health.health, 3.0 - blunt_target.health.health, "more damage")
	assert_lt(broad_target.position.x - 1500.0, blunt_target.position.x - 800.0, "less shove")


func test_arrow_flight_matches_the_shot_model() -> void:
	# Aim preview and enemy aim are pure ballistics; real arrows must agree.
	var start := Vector2(200, 200)
	var velocity := Vector2(900, -500)
	var arrow := Arrow.new(1.5, 1.0)
	arrow.position = start
	arrow.linear_velocity = velocity
	root.add_child(arrow)
	await wait_physics_frames(60)
	var gravity: float = ProjectSettings.get_setting("physics/2d/default_gravity")
	var t := 60.0 / float(Engine.physics_ticks_per_second)
	var expected := ShotModel.position_at(start, velocity, gravity, t)
	assert_almost_eq(arrow.global_position.x, expected.x, 12.0, "x after 1 s")
	assert_almost_eq(arrow.global_position.y, expected.y, 12.0, "y after 1 s")
