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
## Store price in coins (0 = free from the start). Coins only: docs/ARROWHEADS.md.
@export var price_coins: int = 0
## Times the arrow's gravity: Feather floats (0.35), Anchor plunges (2).
@export var gravity_multiplier: float = 1.0
## Times the launch speed from the drag.
@export var speed_multiplier: float = 1.0
## The aim preview shows the whole flight, not just the first part (Feather).
@export var preview_full: bool = false
## What it does beyond shove and damage: "" (nothing), hook, split, bounce, pin,
## cut, pierce, lift, wrap, magnet, burst, heavy. See ArrowEffects.
@export var behaviour: StringName = &""
## Behaviour strength: pull or push impulse, split spread in degrees, bounces,
## pierces, depending on `behaviour`.
@export var effect_power: float = 0.0
## Behaviour radius in px (Popper's burst).
@export var effect_radius: float = 0.0
## Statuses left on an enemy it hits: status id -> seconds (0 = until used up
## or for the rest of the stage). See StatusEffects.
@export var statuses: Dictionary[StringName, float] = {}
## Colour of the head on the arrow and in the selector.
@export var head_color: Color = Color("#1E2230")
## One short line for the selector.
@export var blurb: String = ""


func is_unlimited() -> bool:
	return uses_per_stage < 0
