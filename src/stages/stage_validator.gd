class_name StageValidator
extends RefCounted
## Checks a StageData against the schema and the game's rules
## (docs/ARCHITECTURE.md §6, docs/GDD.md §3.6). A stage ships only if
## validate() returns no errors.

## Most enemies in a level (docs/PROGRESSION.md §6); how many stand at once is capped per wave.
const MAX_ENEMIES := 8
const MAX_ALIVE := 5
## Enemies and props must start on screen at the narrowest aspect (16:9).
const SCREEN := Rect2(0, 0, 1920, 1080)
## The bow sits in the left third, so targets are ahead of it.
const BOW_MAX_X := 640.0
## Enemies need some distance from the bow to be worth aiming at.
const MIN_ENEMY_DISTANCE_X := 300.0


## Returns human-readable errors; an empty result means the stage is valid.
static func validate(stage: StageData) -> PackedStringArray:
	var errors := PackedStringArray(stage.parse_errors)
	if stage.schema != StageData.SCHEMA_VERSION:
		errors.append("schema: expected %d, got %d" % [StageData.SCHEMA_VERSION, stage.schema])
	if stage.id.is_empty():
		errors.append("id: must not be empty")
	if stage.name.is_empty():
		errors.append("name: must not be empty")
	if stage.fall_y <= SCREEN.size.y * 0.5:
		errors.append("fall_y: %s is too high; must be below the middle of the screen" % stage.fall_y)
	if stage.bow.x < SCREEN.position.x or stage.bow.x > BOW_MAX_X or not SCREEN.has_point(stage.bow):
		errors.append("player.bow: %s must be on screen with x <= %d" % [stage.bow, BOW_MAX_X])
	_check_statics(stage, errors)
	_check_props(stage, errors)
	_check_enemies(stage, errors)
	_check_trick(stage, errors)
	_check_arrowheads(stage, errors)
	if errors.is_empty():
		_check_overlaps(stage, errors)
	return errors


## Axis-aligned bounds of a body at its start position.
static func body_rect(body: Dictionary) -> Rect2:
	var size: Vector2 = body.get("size", Vector2(PegEnemy.RADIUS * 2.0, PegEnemy.HEIGHT))
	return Rect2(body.pos - size / 2.0, size)


static func _check_statics(stage: StageData, errors: PackedStringArray) -> void:
	if stage.statics.is_empty():
		errors.append("statics: need at least one surface")
	for i in stage.statics.size():
		var rect: Rect2 = stage.statics[i].rect
		if rect.size.x <= 0.0 or rect.size.y <= 0.0:
			errors.append("statics[%d].rect: width and height must be positive" % i)
		elif rect.position.y >= stage.fall_y:
			errors.append("statics[%d]: top %s is below fall_y" % [i, rect.position.y])


static func _check_props(stage: StageData, errors: PackedStringArray) -> void:
	for i in stage.props.size():
		var prop: Dictionary = stage.props[i]
		var field := "props[%d]" % i
		var size: Vector2 = prop.size
		if size.x <= 0.0 or size.y <= 0.0:
			errors.append("%s.size: width and height must be positive" % field)
		if prop.type == "crate" and prop.hits != StageData.HITS_FROM_CONFIG and prop.hits < 1:
			errors.append("%s.hits: must be at least 1 (use iron_crate for unbreakable)" % field)
		_check_on_screen(stage, prop.pos, field, errors)


static func _check_enemies(stage: StageData, errors: PackedStringArray) -> void:
	if stage.enemies.is_empty() or stage.enemies.size() > MAX_ENEMIES:
		errors.append("enemies: need 1 to %d, got %d" % [MAX_ENEMIES, stage.enemies.size()])
	_check_waves(stage, errors)
	for i in stage.enemies.size():
		var pos: Vector2 = stage.enemies[i].pos
		var field := "enemies[%d]" % i
		_check_on_screen(stage, pos, field, errors)
		if pos.x - stage.bow.x < MIN_ENEMY_DISTANCE_X:
			errors.append("%s: must be at least %d px right of the bow" % [field, MIN_ENEMY_DISTANCE_X])
		if stage.enemies[i].type == "runner":
			_check_patrol(stage, stage.enemies[i], field, errors)
		if stage.enemies[i].type == "archer" and not archer_in_range(stage, pos):
			errors.append("%s: too far for its arrows to reach the player (max about %d px)" % [field, archer_range()])


## Whether an archer at `pos` can reach the player at its shot speed (it
## aims from its bow, a little in front of and above its centre).
static func archer_in_range(stage: StageData, pos: Vector2) -> bool:
	var gravity: float = ProjectSettings.get_setting("physics/2d/default_gravity")
	var origin := pos + Vector2(-34, -20)
	var target := PlayerHurtbox.target_for(stage.bow)
	return ShotModel.solve_launch(origin, target, Config.enemies.archer_shot_speed, gravity) != Vector2.ZERO


