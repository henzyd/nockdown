class_name PlayerHealth
extends RefCounted
## The player's health for one level, in hearts (fractions allowed: enemy
## damage and armour scale with the level, docs/PROGRESSION.md). The player
## never falls (docs/GDD.md §3.2); only enemy shots hurt. `hits_taken` feeds
## the "no hits" star.

signal defeated

var max_health: float
var health: float
var hits_taken := 0


func _init(p_max_health: float) -> void:
	max_health = p_max_health
	health = p_max_health


func take_hit(damage: float) -> void:
	if is_defeated() or damage <= 0.0:
		return
	hits_taken += 1
	health = maxf(0.0, health - damage)
	if health <= 0.0:
		defeated.emit()


func is_defeated() -> bool:
	return health <= 0.0


## Whole hearts for the pips on screen: a fraction of a heart still shows a pip.
func pips_total() -> int:
	return ceili(max_health)


func pips_full() -> int:
	return ceili(health)
