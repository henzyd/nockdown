class_name ShieldEnemy
extends PegEnemy
## A shield bearer: its front shield blocks damage (not the shove), so beat
## it with a lob to the head, a shot from behind or by knocking it off.


func _init(p_fall_y: float, p_config: EnemyConfig) -> void:
	super(p_fall_y, p_config.shield_health, p_config)
	kind = "shield"
	has_shield = true
	mass = 1.4
