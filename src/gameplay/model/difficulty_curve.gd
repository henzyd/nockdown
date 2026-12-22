class_name DifficultyCurve
extends RefCounted
## Level number -> LevelDifficulty (docs/PROGRESSION.md §6). Pure maths over
## ProgressionConfig and the base EnemyConfig; no randomness, so the same level
## is always the same difficulty.


static func at(level: int, config: ProgressionConfig, base: EnemyConfig) -> LevelDifficulty:
	var n := maxi(1, level)
	var d := LevelDifficulty.new()
	d.level = n
	d.growth = 1.0 - exp(-float(n - 1) / config.growth_tau)
	var g := d.growth
	var late := 1.0 + minf(config.late_hp_cap, config.late_hp_per_level * maxf(0.0, n - config.late_start_level))
	d.hp_mult = (1.0 + config.hp_gain * g) * late
	d.mass_mult = 1.0 + config.mass_gain * g
	d.damage_mult = 1.0 + config.damage_gain * g
	d.cooldown_sec = base.archer_cooldown_sec - config.cooldown_drop_sec * g
	d.first_shot_sec = base.archer_first_shot_sec - config.first_shot_drop_sec * g
	d.windup_sec = maxf(config.windup_floor_sec, base.archer_windup_sec - config.windup_drop_sec * g)
	d.aim_error_rad = base.archer_aim_error_rad - config.aim_error_drop * g
	d.shot_speed = base.archer_shot_speed * (1.0 + config.shot_speed_gain * g)
	d.runner_speed = base.runner_speed * (1.0 + config.runner_speed_gain * g)
	d.enemy_total = mini(config.max_enemies, 3 + n / 10)
	d.screen_cap = mini(config.screen_cap_max, 3 + n / 25)
	d.shooter_cap = mini(config.shooter_cap_max, 2 + (n - 1) / 30)
	d.elite_count = 0 if n < config.elite_start_level else 1 + (n - config.elite_start_level) / config.elite_every_levels
	d.elite_count = mini(mini(d.elite_count, config.elite_cap), d.enemy_total)
	d.elite_hp_mult = config.elite_hp
	d.elite_mass_mult = config.elite_mass
	d.shot_stagger_sec = config.shot_stagger_sec
	d.toughness = d.hp_mult * (0.5 + 0.5 * d.mass_mult)
	var accuracy := 1.0 + (base.archer_aim_error_rad - d.aim_error_rad) / base.archer_aim_error_rad * 0.25
	d.lethality = (d.damage_mult * pow(base.archer_cooldown_sec / d.cooldown_sec, 0.8) * accuracy
			* sqrt(float(d.shooter_cap) / 2.0))
	d.threat = config.start_threat * pow(d.toughness, config.offense_exponent) * pow(d.lethality, config.defense_exponent)
	return d


## A copy of `base` with the level's boosts applied: health, shots, runner speed.
## Enemy mass and elite status are applied to the bodies by StageBuilder.
static func boosted_config(difficulty: LevelDifficulty, base: EnemyConfig) -> EnemyConfig:
	var c := base.duplicate() as EnemyConfig
	c.dummy_health = base.dummy_health * difficulty.hp_mult
	c.archer_health = base.archer_health * difficulty.hp_mult
	c.shield_health = base.shield_health * difficulty.hp_mult
	c.runner_health = base.runner_health * difficulty.hp_mult
	c.archer_cooldown_sec = difficulty.cooldown_sec
	c.archer_first_shot_sec = difficulty.first_shot_sec
	c.archer_windup_sec = difficulty.windup_sec
	c.archer_shot_speed = difficulty.shot_speed
	c.archer_aim_error_rad = difficulty.aim_error_rad
	c.runner_speed = difficulty.runner_speed
	c.enemy_arrow_damage = base.enemy_arrow_damage * difficulty.damage_mult
	return c
