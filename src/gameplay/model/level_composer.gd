class_name LevelComposer
extends RefCounted
## Picks the enemy mix for a level inside the three caps (enemies alive at
## once, shooters alive at once, total) from docs/PROGRESSION.md §6 and §7.
## Deterministic: the same level and seed always give the same plan.

## Level at which each type first appears.
const UNLOCK := {"dummy": 1, "archer": 2, "shield": 3, "runner": 6}
## Dummies are training: they stop appearing after this level.
const DUMMY_LAST_LEVEL := 6


static func compose(level: int, seed_value: int, config: ProgressionConfig, base: EnemyConfig) -> LevelPlan:
	var plan := LevelPlan.new()
	var n := maxi(1, level)
	plan.level = n
	plan.difficulty = DifficultyCurve.at(n, config, base)
	var d := plan.difficulty
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([n, seed_value])
	var sizes := _wave_sizes(d)
	var archers_left := _archer_total(n, d, sizes)
	var wave := 1
	for size in sizes:
		var in_wave: Array[String] = []
		var wave_archers := mini(mini(archers_left, d.shooter_cap), size)
		archers_left -= wave_archers
		for i in wave_archers:
			in_wave.append("archer")
		while in_wave.size() < size:
			in_wave.append(_filler(n, rng, in_wave))
		_shuffle(in_wave, rng)
		for type in in_wave:
			plan.enemies.append({"type": type, "wave": wave, "elite": false})
		wave += 1
	_mark_elites(plan, d, rng)
	return plan


## Enemies per wave: fill each wave up to the screen cap, the rest in the next.
static func _wave_sizes(d: LevelDifficulty) -> Array[int]:
	var sizes: Array[int] = []
	var left := d.enemy_total
	while left > 0:
		var size := mini(left, d.screen_cap)
		sizes.append(size)
		left -= size
	return sizes


## Roughly four in ten enemies shoot, never more per wave than the shooter cap.
static func _archer_total(level: int, d: LevelDifficulty, sizes: Array[int]) -> int:
	if level < UNLOCK["archer"]:
		return 0
	var want := maxi(1, roundi(d.enemy_total * 0.4))
	return mini(want, d.shooter_cap * sizes.size())


static func _filler(level: int, rng: RandomNumberGenerator, so_far: Array[String]) -> String:
	var pool: Array[String] = []
	if level <= DUMMY_LAST_LEVEL:
		pool.append("dummy")
	if level >= UNLOCK["shield"]:
		pool.append("shield")
		pool.append("shield")
	if level >= UNLOCK["runner"]:
		pool.append("runner")
	if pool.is_empty():
		pool.append("dummy")
	# Never two runners in the same wave: they would crowd the same ground.
	if so_far.has("runner"):
		pool = pool.filter(func(t: String) -> bool: return t != "runner")
		if pool.is_empty():
			pool.append("shield" if level >= UNLOCK["shield"] else "dummy")
	return pool[rng.randi() % pool.size()]


static func _shuffle(items: Array[String], rng: RandomNumberGenerator) -> void:
	for i in range(items.size() - 1, 0, -1):
		var j := rng.randi() % (i + 1)
		var tmp := items[i]
		items[i] = items[j]
		items[j] = tmp


## Elites go to shield bearers and archers first, never dummies.
static func _mark_elites(plan: LevelPlan, d: LevelDifficulty, rng: RandomNumberGenerator) -> void:
	var candidates: Array[int] = []
	for i in plan.enemies.size():
		if plan.enemies[i].type == "shield" or plan.enemies[i].type == "archer":
			candidates.append(i)
	for i in plan.enemies.size():
		if plan.enemies[i].type == "runner":
			candidates.append(i)
	var marked := 0
	for i in candidates:
		if marked >= d.elite_count:
			break
		plan.enemies[i].elite = true
		marked += 1
