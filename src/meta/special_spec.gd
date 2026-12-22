class_name SpecialSpec
extends RefCounted
## One special arrow in the store (data/progression/specials.json).
## `counters` are enemy types ("archer", "shield", "runner", "dummy") or level
## tags ("stack" crate stacks, "high" enemies on perches, "iron" iron crates).

var id: StringName = &""
var price := 0
## Level the player must have reached before the store sells it.
var unlock_level := 1
var counters := PackedStringArray()


func is_free() -> bool:
	return price == 0
