class_name LevelCatalog
extends RefCounted
## Level number <-> stage id, and loading any level (docs/PROGRESSION.md §7).
## Levels 1..N are the hand-made stages in data/stages/index.json, in order;
## every level after that is generated (LevelGenerator), forever.


static func authored_count() -> int:
	return StageCatalog.stage_ids().size()


static func id_for(level: int) -> String:
	var ids := StageCatalog.stage_ids()
	if level >= 1 and level <= ids.size():
		return ids[level - 1]
	return LevelGenerator.id_for(level)


## 1-based level number for a stage id; 0 when unknown.
static func level_for_id(id: String) -> int:
	if LevelGenerator.is_generated_id(id):
		return LevelGenerator.level_of_id(id)
	return StageCatalog.stage_ids().find(id) + 1


static func load_level(level: int, seed_value := 0) -> StageData:
	var ids := StageCatalog.stage_ids()
	if level >= 1 and level <= ids.size():
		return StageCatalog.load_stage(ids[level - 1])
	return LevelGenerator.generate(level, seed_value, Config.progression, Config.enemies)


static func load_id(id: String) -> StageData:
	if LevelGenerator.is_generated_id(id):
		return LevelGenerator.generate(LevelGenerator.level_of_id(id), 0, Config.progression, Config.enemies)
	return StageCatalog.load_stage(id)
