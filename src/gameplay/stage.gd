extends Node2D
## One playable level (a hand-made stage file in data/stages/, or a generated
## one): drag back to aim, focus slows time, arrows shove and hurt enemies,
## archers shoot back (docs/GDD.md §3). The player's build (gear, hero, arrows)
## and the level's difficulty shape every number (docs/PROGRESSION.md). When it
## ends, the result panel shows the stars and the coins earned.
# The player is a static PegFigureArt (not a body) standing on the perch; it turns
# its bow toward the aim while drawing. The pause button (PauseControl) sits in the
# top-right corner. PLACEHOLDER: the rest of the HUD is drawn in code (docs/ROADMAP.md M1).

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
## Seconds between the last enemy of a wave going down and the next wave arriving.
const WAVE_DELAY_SEC := 1.2
## Home leads here (the pause menu, the briefing and the result panel).
const HUB_SCENE := "res://src/ui/hub.tscn"

## The stage the next reload opens (set from the result panel).
static var queued_stage_id := ""
## Show the level briefing before play starts. Off in headless runs (tests, tools), which
## start playing at once, like SaveService keeps no file there.
static var show_briefing := DisplayServer.get_name() != "headless"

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
var briefing_screen: BriefingScreen
var pause_control: PauseControl
var player_art: PegFigureArt
## 1-based level number, the level's difficulty, the player's final stats and
## the combat and enemy tunables with both applied.
var level_number := 1
var difficulty: LevelDifficulty
var stats: PlayerStats
var tags := PackedStringArray()
var rating: Dictionary = {}
var _combat: CombatConfig
var _enemy_config: EnemyConfig
var _wave := 1
var _meter: FocusMeter
var _drawing := false
var _drag_start := Vector2.ZERO
var _drag_now := Vector2.ZERO
var _enemies_down := 0
var _arrows_loosed := 0
var _hurt_flash := 0.0
var _last_ticks := 0


func _ready() -> void:
	_last_ticks = Time.get_ticks_usec()
	stage_id = _pick_stage_id()
	stage = LevelCatalog.load_id(stage_id)
	var errors := StageValidator.validate(stage)
	if not errors.is_empty():
		push_error("Level '%s' is invalid:\n%s" % [stage_id, "\n".join(errors)])
		return
	level_number = maxi(1, LevelCatalog.level_for_id(stage_id))
	var build := SaveService.progress.build
	stats = build.stats()
	difficulty = DifficultyCurve.at(level_number, Config.progression, Config.enemies)
	_enemy_config = DifficultyCurve.boosted_config(difficulty, Config.enemies)
	_combat = _combat_for(stats)
	tags = LevelGenerator.tags_of(stage)
	_meter = FocusMeter.new(_combat)
	player = PlayerHealth.new(stats.max_health)
	player.defeated.connect(_end.bind(Outcome.DEFEATED))
	trick = TrickTracker.new(stage.trick)
	fill_quiver()
	enemies = StageBuilder.build(stage, self, _combat, _enemy_config, difficulty)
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
	pause_control = PauseControl.new("Level %d   ·   %s" % [level_number, stage.name])
	pause_control.resumed.connect(func() -> void: _last_ticks = Time.get_ticks_usec())
	pause_control.retry_requested.connect(_go_to.bind(stage_id))
	pause_control.home_requested.connect(go_home)
	add_child(pause_control)
	if show_briefing:
		_open_briefing()


func _exit_tree() -> void:
	Engine.time_scale = 1.0


## The arrows carried into this level and the selector showing them. A teaching stage's file
## names its own heads; otherwise Blunt plus the player's equipped specials. Called again when
## the briefing starts the level, so a loadout picked there is the one in the quiver.
func fill_quiver() -> void:
	var build := SaveService.progress.build
	var loadout: Array[StringName] = stage.arrowheads.duplicate()
	if loadout.is_empty():
		loadout = [&"blunt"]
		for id in build.equipped:
			if Config.arrowheads.has(id):
				loadout.append(id)
	for arg in OS.get_cmdline_user_args():  # dev: godot --path . -- --arrows=hook_line,tack,popper
		if arg.begins_with("--arrows="):
			loadout = [&"blunt"] as Array[StringName]
			for id in arg.trim_prefix("--arrows=").split(","):
				loadout.append(StringName(id))
	if arrowhead_bar != null:
		remove_child(arrowhead_bar)
		arrowhead_bar.queue_free()
	quiver = Quiver.new(loadout, Config.arrowheads, stats.special_extra_uses)
	arrowhead_bar = ArrowheadBar.new(quiver)
	add_child(arrowhead_bar)
	rating = PowerModel.rate(build, difficulty, tags)  # the counter bonus follows the loadout


