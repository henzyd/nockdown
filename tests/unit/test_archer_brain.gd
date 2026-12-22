extends GutTest
## ArcherBrain timing: wait, glint, wind-up, shoot, cool down.

var config: EnemyConfig


func before_each() -> void:
	config = EnemyConfig.new()
	config.archer_first_shot_sec = 1.0
	config.archer_windup_sec = 0.6
	config.archer_cooldown_sec = 2.0


func _run(brain: ArcherBrain, seconds: float, can_act := true) -> Array:
	var events := []
	var steps := int(round(seconds / 0.05))
	for i in steps:
		var e := brain.tick(0.05, can_act)
		if e != ArcherBrain.Event.NONE:
			events.append(e)
	return events


func test_glints_before_every_shot() -> void:
	var brain := ArcherBrain.new(config)
	assert_eq(_run(brain, 0.9), [])
	assert_eq(_run(brain, 0.2), [ArcherBrain.Event.GLINT])
	assert_eq(_run(brain, 0.6), [ArcherBrain.Event.SHOOT])


func test_cooldown_between_shots() -> void:
	var brain := ArcherBrain.new(config)
	_run(brain, 1.7)  # first shot done
	assert_eq(_run(brain, 1.9), [])
	assert_eq(_run(brain, 0.2), [ArcherBrain.Event.GLINT])


func test_stun_cancels_the_windup() -> void:
	var brain := ArcherBrain.new(config)
	_run(brain, 1.3)  # mid wind-up
	assert_gt(brain.windup_ratio(), 0.0)
	assert_eq(_run(brain, 2.0, false), [], "no shot while stunned")
	assert_eq(brain.windup_ratio(), 0.0)
	assert_eq(_run(brain, 1.0), [ArcherBrain.Event.GLINT], "a fresh glint before the next shot")
