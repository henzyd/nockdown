extends Node2D
## One playable stage, built from a stage file in data/stages/: drag back to
## aim, focus slows time, arrows shove and hurt enemies, archers shoot back
## (docs/GDD.md §3). When it ends, the result panel shows the stars
## (clear · no hits · trick shot) and offers the next stage or a retry.
# The player is a static PegFigureArt (not a body) standing on the perch; it turns
# its bow toward the aim while drawing. PLACEHOLDER: HUD is drawn in code until
# the UI screens land (docs/ROADMAP.md M1).

enum Outcome { PLAYING, CLEARED, DEFEATED }

const PAPER := Color("#F3ECDF")
const INK := Color("#1E2230")
const TEAL := Color("#17706E")
const BRASS := Color("#D9A441")

## Where the player's feet are, relative to the bow centre (`stage.bow`): the bow
## is held 60 px above the perch top (the perch is 160 px tall, tops at y 820).
const PLAYER_FEET_OFFSET := Vector2(-26, 60)
## The bow arm turns at most this far (radians) toward the aim.
const MAX_BOW_TURN := 0.9
## Flash tint when an enemy arrow hits the player.
const HURT_TINT := Color(1.6, 0.8, 0.75)

## Seconds (real time) between the stage ending and the result panel, so
## the last topple is seen.
const RESULT_DELAY_SEC := 0.9

## The stage the next reload opens (set from the result panel).
static var queued_stage_id := ""

## Stage to load; empty means the queued stage, else the first in data/stages/index.json.
@export var stage_id := ""

var stage: StageData
var player: PlayerHealth
var outcome := Outcome.PLAYING
var enemies: Array[PegEnemy] = []
var trick: TrickTracker
var quiver: Quiver
var arrowhead_bar: ArrowheadBar
var result: StageResult
var result_panel: ResultPanel
var player_art: PegFigureArt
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
	trick = TrickTracker.new(stage.trick)
	var loadout := stage.arrowheads if not stage.arrowheads.is_empty() else Config.arrowheads.default_loadout
	quiver = Quiver.new(loadout, Config.arrowheads)
	arrowhead_bar = ArrowheadBar.new(quiver)
	add_child(arrowhead_bar)
	enemies = StageBuilder.build(stage, self, Config.combat, Config.enemies)
	for enemy in enemies:
		enemy.knocked_down.connect(_on_enemy_down)
		enemy.hit_taken.connect(_on_enemy_hit)
	player_art = PegFigureArt.new("player")
	player_art.position = stage.bow + PLAYER_FEET_OFFSET
	player_art.z_index = -1  # behind the aim dots and the HUD drawn by this node
	add_child(player_art)
	Audio.play_music(&"music_workshop")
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
	_update_player_art()
	queue_redraw()


func _update_player_art() -> void:
	if player_art == null:
		return
	player_art.set_flash(_hurt_flash > 0.0, HURT_TINT)
	player_art.set_windup(1.0 if _drawing else 0.0)
	var turn := 0.0
	if _drawing:
		var v := ShotModel.launch_velocity(_drag_now - _drag_start, get_viewport_rect().size.x, Config.combat)
		if v != Vector2.ZERO:
			turn = clampf(v.angle(), -MAX_BOW_TURN, MAX_BOW_TURN)
	player_art.set_aim(turn)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var touch := event as InputEventScreenTouch
		if touch.pressed:
			if outcome != Outcome.PLAYING:
				return
			# Anywhere on screen starts a draw; on-screen buttons (arrowhead
			# selector, result panel) take their own touches first.
			_drawing = true
			Audio.play(&"draw")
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
	arrow.set_arrowhead(quiver.take())
	arrow.position = stage.bow
	arrow.rotation = velocity.angle()
	arrow.linear_velocity = velocity
	add_child(arrow)
	Audio.play(&"loose")
	_arrows_loosed += 1
	trick.arrow_loosed()


func _on_enemy_down(_enemy: PegEnemy) -> void:
	_enemies_down += 1
	trick.enemy_down()
	if _enemies_down == enemies.size() and outcome == Outcome.PLAYING:
		_end(Outcome.CLEARED)


func _on_enemy_hit(enemy: PegEnemy, zone: HitZones.Zone, _damage: float, arrowhead_id: StringName) -> void:
	var winding_up := enemy is ArcherEnemy and (enemy as ArcherEnemy).brain.state == ArcherBrain.State.WINDING_UP
	trick.enemy_hit(enemy.kind, zone, winding_up, arrowhead_id)


func _on_player_struck(arrow: Arrow) -> void:
	if outcome != Outcome.PLAYING:
		return
	Audio.play(&"player_hurt")
	Fx.splinters(self, arrow.tip_position(), arrow.last_velocity, TEAL)
	arrow.queue_free()
	_hurt_flash = 0.3
	player.take_hit(Config.enemies.enemy_arrow_damage)


func _end(ending: Outcome) -> void:
	if outcome != Outcome.PLAYING:
		return
	outcome = ending
	_drawing = false
	for enemy in enemies:
		enemy.active = false
	arrowhead_bar.visible = false
	if ending == Outcome.CLEARED:
		trick.stage_cleared()
	result = StageResult.new(stage_id, ending == Outcome.CLEARED, player.hits_taken, trick.done, _arrows_loosed)
	var first_stars := SaveService.progress.record(result)
	Audio.play(&"clear" if ending == Outcome.CLEARED else &"defeat")
	await get_tree().create_timer(RESULT_DELAY_SEC, true, false, true).timeout
	if not is_inside_tree():
		return
	result_panel = ResultPanel.new(result, str(stage.trick.get("text", "")), first_stars, stage.name, str(stage.meta.get("hint", "")))
	result_panel.next_requested.connect(_go_to.bind(next_stage_id()))
	result_panel.retry_requested.connect(_go_to.bind(stage_id))
	add_child(result_panel)


func _go_to(id: String) -> void:
	queued_stage_id = id
	get_tree().reload_current_scene()


func _draw() -> void:
	if stage == null:
		return
	var size := get_viewport_rect().size
	var bow := stage.bow
	if _drawing:
		var drag := _drag_now - _drag_start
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
	draw_string(font, Vector2(0, 52), status, HORIZONTAL_ALIGNMENT_CENTER, size.x, 26, INK)  # top centre: the top right holds the arrowhead row
	var hint := str(stage.meta.get("hint", "Drag back on the right side, release to loose"))
	draw_string(font, Vector2(32, 112), hint, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color(INK, 0.6))