## The briefing freezes the level while the player reads it (docs/PROGRESSION.md §5). If they
## buy something in its shop, the level is rebuilt so the new gear counts from the first shot;
## a new loadout only refills the quiver.
func _open_briefing() -> void:
	briefing_screen = BriefingScreen.new(SaveService.progress, stage, level_number, difficulty)
	briefing_screen.start_requested.connect(func() -> void:
		fill_quiver()
		_last_ticks = Time.get_ticks_usec())
	briefing_screen.build_changed.connect(_go_to.bind(stage_id))
	briefing_screen.home_requested.connect(go_home)
	add_child(briefing_screen)


## Combat tunables with the player's stats applied: faster arrows, a longer
## sight line, more focus (docs/PROGRESSION.md §2).
func _combat_for(s: PlayerStats) -> CombatConfig:
	var c := Config.combat.duplicate() as CombatConfig
	c.max_speed *= s.speed_mult
	c.preview_fraction = minf(0.9, c.preview_fraction * s.sight_mult)
	c.focus_capacity_sec *= s.focus_mult
	return c


func _pick_stage_id() -> String:
	if not stage_id.is_empty():
		return stage_id
	if not queued_stage_id.is_empty():
		return queued_stage_id
	for arg in OS.get_cmdline_user_args():  # dev: godot --path . -- --stage=w01_s002  or  --level=25
		if arg.begins_with("--stage="):
			return arg.trim_prefix("--stage=")
		if arg.begins_with("--level="):
			return LevelCatalog.id_for(maxi(1, int(arg.trim_prefix("--level="))))
	return LevelCatalog.id_for(1)


## The next level: the next hand-made stage, then generated levels forever.
func next_stage_id() -> String:
	return LevelCatalog.id_for(level_number + 1)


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
		var v := ShotModel.launch_velocity(_drag_now - _drag_start, get_viewport_rect().size.x, _combat)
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
	var velocity := ShotModel.launch_velocity(drag, get_viewport_rect().size.x, _combat)
	if velocity == Vector2.ZERO or outcome != Outcome.PLAYING:
		return
	var arrow := Arrow.new(_combat.arrow_mass, _combat.arrow_gravity_scale)
	arrow.set_arrowhead(quiver.take())
	arrow.mass *= stats.shove_mult  # the bow and hero make every arrow bite and shove harder
	arrow.bite *= stats.bite_mult
	add_child(arrow)
	arrow.launch(stage.bow, velocity)  # applies the head's speed, as the preview does
	Audio.play(&"loose")
	_arrows_loosed += 1
	trick.arrow_loosed()


func _on_enemy_down(_enemy: PegEnemy) -> void:
	_enemies_down += 1
	trick.enemy_down()
	if outcome != Outcome.PLAYING:
		return
	if _enemies_down == stage.enemies.size():
		_end(Outcome.CLEARED)
	elif _wave_is_down() and _wave < stage.wave_count():
		_spawn_next_wave()


func _wave_is_down() -> bool:
	for enemy in enemies:
		if not enemy.is_down:
			return false
	return true


## The next wave drops in a moment after the last of the one before falls, so
## the screen never holds more than the level's screen cap (docs/PROGRESSION.md §6).
func _spawn_next_wave() -> void:
	_wave += 1
	await get_tree().create_timer(WAVE_DELAY_SEC).timeout
	if not is_inside_tree() or outcome != Outcome.PLAYING:
		return
	var fresh := StageBuilder.spawn_wave(stage, self, _wave, _enemy_config, difficulty)
	enemies.append_array(fresh)
	for enemy in fresh:
		enemy.knocked_down.connect(_on_enemy_down)
		enemy.hit_taken.connect(_on_enemy_hit)
		enemy.modulate.a = 0.0
		create_tween().tween_property(enemy, "modulate:a", 1.0, 0.4)
	Audio.play(&"glint", 0.8)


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
	player.take_hit(_enemy_config.enemy_arrow_damage * stats.damage_taken_mult)


