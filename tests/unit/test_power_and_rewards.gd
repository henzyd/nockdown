extends GutTest
## Power vs Threat, coin rewards, upgrade advice and the map rotation.

var build: PlayerBuild
var cfg: ProgressionConfig
var base: EnemyConfig


func before_each() -> void:
	build = PlayerBuild.new()
	cfg = build.config
	base = Config.enemies


func test_counter_bonus_is_six_percent_each_up_to_three() -> void:
	var stats := build.stats()
	var p := stats.power(cfg, 3.0)
	assert_almost_eq(PowerModel.effective_power(stats, cfg, 3.0, 0), p, 0.0001)
	assert_almost_eq(PowerModel.effective_power(stats, cfg, 3.0, 1), p * 1.06, 0.0001)
	assert_almost_eq(PowerModel.effective_power(stats, cfg, 3.0, 3), p * 1.18, 0.0001)
	assert_almost_eq(PowerModel.effective_power(stats, cfg, 3.0, 9), p * 1.18, 0.0001, "capped at three")
	assert_almost_eq(PowerModel.effective_power(stats, cfg, 3.0, -2), p, 0.0001)


func test_rating_bands() -> void:
	assert_eq(PowerModel.rating_for(1.3, cfg), PowerModel.Rating.EASY)
	assert_eq(PowerModel.rating_for(1.25, cfg), PowerModel.Rating.EASY)
	assert_eq(PowerModel.rating_for(1.1, cfg), PowerModel.Rating.FAIR)
	assert_eq(PowerModel.rating_for(0.9, cfg), PowerModel.Rating.HARD)
	assert_eq(PowerModel.rating_for(0.5, cfg), PowerModel.Rating.WALL)
	assert_eq(PowerModel.label(PowerModel.Rating.WALL), "Wall")


func test_level_one_is_easy_for_a_new_player() -> void:
	var r := PowerModel.rate(build, DifficultyCurve.at(1, cfg, base), PackedStringArray(["dummy"]))
	assert_eq(r.rating, PowerModel.Rating.EASY)
	assert_almost_eq(r.power, 100.0, 0.001)


func test_matching_specials_move_the_rating() -> void:
	var d := DifficultyCurve.at(25, cfg, base)
	var no_match := PowerModel.rate(build, d, PackedStringArray(["dummy"]))
	var match := PowerModel.rate(build, d, PackedStringArray(["archer"]))
	assert_eq(no_match.matching, 0, "no free special counters a training dummy")
	assert_eq(match.matching, 1, "Broadhead counters archers")
	assert_gt(match.ratio, no_match.ratio)


func test_rewards_follow_the_formula() -> void:
	assert_eq(LevelRewards.coins(1, 1, true, 1.0, cfg), 44)
	assert_eq(LevelRewards.coins(1, 3, true, 1.0, cfg), 62)
	assert_eq(LevelRewards.coins(20, 2, true, 1.0, cfg), roundi((30.0 + 14.0 * pow(20.0, 0.85)) * 1.2))
	assert_between(LevelRewards.coins(100, 2, true, 1.0, cfg), 860, 900)


func test_a_defeat_pays_nothing_and_a_replay_pays_less() -> void:
	assert_eq(LevelRewards.coins(30, 0, true, 1.0, cfg), 0)
	var first := LevelRewards.coins(30, 2, true, 1.0, cfg)
	var again := LevelRewards.coins(30, 2, false, 1.0, cfg)
	assert_almost_eq(float(again), float(first) * 0.4, 1.0)


func test_coin_bonus_multiplies_the_reward() -> void:
	assert_almost_eq(float(LevelRewards.coins(50, 2, true, 1.12, cfg)), float(LevelRewards.coins(50, 2, true, 1.0, cfg)) * 1.12, 1.0)


func test_rewards_rise_with_level_and_stars() -> void:
	var last := 0
	for level in range(1, 400):
		var c := LevelRewards.coins(level, 2, true, 1.0, cfg)
		assert_gt(c, last, "level %d pays more than the one before" % level)
		last = c
	assert_gt(LevelRewards.coins(10, 3, true, 1.0, cfg), LevelRewards.coins(10, 1, true, 1.0, cfg))


func test_the_first_upgrade_is_affordable_after_two_levels() -> void:
	var coins := LevelRewards.coins(1, 1, true, 1.0, cfg) + LevelRewards.coins(2, 1, true, 1.0, cfg)
	assert_gte(coins, Gear.price(cfg, 1), "two one-star clears pay for the first gear tier")


