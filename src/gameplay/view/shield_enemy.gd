class_name ShieldEnemy
extends PegEnemy
## A shield bearer: its front shield blocks damage (not the shove), so beat
## it with a lob to the head, a shot from behind or by knocking it off.
# PLACEHOLDER: flat-shape shield (docs/ROADMAP.md M1).


func _init(p_fall_y: float, p_config: EnemyConfig) -> void:
	super(p_fall_y, p_config.shield_health, p_config)
	has_shield = true
	mass = 1.4


func _draw() -> void:
	super()
	var shield := Rect2(-34, HitZones.SHIELD_TOP, 14, 70)
	draw_rect(shield, Color("#8C8F99"))
	draw_rect(shield, INK, false, 3.0)
	draw_circle(shield.get_center(), 4.0, BRASS)
