extends GutTest
## The hub and the in-level pause menu, pressed like a player would. Buttons that change
## scene are checked through what they queue or emit: changing scene would replace the
## test runner.

const STAGE := preload("res://src/gameplay/stage.tscn")
const STAGE_SCRIPT := preload("res://src/gameplay/stage.gd")

var progress: PlayerProgress


func before_each() -> void:
	progress = SaveService.progress
	progress._set_build(PlayerBuild.new())
	progress.stages.clear()
	progress.highest_level = 0
	progress.sound_on = true
	progress.music_on = true
	Audio.apply(progress)


func after_all() -> void:
	before_each()
	STAGE_SCRIPT.queued_stage_id = ""
	get_tree().paused = false


func _hub() -> HubScreen:
	var hub := HubScreen.new(progress)
	hub.navigate = false
	add_child_autofree(hub)
	return hub


func _stage(stage_id: String) -> Node2D:
	var scene: Node2D = STAGE.instantiate()
	scene.stage_id = stage_id
	add_child_autofree(scene)
	await wait_physics_frames(2)
	return scene


func test_the_hub_shows_play_coins_and_the_greyed_side_modes() -> void:
	progress.highest_level = 6
	progress.build.earn(1240)
	var hub := _hub()
	assert_string_contains(hub.kicker_label.text, "Workshop · level 7 of 10")
	assert_string_contains(hub.coin_chip.label.text, ShopModel.coins_text(progress.build.coins))
	assert_eq(hub.mode_buttons.size(), 3)
	for b in hub.mode_buttons:
		assert_true(b.disabled, "%s is not built yet" % b.name)
	for b: Button in hub.find_children("*", "Button", true, false):
		if b.visible:
			assert_gte(b.custom_minimum_size.y, UiTokens.TOUCH_MIN, "48 dp touch rule: %s" % b.name)


func test_play_queues_the_next_level() -> void:
	progress.highest_level = 11
	var hub := _hub()
	(hub.find_child("PlayButton", true, false) as Button).pressed.emit()
	assert_eq(STAGE_SCRIPT.queued_stage_id, LevelCatalog.id_for(12))
	assert_string_contains(hub.kicker_label.text, "Level 12")


func test_the_shop_buttons_open_their_tabs_and_the_hub_follows_purchases() -> void:
	var hub := _hub()
	var tabs := {"GearButton": ShopScreen.Tab.GEAR, "HeroesButton": ShopScreen.Tab.HEROES,
			"ArrowsButton": ShopScreen.Tab.ARROWS, "LoadoutButton": ShopScreen.Tab.ARROWS}
	for button_name: String in tabs:
		(hub.find_child(button_name, true, false) as Button).pressed.emit()
		var shops := hub.get_children().filter(func(n: Node) -> bool: return n is ShopScreen)
		assert_eq(shops.size(), 1, button_name)
		assert_eq((shops[0] as ShopScreen).tab, tabs[button_name], button_name)
		(shops[0] as ShopScreen).close()
		hub.remove_child(shops[0])
	progress.build.earn(500)
	assert_string_contains(hub.coin_chip.label.text, ShopModel.coins_text(progress.build.coins), "the chip follows the purse")


func test_settings_switch_sound_and_music_off_and_save_it() -> void:
	var hub := _hub()
	var screen := hub.open_settings()
	screen.switches.sound_button.pressed.emit()
	assert_false(progress.sound_on)
	assert_false(Audio.sfx_enabled, "applied at once")
	assert_string_contains(screen.switches.sound_button.text, "Off")
	screen.switches.music_button.pressed.emit()
	assert_false(Audio.music_enabled)
	assert_false(progress.to_dict().settings.music, "saved with the progress")
	screen.switches.music_button.pressed.emit()
	assert_true(Audio.music_enabled)


func test_the_pause_button_sits_right_of_the_arrowhead_row() -> void:
	var scene := await _stage("w01_s005")
	var pause: Button = scene.pause_control.button
	var row := scene.arrowhead_bar.get_node("Row") as Control
	assert_lt(row.get_global_rect().end.x, pause.get_global_rect().position.x, "no overlap")
	assert_gte(pause.size.x, UiTokens.TOUCH_MIN)


func test_pausing_freezes_the_level_and_resume_unfreezes_it() -> void:
	var scene := await _stage("w01_s002")
	scene.pause_control.button.pressed.emit()
	var menu: PauseMenu = scene.pause_control.menu
	assert_not_null(menu)
	assert_true(get_tree().paused)
	assert_string_contains((menu.find_child("Card", true, false) as Control).get_child(0).get_child(1).text, "Level 2")
	menu.resume()
	assert_false(get_tree().paused)
	await wait_process_frames(1)
	assert_null(scene.pause_control.menu, "the menu went away")


func test_pause_menu_home_and_retry_are_wired() -> void:
	var scene := await _stage("w01_s002")
	watch_signals(scene.pause_control)
	var menu: PauseMenu = scene.pause_control.open()
	menu.switches.sound_button.pressed.emit()
	assert_false(Audio.sfx_enabled, "the switches work in the menu too")
	(menu.find_child("HomeButton", true, false) as Button).pressed.emit()
	assert_signal_emitted(scene.pause_control, "home_requested")
	assert_false(get_tree().paused, "unpaused before leaving")
	assert_true(scene.pause_control.home_requested.is_connected(scene.go_home))
	assert_true(scene.pause_control.retry_requested.get_connections().size() > 0)


func test_the_pause_button_goes_when_the_level_ends() -> void:
	var scene := await _stage("w01_s001")
	for enemy: PegEnemy in scene.enemies:
		enemy._go_down()
	assert_false(scene.pause_control.visible)
	assert_null(scene.pause_control.open(), "no menu over the result panel")
	await wait_seconds(scene.RESULT_DELAY_SEC + 0.2)
	assert_not_null(scene.result_panel.find_child("HomeButton", true, false))
	assert_true(scene.result_panel.home_requested.is_connected(scene.go_home))
