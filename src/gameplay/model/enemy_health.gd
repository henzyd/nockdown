class_name EnemyHealth
extends RefCounted
## An enemy's health and trip stun. Pure rules; the PegEnemy node feeds it
## hits and time (docs/GDD.md §3.2).

var max_health: float
var health: float
var stun_left := 0.0


func _init(p_max_health: float) -> void:
	max_health = p_max_health
	health = p_max_health


## Applies one arrow hit. Returns the damage dealt (0 for a shield block or a
## slow arrow). Leg hits stun even when they deal no damage. `bite` is the
## arrowhead's damage multiplier (Blunt 1).
func hit(zone: HitZones.Zone, impact_speed: float, config: EnemyConfig, bite := 1.0) -> float:
	if is_defeated():
		return 0.0
	if zone == HitZones.Zone.LEGS:
		stun_left = maxf(stun_left, config.legs_stun_sec)
	if impact_speed < config.min_damage_speed:
		return 0.0
	var damage := config.arrow_bite * bite * HitZones.damage_multiplier(zone, config)
	health = maxf(0.0, health - damage)
	return damage


func tick(delta: float) -> void:
	stun_left = maxf(0.0, stun_left - delta)


func is_stunned() -> bool:
	return stun_left > 0.0


func is_defeated() -> bool:
	return health <= 0.0


func ratio() -> float:
	return health / max_health if max_health > 0.0 else 0.0
