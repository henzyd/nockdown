class_name MapRotation
extends RefCounted
## Which backdrop map a level uses: a new map every `levels_per_map` levels,
## always in order, wrapping to the first after the last (docs/PROGRESSION.md §11).


## 0-based map index for a 1-based level number.
static func map_for_level(level: int, config: ProgressionConfig) -> int:
	return ((maxi(1, level) - 1) / config.levels_per_map) % config.map_count


## First level (1-based) of the pass through the maps that contains `level`, for `map_index`.
static func first_level_of(map_index: int, pass_index: int, config: ProgressionConfig) -> int:
	return (pass_index * config.map_count + map_index) * config.levels_per_map + 1
