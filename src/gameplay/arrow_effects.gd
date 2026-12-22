class_name ArrowEffects
extends RefCounted
## What a special arrowhead does when it lands, beyond the plain shove and
## damage the physics and PegEnemy already give (docs/ARROWHEADS.md). Called
## by Arrow once per body it hits, after the body's own hit handling.
##
## Enemy statuses go through `enemy.add_status(id, seconds)`; behaviours that
## move things use impulses, so knockdowns stay physical.


static func on_hit(arrow: Arrow, body: Node) -> void:
	var spec := arrow.spec
	if spec == null or arrow.from_enemy:
		return
	var enemy := body as PegEnemy
	match spec.behaviour:
		&"hook":
			# The hook bites and holds: the arrow stops shoving, the line does the work.
			arrow.add_collision_exception_with(body)
			arrow.linear_velocity = Vector2.ZERO
			_yank_toward(body, arrow.origin, spec.effect_power)
			if enemy:
				arrow.hooked = enemy
			Audio.play(&"hook_bite")
		&"cut":
			if body is Crate and (body as Crate).hits_to_break > 0:
				(body as Crate).break_now()
				Audio.play(&"saw_cut")
		&"magnet":
			if enemy and enemy.has_shield:
				_tear_shield(enemy, arrow)
			elif body is Crate and (body as Crate).hits_to_break <= 0:
				_pull_toward(body, arrow.origin, spec.effect_power)  # iron crates are dragged
				Audio.play(&"magnet_clang")
		&"burst":
			_burst(arrow, spec)
			return  # statuses go to everything in the ring, done there
		&"wrap":
			if enemy and enemy.linear_velocity.length() > 30.0:
				# A moving figure trips over its own wrapped legs.
				enemy.apply_impulse(Vector2(signf(enemy.linear_velocity.x) * 260.0 * enemy.mass, 0), Vector2(0, -60))
			Audio.play(&"bolas_wrap")
		&"heavy":
			if enemy:
				enemy.apply_central_impulse(Vector2(0, 420.0 * enemy.mass))
		&"lift":
			Audio.play(&"balloon_tie")
		&"pin":
			Audio.play(&"tack_pin")
	if enemy and not enemy.is_down:
		give_statuses(enemy, spec)
		if spec.behaviour == &"" and spec.id == &"ink":
			Audio.play(&"ink_splat")
			Fx.ink(enemy.get_parent(), enemy.to_global(Vector2(-6, -102)))


static func give_statuses(enemy: PegEnemy, spec: ArrowheadSpec) -> void:
	if not enemy.has_method(&"add_status"):
		return
	for id: StringName in spec.statuses:
		enemy.add_status(id, spec.statuses[id])


## Hook-line: the line snaps taut, so the target moves toward you at `speed`
## whatever the arrow's own shove did.
static func _yank_toward(body: Node, to: Vector2, speed: float) -> void:
	var rb := body as RigidBody2D
	if rb == null or rb.freeze:
		return
	var dir := (to - rb.global_position).normalized()
	rb.linear_velocity = (dir + Vector2(0, -0.6)).normalized() * speed  # lifted off its feet


static func _pull_toward(body: Node, to: Vector2, power: float) -> void:
	var rb := body as RigidBody2D
	if rb == null:
		return
	var dir := (to - rb.global_position).normalized()
	rb.apply_central_impulse((dir + Vector2(0, -0.35)).normalized() * power * rb.mass)


static func _tear_shield(enemy: PegEnemy, arrow: Arrow) -> void:
	enemy.has_shield = false
	if enemy.has_method(&"add_status"):
		enemy.add_status(&"disarmed", 0.0)
	Audio.play(&"magnet_clang")
	# The shield flies off toward where the arrow came from.
	var shield := LooseShield.new()
	shield.position = enemy.to_global(Vector2(-20, -46))
	shield.linear_velocity = (arrow.origin - shield.position).normalized() * 520.0 + Vector2(0, -260)
	enemy.get_parent().add_child(shield)


static func _burst(arrow: Arrow, spec: ArrowheadSpec) -> void:
	var at := arrow.tip_position()
	Audio.play(&"popper_pop")
	Fx.confetti(arrow.get_parent(), at, spec.effect_radius)
	for node in arrow.get_parent().get_children():
		var rb := node as RigidBody2D
		if rb == null or rb == arrow or rb is Arrow:
			continue
		var offset := rb.global_position - at
		var dist := offset.length()
		if dist > spec.effect_radius:
			continue
		var falloff := 1.0 - dist / spec.effect_radius
		rb.apply_central_impulse((offset.normalized() + Vector2(0, -0.4)).normalized() * spec.effect_power * falloff * rb.mass)
		if rb is PegEnemy and not (rb as PegEnemy).is_down:
			give_statuses(rb as PegEnemy, spec)
