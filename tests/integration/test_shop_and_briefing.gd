extends GutTest
## The shop and briefing screens, driven like a player: buttons are pressed and the
## build in SaveService.progress must change (docs/PROGRESSION.md).

const STAGE := preload("res://src/gameplay/stage.tscn")

var progress: PlayerProgress


func before_each() -> void:
	progress = SaveService.progress
	progress._set_build(PlayerBuild.new())
	progress.stages.clear()
	progress.highest_level = 0


func after_all() -> void:
	SaveService.progress._set_build(PlayerBuild.new())
	SaveService.progress.stages.clear()
	SaveService.progress.highest_level = 0
	get_tree().paused = false


func _shop(tab := ShopScreen.Tab.GEAR) -> ShopScreen:
	var shop := ShopScreen.new(null, tab)
	add_child_autofree(shop)
	return shop


func _row(shop: ShopScreen, row_name: String) -> ShopRow:
	return shop.find_child("Row" + row_name, true, false) as ShopRow


func _press(shop: ShopScreen, row_name: String) -> void:
	var row := _row(shop, row_name)
	assert_not_null(row, "row %s exists" % row_name)
	row.action.pressed.emit()


func _texts(node: Node) -> String:
	var lines := PackedStringArray()
	for label: Label in node.find_children("*", "Label", true, false):
		lines.append(label.text)
	return "\n".join(lines)


func _briefing_for(level: int) -> BriefingScreen:
	var stage := LevelCatalog.load_level(level)
	var difficulty := DifficultyCurve.at(level, Config.progression, Config.enemies)
	var screen := BriefingScreen.new(progress, stage, level, difficulty)
	add_child_autofree(screen)
	return screen


## --- Gear tab ----------------------------------------------------------------

func test_buying_a_gear_tier_changes_the_build() -> void:
	progress.build.earn(100)
	var shop := _shop()
	_press(shop, "Bow")
	assert_eq(progress.build.tiers[Gear.Slot.BOW], 1)
	assert_eq(progress.build.coins, 10)
	assert_string_contains(shop.status_label.text, "Bought Bow tier 1")
	assert_eq(shop.coin_chip.label.text, "10 coins", "the balance follows the purchase")
	assert_string_contains(_texts(_row(shop, "Bow")), "Tier 1 of 40")


func test_a_purchase_you_cannot_afford_changes_nothing_and_says_how_far() -> void:
	progress.build.earn(30)
	var shop := _shop()
	_press(shop, "Bow")
	assert_eq(progress.build.tiers[Gear.Slot.BOW], 0)
	assert_eq(progress.build.coins, 30)
	assert_string_contains(shop.status_label.text, "60 coins more to go")


func test_all_four_gear_rows_buy_through_the_build() -> void:
	progress.build.earn(100000)
	var shop := _shop()
	for row_name in ["Bow", "Helmet", "Vest"]:
		_press(shop, row_name)
	_press(shop, "Quiver")
	assert_eq(progress.build.tiers, [1, 1, 1] as Array[int])
	assert_eq(progress.build.quiver_tier, 1)
	assert_eq(progress.build.coins, 100000 - 3 * 90 - 800)


func test_power_never_blocks_a_purchase() -> void:
	# A build far stronger than level 1 still buys, and a Wall-level build still buys: the buttons
	# are enabled by coins alone.
	progress.build.tiers = [30, 30, 30]
	progress.build.earn(100000)
	var shop := _shop()
	for row_name in ["Bow", "Helmet", "Vest", "Quiver"]:
		assert_false(_row(shop, row_name).action.disabled, "%s is on sale at any Power" % row_name)
	_press(shop, "Vest")
	assert_eq(progress.build.tiers[Gear.Slot.VEST], 31)


func test_a_maxed_slot_shows_maxed_and_cannot_be_pressed() -> void:
	progress.build.tiers[Gear.Slot.BOW] = 40
	var shop := _shop()
	assert_true(_row(shop, "Bow").action.disabled)
	assert_eq(_row(shop, "Bow").action.text, "Maxed")


