extends Node
## Headless stage probe: fires a sweep of single shots at a stage and reports,
## per enemy, how many shots hurt it and how many knocked it down, with an
## example shot for each. A rough reachability check for stage design; it is
## not a solver (real clears often need several shots).
##
## Run (fast, physics at the normal step):
##   godot --headless --fixed-fps 60 --path . res://tools/probe/stage_probe.tscn -- --stage=w01_s006
## Omit --stage to probe every stage in data/stages/index.json.

const ANGLES_DEG := [-12, -6, 0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 45, 50, 55, 60, 66, 72]
const SPEEDS := [700.0, 1000.0, 1300.0, 1600.0, 1800.0]
const SETTLE_FRAMES := 30
const FLIGHT_FRAMES := 150


func _ready() -> void:
	var ids := StageCatalog.stage_ids()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--stage="):
			ids = PackedStringArray([arg.trim_prefix("--stage=")])
	for stage_id in ids:
		await _probe(stage_id)
	get_tree().quit()


func _probe(stage_id: String) -> void:
	var stage := StageCatalog.load_stage(stage_id)
	var errors := StageValidator.validate(stage)
	if not errors.is_empty():
		print("%s INVALID: %s" % [stage_id, "; ".join(errors)])
		return
	var heads: Array[StringName] = stage.arrowheads if not stage.arrowheads.is_empty() else Config.arrowheads.default_loadout
	var n := stage.enemies.size()
	var hits: Array[int] = []
	var knocks: Array[int] = []
	var example: Array[String] = []
	hits.resize(n)
	knocks.resize(n)
	example.resize(n)
	var best_multi := 0
	var best_multi_shot := ""
	var trials := 0
	for head in heads:
		for angle in ANGLES_DEG:
			for speed in SPEEDS:
				var outcome := await _trial(stage, head, angle, speed)
				trials += 1
				var downs := 0
				for i in n:
					if outcome[i].damage > 0.0:
						hits[i] += 1
					if outcome[i].down:
						knocks[i] += 1
						downs += 1
						if example[i].is_empty():
							example[i] = "%s %d° %d px/s" % [head, angle, speed]
				if downs > best_multi:
					best_multi = downs
					best_multi_shot = "%s %d° %d px/s" % [head, angle, speed]
	print("== %s \"%s\" (%d single shots: %s)" % [stage_id, stage.name, trials, ", ".join(heads)])
	for i in n:
		var e: Dictionary = stage.enemies[i]
		print("   enemies[%d] %-7s at %s  hurt by %3d  knocked down by %3d  e.g. %s" % [
			i, e.type, e.pos, hits[i], knocks[i], example[i] if not example[i].is_empty() else "-"])
	print("   most knocked down by one arrow: %d (%s)" % [best_multi, best_multi_shot])


func _trial(stage: StageData, head: StringName, angle: float, speed: float) -> Array[Dictionary]:
	var root := Node2D.new()
	add_child(root)
	var enemies := StageBuilder.build(stage, root, Config.combat, Config.enemies)
	for enemy in enemies:
		enemy.active = false  # no return fire: this measures reach only
	for i in SETTLE_FRAMES:
		await get_tree().physics_frame
	var arrow := Arrow.new(Config.combat.arrow_mass, Config.combat.arrow_gravity_scale)
	arrow.set_arrowhead(Config.arrowheads.find(head))
	var velocity := Vector2.from_angle(deg_to_rad(-angle)) * speed
	arrow.position = stage.bow
	arrow.rotation = velocity.angle()
	arrow.linear_velocity = velocity
	root.add_child(arrow)
	for i in FLIGHT_FRAMES:
		await get_tree().physics_frame
	var out: Array[Dictionary] = []
	for enemy in enemies:
		out.append({"damage": enemy.health.max_health - enemy.health.health, "down": enemy.is_down})
	root.free()
	await get_tree().physics_frame
	return out
