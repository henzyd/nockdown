extends GutTest
## LoadoutModel and the PlayerBuild loadout calls behind the before-level picker.

var build: PlayerBuild


func before_each() -> void:
	build = PlayerBuild.new()  # owns and carries the three free specials


func _own(ids: Array) -> void:
	for id in ids:
		build.owned_specials.append(StringName(id))


func test_equip_at_fills_an_empty_slot_replaces_or_swaps() -> void:
	build.equipped = [&"broadhead"] as Array[StringName]
	assert_true(build.equip_at(&"splitter", 1), "the next empty slot")
	assert_eq(build.equipped, [&"broadhead", &"splitter"] as Array[StringName])
	assert_true(build.equip_at(&"hook_line", 0), "replaces what is in slot 0")
	assert_eq(build.equipped, [&"hook_line", &"splitter"] as Array[StringName])
	assert_true(build.equip_at(&"splitter", 0), "a carried arrow swaps places")
	assert_eq(build.equipped, [&"splitter", &"hook_line"] as Array[StringName])
	assert_true(build.equip_at(&"splitter", 2), "past the end moves it to the back")
	assert_eq(build.equipped, [&"hook_line", &"splitter"] as Array[StringName])


func test_equip_at_refuses_unowned_out_of_range_and_no_ops() -> void:
	watch_signals(build)
	assert_false(build.equip_at(&"anchor", 0), "not owned")
	assert_false(build.equip_at(&"broadhead", 3), "only three slots")
	assert_false(build.equip_at(&"broadhead", -1))
	assert_false(build.equip_at(&"broadhead", 0), "already there")
	assert_signal_not_emitted(build, "changed")


func test_set_loadout_keeps_owned_unique_and_three_at_most() -> void:
	_own(["spring", "tack"])
	build.set_loadout([&"tack", &"anchor", &"tack", &"spring", &"broadhead", &"splitter"] as Array[StringName])
	assert_eq(build.equipped, [&"tack", &"spring", &"broadhead"] as Array[StringName])


func test_the_loadout_survives_a_save() -> void:
	_own(["spring"])
	build.set_loadout([&"spring", &"splitter"] as Array[StringName])
	var loaded := PlayerBuild.from_dict(build.to_dict())
	assert_eq(loaded.equipped, [&"spring", &"splitter"] as Array[StringName])


func test_tiles_cover_every_special_with_its_state() -> void:
	_own(["spring"])
	build.equipped = [&"broadhead"] as Array[StringName]
	var tiles := LoadoutModel.tiles(build, PackedStringArray(["archer"]), 12)
	assert_eq(tiles.size(), 15)
	var by_id := {}
	for t in tiles:
		by_id[t.id] = t
	assert_eq(int(by_id[&"broadhead"].state), LoadoutModel.State.CARRIED)
	assert_eq(int(by_id[&"broadhead"].slot), 0)
	assert_eq(int(by_id[&"spring"].state), LoadoutModel.State.OWNED)
	assert_eq(int(by_id[&"tack"].state), LoadoutModel.State.FOR_SALE, "level 10 reached")
	assert_eq(int(by_id[&"mallet"].state), LoadoutModel.State.LOCKED, "needs level 15")
	assert_true(by_id[&"broadhead"].helps)
	assert_eq(by_id[&"broadhead"].targets, TagWords.list(PackedStringArray(["archer"])))
	assert_false(by_id[&"splitter"].helps)
	assert_eq(int(by_id[&"tack"].price), 650)


func test_tile_uses_include_the_quiver_upgrade() -> void:
	var before := int(LoadoutModel.tile(build, &"broadhead", PackedStringArray(), 1).uses)
	build.quiver_tier = 1
	assert_eq(int(LoadoutModel.tile(build, &"broadhead", PackedStringArray(), 1).uses), before + build.stats().special_extra_uses)


func test_target_slot_prefers_empty_then_useless_then_first() -> void:
	build.equipped = [&"broadhead"] as Array[StringName]
	assert_eq(LoadoutModel.target_slot(build, PackedStringArray()), 1)
	build.equipped = [&"broadhead", &"hook_line", &"splitter"] as Array[StringName]
	assert_eq(LoadoutModel.target_slot(build, PackedStringArray(["archer", "runner"])), 2, "splitter does nothing here")
	assert_eq(LoadoutModel.target_slot(build, PackedStringArray(["archer", "runner", "stack"])), 0, "all useful")


func test_suggest_puts_the_best_counters_first() -> void:
	_own(["tack", "spring", "mallet"])
	# Archers and runners: Tack counters both, Broadhead and Hook-line one each.
	var picks := LoadoutModel.suggest(build, PackedStringArray(["archer", "runner"]))
	assert_eq(picks, [&"tack", &"broadhead", &"hook_line"] as Array[StringName])
	# Shields and stacks: Mallet counters both; then Spring (shield) and Splitter (stack): the
	# carried Splitter wins the tie for the third place.
	picks = LoadoutModel.suggest(build, PackedStringArray(["shield", "stack"]))
	assert_eq(picks[0], &"mallet")
	assert_true(picks.has(&"splitter"), "carried and useful")
	assert_eq(picks.size(), 3)


func test_suggest_keeps_the_carried_ones_when_nothing_counters() -> void:
	_own(["spring"])
	build.equipped = [&"splitter", &"hook_line"] as Array[StringName]
	var picks := LoadoutModel.suggest(build, PackedStringArray(["iron"]))
	assert_eq(picks, [&"hook_line", &"splitter", &"broadhead"] as Array[StringName], "carried first, then store order")


func test_info_says_why_a_tile_cannot_be_carried() -> void:
	var sale := LoadoutModel.tile(build, &"spring", PackedStringArray(["high"]), 5)
	assert_string_contains(LoadoutModel.info(sale), "In the shop for 500 coins")
	assert_string_contains(LoadoutModel.info(sale), "Good here against")
	var locked := LoadoutModel.tile(build, &"anchor", PackedStringArray(), 5)
	assert_string_contains(LoadoutModel.info(locked), "Reaches the shop at level 60")
