extends Node2D
## One playable stage, built from a stage file in data/stages/: drag back to
## aim, focus slows time, arrows shove and hurt enemies, archers shoot back
## (docs/GDD.md §3). Clear → tap for the next stage; defeat → tap to retry.
# PLACEHOLDER: the player is a drawing, not a body; HUD is drawn in code until
# the UI screens land (docs/ROADMAP.md M1).

enum Outcome { PLAYING, CLEARED, DEFEATED }

const PAPER := Color("#F3ECDF")
const INK := Color("#1E2230")
const RED := Color("#C8401F")
const WALNUT := Color("#6B4226")
const TEAL := Color("#17706E")
const BRASS := Color("#D9A441")

## The stage the next reload opens (set when a stage is cleared).
static var queued_stage_id := ""

## Stage to load; empty means the queued stage, else the first in data/stages/index.json.
@export var stage_id := ""

var stage: StageData
var player: PlayerHealth
var outcome := Outcome.PLAYING
var enemies: Array[PegEnemy] = []
var _meter: FocusMeter
var _drawing := false
var _drag_start := Vector2.ZERO
var _drag_now := Vector2.ZERO
var _enemies_down := 0
var _arrows_loosed := 0
var _hurt_flash := 0.0
var _last_ticks := 0


func _ready() -> void:
	_meter = FocusMeter.new(Config.combat)
	_last_ticks = Time.get_ticks_usec()
	player = PlayerHealth.new(Config.enemies.player_health)
	player.defeated.connect(_end.bind(Outcome.DEFEATED))
	stage_id = _pick_stage_id()
	stage = StageCatalog.load_stage(stage_id)
	var errors := StageValidator.validate(stage)
	if not errors.is_empty():
		push_error("Stage '%s' is invalid:\n%s" % [stage_id, "\n".join(errors)])
		return
	enemies = StageBuilder.build(stage, self, Config.combat, Config.enemies)
	for enemy in enemies:
		enemy.knocked_down.connect(_on_enemy_down)
	var hurtbox := PlayerHurtbox.new(stage.bow)
	hurtbox.struck.connect(_on_player_struck)
	add_child(hurtbox)


func _exit_tree() -> void:
	Engine.time_scale = 1.0


func _pick_stage_id() -> String:
	if not stage_id.is_empty():
		return stage_id
	if not queued_stage_id.is_empty():
		return queued_stage_id
	for arg in OS.get_cmdline_user_args():  # dev: godot --path . -- --stage=w01_s002
		if arg.begins_with("--stage="):
			return arg.trim_prefix("--stage=")
	var ids := StageCatalog.stage_ids()
	return ids[0] if not ids.is_empty() else ""


## The stage after this one in the index, wrapping to the first.
func next_stage_id() -> String:
	var ids := StageCatalog.stage_ids()
	var i := ids.find(stage_id)
	return ids[(i + 1) % ids.size()] if i >= 0 and not ids.is_empty() else stage_id


func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()
	var real_dt := float(now - _last_ticks) / 1_000_000.0
	_last_ticks = now
	_hurt_flash = maxf(0.0, _hurt_flash - real_dt)
	Engine.time_scale = _meter.tick(real_dt, _drawing)
	queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var touch := event as InputEventScreenTouch
		if touch.pressed:
			if outcome != Outcome.PLAYING:
				queued_stage_id = next_stage_id() if outcome == Outcome.CLEARED else stage_id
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
	if velocity == Vector2.ZERO or outcome != Outcome.PLAYING:
		return
	var arrow := Arrow.new(Config.combat.arrow_mass, Config.combat.arrow_gravity_scale)
	arrow.position = stage.bow
	arrow.rotation = velocity.angle()
	arrow.linear_velocity = velocity
	add_child(arrow)
	_arrows_loosed += 1


func _on_enemy_down(_enemy: PegEnemy) -> void:
	_enemies_down += 1
	if _enemies_down == enemies.size() and outcome == Outcome.PLAYING:
		_end(Outcome.CLEARED)


func _on_player_struck(arrow: Arrow) -> void:
	if outcome != Outcome.PLAYING:
		return
	arrow.queue_free()
	_hurt_flash = 0.3
	player.take_hit(Config.enemies.enemy_arrow_damage)


func _end(result: Outcome) -> void:
	if outcome != Outcome.PLAYING:
		return
	outcome = result
	_drawing = false
	for enemy in enemies:
		enemy.active = false


func _draw() -> void:
	if stage == null:
		return
	var size := get_viewport_rect().size
	var bow := stage.bow
	# Player peg (static stand-in).
	var body_color := TEAL.lerp(RED, 0.6) if _hurt_flash > 0.0 else TEAL
	draw_circle(bow + Vector2(-30, -40), 20.0, Color("#E8C49A"))
	draw_rect(Rect2(bow + Vector2(-52, -18), Vector2(44, 78)), body_color)
	draw_arc(bow, 46.0, -1.2, 1.2, 16, WALNUT, 6.0)
	if _drawing:
		var drag := _drag_now - _drag_start
		draw_line(_drag_start, _drag_now, Color(INK, 0.35), 4.0)
		var v := ShotModel.launch_velocity(drag, size.x, Config.combat)
		var gravity: float = ProjectSettings.get_setting("physics/2d/default_gravity") * Config.combat.arrow_gravity_scale
		for p in ShotModel.preview_points(bow, v, gravity, Config.combat):
			draw_circle(p, 7.0, PAPER)
			draw_arc(p, 7.0, 0.0, TAU, 12, INK, 2.0)
	_draw_hud(size)


func _draw_hud(size: Vector2) -> void:
	var font := ThemeDB.fallback_font
	draw_rect(Rect2(32, 32, 320, 14), Color(INK, 0.2))
	draw_rect(Rect2(32, 32, 320 * _meter.ratio(), 14), BRASS)
	draw_string(font, Vector2(32, 76), "Focus", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, INK)
	for i in player.max_health:  # health pips
		var c := Vector2(400 + i * 36, 40)
		draw_circle(c, 13.0, TEAL if i < player.health else Color(INK, 0.15))
		draw_arc(c, 13.0, 0.0, TAU, 20, INK, 2.0)
	var status := "%s   ·   knocked down %d / %d   ·   arrows %d" % [stage.name, _enemies_down, enemies.size(), _arrows_loosed]
	draw_string(font, Vector2(size.x - 820, 52), status, HORIZONTAL_ALIGNMENT_RIGHT, 780, 26, INK)
	match outcome:
		Outcome.CLEARED:
			draw_string(font, Vector2(0, 300), "Stage clear! Tap for the next stage", HORIZONTAL_ALIGNMENT_CENTER, size.x, 64, INK)
		Outcome.DEFEATED:
			draw_string(font, Vector2(0, 300), "Knocked out. Tap to try again", HORIZONTAL_ALIGNMENT_CENTER, size.x, 64, RED)
	var hint := str(stage.meta.get("hint", "Drag back on the right side, release to loose"))
	draw_string(font, Vector2(32, size.y - 24), hint, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, Color(INK, 0.6))
