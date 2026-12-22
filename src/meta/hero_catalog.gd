class_name HeroCatalog
extends RefCounted
## All heroes, loaded from data/progression/heroes.json. Bad input never
## crashes: problems are collected in `errors` and reported by the tests.

const PATH := "res://data/progression/heroes.json"
const STARTER := &"pip"
## Every stat a hero may change, with the most a single hero may add.
const STAT_CAPS := {
	"bite": 0.25, "shove": 0.25, "speed": 0.25, "sight": 0.5, "focus": 0.5,
	"hearts": 2.0, "reduction": 0.1, "coin": 0.15,
}

var heroes: Array[HeroSpec] = []
var errors := PackedStringArray()


static func load_default() -> HeroCatalog:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	if not parsed is Dictionary:
		var broken := HeroCatalog.new()
		broken.errors.append("Not a JSON object: %s" % PATH)
		return broken
	return from_dict(parsed)


static func from_dict(data: Dictionary) -> HeroCatalog:
	var catalog := HeroCatalog.new()
	var raw: Variant = data.get("heroes")
	if not raw is Array:
		catalog.errors.append("heroes: expected an array")
		return catalog
	for i in raw.size():
		catalog._parse(raw[i], "heroes[%d]" % i)
	catalog._check()
	return catalog


func find(id: StringName) -> HeroSpec:
	for hero in heroes:
		if hero.id == id:
			return hero
	return null


func has(id: StringName) -> bool:
	return find(id) != null


func _parse(raw: Variant, field: String) -> void:
	if not raw is Dictionary:
		errors.append("%s: expected an object" % field)
		return
	var hero := HeroSpec.new()
	hero.id = StringName(str(raw.get("id", "")))
	hero.display_name = str(raw.get("name", ""))
	hero.price = int(raw.get("price", -1))
	hero.look = str(raw.get("look", ""))
	hero.blurb = str(raw.get("blurb", ""))
	var bonuses: Variant = raw.get("bonuses", {})
	if bonuses is Dictionary:
		for stat: Variant in bonuses:
			var key := str(stat)
			if not STAT_CAPS.has(key):
				errors.append("%s.bonuses: unknown stat '%s'" % [field, key])
			elif not (bonuses[stat] is float or bonuses[stat] is int):
				errors.append("%s.bonuses.%s: expected a number" % [field, key])
			elif float(bonuses[stat]) < 0.0 or float(bonuses[stat]) > float(STAT_CAPS[key]):
				errors.append("%s.bonuses.%s: %s is outside 0..%s" % [field, key, bonuses[stat], STAT_CAPS[key]])
			else:
				hero.bonuses[key] = float(bonuses[stat])
	else:
		errors.append("%s.bonuses: expected an object" % field)
	if hero.id == &"" or hero.display_name.is_empty():
		errors.append("%s: id and name are required" % field)
	if hero.price < 0:
		errors.append("%s.price: expected a whole number of 0 or more" % field)
	heroes.append(hero)


func _check() -> void:
	var seen := {}
	for hero in heroes:
		if seen.has(hero.id):
			errors.append("duplicate hero id '%s'" % hero.id)
		seen[hero.id] = true
	var starter := find(STARTER)
	if starter == null:
		errors.append("the starter hero '%s' is missing" % STARTER)
	elif starter.price != 0 or not starter.bonuses.is_empty():
		errors.append("the starter hero must be free and have no bonuses")
