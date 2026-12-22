class_name LevelGenerator
extends RefCounted
## Builds a playable level for any level number from the composer's plan and
## one of the arenas in data/progression/arenas.json (docs/PROGRESSION.md §7).
## Deterministic, and every result passes StageValidator (a test checks 1..700).

const ARENAS_PATH := "res://data/progression/arenas.json"
const ID_PREFIX := "gen_"

static var _arenas: Array = []


static func id_for(level: int) -> String:
	return "%s%04d" % [ID_PREFIX, level]


static func is_generated_id(id: String) -> bool:
	return id.begins_with(ID_PREFIX)


static func level_of_id(id: String) -> int:
	return int(id.trim_prefix(ID_PREFIX))


static func arenas() -> Array:
	if _arenas.is_empty():
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(ARENAS_PATH))
		if parsed is Dictionary and parsed.get("arenas") is Array:
			_arenas = parsed.arenas
	return _arenas


static func generate(level: int, seed_value: int, config: ProgressionConfig, base: EnemyConfig) -> StageData:
	var plan := LevelComposer.compose(level, seed_value, config, base)
	return from_plan(plan, seed_value)


static func from_plan(plan: LevelPlan, seed_value: int) -> StageData:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([plan.level, seed_value, "layout"])
	var arena := _pick_arena(plan, rng)
	var data := {
		"schema": StageData.SCHEMA_VERSION,
		"id": id_for(plan.level),
		"name": str(arena.id).replace("_", " ").capitalize(),
		"region": "generated",
		"fall_y": 1150,
		"player": {"bow": [300, 760]},
		"statics": [{"kind": "tabletop", "rect": [-200, 980, 2320, 60]}, {"kind": "perch", "rect": [200, 820, 180, 160]}],
		"props": arena.get("props", []).duplicate(true),
		"enemies": [],
		"arrowheads": [],
		"meta": {},
	}
	data.statics.append_array(arena.get("statics", []).duplicate(true))
	var probe := StageData.from_dict(data.duplicate(true))
	var placed := _place(plan, arena, rng, probe)
	data.enemies = placed
	var stage_for_trick := StageData.from_dict(data.duplicate(true))
	data.trick = _pick_trick(plan, stage_for_trick, rng)
	data.meta = {"hint": _hint(plan)}
	var stage := StageData.from_dict(data)
	return stage


static func _pick_arena(plan: LevelPlan, rng: RandomNumberGenerator) -> Dictionary:
	var fits: Array = []
	for a in arenas():
		if a.slots.size() >= plan.enemies.size():
			fits.append(a)
	var start := rng.randi() % maxi(1, fits.size())
	return fits[(start + plan.level) % fits.size()]


## Assigns every planned enemy a slot. Hardest constraints first: runners need a
## patrol, archers need range to the player, later waves need a fixed surface.
static func _place(plan: LevelPlan, arena: Dictionary, rng: RandomNumberGenerator, probe: StageData) -> Array:
	var slots: Array = arena.slots.duplicate()
	for i in range(slots.size() - 1, 0, -1):
		var j := rng.randi() % (i + 1)
		var tmp: Variant = slots[i]
		slots[i] = slots[j]
		slots[j] = tmp
	# Later waves are the pickiest about slots (no crate stacks), so they choose first;
	# within a wave the hardest types go first.
	var order: Array[int] = []
	for wave in range(plan.wave_sizes().size(), 0, -1):
		for type in ["runner", "archer", "shield", "dummy"]:
			for i in plan.enemies.size():
				if plan.enemies[i].type == type and int(plan.enemies[i].wave) == wave:
					order.append(i)
	var out: Array = []
	out.resize(plan.enemies.size())
	var taken: Array = []
	for i in order:
		var enemy: Dictionary = plan.enemies[i]
		var type := str(enemy.type)
		var slot := _find_slot(slots, taken, enemy, probe)
		if slot.is_empty() and type != "shield":
			type = "shield"  # nothing suitable left: a shield bearer can stand anywhere
			slot = _find_slot(slots, taken, {"type": type, "wave": enemy.wave}, probe)
		if slot.is_empty():
			slot = _find_slot(slots, taken, {"type": "dummy", "wave": enemy.wave, "any": true}, probe)
			type = "dummy"
		taken.append(slot)
		var item := {"type": type, "pos": slot.pos.duplicate(), "wave": int(enemy.wave)}
		if type == "runner":
			item["patrol"] = slot.patrol.duplicate()
		if enemy.elite:
			item["elite"] = true
		out[i] = item
	return out.filter(func(e: Variant) -> bool: return e != null)


static func _find_slot(slots: Array, taken: Array, enemy: Dictionary, probe: StageData) -> Dictionary:
	for slot in slots:
		if taken.has(slot):
			continue
		if int(enemy.wave) >= 2 and slot.kind == "stack":
			continue  # a crate stack may be gone by the time the next wave arrives
		if enemy.type == "runner" and not slot.has("patrol"):
			continue
		if enemy.type == "archer" and not StageValidator.archer_in_range(probe, Vector2(slot.pos[0], slot.pos[1])):
			continue
		return slot
	return {}


## A trick the level can produce: prefer one that fits its enemies, rotating with the level.
static func _pick_trick(plan: LevelPlan, stage: StageData, rng: RandomNumberGenerator) -> Dictionary:
	var options: Array[Dictionary] = []
	var types := stage.enemies.map(func(e: Dictionary) -> String: return e.type)
	if types.has("archer"):
		options.append({"type": "windup_hit", "text": "Hit an archer mid wind-up"})
	if types.has("shield"):
		options.append({"type": "zone_hit", "zone": "head", "enemy": "shield", "text": "Lob an arrow onto a shield bearer's head"})
	if stage.enemies.size() >= 2:
		options.append({"type": "multi_knock", "count": 2, "text": "Knock two down with one arrow"})
	options.append({"type": "arrows_at_most", "count": stage.enemies.size() + 2, "text": "Clear with %d arrows or fewer" % (stage.enemies.size() + 2)})
	return options[(plan.level + rng.randi()) % options.size()]


static func _hint(plan: LevelPlan) -> String:
	if plan.count_of("shield") > 0 and plan.count_of("archer") > 0:
		return "Shields block damage: lob over them, shoot the archers first"
	if plan.count_of("runner") > 0:
		return "Aim where the runner will be"
	if plan.count_of("archer") > 1:
		return "Watch the glints: shoot first"
	if plan.count_of("shield") > 0:
		return "Shields block damage, not a shove"
	return "Shove them off their perch"


## Tags a level offers to special arrows' counters (docs/PROGRESSION.md §4).
static func tags_of(stage: StageData) -> PackedStringArray:
	var tags := PackedStringArray()
	for e in stage.enemies:
		if not tags.has(str(e.type)):
			tags.append(str(e.type))
		if e.pos.y < 860.0 and not tags.has("high"):  # off the table: on crates or a shelf
			tags.append("high")
	var crate_x := {}
	for p in stage.props:
		if p.type == "iron_crate" and not tags.has("iron"):
			tags.append("iron")
		if p.type == "crate":
			crate_x[int(p.pos.x)] = int(crate_x.get(int(p.pos.x), 0)) + 1
	for x in crate_x:
		if crate_x[x] >= 2 and not tags.has("stack"):
			tags.append("stack")
	return tags
