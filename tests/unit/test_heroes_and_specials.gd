extends GutTest
## The hero and special-arrow data files, and what a hero is worth.


func test_hero_file_is_valid() -> void:
	var catalog := HeroCatalog.load_default()
	assert_eq(catalog.errors, PackedStringArray(), "heroes.json has no errors")
	assert_eq(catalog.heroes.size(), 8)


func test_the_starter_is_free_and_plain() -> void:
	var pip := HeroCatalog.load_default().find(HeroCatalog.STARTER)
	assert_not_null(pip)
	assert_eq(pip.price, 0)
	assert_true(pip.bonuses.is_empty())


func test_heroes_get_pricier_and_never_free_after_the_starter() -> void:
	var last := -1
	for hero in HeroCatalog.load_default().heroes:
		assert_gt(hero.price, last, "%s costs more than the one before" % hero.id)
		last = hero.price


func test_no_hero_bonus_breaks_its_cap() -> void:
	for hero in HeroCatalog.load_default().heroes:
		for stat: String in hero.bonuses:
			assert_lte(float(hero.bonuses[stat]), float(HeroCatalog.STAT_CAPS[stat]), "%s %s" % [hero.id, stat])


func test_the_best_hero_is_worth_under_twenty_percent_power() -> void:
	var cfg := ProgressionConfig.new()
	var catalog := HeroCatalog.load_default()
	for hero in catalog.heroes:
		for gear in [0, 10, 30, 40]:
			var base := PlayerStats.compose(cfg, gear, gear, gear, 0, null, 3.0).power(cfg, 3.0)
			var with_hero := PlayerStats.compose(cfg, gear, gear, gear, 0, hero, 3.0).power(cfg, 3.0)
			assert_lte(with_hero / base, 1.2, "%s at gear %d" % [hero.id, gear])
			assert_gte(with_hero, base, "a hero never lowers Power")


func test_a_hero_with_only_utility_stats_still_helps() -> void:
	var cfg := ProgressionConfig.new()
	var juniper := HeroCatalog.load_default().find(&"juniper")
	var base := PlayerStats.compose(cfg, 0, 0, 0, 0, null, 3.0).power(cfg, 3.0)
	assert_gt(PlayerStats.compose(cfg, 0, 0, 0, 0, juniper, 3.0).power(cfg, 3.0), base)


func test_bad_hero_data_is_reported_not_crashed() -> void:
	var bad := HeroCatalog.from_dict({"heroes": [
		{"id": "pip", "name": "Pip", "price": 0, "bonuses": {}},
		{"id": "pip", "name": "Dup", "price": 5, "bonuses": {"bite": 9.0, "magic": 1}},
		{"id": "x", "name": "X", "price": -3, "bonuses": {"bite": "lots"}},
	]})
	assert_gt(bad.errors.size(), 3)
	assert_string_contains("\n".join(bad.errors), "duplicate hero id")
	assert_string_contains("\n".join(bad.errors), "unknown stat 'magic'")
	assert_string_contains("\n".join(bad.errors), "outside")


func test_special_file_is_valid() -> void:
	var catalog := SpecialCatalog.load_default()
	assert_eq(catalog.errors, PackedStringArray())
	assert_eq(catalog.specials.size(), 15)
	assert_eq(catalog.free_ids(), [&"broadhead", &"hook_line", &"splitter"] as Array[StringName])


func test_special_prices_and_unlocks_rise_together() -> void:
	var price := 0
	var level := 0
	for spec in SpecialCatalog.load_default().specials:
		if spec.is_free():
			continue
		assert_gt(spec.price, price, "%s price rises" % spec.id)
		assert_gt(spec.unlock_level, level, "%s unlocks later" % spec.id)
		price = spec.price
		level = spec.unlock_level


func test_matching_counts_each_equipped_special_once() -> void:
	var catalog := SpecialCatalog.load_default()
	var tags := PackedStringArray(["shield", "archer"])
	assert_eq(catalog.matches([&"mallet", &"broadhead", &"bolas"] as Array[StringName], tags), 2, "bolas counters runners only")
	assert_eq(catalog.matches([&"tack"] as Array[StringName], tags), 1, "tack counters both tags but counts once")
	assert_eq(catalog.matches([] as Array[StringName], tags), 0)
