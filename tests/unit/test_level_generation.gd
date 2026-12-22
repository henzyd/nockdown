extends GutTest
## The composer's plans and generated levels (docs/PROGRESSION.md §7).

var cfg: ProgressionConfig
var base: EnemyConfig


func before_each() -> void:
	cfg = ProgressionConfig.new()
	base = EnemyConfig.new()


func _plan(level: int, seed_value := 0) -> LevelPlan:
	return LevelComposer.compose(level, seed_value, cfg, base)


func test_plans_respect_every_cap_for_700_levels() -> void:
	for level in range(1, 701):
		var plan := _plan(level)
		var d := plan.difficulty
		assert_eq(plan.enemies.size(), d.enemy_total, "level %d total" % level)
		for wave in plan.wave_sizes().size():
			var size := plan.wave_sizes()[wave]
			assert_lte(size, d.screen_cap, "level %d wave %d fits the screen" % [level, wave + 1])
			assert_lte(plan.count_of("archer", wave + 1), d.shooter_cap, "level %d wave %d shooters" % [level, wave + 1])
		var elites := plan.enemies.filter(func(e: Dictionary) -> bool: return e.elite).size()
		assert_lte(elites, d.elite_count)


func test_types_unlock_in_order() -> void:
	assert_eq(_plan(1).count_of("dummy"), 3, "level 1 is training")
	assert_eq(_plan(1).count_of("archer"), 0)
	assert_gte(_plan(2).count_of("archer"), 1, "archers from level 2")
	for level in range(1, 3):
		assert_eq(_plan(level).count_of("shield"), 0, "no shield bearers before level 3")
	for level in range(1, 6):
		assert_eq(_plan(level).count_of("runner"), 0, "no runners before level 6")
	for level in range(7, 400):
		assert_eq(_plan(level).count_of("dummy"), 0, "dummies stop after level 6 (level %d)" % level)


func test_elites_are_never_dummies() -> void:
	for level in range(20, 300):
		for e in _plan(level).enemies:
			if e.elite:
				assert_ne(e.type, "dummy")


func test_the_same_level_is_always_the_same_plan() -> void:
	for level in [3, 17, 44, 120, 333]:
		assert_eq(_plan(level, 5).enemies, _plan(level, 5).enemies)


func test_a_different_seed_can_change_the_mix() -> void:
	var different := 0
	for level in range(8, 60):
		if _plan(level, 1).enemies != _plan(level, 2).enemies:
			different += 1
	assert_gt(different, 10)


func test_no_two_runners_share_a_wave() -> void:
	for level in range(6, 400):
		var plan := _plan(level)
		for wave in plan.wave_sizes().size():
			assert_lte(plan.count_of("runner", wave + 1), 1, "level %d wave %d" % [level, wave + 1])


func test_generated_levels_are_valid_for_700_levels_and_three_seeds() -> void:
	for seed_value in [0, 1, 7]:
		for level in range(11, 701):
			var stage := LevelGenerator.generate(level, seed_value, cfg, base)
			var errors := StageValidator.validate(stage)
			assert_true(errors.is_empty(), "level %d seed %d:\n%s" % [level, seed_value, "\n".join(errors)])
			if not errors.is_empty():
				return


func test_generated_levels_keep_the_plan_counts() -> void:
	for level in [11, 25, 40, 75, 200, 600]:
		var stage := LevelGenerator.generate(level, 0, cfg, base)
		var plan := _plan(level)
		assert_eq(stage.enemies.size(), plan.enemies.size(), "level %d enemy count" % level)
		assert_eq(stage.wave_count(), plan.wave_sizes().size(), "level %d waves" % level)
		for wave in range(1, stage.wave_count() + 1):
			var alive := stage.enemies.filter(func(e: Dictionary) -> bool: return e.wave == wave).size()
			assert_lte(alive, plan.difficulty.screen_cap, "level %d wave %d on screen" % [level, wave])


func test_later_waves_never_stand_on_crate_stacks() -> void:
	for level in range(30, 400):
		var stage := LevelGenerator.generate(level, 0, cfg, base)
		for e in stage.enemies:
			if e.wave >= 2:
				var feet: float = e.pos.y + PegEnemy.HEIGHT / 2.0
				for prop in stage.props:
					var crate_top: float = prop.pos.y - prop.size.y / 2.0
					var on_crate: bool = absf(prop.pos.x - e.pos.x) < prop.size.x / 2.0 + 20.0 and absf(feet - crate_top) < 8.0
					assert_false(on_crate, "level %d: a wave %d enemy stands on a crate" % [level, e.wave])


func test_generation_is_deterministic() -> void:
	var a := LevelGenerator.generate(77, 3, cfg, base)
	var b := LevelGenerator.generate(77, 3, cfg, base)
	assert_eq(a.enemies, b.enemies)
	assert_eq(a.props, b.props)
	assert_eq(a.trick, b.trick)
	assert_eq(a.id, "gen_0077")


func test_generated_tricks_fit_the_level() -> void:
	for level in range(11, 200):
		var stage := LevelGenerator.generate(level, 0, cfg, base)
		assert_true(TrickTracker.check(stage.trick).is_empty(), "level %d trick" % level)


func test_elites_carry_through_to_the_stage() -> void:
	var stage := LevelGenerator.generate(100, 0, cfg, base)
	assert_eq(stage.enemies.filter(func(e: Dictionary) -> bool: return e.elite).size(), _plan(100).difficulty.elite_count)


func test_level_numbers_and_ids_round_trip() -> void:
	var count := LevelCatalog.authored_count()
	assert_gt(count, 0)
	for level in range(1, count + 40):
		assert_eq(LevelCatalog.level_for_id(LevelCatalog.id_for(level)), level, "level %d" % level)
	assert_eq(LevelCatalog.id_for(count + 1), LevelGenerator.id_for(count + 1), "generation starts right after the hand-made levels")


func test_every_arena_slot_is_free_of_overlaps() -> void:
	# Fill every slot of every arena at once: nothing may overlap or leave the screen.
	for arena: Dictionary in LevelGenerator.arenas():
		var enemies: Array = []
		for slot in arena.slots:
			enemies.append({"type": "dummy", "pos": slot.pos, "wave": 1})
		var data := {
			"schema": 1, "id": "t", "name": "t", "region": "t", "fall_y": 1150, "player": {"bow": [300, 760]},
			"statics": [{"kind": "tabletop", "rect": [-200, 980, 2320, 60]}, {"kind": "perch", "rect": [200, 820, 180, 160]}] + arena.statics,
			"props": arena.props, "enemies": enemies.slice(0, 5), "trick": {"type": "arrows_at_most", "count": 5, "text": "t"},
		}
		var errors := StageValidator.validate(StageData.from_dict(data))
		assert_true(errors.is_empty(), "arena %s:\n%s" % [arena.id, "\n".join(errors)])
		data.enemies = enemies.slice(5)
		errors = StageValidator.validate(StageData.from_dict(data))
		assert_true(errors.is_empty(), "arena %s (rest):\n%s" % [arena.id, "\n".join(errors)])


func test_tags_describe_the_level() -> void:
	var stage := StageCatalog.load_stage("w01_s003")
	var tags := LevelGenerator.tags_of(stage)
	assert_true(tags.has("shield"))
	assert_true(tags.has("iron"))
	assert_true(tags.has("stack"))
	assert_true(tags.has("high"), "the shield bearer stands on a stack")
