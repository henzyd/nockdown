extends GutTest
## The progression systems inside a running level: waves, enemy boosts, the
## player's stats on the bow, coins and the upgrade hint (docs/PROGRESSION.md).

const STAGE := preload("res://src/gameplay/stage.tscn")


func before_each() -> void:
	SaveService.progress._set_build(PlayerBuild.new())
	SaveService.progress.stages.clear()
	SaveService.progress.highest_level = 0


func after_all() -> void:
	SaveService.progress._set_build(PlayerBuild.new())
	SaveService.progress.stages.clear()


func _play(stage_id: String) -> Node2D:
	var scene: Node2D = STAGE.instantiate()
	scene.stage_id = stage_id
	add_child_autofree(scene)
	await wait_physics_frames(2)
	return scene


func _alive(scene: Node2D) -> int:
	return scene.enemies.filter(func(e: PegEnemy) -> bool: return not e.is_down).size()


func test_a_big_level_comes_in_waves_that_never_fill_the_screen() -> void:
	var scene := await _play(LevelGenerator.id_for(60))
	assert_eq(scene.stage.enemies.size(), 8, "level 60 has eight enemies in all")
	assert_eq(scene.enemies.size(), 5, "but only the first wave of five is on screen")
	for enemy: PegEnemy in scene.enemies.duplicate():
		enemy._go_down()
	assert_eq(scene.outcome, scene.Outcome.PLAYING, "three more are still to come")
	await wait_seconds(scene.WAVE_DELAY_SEC + 0.3)
	assert_eq(scene.enemies.size(), 8, "the second wave arrived")
	assert_eq(_alive(scene), 3, "only the new wave is standing")


func test_the_level_ends_when_the_last_wave_falls() -> void:
	var scene := await _play(LevelGenerator.id_for(40))
	for enemy: PegEnemy in scene.enemies.duplicate():
		enemy._go_down()
	await wait_seconds(scene.WAVE_DELAY_SEC + 0.3)
	for enemy: PegEnemy in scene.enemies.duplicate():
		if not enemy.is_down:
			enemy._go_down()
	assert_eq(scene.outcome, scene.Outcome.CLEARED)


func test_a_single_wave_level_has_no_second_wave() -> void:
	var scene := await _play("w01_s002")
	for enemy: PegEnemy in scene.enemies.duplicate():
		enemy._go_down()
	assert_eq(scene.outcome, scene.Outcome.CLEARED)


func test_enemies_get_the_levels_boost() -> void:
	var scene := await _play(LevelGenerator.id_for(100))
	var d: LevelDifficulty = scene.difficulty
	assert_eq(d.level, 100)
	for enemy: PegEnemy in scene.enemies:
		var base_health := Config.enemies.dummy_health
		match enemy.kind:
			"archer": base_health = Config.enemies.archer_health
			"shield": base_health = Config.enemies.shield_health
			"runner": base_health = Config.enemies.runner_health
		var expected := base_health * d.hp_mult * (d.elite_hp_mult if enemy.elite else 1.0)
		assert_almost_eq(enemy.health.max_health, expected, 0.001, "%s health" % enemy.kind)
	var archers: Array = scene.enemies.filter(func(e: PegEnemy) -> bool: return e is ArcherEnemy)
	if not archers.is_empty():
		assert_almost_eq((archers[0] as ArcherEnemy).config.archer_cooldown_sec, d.cooldown_sec, 0.001)


func test_enemies_weigh_more_deeper_in() -> void:
	var base_mass := {"dummy": 1.0, "archer": 1.0, "shield": 1.4, "runner": 0.8}
	var checked := 0
	for level in [2, 20, 60, 150]:
		var scene := await _play(LevelGenerator.id_for(level) if level > 10 else "w01_s002")
		for enemy: PegEnemy in scene.enemies:
			var expected: float = base_mass[enemy.kind] * scene.difficulty.mass_mult * (scene.difficulty.elite_mass_mult if enemy.elite else 1.0)
			assert_almost_eq(enemy.mass, expected, 0.001, "level %d %s mass" % [level, enemy.kind])
			checked += 1
		scene.queue_free()
		await wait_physics_frames(2)
	assert_gt(checked, 10)


func test_archers_in_one_wave_never_open_fire_together() -> void:
	var scene := await _play("w01_s007")  # two archers
	var archers: Array = scene.enemies.filter(func(e: PegEnemy) -> bool: return e is ArcherEnemy)
	assert_eq(archers.size(), 2)
	assert_almost_eq((archers[1] as ArcherEnemy).config.archer_first_shot_sec - (archers[0] as ArcherEnemy).config.archer_first_shot_sec,
			scene.difficulty.shot_stagger_sec, 0.001)


