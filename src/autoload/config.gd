extends Node
## Loads data/config/*.tres tunables once, for read-only access.
## Usage: Config.combat.max_speed, Config.enemies.archer_windup_sec

const COMBAT_PATH := "res://data/config/combat.tres"
const ENEMIES_PATH := "res://data/config/enemies.tres"

var combat: CombatConfig
var enemies: EnemyConfig


func _init() -> void:
	combat = load(COMBAT_PATH) as CombatConfig
	if combat == null:
		push_error("Missing or invalid config: %s" % COMBAT_PATH)
		combat = CombatConfig.new()
	enemies = load(ENEMIES_PATH) as EnemyConfig
	if enemies == null:
		push_error("Missing or invalid config: %s" % ENEMIES_PATH)
		enemies = EnemyConfig.new()
