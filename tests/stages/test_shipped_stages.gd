extends GutTest
## Every stage listed in data/stages/index.json must load, validate and build.
## This is the stage regression gate.


func test_index_lists_stages() -> void:
	assert_gt(StageCatalog.stage_ids().size(), 0)


func test_every_stage_is_valid() -> void:
	for stage_id in StageCatalog.stage_ids():
		var stage := StageCatalog.load_stage(stage_id)
		var errors := StageValidator.validate(stage)
		assert_true(errors.is_empty(), "%s invalid:\n%s" % [stage_id, "\n".join(errors)])
		assert_eq(stage.id, stage_id, "%s: id matches file name" % stage_id)


func test_every_stage_builds() -> void:
	for stage_id in StageCatalog.stage_ids():
		var stage := StageCatalog.load_stage(stage_id)
		var root := Node2D.new()
		add_child(root)
		var enemies := StageBuilder.build(stage, root, Config.combat, Config.enemies)
		assert_eq(enemies.size(), stage.enemies.size(), "%s: one PegEnemy per enemy" % stage_id)
		assert_eq(root.get_child_count(), stage.statics.size() + stage.props.size() + stage.enemies.size())
		await _clear(root)


func test_enemies_stay_up_for_a_moment() -> void:
	# Nothing should fall over on its own before the player shoots.
	for stage_id in StageCatalog.stage_ids():
		var stage := StageCatalog.load_stage(stage_id)
		var root := Node2D.new()
		add_child(root)
		var enemies := StageBuilder.build(stage, root, Config.combat, Config.enemies)
		await wait_physics_frames(90)
		for i in enemies.size():
			assert_false(enemies[i].is_down, "%s: enemies[%d] fell before any shot" % [stage_id, i])
		await _clear(root)


func test_archers_can_reach_the_player() -> void:
	# An archer that can never hit the player isn't a threat; catch bad placements.
	for stage_id in StageCatalog.stage_ids():
		var stage := StageCatalog.load_stage(stage_id)
		var archers := stage.enemies.filter(func(e: Dictionary) -> bool: return e.type == "archer")
		if archers.is_empty():
			continue
		# Perfect aim: this checks that nothing blocks the path, not the dice.
		var cfg := Config.enemies.duplicate() as EnemyConfig
		cfg.archer_aim_error_rad = 0.0
		var root := Node2D.new()
		add_child(root)
		StageBuilder.build(stage, root, Config.combat, cfg)
		var hurtbox := PlayerHurtbox.new(stage.bow)
		root.add_child(hurtbox)
		# A plain counter, not watch_signals: GUT's watcher hangs at teardown
		# when the watched object was freed during the test (as _clear does).
		var strikes := [0]
		hurtbox.struck.connect(func(_arrow: Arrow) -> void: strikes[0] += 1)
		await wait_physics_frames(int((cfg.archer_first_shot_sec + cfg.archer_windup_sec + 2.0) * 60.0))
		assert_gt(strikes[0], 0, "%s: no archer shot reached the player" % stage_id)
		await _clear(root)


## Stages share one physics world here, so each must be gone before the next is built.
func _clear(root: Node) -> void:
	root.free()
	await wait_physics_frames(2)
