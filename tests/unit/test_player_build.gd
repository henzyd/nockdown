extends GutTest
## Buying, equipping and saving a build (docs/PROGRESSION.md).

var build: PlayerBuild


func before_each() -> void:
	build = PlayerBuild.new()


func test_a_new_build_is_empty_handed() -> void:
	assert_eq(build.coins, 0)
	assert_eq(build.tiers, [0, 0, 0] as Array[int])
	assert_eq(build.hero, HeroCatalog.STARTER)
	assert_eq(build.owned_specials, [&"broadhead", &"hook_line", &"splitter"] as Array[StringName])
	assert_eq(build.equipped.size(), 3)


func test_gear_needs_coins_and_charges_them() -> void:
	assert_eq(build.upgrade_gear(Gear.Slot.BOW), PlayerBuild.Buy.NOT_ENOUGH_COINS)
	build.earn(100)
	watch_signals(build)
	assert_eq(build.upgrade_gear(Gear.Slot.BOW), PlayerBuild.Buy.OK)
	assert_eq(build.coins, 10)
	assert_eq(build.tiers[Gear.Slot.BOW], 1)
	assert_signal_emitted(build, "changed")
	assert_eq(build.next_gear_price(Gear.Slot.BOW), Gear.price(build.config, 2))


func test_gear_stops_at_the_cap() -> void:
	build.tiers = [40, 0, 0]
	build.earn(1000000)
	assert_eq(build.upgrade_gear(Gear.Slot.BOW), PlayerBuild.Buy.MAXED)
	assert_eq(build.coins, 1000000, "a maxed slot costs nothing")
	assert_eq(build.next_gear_price(Gear.Slot.BOW), -1)


func test_earning_nothing_or_less_changes_nothing() -> void:
	build.earn(0)
	build.earn(-50)
	assert_eq(build.coins, 0)


func test_quiver_upgrades_in_three_steps() -> void:
	build.earn(100000)
	for i in 3:
		assert_eq(build.upgrade_quiver(), PlayerBuild.Buy.OK)
	assert_eq(build.upgrade_quiver(), PlayerBuild.Buy.MAXED)
	assert_eq(build.stats().special_extra_uses, 3)
	assert_eq(build.coins, 100000 - 800 - 2400 - 6000)


func test_buying_and_selecting_heroes() -> void:
	assert_eq(build.buy_hero(&"rook"), PlayerBuild.Buy.NOT_ENOUGH_COINS)
	build.earn(900)
	assert_eq(build.buy_hero(&"rook"), PlayerBuild.Buy.OK)
	assert_eq(build.buy_hero(&"rook"), PlayerBuild.Buy.OWNED)
	assert_eq(build.buy_hero(&"nobody"), PlayerBuild.Buy.UNKNOWN)
	assert_eq(build.hero, HeroCatalog.STARTER, "buying does not switch heroes")
	assert_false(build.select_hero(&"juniper"), "cannot select a hero you don't own")
	assert_true(build.select_hero(&"rook"))
	assert_almost_eq(build.stats().max_health, 4.0, 0.0001, "Rook adds a heart")
	assert_true(build.select_hero(&"pip"))
	assert_eq(build.stats().max_health, 3.0, "only the active hero counts")


func test_specials_unlock_by_level_and_cost_coins() -> void:
	build.earn(10000)
	assert_eq(build.buy_special(&"spring", 4), PlayerBuild.Buy.LOCKED)
	assert_eq(build.buy_special(&"spring", 5), PlayerBuild.Buy.OK)
	assert_eq(build.buy_special(&"spring", 9), PlayerBuild.Buy.OWNED)
	assert_eq(build.buy_special(&"nothing", 99), PlayerBuild.Buy.UNKNOWN)
	assert_eq(build.coins, 9500)
	assert_true(build.owned_specials.has(&"spring"))


