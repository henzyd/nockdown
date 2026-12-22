extends GutTest
## StatusEffects rules and their effect on an archer's timing
## (docs/ARROWHEADS.md, Statuses).

var cfg: StatusConfig


func before_each() -> void:
	cfg = load("res://data/config/statuses.tres")


func test_config_loads() -> void:
	assert_not_null(cfg)
	assert_almost_eq(cfg.slowed_time_scale, 1.6, 0.001)


func test_timed_status_expires() -> void:
	var s := StatusEffects.new(cfg)
	s.apply(&"chipped", 6.0)
	s.tick(5.9)
	assert_true(s.has(&"chipped"))
	assert_eq(s.damage_taken_scale(), cfg.chipped_damage_taken)
	s.tick(0.2)
	assert_false(s.has(&"chipped"))
	assert_eq(s.damage_taken_scale(), 1.0)


func test_second_hit_refreshes_not_stacks() -> void:
	var s := StatusEffects.new(cfg)
	s.apply(&"slowed", 4.0)
	s.tick(3.0)
	s.apply(&"slowed", 4.0)
	assert_almost_eq(s.seconds_left(&"slowed"), 4.0, 0.001, "refreshed to the full time")
	s.apply(&"slowed", 1.0)
	assert_almost_eq(s.seconds_left(&"slowed"), 4.0, 0.001, "a shorter hit doesn't cut it short")
	assert_almost_eq(s.windup_scale(), cfg.slowed_time_scale, 0.001, "and doesn't stack")


func test_what_blocks_shooting_and_walking() -> void:
	for id in [&"stunned", &"pinned", &"tickled", &"lifted"]:
		var s := StatusEffects.new(cfg)
		s.apply(id, 2.0)
		assert_true(s.blocks_shooting(), "%s blocks shooting" % id)
		assert_true(s.blocks_walking(), "%s blocks walking" % id)
	for id in [&"held", &"tangled"]:
		var s := StatusEffects.new(cfg)
		s.apply(id, 2.0)
		assert_false(s.blocks_shooting(), "%s still lets it shoot" % id)
		assert_true(s.blocks_walking(), "%s blocks walking" % id)


func test_inked_counts_wild_shots() -> void:
	var s := StatusEffects.new(cfg)
	s.apply(&"inked", 0.0)
	assert_true(s.take_wild_shot())
	assert_true(s.take_wild_shot())
	assert_false(s.take_wild_shot(), "only %d wild shots" % cfg.inked_shots)
	assert_false(s.has(&"inked"))


func test_flinch_delays_add_up_once() -> void:
	var s := StatusEffects.new(cfg)
	s.apply(&"flinch", 0.0)
	s.apply(&"flinch", 0.0)
	assert_almost_eq(s.take_shot_delay(), 2.0 * cfg.flinch_delay_sec, 0.001)
	assert_eq(s.take_shot_delay(), 0.0, "reading clears it")


func test_disarmed_lasts_the_stage() -> void:
	var s := StatusEffects.new(cfg)
	s.apply(&"disarmed", 0.0)
	s.tick(999.0)
	assert_true(s.has(&"disarmed"))


func test_squashed_scales() -> void:
	var s := StatusEffects.new(cfg)
	s.apply(&"squashed", 5.0)
	assert_almost_eq(s.height_scale(), cfg.squashed_height, 0.001)
	assert_almost_eq(s.walk_scale(), cfg.squashed_walk, 0.001)
	assert_almost_eq(s.windup_scale(), cfg.squashed_windup_scale, 0.001)
	assert_eq(s.cooldown_scale(), 1.0)


func _seconds_between_shots(windup_scale: float, cooldown_scale: float) -> float:
	var ec := EnemyConfig.new()
	ec.archer_first_shot_sec = 0.0
	var brain := ArcherBrain.new(ec)
	var t := 0.0
	var shots: Array[float] = []
	while shots.size() < 3 and t < 60.0:
		if brain.tick(0.01, true, windup_scale, cooldown_scale) == ArcherBrain.Event.SHOOT:
			shots.append(t)
		t += 0.01
	return shots[2] - shots[1]


func test_slowed_archer_shoots_less_often() -> void:
	var normal := _seconds_between_shots(1.0, 1.0)
	var slowed := _seconds_between_shots(cfg.slowed_time_scale, cfg.slowed_time_scale)
	assert_almost_eq(normal, 4.6, 0.05, "wind-up 0.6 s + 4 s wait")
	assert_almost_eq(slowed, 4.6 * cfg.slowed_time_scale, 0.05, "1.6x longer: 7.4 s")


func test_flinch_pushes_the_next_shot_back() -> void:
	var ec := EnemyConfig.new()
	var brain := ArcherBrain.new(ec)
	var before := brain.time_left
	brain.delay(1.0)
	assert_almost_eq(brain.time_left, before + 1.0, 0.001)
