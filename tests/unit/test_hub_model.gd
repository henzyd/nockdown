extends GutTest
## HubModel's words and the saved Sound and Music switches.

const SaveServiceScript := preload("res://src/autoload/save_service.gd")
const PATH := "user://test_settings_save.json"


func after_each() -> void:
	for p in [PATH, PATH + ".tmp"]:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(p))


func test_play_opens_the_level_after_the_highest_cleared() -> void:
	var progress := PlayerProgress.new()
	assert_eq(HubModel.next_level(progress), 1, "a new player starts at level 1")
	progress.highest_level = 6
	assert_eq(HubModel.next_level(progress), 7)


func test_the_kicker_counts_workshop_levels_then_just_numbers() -> void:
	assert_eq(HubModel.play_kicker(7, "Crossfire", 10), "Workshop · level 7 of 10 · Crossfire")
	assert_eq(HubModel.play_kicker(23, "Twin shelves", 10), "Level 23 · Twin shelves")
	assert_eq(HubModel.play_kicker(23, "", 10), "Level 23")


func test_the_three_side_modes_are_listed() -> void:
	var names := HubModel.SIDE_MODES.map(func(m: Dictionary) -> String: return m.name)
	assert_eq(names, ["Gauntlet", "Daily trick shot", "Duel"])
	assert_eq(HubModel.COMING_SOON, "Coming soon")


func test_hero_name_is_the_active_hero() -> void:
	var build := PlayerBuild.new()
	assert_eq(HubModel.hero_name(build), Config.heroes.find(build.hero).display_name)


func test_sound_switches_are_saved() -> void:
	var progress := PlayerProgress.new()
	assert_true(progress.sound_on and progress.music_on, "both on for a new player")
	watch_signals(progress)
	progress.set_music(false)
	assert_signal_emitted(progress, "changed")
	progress.set_sound(false)
	assert_true(SaveServiceScript.write_progress(progress, PATH))
	var loaded := SaveServiceScript.load_progress(PATH)
	assert_false(loaded.sound_on)
	assert_false(loaded.music_on)


func test_an_older_save_keeps_both_switches_on() -> void:
	var loaded := PlayerProgress.from_dict({"stages": {}, "highest_level": 3})
	assert_true(loaded.sound_on)
	assert_true(loaded.music_on)
	assert_eq(loaded.highest_level, 3)