func test_the_loadout_holds_three_and_replaces_the_oldest() -> void:
	build.earn(100000)
	build.buy_special(&"tack", 99)
	assert_eq(build.equipped.size(), 3, "already full with the free three")
	assert_false(build.equipped.has(&"tack"), "a purchase doesn't push out the loadout by itself")
	assert_true(build.equip(&"tack"))
	assert_eq(build.equipped, [&"hook_line", &"splitter", &"tack"] as Array[StringName])
	assert_false(build.equip(&"tack"), "already equipped")
	assert_false(build.equip(&"saw"), "not owned")
	build.unequip(&"tack")
	assert_eq(build.equipped.size(), 2)


func test_round_trip_keeps_everything() -> void:
	build.earn(50000)
	build.upgrade_gear(Gear.Slot.HELMET)
	build.upgrade_gear(Gear.Slot.VEST)
	build.upgrade_quiver()
	build.buy_hero(&"wing")
	build.select_hero(&"wing")
	build.buy_special(&"mallet", 99)
	build.equip(&"mallet")
	var copy := PlayerBuild.from_dict(JSON.parse_string(JSON.stringify(build.to_dict())))
	assert_eq(copy.coins, build.coins)
	assert_eq(copy.tiers, build.tiers)
	assert_eq(copy.quiver_tier, 1)
	assert_eq(copy.hero, &"wing")
	assert_eq(copy.owned_heroes, build.owned_heroes)
	assert_eq(copy.owned_specials, build.owned_specials)
	assert_eq(copy.equipped, build.equipped)
	assert_almost_eq(copy.power(), build.power(), 0.0001)


func test_bad_save_data_is_cleaned_not_trusted() -> void:
	var copy := PlayerBuild.from_dict({
		"coins": -500, "tiers": [99, -4, "x"], "quiver": 50,
		"heroes": ["rook", "ghost", "rook"], "hero": "starling",
		"specials": ["tack", "ghost"], "equipped": ["tack", "tack", "saw", "ghost"],
	})
	assert_eq(copy.coins, 0)
	assert_eq(copy.tiers[0], 40, "tiers clamp to the cap")
	assert_eq(copy.tiers[1], 0)
	assert_eq(copy.quiver_tier, 3)
	assert_eq(copy.owned_heroes, [&"pip", &"rook"] as Array[StringName], "unknown and duplicate heroes dropped")
	assert_eq(copy.hero, &"pip", "an unowned active hero falls back to the starter")
	assert_true(copy.owned_specials.has(&"tack"))
	assert_false(copy.owned_specials.has(&"ghost"))
	assert_eq(copy.equipped, [&"tack"] as Array[StringName], "only owned, unique specials stay equipped")


func test_missing_save_data_gives_a_fresh_build() -> void:
	var copy := PlayerBuild.from_dict({})
	assert_eq(copy.coins, 0)
	assert_eq(copy.owned_heroes.size(), 1)
	assert_eq(copy.equipped.size(), 3)


func test_progress_saves_the_build_and_old_saves_still_load() -> void:
	var p := PlayerProgress.new()
	p.build.earn(777)
	p.record(_cleared("w01_s003", 3))
	var loaded := PlayerProgress.from_dict(JSON.parse_string(JSON.stringify(p.to_dict())))
	assert_eq(loaded.build.coins, 777)
	assert_eq(loaded.highest_level, 3)
	assert_eq(loaded.reached_level(), 4)
	var old := PlayerProgress.from_dict({"stages": {}})
	assert_eq(old.build.coins, 0, "a version 1 save has no build: it starts fresh")
	assert_eq(old.highest_level, 0)


func test_changes_to_the_build_reach_the_save_signal() -> void:
	var p := PlayerProgress.new()
	watch_signals(p)
	p.build.earn(5)
	assert_signal_emitted(p, "changed")


func _cleared(id: String, level: int) -> StageResult:
	var r := StageResult.new(id, true, 0, false, 3)
	r.level = level
	return r
