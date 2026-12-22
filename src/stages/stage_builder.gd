class_name StageBuilder
extends RefCounted
## Turns a validated StageData into physics nodes under a parent node.


## Adds surfaces, props and enemies to `parent`; returns the enemies so the
## caller can listen for knockdowns. Archers aim at the player's hurtbox.
static func build(stage: StageData, parent: Node, combat: CombatConfig, enemy_config: EnemyConfig) -> Array[PegEnemy]:
	for item in stage.statics:
		parent.add_child(Surface.new(item.kind, item.rect))
	for prop in stage.props:
		var hits: int = prop.hits
		if hits == StageData.HITS_FROM_CONFIG:
			hits = combat.crate_hits_to_break
		var crate := Crate.new(prop.size, combat.crate_mass, hits)
		crate.position = prop.pos
		parent.add_child(crate)
	var enemies: Array[PegEnemy] = []
	var target := PlayerHurtbox.target_for(stage.bow)
	for i in stage.enemies.size():
		var enemy := _make_enemy(stage.enemies[i], stage, enemy_config, target, i)
		enemy.position = stage.enemies[i].pos
		enemy.kind = stage.enemies[i].type
		parent.add_child(enemy)
		enemies.append(enemy)
	return enemies


static func _make_enemy(spec: Dictionary, stage: StageData, config: EnemyConfig, target: Vector2, index: int) -> PegEnemy:
	match spec.type:
		"archer":
			# Seeded per stage and enemy, so a retry plays the same shots.
			return ArcherEnemy.new(stage.fall_y, config, target, hash(stage.id) + index)
		"shield":
			return ShieldEnemy.new(stage.fall_y, config)
		"runner":
			return RunnerEnemy.new(stage.fall_y, config, spec.patrol.x, spec.patrol.y)
	return PegEnemy.new(stage.fall_y, config.dummy_health, config)
