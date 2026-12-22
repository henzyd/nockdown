class_name HeroSpec
extends RefCounted
## One buyable hero (data/progression/heroes.json). Bonuses are small and
## capped (docs/PROGRESSION.md §3); only the active hero counts.

var id: StringName = &""
var display_name := ""
var price := 0
## Stat name -> value. Percent stats are fractions (0.10 = +10%); "hearts" is flat.
var bonuses: Dictionary = {}
var look := ""
var blurb := ""


func bonus(stat: String) -> float:
	return float(bonuses.get(stat, 0.0))