func _end(ending: Outcome) -> void:
	if outcome != Outcome.PLAYING:
		return
	outcome = ending
	_drawing = false
	for enemy in enemies:
		enemy.active = false
	arrowhead_bar.visible = false
	pause_control.visible = false
	if ending == Outcome.CLEARED:
		trick.stage_cleared()
	result = StageResult.new(stage_id, ending == Outcome.CLEARED, player.hits_taken, trick.done, _arrows_loosed)
	result.level = level_number
	var progress := SaveService.progress
	var was_cleared := progress.is_cleared(stage_id)
	result.coins = LevelRewards.coins(level_number, result.star_count(), not was_cleared, stats.coin_mult, Config.progression)
	var first_stars := progress.record(result)
	progress.build.earn(result.coins)
	var advice := ""
	if ending == Outcome.DEFEATED:
		advice = UpgradeAdvisor.hint(progress.build, difficulty, tags, progress.reached_level())
	Audio.play(&"clear" if ending == Outcome.CLEARED else &"defeat")
	await get_tree().create_timer(RESULT_DELAY_SEC, true, false, true).timeout
	if not is_inside_tree():
		return
	result_panel = ResultPanel.new(result, str(stage.trick.get("text", "")), first_stars, stage.name, str(stage.meta.get("hint", "")),
			advice, progress.build.coins)
	result_panel.next_requested.connect(_go_to.bind(next_stage_id()))
	result_panel.retry_requested.connect(_go_to.bind(stage_id))
	result_panel.home_requested.connect(go_home)
	result_panel.advice_provider = func() -> String: return UpgradeAdvisor.hint(progress.build, difficulty, tags, progress.reached_level())
	add_child(result_panel)


func _go_to(id: String) -> void:
	queued_stage_id = id
	get_tree().reload_current_scene()


## Back to the hub, whose Play opens the next level reached.
func go_home() -> void:
	queued_stage_id = ""
	get_tree().change_scene_to_file(HUB_SCENE)


func _draw() -> void:
	if stage == null:
		return
	var size := get_viewport_rect().size
	var bow := stage.bow
	if _drawing:
		var drag := _drag_now - _drag_start
		var head := quiver.current()
		var v := ShotModel.launch_velocity(drag, size.x, _combat) * (head.speed_multiplier if head else 1.0)
		var gravity: float = ProjectSettings.get_setting("physics/2d/default_gravity") * _combat.arrow_gravity_scale * (head.gravity_multiplier if head else 1.0)
		for p in ShotModel.preview_points(bow, v, gravity, _combat, head != null and head.preview_full):
			draw_circle(p, 7.0, PAPER)
			draw_arc(p, 7.0, 0.0, TAU, 12, INK, 2.0)
	_draw_hud(size)


func _draw_hud(size: Vector2) -> void:
	var font := ThemeDB.fallback_font
	draw_rect(Rect2(32, 32, 320, 14), Color(INK, 0.2))
	draw_rect(Rect2(32, 32, 320 * _meter.ratio(), 14), BRASS)
	draw_string(font, Vector2(32, 76), "Focus", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, INK)
	for i in player.pips_total():  # health pips: a part-heart still shows as a pip
		var c := Vector2(400 + i * 36, 40)
		draw_circle(c, 13.0, TEAL if i < player.pips_full() else Color(INK, 0.15))
		draw_arc(c, 13.0, 0.0, TAU, 20, INK, 2.0)
	var status := "Level %d · %s · knocked down %d / %d · arrows %d" % [level_number, stage.name, _enemies_down, stage.enemies.size(), _arrows_loosed]
	_draw_status(font, status, size)
	var hint := str(stage.meta.get("hint", "Drag back anywhere, release to loose"))
	draw_string(font, Vector2(32, 112), hint, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color(INK, 0.6))
	var power_line := "Power %d   ·   level threat %d   ·   %s" % [roundi(rating.power), roundi(rating.threat), PowerModel.label(rating.rating)]
	draw_string(font, Vector2(32, 144), power_line, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color(INK, 0.6))


## The status line, centred between the focus and health block (top left) and the arrowhead
## row and pause button (top right), shrunk to fit if the level's name is long.
func _draw_status(font: Font, status: String, size: Vector2) -> void:
	const LEFT := 520.0
	var right := size.x - PauseControl.MARGIN.x - UiTokens.TOUCH_MIN
	if arrowhead_bar != null and arrowhead_bar.visible:
		right = (arrowhead_bar.get_node("Row") as Control).get_global_rect().position.x
	var width := right - LEFT - 24.0
	var font_size := 26
	while font_size > 18 and font.get_string_size(status, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x > width:
		font_size -= 1
	draw_string(font, Vector2(LEFT, 52), status, HORIZONTAL_ALIGNMENT_CENTER, width, font_size, INK)
