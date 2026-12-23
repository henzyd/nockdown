extends GutTest
## The loadout picker in the level briefing, pressed like a player would, and the level
## carrying what was picked (docs/ARROWHEADS.md). Levels 1–5 are teaching stages that name
## their own arrows; picking starts at level 6. Most tests use a generated level.

const STAGE := preload("res://src/gameplay/stage.tscn")
const PICK_LEVEL := 12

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


func _briefing_for(level: int) -> BriefingScreen:
	var stage := LevelCatalog.load_level(level)
	var difficulty := DifficultyCurve.at(level, Config.progression, Config.enemies)
	var screen := BriefingScreen.new(progress, stage, level, difficulty)
	add_child_autofree(screen)
	return screen


func _tile(screen: BriefingScreen, id: String) -> LoadoutTile:
	return screen.find_child("Tile_" + id, true, false) as LoadoutTile


func _slot(screen: BriefingScreen, index: int) -> LoadoutTile:
	return screen.find_child("Slot%d" % index, true, false) as LoadoutTile


func _generated_level_with(tag: String) -> int:
	for level in range(11, 60):
		if LevelGenerator.tags_of(LevelCatalog.load_level(level)).has(tag):
			return level
	fail_test("no generated level with %s" % tag)
	return 11


func _own(ids: Array) -> void:
	for id in ids:
		progress.build.owned_specials.append(StringName(id))


func test_the_briefing_shows_blunt_three_slots_and_all_fifteen_arrows() -> void:
	var screen := _briefing_for(PICK_LEVEL)
	assert_not_null(screen.picker)
	assert_not_null(screen.find_child("SlotBlunt", true, false))
	for i in 3:
		assert_eq(_slot(screen, i).spec.id, progress.build.equipped[i])
	assert_eq(screen.picker.tiles.size(), 15)
	for tile: LoadoutTile in screen.picker.tiles.values():
		assert_gte(tile.custom_minimum_size.y, UiTokens.TOUCH_MIN, "48 dp touch rule")
	get_tree().paused = false


func test_tapping_a_slot_then_an_arrow_carries_it_there() -> void:
	_own(["spring"])
	var screen := _briefing_for(PICK_LEVEL)
	_slot(screen, 1).pressed.emit()
	assert_eq(screen.picker.selected_slot, 1)
	_tile(screen, "spring").pressed.emit()
	assert_eq(progress.build.equipped, [&"broadhead", &"spring", &"splitter"] as Array[StringName])
	assert_eq(_slot(screen, 1).spec.id, &"spring", "the slot redraws")
	assert_string_contains(screen.picker.info_label.text, "replaces Hook-line")
	assert_true(_tile(screen, "spring").carried)
	get_tree().paused = false


func test_tapping_the_chosen_slot_again_empties_it() -> void:
	var screen := _briefing_for(PICK_LEVEL)
	_slot(screen, 2).pressed.emit()
	_slot(screen, 2).pressed.emit()
	assert_eq(progress.build.equipped.size(), 2)
	assert_null(_slot(screen, 2).spec, "an empty slot")
	assert_eq(screen.picker.selected_slot, 2, "the empty slot is the next one to fill")
	_tile(screen, "splitter").pressed.emit()
	assert_eq(progress.build.equipped.size(), 3)
	get_tree().paused = false


func test_the_first_tap_on_the_preselected_slot_only_chooses_it() -> void:
	var screen := _briefing_for(PICK_LEVEL)
	var first := screen.picker.selected_slot
	var before := progress.build.equipped.duplicate()
	_slot(screen, first).pressed.emit()
	assert_eq(progress.build.equipped, before, "nothing taken out")
	assert_string_contains(screen.picker.info_label.text, "Tap it again to take it out")
	get_tree().paused = false


func test_a_carried_tile_goes_back_in_the_trunk() -> void:
	var screen := _briefing_for(PICK_LEVEL)
	_tile(screen, "hook_line").pressed.emit()
	assert_false(progress.build.equipped.has(&"hook_line"))
	assert_string_contains(screen.picker.info_label.text, "back in the trunk")
	get_tree().paused = false


