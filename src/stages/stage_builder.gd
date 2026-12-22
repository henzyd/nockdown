class_name StageBuilder
extends RefCounted
## Turns a validated StageData into physics nodes under a parent node.
## Wave 1 is built with the surfaces and props; later waves are spawned
## one at a time with `spawn_wave` when the one before is down.


## Adds surfaces, props and the first wave to `parent`; returns the first wave's
## enemies so the caller can listen for knockdowns. Archers aim at the player's
## hurtbox. `enemy_config` should already carry the level's boosts (see
## DifficultyCurve.boosted_config); `difficulty` adds mass, elites and shot stagger.
static func build(stage: StageData, parent: Node, combat: CombatConfig, enemy_config: EnemyConfig,
		difficulty: LevelDifficulty = null) -> Array[PegEnemy]:
	for item in stage.statics:
		parent.add_child(Surface.new(item.kind, item.rect))
	for prop in stage.props:
		var hits: int = prop.hits
		if hits == StageData.HITS_FROM_CONFIG:
			hits = combat.crate_hits_to_break
		var crate := Crate.new(prop.size, combat.crate_mass, hits)
		crate.position = prop.pos
		parent.add_child(crate)
	return spawn_wave(stage, parent, 1, enemy_config, difficulty)


## Adds the enemies of one wave (1-based) to `parent` and returns them.
static func spawn_wave(stage: StageData, parent: Node, wave: int, enemy_config: EnemyConfig,
		difficulty: LevelDifficulty = null) -> Array[PegEnemy]:
	var enemies: Array[PegEnemy] = []
	var target := PlayerHurtbox.target_for(stage.bow)
	var archers_in_wave := 0
	for i in stage.enemies.size():
		var spec: Dictionary = stage.enemies[i]
		if int(spec.wave) != wave:
			continue
		var config := enemy_config
		if spec.type == "archer" and difficulty != null and archers_in_wave > 0:
			# Archers in one wave never fire together.
			config = enemy_config.duplicate() as EnemyConfig
			config.archer_first_shot_sec += difficulty.shot_stagger_sec * archers_in_wave
		if spec.type == "archer":
			archers_in_wave += 1
		var enemy := _make_enemy(spec, stage, config, target, i)
		enemy.position = spec.pos
		enemy.kind = spec.type
		_apply_level(enemy, spec, difficulty)
		parent.add_child(enemy)
		enemies.append(enemy)
	return enemies


## Mass and elite status from the level's difficulty.
static func _apply_level(enemy: PegEnemy, spec: Dictionary, difficulty: LevelDifficulty) -> void:
	if difficulty == null:
		return
	enemy.mass *= difficulty.mass_mult
	if spec.elite:
		enemy.elite = true
		enemy.mass *= difficulty.elite_mass_mult
		enemy.health = EnemyHealth.new(enemy.health.max_health * difficulty.elite_hp_mult)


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
