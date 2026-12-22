class_name SpecialCatalog
extends RefCounted
## The special-arrow store, loaded from data/progression/specials.json.

const PATH := "res://data/progression/specials.json"
const TAGS: PackedStringArray = ["archer", "shield", "runner", "dummy", "stack", "high", "iron"]

var specials: Array[SpecialSpec] = []
var errors := PackedStringArray()


static func load_default() -> SpecialCatalog:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	if not parsed is Dictionary:
		var broken := SpecialCatalog.new()
		broken.errors.append("Not a JSON object: %s" % PATH)
		return broken
	return from_dict(parsed)


static func from_dict(data: Dictionary) -> SpecialCatalog:
	var catalog := SpecialCatalog.new()
	var raw: Variant = data.get("specials")
	if not raw is Array:
		catalog.errors.append("specials: expected an array")
		return catalog
	var seen := {}
	for i in raw.size():
		var field := "specials[%d]" % i
		if not raw[i] is Dictionary:
			catalog.errors.append("%s: expected an object" % field)
			continue
		var spec := SpecialSpec.new()
		spec.id = StringName(str(raw[i].get("id", "")))
		spec.price = int(raw[i].get("price", -1))
		spec.unlock_level = int(raw[i].get("unlock_level", 0))
		var counters: Variant = raw[i].get("counters", [])
		if counters is Array:
			for tag in counters:
				if TAGS.has(str(tag)):
					spec.counters.append(str(tag))
				else:
					catalog.errors.append("%s.counters: unknown tag '%s'" % [field, tag])
		if spec.id == &"" or seen.has(spec.id):
			catalog.errors.append("%s: id must be set and unique" % field)
		if spec.price < 0 or spec.unlock_level < 1:
			catalog.errors.append("%s: price must be 0 or more and unlock_level 1 or more" % field)
		if spec.counters.is_empty():
			catalog.errors.append("%s: needs at least one counter" % field)
		seen[spec.id] = true
		catalog.specials.append(spec)
	return catalog


func find(id: StringName) -> SpecialSpec:
	for spec in specials:
		if spec.id == id:
			return spec
	return null


## Ids that cost nothing: owned from the start.
func free_ids() -> Array[StringName]:
	var out: Array[StringName] = []
	for spec in specials:
		if spec.is_free():
			out.append(spec.id)
	return out


## How many of `equipped` counter at least one tag of the level.
func matches(equipped: Array[StringName], tags: PackedStringArray) -> int:
	var count := 0
	for id in equipped:
		var spec := find(id)
		if spec == null:
			continue
		for tag in spec.counters:
			if tags.has(tag):
				count += 1
				break
	return count
