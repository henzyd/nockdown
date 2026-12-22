extends Node
## Loads data/config/*.tres tunables once, for read-only access.
## Usage: Config.combat.max_speed

const COMBAT_PATH := "res://data/config/combat.tres"

var combat: CombatConfig


func _init() -> void:
	combat = load(COMBAT_PATH) as CombatConfig
	if combat == null:
		push_error("Missing or invalid config: %s" % COMBAT_PATH)
		combat = CombatConfig.new()