## --- Heroes tab --------------------------------------------------------------

func test_buying_then_selecting_a_hero_changes_the_build() -> void:
	progress.build.earn(1000)
	var shop := _shop(ShopScreen.Tab.HEROES)
	assert_eq(shop.find_children("Row*", "PanelContainer", true, false).size(), 8, "eight heroes")
	assert_true(_row(shop, "Pip").action.disabled, "Pip is the active hero")
	assert_eq(_row(shop, "Pip").action.text, "Active")
	assert_eq(_row(shop, "Rook").action.text, "Buy · 900")
	_press(shop, "Rook")
	assert_true(progress.build.owned_heroes.has(&"rook"))
	assert_eq(progress.build.coins, 100)
	assert_eq(progress.build.hero, &"pip", "buying does not switch")
	assert_eq(_row(shop, "Rook").action.text, "Select")
	_press(shop, "Rook")
	assert_eq(progress.build.hero, &"rook")
	assert_eq(_row(shop, "Rook").action.text, "Active")
	assert_eq(_row(shop, "Pip").action.text, "Select", "swapping back is free")
	assert_eq(shop.coin_chip.label.text, "100 coins")


func test_an_unaffordable_hero_stays_unowned() -> void:
	progress.build.earn(899)
	var shop := _shop(ShopScreen.Tab.HEROES)
	_press(shop, "Rook")
	assert_false(progress.build.owned_heroes.has(&"rook"))
	assert_eq(progress.build.coins, 899)
	assert_string_contains(shop.status_label.text, "1 coin more to go")


## --- Arrows tab --------------------------------------------------------------

func test_the_arrows_tab_lists_fifteen_specials_and_locks_by_level() -> void:
	progress.build.earn(10000)
	var shop := _shop(ShopScreen.Tab.ARROWS)
	assert_eq(shop.find_children("Row*", "PanelContainer", true, false).size(), 15)
	assert_true(_row(shop, "Spring").action.disabled, "level 5 not reached")
	assert_eq(_row(shop, "Spring").action.text, "Level 5")
	_press(shop, "Spring")
	assert_false(progress.build.owned_specials.has(&"spring"), "a locked arrow cannot be bought")
	assert_eq(progress.build.coins, 10000)


func test_buying_and_equipping_an_arrow_changes_the_loadout() -> void:
	progress.highest_level = 4  # level 5 reached
	progress.build.earn(600)
	var shop := _shop(ShopScreen.Tab.ARROWS)
	assert_eq(_row(shop, "Spring").action.text, "Buy · 500")
	_press(shop, "Spring")
	assert_true(progress.build.owned_specials.has(&"spring"))
	assert_eq(progress.build.coins, 100)
	assert_false(progress.build.equipped.has(&"spring"), "the three free arrows already fill the loadout")
	assert_eq(_row(shop, "Spring").action.text, "Equip")
	_press(shop, "Spring")
	assert_true(progress.build.equipped.has(&"spring"))
	assert_eq(progress.build.equipped.size(), ArrowheadSet.MAX_SPECIALS, "at most three")
	assert_false(progress.build.equipped.has(&"broadhead"), "the oldest made room")
	assert_string_contains(shop.status_label.text, "replaces Broadhead")
	assert_eq(_row(shop, "Spring").action.text, "Unequip")
	_press(shop, "Spring")
	assert_false(progress.build.equipped.has(&"spring"))
	assert_eq(progress.build.equipped.size(), 2)


func test_the_arrows_tab_shows_counters_and_uses() -> void:
	var shop := _shop(ShopScreen.Tab.ARROWS)
	var joined := _texts(_row(shop, "Broadhead"))
	assert_string_contains(joined, "Good against: archers")
	assert_string_contains(joined, "Uses:")
	assert_string_contains(joined, "Carried")


## --- Everything on every tab ----------------------------------------------------

