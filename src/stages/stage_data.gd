class_name StageData
extends RefCounted
## Typed contents of one stage JSON file (schema: docs/ARCHITECTURE.md §6).
##
## Parsing never crashes on bad input. Problems are collected in
## `parse_errors` and reported by StageValidator. Coordinates are in the
## 1920x1080 base viewport; y grows downward.

const SCHEMA_VERSION := 1
const STATIC_KINDS: PackedStringArray = ["tabletop", "perch", "shelf"]
const PROP_TYPES: PackedStringArray = ["crate", "iron_crate"]
const ENEMY_TYPES: PackedStringArray = ["dummy", "archer", "shield", "runner"]
const DEFAULT_CRATE_SIZE := Vector2(110, 90)
## Crate hits when a stage doesn't set "hits": use Config.combat.crate_hits_to_break.
const HITS_FROM_CONFIG := -1

var schema: int = 0
var id: String = ""
var name: String = ""
var region: String = ""
## Anything that falls below this line is out of the stage.
var fall_y: float = 0.0
## Where arrows leave the bow.
var bow: Vector2 = Vector2.ZERO
## { "kind": String, "rect": Rect2 }
var statics: Array[Dictionary] = []
## { "type": String, "pos": Vector2 (centre), "size": Vector2, "hits": int }
var props: Array[Dictionary] = []
## { "type": String, "pos": Vector2 (centre), "patrol": Vector2 (min_x, max_x; runners only),
## "wave": int (1-based; later waves appear once the one before is down), "elite": bool }
var enemies: Array[Dictionary] = []
## The trick-shot star: { "type": ..., "text": ..., ... } (see TrickTracker).
var trick: Dictionary = {}
## Arrowhead ids carried into this stage (Blunt is always added). Empty: the
## default loadout from data/config/arrowheads.tres.
var arrowheads: Array[StringName] = []
## Free-form: "hint" (one short line shown in the HUD).
var meta: Dictionary = {}
var parse_errors: PackedStringArray = PackedStringArray()


static func load_file(path: String) -> StageData:
	if not FileAccess.file_exists(path):
		var missing := StageData.new()
		missing.parse_errors.append("File not found: %s" % path)
		return missing
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary:
		var broken := StageData.new()
		broken.parse_errors.append("Not a JSON object: %s" % path)
		return broken
	return from_dict(parsed)


static func from_dict(data: Dictionary) -> StageData:
	var stage := StageData.new()
	stage._parse(data)
	return stage


func _parse(data: Dictionary) -> void:
	schema = _to_int(data.get("schema"), "schema")
	id = str(data.get("id", ""))
	name = str(data.get("name", ""))
	region = str(data.get("region", ""))
	fall_y = _to_float(data.get("fall_y"), "fall_y")
	var player: Variant = data.get("player")
	if player is Dictionary:
		bow = _to_vec2(player.get("bow"), "player.bow")
	else:
		parse_errors.append("player: expected an object")
	for item in _array(data.get("statics"), "statics"):
		_parse_static(item.value, item.field)
	for item in _array(data.get("props", []), "props"):
		_parse_prop(item.value, item.field)
	for item in _array(data.get("enemies"), "enemies"):
		_parse_enemy(item.value, item.field)
	if data.has("arrowheads"):
		for item in _array(data.get("arrowheads"), "arrowheads"):
			arrowheads.append(StringName(str(item.value)))
	var raw_trick: Variant = data.get("trick")
	if raw_trick is Dictionary:
		trick = raw_trick
	else:
		parse_errors.append("trick: expected an object")
	var raw_meta: Variant = data.get("meta", {})
	meta = raw_meta if raw_meta is Dictionary else {}


func _parse_static(raw: Variant, field: String) -> void:
	if not raw is Dictionary:
		parse_errors.append("%s: expected an object" % field)
		return
	var kind := str(raw.get("kind", ""))
	if not STATIC_KINDS.has(kind):
		parse_errors.append("%s.kind: unknown kind '%s'" % [field, kind])
	statics.append({"kind": kind, "rect": _to_rect(raw.get("rect"), field + ".rect")})


func _parse_prop(raw: Variant, field: String) -> void:
	if not raw is Dictionary:
		parse_errors.append("%s: expected an object" % field)
		return
	var type := str(raw.get("type", ""))
	if not PROP_TYPES.has(type):
		parse_errors.append("%s.type: unknown prop '%s'" % [field, type])
	var size := DEFAULT_CRATE_SIZE
	if raw.has("size"):
		size = _to_vec2(raw.get("size"), field + ".size")
	var hits := HITS_FROM_CONFIG
	if type == "iron_crate":
		hits = 0  # never breaks
	elif raw.has("hits"):
		hits = _to_int(raw.get("hits"), field + ".hits")
	props.append({"type": type, "pos": _to_vec2(raw.get("pos"), field + ".pos"), "size": size, "hits": hits})


func _parse_enemy(raw: Variant, field: String) -> void:
	if not raw is Dictionary:
		parse_errors.append("%s: expected an object" % field)
		return
	var type := str(raw.get("type", ""))
	if not ENEMY_TYPES.has(type):
		parse_errors.append("%s.type: unknown enemy '%s'" % [field, type])
	var enemy := {"type": type, "pos": _to_vec2(raw.get("pos"), field + ".pos"),
			"wave": _to_int(raw.get("wave", 1), field + ".wave"), "elite": bool(raw.get("elite", false))}
	if type == "runner":
		enemy.patrol = _to_vec2(raw.get("patrol"), field + ".patrol")
	enemies.append(enemy)


## Number of waves (the highest wave number used).
func wave_count() -> int:
	var n := 1
	for e in enemies:
		n = maxi(n, int(e.wave))
	return n


## Wraps each array element with its field name; reports a non-array once.
func _array(value: Variant, field: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not value is Array:
		parse_errors.append("%s: expected an array" % field)
		return out
	for i in value.size():
		out.append({"value": value[i], "field": "%s[%d]" % [field, i]})
	return out


# JSON numbers arrive as floats; whole numbers only where an int is expected.
func _to_int(value: Variant, field: String) -> int:
	if (value is float or value is int) and float(value) == floorf(float(value)):
		return int(value)
	parse_errors.append("%s: expected a whole number, got %s" % [field, value])
	return 0


func _to_float(value: Variant, field: String) -> float:
	if value is float or value is int:
		return float(value)
	parse_errors.append("%s: expected a number, got %s" % [field, value])
	return 0.0


func _to_vec2(value: Variant, field: String) -> Vector2:
	if value is Array and value.size() == 2:
		return Vector2(_to_float(value[0], field + "[0]"), _to_float(value[1], field + "[1]"))
	parse_errors.append("%s: expected [x, y]" % field)
	return Vector2.ZERO


func _to_rect(value: Variant, field: String) -> Rect2:
	if value is Array and value.size() == 4:
		return Rect2(
			_to_float(value[0], field + "[0]"), _to_float(value[1], field + "[1]"),
			_to_float(value[2], field + "[2]"), _to_float(value[3], field + "[3]"))
	parse_errors.append("%s: expected [x, y, width, height]" % field)
	return Rect2()
