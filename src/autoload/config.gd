extends Node
## Loads data/config/*.tres tunables once, for read-only access.
## Usage: Config.combat.max_speed, Config.enemies.archer_windup_sec,
## Config.arrowheads.find(&"broadhead")

const COMBAT_PATH := "res://data/config/combat.tres"
const ENEMIES_PATH := "res://data/config/enemies.tres"
const ARROWHEADS_PATH := "res://data/config/arrowheads.tres"

var combat: CombatConfig
var enemies: EnemyConfig
var arrowheads: ArrowheadSet


func _init() -> void:
	combat = load(COMBAT_PATH) as CombatConfig
	if combat == null:
		push_error("Missing or invalid config: %s" % COMBAT_PATH)
		combat = CombatConfig.new()
	enemies = load(ENEMIES_PATH) as EnemyConfig
	if enemies == null:
		push_error("Missing or invalid config: %s" % ENEMIES_PATH)
		enemies = EnemyConfig.new()
	arrowheads = load(ARROWHEADS_PATH) as ArrowheadSet
	if arrowheads == null or not arrowheads.has(&"blunt"):
		push_error("Missing or invalid config: %s" % ARROWHEADS_PATH)
		arrowheads = ArrowheadSet.new()
		var blunt := ArrowheadSpec.new()
		blunt.id = &"blunt"
		blunt.display_name = "Blunt"
		arrowheads.arrowheads.append(blunt)
