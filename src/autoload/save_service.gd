extends Node
## Owns the live PlayerProgress and keeps it in user://save.json
## (docs/ARCHITECTURE.md §8). Mirrors Sandveyor's SaveService:
##
## - Versioned JSON: { "version": N, ...PlayerProgress.to_dict() }.
## - Atomic writes: write save.json.tmp, then rename it over save.json.
## - Changes flush once at the end of the frame; app pause and close flush too.
## - A corrupt file, or one from a newer version, is moved aside to
##   save.json.bad and the player starts fresh instead of the game failing.
##
## Headless runs (tests, tools) never touch the real save: they keep progress
## in memory unless a test gives an explicit path.

signal saved

const VERSION := 3  # 2: adds the player's build (coins, gear, heroes) and highest_level; 3: settings
const DEFAULT_PATH := "user://save.json"

var progress: PlayerProgress
## Where the save lives. Empty means memory only (headless runs).
var path := ""
var _dirty := false
var _flush_queued := false


func _init() -> void:
	use_path("" if DisplayServer.get_name() == "headless" else DEFAULT_PATH)


## Switches to the save at `new_path` (empty: memory only) and loads it.
func use_path(new_path: String) -> void:
	path = new_path
	_set_progress(load_progress(path) if not path.is_empty() else PlayerProgress.new())


## Reads the save at `file_path`. Missing: fresh progress. Unreadable,
## corrupt or from a newer version: moved aside, then fresh progress.
static func load_progress(file_path: String) -> PlayerProgress:
	if not FileAccess.file_exists(file_path):
		return PlayerProgress.new()
	var json := JSON.new()
	var parsed: Variant = json.data if json.parse(FileAccess.get_file_as_string(file_path)) == OK else null
	if not parsed is Dictionary:
		_quarantine(file_path, "not a JSON object")
		return PlayerProgress.new()
	var version: Variant = parsed.get("version", 0)
	if not (version is int or version is float) or int(version) > VERSION:
		_quarantine(file_path, "unsupported version %s" % version)
		return PlayerProgress.new()
	# Older saves lack the build, highest_level or settings: from_dict starts those fresh.
	return PlayerProgress.from_dict(parsed)


## Writes `state` to `file_path` atomically. Returns false on failure.
static func write_progress(state: PlayerProgress, file_path: String) -> bool:
	var data := state.to_dict()
	data["version"] = VERSION
	var temp_path := file_path + ".tmp"
	var file := FileAccess.open(temp_path, FileAccess.WRITE)
	if file == null:
		push_warning("Save failed: cannot open %s (%s)" % [temp_path, FileAccess.get_open_error()])
		return false
	file.store_string(JSON.stringify(data, "\t"))
	file.flush()
	var ok := file.get_error() == OK
	file.close()
	if not ok:
		push_warning("Save failed: write error on %s" % temp_path)
		return false
	var from := ProjectSettings.globalize_path(temp_path)
	var to := ProjectSettings.globalize_path(file_path)
	# Some platforms refuse to rename over an existing file; then remove it first.
	if DirAccess.rename_absolute(from, to) != OK:
		DirAccess.remove_absolute(to)
		if DirAccess.rename_absolute(from, to) != OK:
			push_warning("Save failed: cannot replace %s" % file_path)
			return false
	return true


## Writes now. Safe to call often.
func save_now() -> bool:
	_dirty = false
	if path.is_empty():
		return true
	var ok := write_progress(progress, path)
	if ok:
		saved.emit()
	return ok


func _set_progress(state: PlayerProgress) -> void:
	if progress and progress.changed.is_connected(_on_changed):
		progress.changed.disconnect(_on_changed)
	progress = state
	progress.changed.connect(_on_changed)
	_dirty = false


func _on_changed() -> void:
	_dirty = true
	if not _flush_queued:
		_flush_queued = true
		_flush.call_deferred()


func _flush() -> void:
	_flush_queued = false
	if _dirty:
		save_now()


func _notification(what: int) -> void:
	match what:
		NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_CLOSE_REQUEST, NOTIFICATION_PREDELETE:
			if _dirty:
				save_now()


static func _quarantine(file_path: String, reason: String) -> void:
	push_warning("Save file %s is unusable (%s); starting fresh." % [file_path, reason])
	var from := ProjectSettings.globalize_path(file_path)
	DirAccess.remove_absolute(from + ".bad")
	DirAccess.rename_absolute(from, from + ".bad")
