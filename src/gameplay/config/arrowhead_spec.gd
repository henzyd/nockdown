class_name ArrowheadSpec
extends Resource
## One arrowhead type (docs/GDD.md §3.4). Values live in data/config/arrowheads.tres.

@export var id: StringName = &""
@export var display_name: String = ""
## Uses per stage; -1 means unlimited (Blunt). Uses refill every stage.
@export var uses_per_stage: int = -1
## Times CombatConfig.arrow_mass: heavier arrows shove harder.
@export var mass_multiplier: float = 1.0
## Times EnemyConfig.arrow_bite: damage before the hit-zone multiplier.
@export var bite_multiplier: float = 1.0
## Colour of the head on the arrow and in the selector.
@export var head_color: Color = Color("#1E2230")
## One short line for the selector.
@export var blurb: String = ""


func is_unlimited() -> bool:
	return uses_per_stage < 0
