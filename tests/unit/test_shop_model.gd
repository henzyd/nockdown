extends GutTest
## The shop's rows and the level briefing's words, as plain data
## (docs/PROGRESSION.md §2–§5, §9).

var build: PlayerBuild


func before_each() -> void:
	build = PlayerBuild.new()


func _briefing(level: int, b: PlayerBuild = null, reached := 1) -> LevelBriefing:
	var use := b if b != null else build
	var stage := LevelCatalog.load_level(level)
	var difficulty := DifficultyCurve.at(level, Config.progression, Config.enemies)
	return LevelBriefing.compose(use, level, stage, difficulty, reached)


## --- Numbers -----------------------------------------------------------------

func test_numbers_get_thousands_separators() -> void:
	assert_eq(ShopModel.number(0), "0")
	assert_eq(ShopModel.number(999), "999")
	assert_eq(ShopModel.number(1240), "1,240")
	assert_eq(ShopModel.number(79540), "79,540")
	assert_eq(ShopModel.number(1234567), "1,234,567")
	assert_eq(ShopModel.coins_text(1), "1 coin")
	assert_eq(ShopModel.coins_text(90), "90 coins")


## --- Gear --------------------------------------------------------------------

func test_gear_rows_show_tier_price_and_the_stat_change() -> void:
	var rows := ShopModel.gear_rows(build)
	assert_eq(rows.size(), 4, "bow, helmet, vest and quiver")
	var bow := rows[0]
	assert_eq(bow.name, "Bow")
	assert_eq(bow.tier, 0)
	assert_eq(bow.tier_cap, 40)
	assert_eq(bow.price, 90, "tier 1 costs 90 coins")
	assert_false(bow.affordable)
	assert_string_contains(bow.change, "+4.0% damage")
	assert_string_contains(bow.change, "+1.2% shove")
	assert_string_contains(bow.change, "+0.6% arrow speed")
	assert_string_contains(bow.change, "+3.0% sight line")
	assert_gt(bow.power_gain, 0.0)
	assert_string_contains(rows[1].change, "−1.3% damage taken")
	assert_string_contains(rows[2].change, "+0.17 hearts")
	assert_eq(rows[3].name, "Quiver")
	assert_eq(rows[3].price, 800)
	assert_string_contains(rows[3].change, "+1 use of every special arrow")
	assert_string_contains(rows[3].change, "+3% Power")


func test_a_gear_row_is_affordable_exactly_when_the_coins_cover_it() -> void:
	build.earn(89)
	assert_false(ShopModel.gear_row(build, Gear.Slot.BOW).affordable)
	build.earn(1)
	assert_true(ShopModel.gear_row(build, Gear.Slot.BOW).affordable)


func test_a_maxed_slot_has_no_price_and_no_change() -> void:
	build.tiers[Gear.Slot.BOW] = build.config.gear_tier_cap
	var row := ShopModel.gear_row(build, Gear.Slot.BOW)
	assert_true(row.maxed)
	assert_eq(row.price, -1)
	assert_false(row.affordable)
	build.quiver_tier = 3
	assert_true(ShopModel.quiver_row(build).maxed)


func test_the_stat_change_matches_what_the_purchase_really_does() -> void:
	build.earn(100000)
	build.tiers = [10, 10, 10]
	for slot in ShopModel.GEAR_SLOTS:
		var row := ShopModel.gear_row(build, slot)
		var power_before := build.power()
		assert_eq(build.upgrade_gear(slot), PlayerBuild.Buy.OK)
		assert_almost_eq(build.power() - power_before, float(row.power_gain), 0.0001, "%s power gain" % row.name)


## --- Heroes ------------------------------------------------------------------

func test_there_are_eight_heroes_with_their_prices_and_bonus_words() -> void:
	var rows := ShopModel.hero_rows(build)
	assert_eq(rows.size(), 8)
	assert_eq(rows[0].name, "Pip")
	assert_true(rows[0].owned)
	assert_true(rows[0].active)
	assert_eq(rows[0].bonuses, "No bonuses")
	assert_eq(rows[1].name, "Rook")
	assert_eq(rows[1].price, 900)
	assert_eq(rows[1].bonuses, "+1 heart, −3% damage taken")
	assert_false(rows[1].owned)
	assert_eq(rows[2].bonuses, "+25% sight line, +10% focus time")
	assert_eq(rows[7].bonuses, "+5% damage, +5% arrow speed, +1 heart, −3% damage taken")


func test_hero_rows_follow_ownership_and_the_active_hero() -> void:
	build.earn(900)
	build.buy_hero(&"rook")
	build.select_hero(&"rook")
	var rows := ShopModel.hero_rows(build)
	assert_true(rows[1].owned and rows[1].active)
	assert_false(rows[0].active)
	assert_true(rows[0].owned, "Pip stays owned")
	assert_lt(float(rows[0].power_delta), 0.0, "power_delta compares each hero with the active one: Pip is weaker than Rook")
	assert_almost_eq(float(rows[1].power_delta), 0.0, 0.0001)


## --- Arrows ------------------------------------------------------------------

func test_the_store_lists_all_fifteen_specials_with_unlock_levels() -> void:
	var rows := ShopModel.arrow_rows(build, 1)
	assert_eq(rows.size(), 15)
	var by_id := {}
	for row in rows:
		by_id[row.id] = row
	assert_true(by_id.broadhead.owned)
	assert_true(by_id.broadhead.equipped)
	assert_eq(by_id.broadhead.counters, "archers")
	assert_eq(by_id.broadhead.uses, Config.arrowheads.find(&"broadhead").uses_per_stage)
	assert_true(by_id.spring.locked, "Spring unlocks at level 5")
	assert_eq(by_id.spring.unlock_level, 5)
	assert_eq(by_id.spring.price, 500)
	assert_eq(by_id.spring.counters, "high perches, shield bearers")
	assert_eq(by_id.anchor.unlock_level, 60)
	assert_false(ShopModel.arrow_rows(build, 5)[3].locked, "level 5 reached: Spring is on sale")