func test_the_players_stats_reach_the_bow() -> void:
	var build := SaveService.progress.build
	build.tiers = [20, 10, 12]
	build.earn(1000)
	build.buy_hero(&"pip")
	var scene := await _play("w01_s002")
	var stats: PlayerStats = scene.stats
	assert_almost_eq(scene.player.max_health, stats.max_health, 0.0001)
	assert_gt(stats.max_health, 3.0)
	assert_almost_eq(scene._combat.max_speed, Config.combat.max_speed * stats.speed_mult, 0.001)
	assert_almost_eq(scene._combat.preview_fraction, minf(0.9, Config.combat.preview_fraction * stats.sight_mult), 0.0001)
	assert_eq(Config.combat.max_speed, 1800.0, "the shared config is untouched")
	scene._loose(Vector2(-400, 150))
	var arrows: Array = scene.get_children().filter(func(n: Node) -> bool: return n is Arrow)
	assert_eq(arrows.size(), 1)
	var arrow: Arrow = arrows[0]
	assert_almost_eq(arrow.bite, stats.bite_mult, 0.0001, "a Blunt arrow bites for the bow's multiplier")
	assert_almost_eq(arrow.mass, Config.combat.arrow_mass * stats.shove_mult, 0.0001)


func test_a_stronger_hero_takes_less_damage() -> void:
	var build := SaveService.progress.build
	build.earn(100000)
	build.buy_hero(&"rook")
	build.select_hero(&"rook")
	build.tiers = [0, 20, 0]
	var scene := await _play("w01_s002")
	assert_eq(scene.player.max_health, 4.0, "Rook adds a heart")
	var hurtbox: Variant = scene.get_children().filter(func(n: Node) -> bool: return n is PlayerHurtbox)[0]
	var arrow := Arrow.new(1.5, 1.0, true)
	scene.add_child(arrow)
	scene._on_player_struck(arrow)
	assert_almost_eq(scene.player.health, 4.0 - scene.stats.damage_taken_mult * scene._enemy_config.enemy_arrow_damage, 0.0001)
	assert_lt(scene.stats.damage_taken_mult, 0.8)
	assert_not_null(hurtbox)


func test_a_clear_pays_coins_and_a_replay_pays_less() -> void:
	var scene := await _play("w01_s001")
	for enemy: PegEnemy in scene.enemies.duplicate():
		enemy._go_down()
	var first: int = scene.result.coins
	assert_eq(first, LevelRewards.coins(1, 3, true, 1.0, Config.progression))
	assert_eq(SaveService.progress.build.coins, first)
	assert_eq(SaveService.progress.highest_level, 1)
	var again := await _play("w01_s001")
	for enemy: PegEnemy in again.enemies.duplicate():
		enemy._go_down()
	assert_eq(again.result.coins, LevelRewards.coins(1, 3, false, 1.0, Config.progression))
	assert_lt(again.result.coins, first)
	assert_eq(SaveService.progress.highest_level, 1, "replaying does not move the highest level")


func test_a_defeat_pays_nothing() -> void:
	var scene := await _play("w01_s002")
	for i in 5:
		scene.player.take_hit(1.0)
	assert_eq(scene.result.coins, 0)
	assert_eq(SaveService.progress.build.coins, 0)


func test_a_wall_level_defeat_suggests_an_upgrade() -> void:
	SaveService.progress.build.earn(50)
	var scene := await _play(LevelGenerator.id_for(120))
	for i in 10:
		scene.player.take_hit(1.0)
	await wait_seconds(scene.RESULT_DELAY_SEC + 0.2)
	var panel: ResultPanel = scene.result_panel
	assert_not_null(panel)
	assert_string_contains(panel.advice, "Wall")
	assert_string_contains(panel.advice, "Best next buy")


func test_an_easy_level_defeat_stays_quiet() -> void:
	var scene := await _play("w01_s001")
	for i in 5:
		scene.player.take_hit(1.0)
	await wait_seconds(scene.RESULT_DELAY_SEC + 0.2)
	assert_eq(scene.result_panel.advice, "")


func test_the_hud_says_which_level_and_how_it_rates() -> void:
	var scene := await _play(LevelGenerator.id_for(30))
	assert_eq(scene.level_number, 30)
	assert_eq(scene.rating.threat, scene.difficulty.threat)
	assert_true(scene.rating.has("rating"))


func test_generated_levels_build_without_enemies_falling_over() -> void:
	for level in [11, 25, 50, 90]:
		var scene := await _play(LevelGenerator.id_for(level))
		await wait_physics_frames(80)
		for enemy: PegEnemy in scene.enemies:
			assert_false(enemy.is_down, "level %d: %s fell before any shot" % [level, enemy.kind])
		scene.queue_free()
		await wait_physics_frames(2)
