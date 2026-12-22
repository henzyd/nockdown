extends GutTest
## Gear price curve and the stats a build adds up to (docs/PROGRESSION.md §2).

var cfg: ProgressionConfig


func before_each() -> void:
	cfg = ProgressionConfig.new()


func test_gear_prices_follow_the_curve() -> void:
	assert_eq(Gear.price(cfg, 1), 90)
	assert_eq(Gear.price(cfg, 10), 430)
	assert_eq(Gear.price(cfg, 20), 2455)
	assert_eq(Gear.price(cfg, 30), 13965)
	assert_eq(Gear.price(cfg, 40), 79540)
	assert_eq(Gear.price(cfg, 0), -1, "there is no tier 0 to buy")
	assert_eq(Gear.price(cfg, 41), -1, "no tier above the cap")


func test_prices_rise_every_tier_and_round_to_five() -> void:
	var last := 0
	for tier in range(1, cfg.gear_tier_cap + 1):
		var price := Gear.price(cfg, tier)
		assert_gt(price, last, "tier %d costs more than tier %d" % [tier, tier - 1])
		assert_eq(price % cfg.price_round, 0, "tier %d price is a multiple of %d" % [tier, cfg.price_round])
		last = price


func test_a_slot_to_the_cap_costs_about_half_a_million() -> void:
	assert_eq(Gear.total_price(cfg, 0, 30), 87010, "tiers 1 to 30, the main road")
	assert_eq(Gear.total_price(cfg, 0, cfg.gear_tier_cap), 497695, "tiers 31 to 40 are the master tiers")


func test_a_new_player_has_base_stats_and_100_power() -> void:
	var stats := PlayerStats.compose(cfg, 0, 0, 0, 0, null, 3.0)
	assert_eq(stats.bite_mult, 1.0)
	assert_eq(stats.max_health, 3.0)
	assert_eq(stats.damage_taken_mult, 1.0)
	assert_almost_eq(stats.power(cfg, 3.0), 100.0, 0.001)


func test_each_slot_changes_its_own_stats() -> void:
	var bow := PlayerStats.compose(cfg, 10, 0, 0, 0, null, 3.0)
	assert_almost_eq(bow.bite_mult, 1.4, 0.0001)
	assert_almost_eq(bow.shove_mult, 1.12, 0.0001)
	assert_almost_eq(bow.speed_mult, 1.06, 0.0001)
	assert_almost_eq(bow.sight_mult, 1.3, 0.0001)
	assert_eq(bow.max_health, 3.0, "the bow does not add hearts")
	var helmet := PlayerStats.compose(cfg, 0, 10, 0, 0, null, 3.0)
	assert_almost_eq(helmet.damage_taken_mult, 0.867, 0.0001)
	assert_eq(helmet.bite_mult, 1.0)
	var vest := PlayerStats.compose(cfg, 0, 0, 10, 0, null, 3.0)
	assert_almost_eq(vest.max_health, 4.7, 0.0001)
	assert_eq(vest.damage_taken_mult, 1.0)


func test_every_upgrade_adds_power() -> void:
	var base := PlayerStats.compose(cfg, 5, 5, 5, 0, null, 3.0).power(cfg, 3.0)
	assert_gt(PlayerStats.compose(cfg, 6, 5, 5, 0, null, 3.0).power(cfg, 3.0), base)
	assert_gt(PlayerStats.compose(cfg, 5, 6, 5, 0, null, 3.0).power(cfg, 3.0), base)
	assert_gt(PlayerStats.compose(cfg, 5, 5, 6, 0, null, 3.0).power(cfg, 3.0), base)
	assert_gt(PlayerStats.compose(cfg, 5, 5, 5, 1, null, 3.0).power(cfg, 3.0), base)


func test_power_at_tier_30_and_40() -> void:
	assert_between(PlayerStats.compose(cfg, 30, 30, 30, 0, null, 3.0).power(cfg, 3.0), 380.0, 395.0)
	assert_between(PlayerStats.compose(cfg, 40, 40, 40, 0, null, 3.0).power(cfg, 3.0), 520.0, 560.0)


func test_helmet_and_hero_reduction_is_capped() -> void:
	var hero := HeroSpec.new()
	hero.bonuses = {"reduction": 0.1}
	var stats := PlayerStats.compose(cfg, 0, 30, 0, 0, hero, 3.0)
	assert_gte(stats.damage_taken_mult, 1.0 - cfg.reduction_cap)


func test_coin_bonus_is_capped() -> void:
	var hero := HeroSpec.new()
	hero.bonuses = {"coin": 0.9}
	assert_almost_eq(PlayerStats.compose(cfg, 0, 0, 0, 0, hero, 3.0).coin_mult, 1.15, 0.0001)


func test_quiver_adds_uses_and_power() -> void:
	var s := PlayerStats.compose(cfg, 0, 0, 0, 2, null, 3.0)
	assert_eq(s.special_extra_uses, 2)
	assert_almost_eq(s.power(cfg, 3.0), 106.0, 0.001)


func test_the_shipped_config_file_loads_and_matches() -> void:
	var loaded := load("res://data/config/progression.tres") as ProgressionConfig
	assert_not_null(loaded, "data/config/progression.tres parses")
	assert_eq(loaded.gear_tier_cap, 40)
	assert_eq(loaded.quiver_prices, PackedInt32Array([800, 2400, 6000]))
	assert_eq(Config.progression.start_threat, loaded.start_threat, "the autoload read the same file")