## The farthest an archer can shoot on level ground, for messages.
static func archer_range() -> int:
	var gravity: float = ProjectSettings.get_setting("physics/2d/default_gravity")
	return int(pow(Config.enemies.archer_shot_speed, 2) / gravity)


## A runner's patrol must contain its start, stay on screen and keep its distance from the bow.
static func _check_patrol(stage: StageData, enemy: Dictionary, field: String, errors: PackedStringArray) -> void:
	var patrol: Vector2 = enemy.patrol
	var pos: Vector2 = enemy.pos
	if patrol.x >= patrol.y:
		errors.append("%s.patrol: expected [min_x, max_x] with min_x < max_x" % field)
	elif pos.x < patrol.x or pos.x > patrol.y:
		errors.append("%s.patrol: start x %s is outside the patrol" % [field, pos.x])
	if patrol.x - stage.bow.x < MIN_ENEMY_DISTANCE_X or patrol.y > SCREEN.end.x:
		errors.append("%s.patrol: must stay on screen and %d px right of the bow" % [field, MIN_ENEMY_DISTANCE_X])


## Waves count up from 1 without gaps, and no wave puts more than MAX_ALIVE on screen.
static func _check_waves(stage: StageData, errors: PackedStringArray) -> void:
	var sizes := {}
	for i in stage.enemies.size():
		var wave: int = stage.enemies[i].wave
		if wave < 1:
			errors.append("enemies[%d].wave: must be 1 or more" % i)
		sizes[wave] = int(sizes.get(wave, 0)) + 1
	for wave in range(1, stage.wave_count() + 1):
		if not sizes.has(wave):
			errors.append("enemies: wave %d is empty (waves must be numbered 1, 2, 3 without gaps)" % wave)
		elif sizes[wave] > MAX_ALIVE:
			errors.append("enemies: wave %d has %d enemies; at most %d may stand at once" % [wave, sizes[wave], MAX_ALIVE])


static func _check_on_screen(stage: StageData, pos: Vector2, field: String, errors: PackedStringArray) -> void:
	if not SCREEN.has_point(pos) or pos.y >= stage.fall_y:
		errors.append("%s.pos: %s must be on screen and above fall_y" % [field, pos])


static func _check_arrowheads(stage: StageData, errors: PackedStringArray) -> void:
	var specials := 0
	for id in stage.arrowheads:
		if not Config.arrowheads.has(id):
			errors.append("arrowheads: unknown arrowhead '%s'" % id)
		elif id != &"blunt":
			specials += 1
	if specials > ArrowheadSet.MAX_SPECIALS:
		errors.append("arrowheads: at most %d specials" % ArrowheadSet.MAX_SPECIALS)


## The trick must be a known type the stage can actually produce.
static func _check_trick(stage: StageData, errors: PackedStringArray) -> void:
	if stage.trick.is_empty():
		return  # already reported by the parser
	var trick_errors := TrickTracker.check(stage.trick)
	errors.append_array(trick_errors)
	if not trick_errors.is_empty():
		return
	var types := stage.enemies.map(func(e: Dictionary) -> String: return e.type)
	match str(stage.trick.type):
		"windup_hit":
			if not types.has("archer"):
				errors.append("trick: windup_hit needs an archer in the stage")
		"zone_hit":
			if stage.trick.has("enemy") and not types.has(str(stage.trick.enemy)):
				errors.append("trick.enemy: no '%s' in the stage" % stage.trick.enemy)
			if stage.trick.has("arrowhead"):
				var carried := stage.arrowheads if not stage.arrowheads.is_empty() else Config.arrowheads.default_loadout
				if not carried.has(StringName(str(stage.trick.arrowhead))):
					errors.append("trick.arrowhead: '%s' isn't carried in this stage" % stage.trick.arrowhead)
		"multi_knock":
			if int(stage.trick.count) > stage.enemies.size():
				errors.append("trick.count: more than the stage's enemies")


## Bodies may touch but not overlap surfaces or each other, or physics
## shoves them apart on the first frame.
static func _check_overlaps(stage: StageData, errors: PackedStringArray) -> void:
	var bodies: Array[Dictionary] = []
	for i in stage.props.size():
		bodies.append({"field": "props[%d]" % i, "rect": body_rect(stage.props[i])})
	for i in stage.enemies.size():
		bodies.append({"field": "enemies[%d]" % i, "rect": body_rect(stage.enemies[i]), "wave": stage.enemies[i].wave})
	for a in bodies.size():
		for i in stage.statics.size():
			if bodies[a].rect.intersects(stage.statics[i].rect):
				errors.append("%s overlaps statics[%d]" % [bodies[a].field, i])
		for b in range(a + 1, bodies.size()):
			if bodies[a].has("wave") and bodies[b].has("wave") and bodies[a].wave != bodies[b].wave:
				continue  # different waves are never on screen together
			if bodies[a].rect.intersects(bodies[b].rect):
				errors.append("%s overlaps %s" % [bodies[a].field, bodies[b].field])