func test_the_counter_line_follows_the_loadout() -> void:
	var level := _generated_level_with("archer")
	var screen := _briefing_for(level)
	var with_broadhead := screen.briefing.matching
	var line_before := (screen.find_child("CounterLine", true, false) as Label).text
	_tile(screen, "broadhead").pressed.emit()
	assert_eq(screen.briefing.matching, with_broadhead - 1, "level %d redraws without the Broadhead" % level)
	assert_ne((screen.find_child("CounterLine", true, false) as Label).text, line_before)
	get_tree().paused = false


func test_suggest_fills_the_slots_for_the_level() -> void:
	_own(["tack"])
	progress.build.equipped = [&"splitter"] as Array[StringName]
	var screen := _briefing_for(PICK_LEVEL)
	(screen.find_child("SuggestButton", true, false) as Button).pressed.emit()
	var expected := LoadoutModel.suggest(progress.build, screen.picker.tags)
	assert_eq(progress.build.equipped, expected)
	assert_eq(progress.build.equipped.size(), 3)
	assert_string_contains(screen.picker.info_label.text, "Suggested for this level")
	get_tree().paused = false


func test_a_for_sale_arrow_opens_the_arrows_shop_and_a_locked_one_says_when() -> void:
	progress.highest_level = 9  # level 10 reached: Spring and Tack are on sale
	var screen := _briefing_for(PICK_LEVEL)
	_tile(screen, "spring").pressed.emit()
	var shops := screen.get_children().filter(func(n: Node) -> bool: return n is ShopScreen)
	assert_eq(shops.size(), 1, "the shop opened")
	assert_eq((shops[0] as ShopScreen).tab, ShopScreen.Tab.ARROWS)
	assert_false(progress.build.owned_specials.has(&"spring"), "opening the shop buys nothing")
	(shops[0] as ShopScreen).close()
	_tile(screen, "anchor").pressed.emit()
	assert_string_contains(screen.picker.info_label.text, "level 60")
	assert_true(_tile(screen, "anchor").faded)
	get_tree().paused = false


func test_a_teaching_level_shows_its_own_arrows_read_only() -> void:
	var screen := _briefing_for(5)  # teaches the Broadhead and names its arrows
	assert_true(screen.picker.teaching)
	assert_null(screen.find_child("Trunk", true, false), "nothing to pick")
	assert_null(screen.find_child("SuggestButton", true, false))
	assert_null(screen.find_child("CounterLine", true, false), "the loadout's bonus does not apply here")
	assert_eq(_slot(screen, 0).spec.id, &"broadhead")
	assert_true(_slot(screen, 0).disabled)
	assert_null(_slot(screen, 1))
	screen.free()
	screen = _briefing_for(1)  # Blunt only
	assert_null(_slot(screen, 0))
	assert_string_contains(screen.picker.info_label.text, "Blunt only")
	assert_string_contains(screen.picker.info_label.text, "from level 6")
	get_tree().paused = false


func test_picking_starts_at_level_6() -> void:
	for level in range(6, 11):  # the rest of the Workshop is hand-made but not teaching
		var screen := _briefing_for(level)
		assert_false(screen.picker.teaching, "level %d lets you pick" % level)
		assert_not_null(screen.find_child("Trunk", true, false))
		assert_eq(_slot(screen, 0).spec.id, progress.build.equipped[0])
		screen.free()
	get_tree().paused = false


func test_the_level_carries_what_the_briefing_picked() -> void:
	_own(["spring"])
	var script: GDScript = load("res://src/gameplay/stage.gd")
	var scene: Node2D = STAGE.instantiate()
	scene.stage_id = LevelCatalog.id_for(PICK_LEVEL)
	script.show_briefing = true
	add_child_autofree(scene)
	script.show_briefing = false
	var before: ArrowheadBar = scene.arrowhead_bar
	scene.briefing_screen.picker.press_slot(0)
	scene.briefing_screen.picker.press_tile(&"spring")
	scene.briefing_screen.start()
	var carried: Array[StringName] = []
	for spec in scene.quiver.slots:
		carried.append(spec.id)
	assert_eq(carried, [&"blunt", &"spring", &"hook_line", &"splitter"] as Array[StringName])
	assert_ne(scene.arrowhead_bar, before, "the selector was rebuilt")
	assert_eq(scene.arrowhead_bar.slots.size(), 4)
	assert_false(get_tree().paused)