func test_touch_targets_are_at_least_48dp_and_the_balance_is_always_visible() -> void:
	progress.build.earn(1234)
	var shop := _shop()
	for t: ShopScreen.Tab in ShopScreen.TAB_NAMES:
		shop.show_tab(t)
		assert_eq(shop.coin_chip.label.text, "1,234 coins", "balance on tab %d" % t)
		assert_true(shop.coin_chip.is_visible_in_tree())
		var node: Node = shop.coin_chip
		while node != null and node != shop:
			assert_false(node is ScrollContainer, "the balance never scrolls away")
			node = node.get_parent()
		var buttons := shop.find_children("*", "Button", true, false)
		assert_gt(buttons.size(), 5)
		for button: Button in buttons:
			assert_gte(button.custom_minimum_size.y, UiTokens.TOUCH_MIN, "%s on tab %d" % [button.text, t])


func test_closing_says_whether_the_build_changed() -> void:
	progress.build.earn(100)
	var shop := _shop()
	watch_signals(shop)
	shop.close()
	assert_signal_emitted_with_parameters(shop, "closed", [false])
	var again := _shop()
	watch_signals(again)
	_press(again, "Bow")
	again.close()
	assert_signal_emitted_with_parameters(again, "closed", [true])


func test_the_shop_says_level_never_stage() -> void:
	progress.build.earn(100)
	for t: ShopScreen.Tab in ShopScreen.TAB_NAMES:
		var shop := _shop(t)
		for label: Label in shop.find_children("*", "Label", true, false):
			assert_false(label.text.to_lower().contains("stage"), label.text)
		shop.queue_free()


## --- Briefing ----------------------------------------------------------------

func test_the_briefing_shows_the_rating_the_power_model_gives() -> void:
	for level in [1, 10, 60, 120]:
		var screen := _briefing_for(level)
		var stage := LevelCatalog.load_level(level)
		var rated := PowerModel.rate(progress.build, DifficultyCurve.at(level, Config.progression, Config.enemies), LevelGenerator.tags_of(stage))
		var pill: PanelContainer = screen.find_child("RatingPill", true, false)
		var pill_label: Label = pill.get_child(0)
		assert_eq(pill_label.text, PowerModel.label(rated.rating), "level %d" % level)
		assert_eq((screen.find_child("Verdict", true, false) as Label).text, screen.briefing.verdict())
		assert_string_contains((screen.find_child("Verdict", true, false) as Label).text, PowerModel.label(rated.rating))
		assert_eq((screen.find_child("Headline", true, false) as Label).text, "Level %d" % level)
		assert_string_contains((screen.find_child("EnemiesLine", true, false) as Label).text, screen.briefing.enemies_line())
		screen.queue_free()
		await wait_physics_frames(1)


func test_the_briefing_freezes_the_level_until_start() -> void:
	var screen := _briefing_for(1)
	assert_true(get_tree().paused, "the level waits behind the briefing")
	watch_signals(screen)
	(screen.find_child("StartButton", true, false) as Button).pressed.emit()
	assert_false(get_tree().paused)
	assert_signal_emitted(screen, "start_requested")


func test_leaving_the_briefing_never_leaves_the_game_frozen() -> void:
	var screen := _briefing_for(1)
	assert_true(get_tree().paused)
	screen.free()
	assert_false(get_tree().paused)


func test_the_briefing_reaches_the_shop_and_asks_for_a_rebuild_after_a_purchase() -> void:
	progress.build.earn(100)
	var screen := _briefing_for(60)
	var wall_before := screen.briefing.power
	watch_signals(screen)
	var shop := screen.open_shop()
	_press(shop, "Bow")
	shop.close()
	assert_signal_emitted(screen, "build_changed", "the level was built with the old stats")
	assert_eq(progress.build.tiers[Gear.Slot.BOW], 1)
	screen.refresh()
	assert_gt(screen.briefing.power, wall_before, "the briefing shows the new Power")
	get_tree().paused = false