func test_the_quiver_adds_uses_to_every_special() -> void:
	var base_uses: int = ShopModel.arrow_rows(build, 1)[0].uses
	build.quiver_tier = 2
	assert_eq(ShopModel.arrow_rows(build, 1)[0].uses, base_uses + 2)


func test_purchase_messages_say_what_happened() -> void:
	assert_eq(ShopModel.outcome_text(PlayerBuild.Buy.OK, "Bow tier 1", 90, 10), "Bought Bow tier 1 for 90 coins.")
	assert_eq(ShopModel.outcome_text(PlayerBuild.Buy.NOT_ENOUGH_COINS, "Bow tier 1", 90, 30), "60 coins more to go for Bow tier 1.")
	assert_string_contains(ShopModel.outcome_text(PlayerBuild.Buy.LOCKED, "Spring arrow", 500, 0), "not in the store yet")
	assert_string_contains(ShopModel.outcome_text(PlayerBuild.Buy.MAXED, "Bow", 0, 0), "fully upgraded")


## --- The level briefing ------------------------------------------------------

func test_the_briefing_text_matches_the_rating() -> void:
	var seen := {}
	for level in range(1, 160, 3):
		var b := _briefing(level)
		var difficulty := DifficultyCurve.at(level, Config.progression, Config.enemies)
		var rated := PowerModel.rate(build, difficulty, LevelGenerator.tags_of(LevelCatalog.load_level(level)))
		assert_eq(b.rating, rated.rating, "level %d" % level)
		assert_eq(b.rating_label(), PowerModel.label(rated.rating))
		assert_string_contains(b.rating_line(), PowerModel.label(rated.rating))
		assert_string_contains(b.rating_line(), "Power %d" % roundi(rated.power))
		assert_string_contains(b.rating_line(), "Threat %d" % roundi(rated.threat))
		assert_string_contains(b.text(), PowerModel.label(rated.rating) + ":", "the verdict starts with the rating word")
		for other in PowerModel.LABELS:
			if other != rated.rating:
				assert_false(b.text().contains(PowerModel.LABELS[other] + ":"), "level %d says %s but is %s" % [level, PowerModel.LABELS[other], b.rating_label()])
		seen[rated.rating] = true
	assert_true(seen.has(PowerModel.Rating.EASY), "a new player finds the first levels Easy")
	assert_true(seen.has(PowerModel.Rating.WALL), "and a deep level a Wall")


func test_the_briefing_follows_the_build() -> void:
	var before := _briefing(60)
	build.tiers = [30, 30, 30]
	var after := _briefing(60)
	assert_gt(after.power, before.power)
	assert_eq(after.threat, before.threat, "the level did not change")
	assert_lt(int(after.rating), int(before.rating), "stronger gear moves the rating toward Easy")


func test_the_briefing_names_the_level_and_its_enemies() -> void:
	var b := _briefing(1)
	assert_eq(b.headline(), "Level 1")
	assert_string_contains(b.enemies_line(), "dumm")
	var third := _briefing(6)
	assert_string_contains(third.text(), "Level 6")
	var counted := 0
	for e in _briefing(40).enemies:
		counted += int(e.count)
	assert_eq(counted, LevelCatalog.load_level(40).enemies.size(), "every enemy is counted once")


func test_the_briefing_says_which_carried_arrows_counter_the_level() -> void:
	# Level 3 has archers; Broadhead (counters archers) is carried by default, Splitter is not needed.
	var level := 1
	for candidate in range(2, 11):
		if LevelGenerator.tags_of(LevelCatalog.load_level(candidate)).has("archer"):
			level = candidate
			break
	var b := _briefing(level)
	assert_gt(b.matching, 0, "Broadhead counters archers")
	var lines := b.arrow_lines()
	assert_eq(lines.size(), build.equipped.size())
	assert_true(lines.any(func(l: String) -> bool: return l.begins_with("Broadhead counters archers")))
	assert_string_contains(b.counter_line(), "+%d%% Power" % roundi(build.config.counter_bonus * b.matching * 100.0))
	var rated := PowerModel.rate(build, DifficultyCurve.at(level, Config.progression, Config.enemies), LevelGenerator.tags_of(LevelCatalog.load_level(level)))
	assert_eq(b.matching, rated.matching)


func test_a_spare_arrow_that_would_help_is_suggested() -> void:
	build.earn(100000)
	build.buy_special(&"tack", 10)  # counters archers and runners; the three free arrows fill the loadout
	assert_false(build.equipped.has(&"tack"))
	for candidate in range(2, 11):
		var stage := LevelCatalog.load_level(candidate)
		if LevelGenerator.tags_of(stage).has("archer"):
			var b := _briefing(candidate, null, 10)
			assert_string_contains(b.spare_line(), "Tack counters archers")
			return
	fail_test("no archer level among the first ten")


func test_the_briefing_carries_the_top_upgrade_hint() -> void:
	build.earn(50)
	var b := _briefing(60)
	var top := UpgradeAdvisor.top(build, DifficultyCurve.at(60, Config.progression, Config.enemies), LevelGenerator.tags_of(LevelCatalog.load_level(60)), 1, 1)
	assert_eq(top.size(), 1)
	assert_eq(b.advice.label, top[0].label)
	assert_string_contains(b.advice_line(), str(top[0].label))
	assert_string_contains(b.advice_line(), "more to go", "50 coins do not cover it")
	build.earn(100000)
	assert_false(_briefing(60).advice_line().contains("more to go"), "affordable: no countdown")
