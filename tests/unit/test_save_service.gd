extends GutTest
## SaveService file handling (memory-only in headless runs unless given a path).

const SaveServiceScript := preload("res://src/autoload/save_service.gd")
const PATH := "user://test_save.json"


func after_each() -> void:
	for p in [PATH, PATH + ".bad", PATH + ".tmp"]:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(p))


func test_headless_save_is_memory_only() -> void:
	assert_eq(SaveService.path, "")


func test_write_then_load() -> void:
	var p := PlayerProgress.new()
	p.record(StageResult.new("w01_s001", true, 0, true, 3))
	assert_true(SaveServiceScript.write_progress(p, PATH))
	var loaded := SaveServiceScript.load_progress(PATH)
	assert_eq(loaded.stars("w01_s001"), [true, true, true] as Array[bool])


func test_corrupt_file_is_set_aside() -> void:
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	f.store_string("{not json")
	f.close()
	var loaded := SaveServiceScript.load_progress(PATH)
	assert_eq(loaded.stages.size(), 0)
	assert_true(FileAccess.file_exists(PATH + ".bad"))
	assert_false(FileAccess.file_exists(PATH))


func test_newer_version_is_set_aside() -> void:
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	f.store_string(JSON.stringify({"version": 99, "stages": {}}))
	f.close()
	SaveServiceScript.load_progress(PATH)
	assert_true(FileAccess.file_exists(PATH + ".bad"))