func test_closing_the_shop_unchanged_just_refreshes_the_briefing() -> void:
	var screen := _briefing_for(2)
	watch_signals(screen)
	var shop := screen.open_shop()
	shop.close()
	assert_signal_not_emitted(screen, "build_changed")
	get_tree().paused = false


func test_the_briefing_has_a_shop_button_and_a_coin_balance() -> void:
	progress.build.earn(321)
	var screen := _briefing_for(3)
	assert_not_null(screen.find_child("ShopButton", true, false))
	assert_eq(screen.coin_chip.label.text, "321 coins")
	for button: Button in screen.find_children("*", "Button", true, false):
		assert_gte(button.custom_minimum_size.y, UiTokens.TOUCH_MIN)
	get_tree().paused = false


## --- Wired into the level and the result panel ---------------------------------

func test_the_stage_opens_the_briefing_when_asked() -> void:
	var script: GDScript = load("res://src/gameplay/stage.gd")
	var scene: Node2D = STAGE.instantiate()
	scene.stage_id = "w01_s002"
	script.show_briefing = true
	add_child_autofree(scene)
	script.show_briefing = false
	assert_not_null(scene.briefing_screen)
	assert_true(get_tree().paused)
	assert_eq(scene.briefing_screen.briefing.level, 2)
	scene.briefing_screen.start()
	assert_false(get_tree().paused)


func test_the_stage_skips_the_briefing_in_headless_runs() -> void:
	var scene: Node2D = STAGE.instantiate()
	scene.stage_id = "w01_s001"
	add_child_autofree(scene)
	assert_null(scene.briefing_screen)
	assert_false(get_tree().paused)


func test_the_result_panel_reaches_the_shop_and_refreshes_the_purse() -> void:
	progress.build.earn(100)
	var result := StageResult.new("w01_s001", true, 0, true, 1)
	result.level = 1
	result.coins = 44
	var panel := ResultPanel.new(result, "", [true, true, true] as Array[bool], "Test", "", "", progress.build.coins)
	add_child_autofree(panel)
	var button := panel.find_child("ShopButton", true, false) as Button
	assert_not_null(button, "the result panel links to the shop")
	assert_gte(button.custom_minimum_size.y, UiTokens.TOUCH_MIN)
	assert_string_contains((panel.find_child("WalletLabel", true, false) as Label).text, "Purse: 100 coins")
	var shop := panel.open_shop()
	_press(shop, "Bow")
	shop.close()
	assert_eq(progress.build.tiers[Gear.Slot.BOW], 1)
	assert_string_contains((panel.find_child("WalletLabel", true, false) as Label).text, "Purse: 10 coins")


func test_a_defeat_panel_has_the_shop_and_refreshes_its_advice() -> void:
	progress.build.earn(50)
	var result := StageResult.new("gen_0120", false, 3, false, 4)
	result.level = 120
	var difficulty := DifficultyCurve.at(120, Config.progression, Config.enemies)
	var tags := LevelGenerator.tags_of(LevelCatalog.load_level(120))
	var advice := UpgradeAdvisor.hint(progress.build, difficulty, tags, 1)
	assert_ne(advice, "")
	var panel := ResultPanel.new(result, "", [false, false, false] as Array[bool], "Test", "", advice, progress.build.coins)
	panel.advice_provider = func() -> String: return UpgradeAdvisor.hint(progress.build, difficulty, tags, 1)
	add_child_autofree(panel)
	assert_not_null(panel.find_child("ShopButton", true, false))
	assert_null(panel.find_child("NextButton", true, false), "still no Next on a defeat")
	var shop := panel.open_shop()
	progress.build.earn(100000)
	shop.close()
	var shown := (panel.find_child("AdviceLabel", true, false) as Label).text
	assert_eq(shown, UpgradeAdvisor.hint(progress.build, difficulty, tags, 1))
	assert_ne(shown, advice, "the hint no longer says how many coins are missing")
