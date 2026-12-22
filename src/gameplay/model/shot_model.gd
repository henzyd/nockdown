class_name ShotModel
extends RefCounted
## Pure shot maths (no Nodes): drag vector -> launch velocity, and the
## sampled aim-preview arc. Drag back to shoot forward (docs/GDD.md §3.1).


## Returns the launch velocity for a drag from touch-down to the current
## finger position. Zero vector means "no shot" (drag too short).
static func launch_velocity(drag: Vector2, viewport_width: float, config: CombatConfig) -> Vector2:
	var length := drag.length()
	if length < config.min_drag_px:
		return Vector2.ZERO
	var full_power_px := viewport_width * config.full_power_drag_ratio
	var t := clampf((length - config.min_drag_px) / maxf(1.0, full_power_px - config.min_drag_px), 0.0, 1.0)
	var speed := lerpf(config.min_speed, config.max_speed, pow(t, config.power_exponent))
	return -drag.normalized() * speed


## Power as 0..1 for UI (bow bend, power ring).
static func power_ratio(drag: Vector2, viewport_width: float, config: CombatConfig) -> float:
	var v := launch_velocity(drag, viewport_width, config)
	if v == Vector2.ZERO:
		return 0.0
	return inverse_lerp(config.min_speed, config.max_speed, v.length())


## Position after t seconds of ballistic flight (y grows downward).
static func position_at(origin: Vector2, velocity: Vector2, gravity: float, t: float) -> Vector2:
	return origin + velocity * t + Vector2(0.0, 0.5 * gravity * t * t)


## Dots for the aim preview: only the first `preview_fraction` of the flight,
## or all of it when `full` (the Feather arrowhead), with three times the dots.
static func preview_points(origin: Vector2, velocity: Vector2, gravity: float, config: CombatConfig, full := false) -> PackedVector2Array:
	var points := PackedVector2Array()
	if velocity == Vector2.ZERO or config.preview_dots <= 0:
		return points
	var shown_sec := config.preview_flight_sec * (1.0 if full else config.preview_fraction)
	var dots := config.preview_dots * (3 if full else 1)
	for i in dots:
		var t := shown_sec * float(i + 1) / float(dots)
		points.append(position_at(origin, velocity, gravity, t))
	return points


## Launch velocity at a fixed `speed` that lands on `target` (for enemy
## shots). Picks the flatter arc unless `high_arc`. Returns Vector2.ZERO when
## the target is out of reach at that speed.
static func solve_launch(origin: Vector2, target: Vector2, speed: float, gravity: float, high_arc := false) -> Vector2:
	var dx := target.x - origin.x
	var rise := origin.y - target.y  # positive when the target is higher
	var distance := absf(dx)
	if distance < 0.001 or speed <= 0.0 or gravity <= 0.0:
		return Vector2.ZERO
	var s2 := speed * speed
	var root := s2 * s2 - gravity * (gravity * distance * distance + 2.0 * rise * s2)
	if root < 0.0:
		return Vector2.ZERO
	var tan_angle := (s2 + (sqrt(root) if high_arc else -sqrt(root))) / (gravity * distance)
	var angle := atan(tan_angle)
	return Vector2(signf(dx) * speed * cos(angle), -speed * sin(angle))
