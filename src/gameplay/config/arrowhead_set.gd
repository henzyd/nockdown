class_name ArrowheadSet
extends Resource
## Every arrowhead in the game, and the default loadout (docs/GDD.md §3.4:
## Blunt is always carried; up to three specials ride with it).

const MAX_SPECIALS := 3

@export var arrowheads: Array[ArrowheadSpec] = []
## Ids carried when a stage file doesn't list its own. Blunt comes first.
@export var default_loadout: Array[StringName] = [&"blunt"]


func find(id: StringName) -> ArrowheadSpec:
	for spec in arrowheads:
		if spec.id == id:
			return spec
	return null


func has(id: StringName) -> bool:
	return find(id) != null
