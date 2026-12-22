class_name LevelPlan
extends RefCounted
## Who turns up in a level: enemy types in waves, with elites flagged
## (docs/PROGRESSION.md §7). Made by LevelComposer, placed by LevelGenerator.

var level := 1
var difficulty: LevelDifficulty
## { "type": String, "wave": int (1-based), "elite": bool }
var enemies: Array[Dictionary] = []


func wave_sizes() -> Array[int]:
	var sizes: Array[int] = []
	for e in enemies:
		while sizes.size() < int(e.wave):
			sizes.append(0)
		sizes[int(e.wave) - 1] += 1
	return sizes


func count_of(type: String, wave := 0) -> int:
	var n := 0
	for e in enemies:
		if e.type == type and (wave == 0 or int(e.wave) == wave):
			n += 1
	return n


## Enemy types present, for the level briefing's counters.
func types() -> PackedStringArray:
	var out := PackedStringArray()
	for e in enemies:
		if not out.has(str(e.type)):
			out.append(str(e.type))
	return out
