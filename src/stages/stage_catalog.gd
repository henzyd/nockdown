class_name StageCatalog
extends RefCounted
## Stage order and file lookup. Order comes from data/stages/index.json so
## stages can be reordered without renaming files.

const STAGES_DIR := "res://data/stages/"
const INDEX_PATH := STAGES_DIR + "index.json"


static func stage_ids() -> PackedStringArray:
	var ids := PackedStringArray()
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(INDEX_PATH))
	if not parsed is Dictionary or not parsed.get("stages") is Array:
		push_error("Stage index is missing or malformed: %s" % INDEX_PATH)
		return ids
	for stage_id: Variant in parsed.stages:
		ids.append(str(stage_id))
	return ids


static func path_for(stage_id: String) -> String:
	return STAGES_DIR + stage_id + ".json"


static func load_stage(stage_id: String) -> StageData:
	return StageData.load_file(path_for(stage_id))
