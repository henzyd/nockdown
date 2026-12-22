class_name PlayerHealth
extends RefCounted
## The player's health for one stage. The player never falls (docs/GDD.md
## §3.2); only enemy shots hurt. `hits_taken` feeds the "no hits" star.

signal defeated

var max_health: int
var health: int
var hits_taken := 0


func _init(p_max_health: int) -> void:
	max_health = p_max_health
	health = p_max_health


func take_hit(damage: int) -> void:
	if is_defeated() or damage <= 0:
		return
	hits_taken += 1
	health = maxi(0, health - damage)
	if health == 0:
		defeated.emit()


func is_defeated() -> bool:
	return health <= 0
