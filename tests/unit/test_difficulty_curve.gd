extends GutTest
## Level difficulty: boosts, counts and the caps that keep the screen readable
## (docs/PROGRESSION.md §6).

var cfg: ProgressionConfig
var base: EnemyConfig


func before_each() -> void:
	cfg = ProgressionConfig.new()
	base = EnemyConfig.new()


func _at(level: int) -> LevelDifficulty:
	return DifficultyCurve.at(level, cfg, base)


func test_level_one_is_the_base_game() -> void:
	var d := _at(1)
	assert_eq(d.hp_mult, 1.0)
	assert_eq(d.mass_mult, 1.0)
	assert_eq(d.damage_mult, 1.0)
	assert_eq(d.cooldown_sec, base.archer_cooldown_sec)
	assert_eq(d.first_shot_sec, base.archer_first_shot_sec)
	assert_eq(d.windup_sec, base.archer_windup_sec)
	assert_eq(d.shot_speed, base.archer_shot_speed)
	assert_almost_eq(d.threat, cfg.start_threat, 0.001)


func test_threat_never_goes_down() -> void:
	var last := 0.0
	for level in range(1, 1201):
		var t := _at(level).threat
		assert_gte(t, last - 0.0001, "threat at level %d" % level)
		last = t


func test_every_boost_grows_or_holds() -> void:
	var prev := _at(1)
	for level in range(2, 701):
		var d := _at(level)
		assert_gte(d.hp_mult, prev.hp_mult, "hp %d" % level)
		assert_gte(d.mass_mult, prev.mass_mult, "mass %d" % level)
		assert_gte(d.damage_mult, prev.damage_mult, "damage %d" % level)
		assert_lte(d.cooldown_sec, prev.cooldown_sec, "cooldown %d" % level)
		assert_lte(d.first_shot_sec, prev.first_shot_sec, "first shot %d" % level)
		assert_lte(d.aim_error_rad, prev.aim_error_rad, "aim %d" % level)
		assert_gte(d.shot_speed, prev.shot_speed, "shot speed %d" % level)
		prev = d


func test_documented_threat_values() -> void:
	assert_between(_at(10).threat, 96.0, 102.0)
	assert_between(_at(20).threat, 124.0, 133.0)
	assert_between(_at(50).threat, 215.0, 226.0)
	assert_between(_at(100).threat, 326.0, 340.0)
	assert_between(_at(300).threat, 448.0, 462.0)
	assert_between(_at(600).threat, 530.0, 545.0)


func test_a_new_player_hits_a_wall_around_level_eleven() -> void:
	# Power 100, no upgrades, no counters: the first level rated under Fair.
	var first_wall := 0
	for level in range(1, 60):
		if 100.0 / _at(level).threat < cfg.rating_fair:
			first_wall = level
			break
	assert_between(first_wall, 8, 14, "the first level an un-upgraded player finds hard")


func test_enemy_counts_and_caps_never_pass_the_limits() -> void:
	for level in range(1, 1001):
		var d := _at(level)
		assert_between(d.enemy_total, 3, cfg.max_enemies, "total %d" % level)
		assert_lte(d.screen_cap, cfg.screen_cap_max, "screen cap %d" % level)
		assert_lte(d.shooter_cap, cfg.shooter_cap_max, "shooter cap %d" % level)
		assert_lte(d.screen_cap, 5, "never more than five figures on screen")
		assert_lte(d.shooter_cap, 4, "never more than four shooters")
		assert_gte(d.windup_sec, cfg.windup_floor_sec, "wind-up stays readable at %d" % level)
		assert_lte(d.elite_count, d.enemy_total)


func test_counts_at_the_documented_levels() -> void:
	assert_eq([_at(1).enemy_total, _at(1).screen_cap, _at(1).shooter_cap, _at(1).wave_count()], [3, 3, 2, 1])
	assert_eq([_at(30).enemy_total, _at(30).screen_cap, _at(30).shooter_cap, _at(30).wave_count()], [6, 4, 2, 2])
	assert_eq([_at(31).shooter_cap, _at(61).shooter_cap, _at(91).shooter_cap], [3, 4, 4], "a third shooter at level 31, a fourth at 61")
	assert_eq([_at(60).enemy_total, _at(60).screen_cap, _at(60).shooter_cap], [8, 5, 3])
	assert_eq(_at(100).wave_count(), 2, "eight enemies come as 5 + 3, never all at once")


func test_elites_arrive_from_level_twenty() -> void:
	assert_eq(_at(19).elite_count, 0)
	assert_eq(_at(20).elite_count, 1)
	assert_eq(_at(60).elite_count, 2)
	assert_eq(_at(100).elite_count, 3)
	assert_eq(_at(600).elite_count, 4, "never more than four elites, so they stay special")


func test_late_game_keeps_growing_after_the_curve_flattens() -> void:
	assert_gt(_at(1000).hp_mult, _at(300).hp_mult)
	var late := _at(5000)
	assert_almost_eq(late.hp_mult / (1.0 + cfg.hp_gain * late.growth), 1.0 + cfg.late_hp_cap, 0.0001, "the late factor stops at its cap")


func test_boosted_config_scales_a_copy_and_leaves_the_original() -> void:
	var d := _at(100)
	var boosted := DifficultyCurve.boosted_config(d, base)
	assert_almost_eq(boosted.archer_health, 3.0 * d.hp_mult, 0.0001)
	assert_almost_eq(boosted.runner_health, 2.0 * d.hp_mult, 0.0001)
	assert_eq(boosted.archer_cooldown_sec, d.cooldown_sec)
	assert_almost_eq(boosted.enemy_arrow_damage, d.damage_mult, 0.0001)
	assert_eq(base.archer_health, 3.0, "the shared config is untouched")
	assert_eq(base.enemy_arrow_damage, 1.0)


func test_wave_count_matches_the_screen_cap() -> void:
	for level in range(1, 400):
		var d := _at(level)
		assert_lte(ceili(float(d.enemy_total) / d.wave_count()), d.screen_cap, "level %d fits its waves on screen" % level)