func test_map_rotation_changes_every_ten_levels_in_order() -> void:
	for level in range(1, 11):
		assert_eq(MapRotation.map_for_level(level, cfg), 0, "levels 1-10 use map 1")
	assert_eq(MapRotation.map_for_level(11, cfg), 1)
	assert_eq(MapRotation.map_for_level(20, cfg), 1)
	assert_eq(MapRotation.map_for_level(21, cfg), 2)
	assert_eq(MapRotation.map_for_level(591, cfg), 59, "levels 591-600 use the last map")
	assert_eq(MapRotation.map_for_level(600, cfg), 59)


func test_map_rotation_wraps_to_the_first_map() -> void:
	assert_eq(MapRotation.map_for_level(601, cfg), 0)
	assert_eq(MapRotation.map_for_level(610, cfg), 0)
	assert_eq(MapRotation.map_for_level(611, cfg), 1)
	assert_eq(MapRotation.map_for_level(1201, cfg), 0, "and again after the second pass")


func test_map_rotation_never_skips_or_repeats_out_of_order() -> void:
	var last := 0
	for level in range(1, 1300):
		var m := MapRotation.map_for_level(level, cfg)
		assert_true(m == last or m == (last + 1) % cfg.map_count, "level %d jumps from map %d to %d" % [level, last, m])
		last = m


func test_map_first_level_helper() -> void:
	assert_eq(MapRotation.first_level_of(0, 0, cfg), 1)
	assert_eq(MapRotation.first_level_of(1, 0, cfg), 11)
	assert_eq(MapRotation.first_level_of(0, 1, cfg), 601)


func test_the_advisor_ranks_by_power_per_coin() -> void:
	build.earn(1000)
	var d := DifficultyCurve.at(30, cfg, base)
	var tags := PackedStringArray(["archer", "shield"])
	var options := UpgradeAdvisor.top(build, d, tags, 30, 5)
	assert_gt(options.size(), 0)
	for i in range(1, options.size()):
		var a: Dictionary = options[i - 1]
		var b: Dictionary = options[i]
		assert_gte(float(a.gain) / a.price, float(b.gain) / b.price, "options are best value first")
	for o in options:
		assert_gt(float(o.gain), 0.0)
		assert_eq(o.affordable, build.coins >= o.price)


func test_the_advisor_only_offers_specials_that_counter_the_level() -> void:
	build.earn(100000)
	var d := DifficultyCurve.at(60, cfg, base)
	var options := UpgradeAdvisor.top(build, d, PackedStringArray(["runner"]), 60, 30)
	var ids: Array = options.map(func(o: Dictionary) -> String: return o.id)
	assert_true(ids.has("bolas"), "Bolas counters runners")
	assert_false(ids.has("saw"), "Saw counters stacks, not runners")
	assert_false(ids.has("mallet"))


func test_locked_specials_are_not_offered() -> void:
	var d := DifficultyCurve.at(8, cfg, base)
	var options := UpgradeAdvisor.top(build, d, PackedStringArray(["archer", "shield", "runner"]), 8, 30)
	var ids: Array = options.map(func(o: Dictionary) -> String: return o.id)
	assert_false(ids.has("anchor"))
	assert_false(ids.has("magnet"))


func test_the_defeat_hint_speaks_only_on_hard_and_wall_levels() -> void:
	var easy := DifficultyCurve.at(1, cfg, base)
	assert_eq(UpgradeAdvisor.hint(build, easy, PackedStringArray(["dummy"]), 1), "")
	var wall := DifficultyCurve.at(120, cfg, base)
	var line := UpgradeAdvisor.hint(build, wall, PackedStringArray(["archer"]), 120)
	assert_string_contains(line, "Wall")
	assert_string_contains(line, "Best next buy")
	assert_string_contains(line, "more to go")


func test_the_hint_notes_when_you_can_afford_it() -> void:
	build.earn(100000)
	var wall := DifficultyCurve.at(120, cfg, base)
	var line := UpgradeAdvisor.hint(build, wall, PackedStringArray(["archer"]), 120)
	assert_false("more to go" in line)


func test_a_maxed_build_has_nothing_left_to_advise() -> void:
	build.tiers = [40, 40, 40]
	build.quiver_tier = 3
	for hero in build.heroes.heroes:
		build.owned_heroes.append(hero.id)
	for spec in build.specials.specials:
		build.owned_specials.append(spec.id)
	var wall := DifficultyCurve.at(600, cfg, base)
	assert_eq(UpgradeAdvisor.top(build, wall, PackedStringArray(["archer"]), 600).size(), 0)
