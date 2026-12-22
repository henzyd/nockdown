extends Node2D
## Greybox sandbox for the core feel: drag back to aim, focus slows time,
## arrows shove crates and peg enemies off the stage (docs/GDD.md §3).
# PLACEHOLDER: hand-placed layout built in code; real stages will be data
# files (docs/ROADMAP.md M1).

const PAPER := Color("#F3ECDF")
const INK := Color("#1E2230")
const MAPLE := Color("#C98A4B")
const WALNUT := Color("#6B4226")
const TEAL := Color("#17706E")
const BRASS := Color("#D9A441")
const FLOOR_Y := 980.0
const FALL_Y := 1150.0
const BOW_ORIGIN := Vector2(300, 760)

var _meter: FocusMeter
var _drawing := false
var _drag_start := Vector2.ZERO
var _drag_now := Vector2.ZERO
var _enemies_total := 0
var _enemies_down := 0
var _arrows_loosed := 0
var _last_ticks := 0


func _ready() -> void:
	_meter = FocusMeter.new(Config.combat)
	_last_ticks = Time.get_ticks_usec()
	_build_stage()


func _exit_tree() -> void:
	Engine.time_scale = 1.0


func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	var real_dt := float(now - _last_ticks) / 1_000_000.0
	_last_ticks = now
	Engine.time_scale = _meter.tick(real_dt, _drawing)
	queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var touch := event as InputEventScreenTouch
		if touch.pressed:
			if _enemies_down == _enemies_total:
				get_tree().reload_current_scene()
				return
			if touch.position.x > get_viewport_rect().size.x / 3.0:
				_drawing = true
				_drag_start = touch.position
				_drag_now = touch.position
		elif _drawing:
			_drawing = false
			_loose(_drag_now - _drag_start)
	elif event is InputEventScreenDrag and _drawing:
		_drag_now = (event as InputEventScreenDrag).position


func _loose(drag: Vector2) -> void:
	var velocity := ShotModel.launch_velocity(drag, get_viewport_rect().size.x, Config.combat)
	if velocity == Vector2.ZERO:
		return
	var arrow := Arrow.new(Config.combat.arrow_mass, Config.combat.arrow_gravity_scale)
	arrow.position = BOW_ORIGIN
	arrow.rotation = velocity.angle()
	arrow.linear_velocity = velocity
	add_child(arrow)
	_arrows_loosed += 1


func _build_stage() -> void:
	_add_static(Rect2(-200, FLOOR_Y, 2320, 60))  # tabletop
	_add_static(Rect2(200, 820, 180, 160))  # player's perch
	_add_static(Rect2(1560, 640, 300, 24))  # high shelf, right
	# A crate tower with a peg on top.
	_add_crate(Vector2(1180, FLOOR_Y - 45))
	_add_crate(Vector2(1180, FLOOR_Y - 135))
	_add_enemy(Vector2(1180, FLOOR_Y - 236))
	# A peg on the high shelf, near its edge.
	_add_enemy(Vector2(1640, 640 - 58))
	# A peg on the floor behind a sturdy (unbreakable) crate.
	_add_crate(Vector2(1420, FLOOR_Y - 45), 0)
	_add_enemy(Vector2(1520, FLOOR_Y - 58))


func _add_static(rect: Rect2) -> void:
	var body := StaticBody2D.new()
	var shape := RectangleShape2D.new()
	shape.size = rect.size
	var col := CollisionShape2D.new()
	col.shape = shape
	col.position = rect.size / 2.0
	body.position = rect.position
	body.add_child(col)
	add_child(body)


func _add_crate(pos: Vector2, hits_to_break := -1) -> void:
	var hits := Config.combat.crate_hits_to_break if hits_to_break < 0 else hits_to_break
	var crate := Crate.new(Vector2(110, 90), 2.0, hits)
	crate.position = pos
	add_child(crate)


func _add_enemy(pos: Vector2) -> void:
	var enemy := PegEnemy.new(FALL_Y)
	enemy.position = pos
	enemy.knocked_down.connect(_on_enemy_down)
	add_child(enemy)
	_enemies_total += 1


func _on_enemy_down(_enemy: PegEnemy) -> void:
	_enemies_down += 1


func _draw() -> void:
	var size := get_viewport_rect().size
	draw_rect(Rect2(-200, FLOOR_Y, size.x + 400, 60), MAPLE)
	draw_rect(Rect2(200, 820, 180, 160), MAPLE)
	draw_rect(Rect2(200, 820, 180, 160), WALNUT, false, 4.0)
	draw_rect(Rect2(1560, 640, 300, 24), WALNUT)
	# Player peg (static stand-in).
	draw_circle(BOW_ORIGIN + Vector2(-30, -40), 20.0, Color("#E8C49A"))
	draw_rect(Rect2(BOW_ORIGIN + Vector2(-52, -18), Vector2(44, 78)), TEAL)
	draw_arc(BOW_ORIGIN, 46.0, -1.2, 1.2, 16, WALNUT, 6.0)
	if _drawing:
		var drag := _drag_now - _drag_start
		draw_line(_drag_start, _drag_now, Color(INK, 0.35), 4.0)
		var v := ShotModel.launch_velocity(drag, size.x, Config.combat)
		var gravity: float = ProjectSettings.get_setting("physics/2d/default_gravity") * Config.combat.arrow_gravity_scale
		for p in ShotModel.preview_points(BOW_ORIGIN, v, gravity, Config.combat):
			draw_circle(p, 7.0, PAPER)
			draw_arc(p, 7.0, 0.0, TAU, 12, INK, 2.0)
	_draw_hud(size)


func _draw_hud(size: Vector2) -> void:
	var font := ThemeDB.fallback_font
	draw_rect(Rect2(32, 32, 320, 14), Color(INK, 0.2))
	draw_rect(Rect2(32, 32, 320 * _meter.ratio(), 14), BRASS)
	draw_string(font, Vector2(32, 76), "Focus", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, INK)
	var status := "Knocked down %d / %d   ·   arrows %d" % [_enemies_down, _enemies_total, _arrows_loosed]
	draw_string(font, Vector2(size.x - 620, 52), status, HORIZONTAL_ALIGNMENT_RIGHT, 580, 26, INK)
	if _enemies_down == _enemies_total and _enemies_total > 0:
		draw_string(font, Vector2(0, 300), "Stage clear! Tap to reset", HORIZONTAL_ALIGNMENT_CENTER, size.x, 64, INK)
	draw_string(font, Vector2(32, size.y - 24), "Greybox sandbox: drag back on the right side, release to loose", HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color(INK, 0.6))
