class_name BriefingScreen
extends CanvasLayer
## Shown before a level starts, with the level frozen behind it. Left: the level number,
## Power against Threat and the rating, who is in it, what the carried arrows add, and the
## best next upgrade (LevelBriefing has the words). Right: the loadout picker, where the
## player chooses the three specials to carry (LoadoutPicker). It predicts, it never
## blocks: Start is always there. The Shop is one tap away; if the build changed there,
## `build_changed` fires so the level can be rebuilt with the new stats. A loadout change
## alone needs no rebuild: the stage refills its quiver from the build on Start.

signal start_requested
signal build_changed
signal home_requested

const LEFT_WIDTH := 860.0
const BAR_WIDTH := 640.0
const BAR_HEIGHT := 30.0
const RATING_FILL := {
	PowerModel.Rating.EASY: UiTokens.TEAL, PowerModel.Rating.FAIR: UiTokens.BRASS,
	PowerModel.Rating.HARD: UiTokens.MAPLE, PowerModel.Rating.WALL: UiTokens.RED,
}
const RATING_TEXT := {
	PowerModel.Rating.EASY: UiTokens.PAPER_SOFT, PowerModel.Rating.FAIR: UiTokens.INK,
	PowerModel.Rating.HARD: UiTokens.INK, PowerModel.Rating.WALL: UiTokens.PAPER_SOFT,
}

var progress: PlayerProgress
var briefing: LevelBriefing
var coin_chip: CoinChip
var picker: LoadoutPicker
var _stage: StageData
var _level := 1
var _difficulty: LevelDifficulty
var _content: VBoxContainer
var _paused_tree := false


func _init(p_progress: PlayerProgress, p_stage: StageData, p_level: int, p_difficulty: LevelDifficulty) -> void:
	progress = p_progress
	_stage = p_stage
	_level = p_level
	_difficulty = p_difficulty
	layer = 8
	process_mode = Node.PROCESS_MODE_ALWAYS  # the level behind it is paused; this is not
	_build()
	refresh()


func _ready() -> void:
	# Freeze the level while the player reads. Start (or leaving the tree) unfreezes it.
	get_tree().paused = true
	_paused_tree = true


func _exit_tree() -> void:
	if _paused_tree and get_tree() != null:
		get_tree().paused = false
		_paused_tree = false


func _build() -> void:
	var scrim := ColorRect.new()
	scrim.color = UiTokens.SCRIM
	scrim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(scrim)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var card := PanelContainer.new()
	var box := UiStyle.box(UiTokens.PAPER_SOFT, UiTokens.WALNUT, 28, 6)
	box.set_content_margin_all(40)
	card.add_theme_stylebox_override("panel", box)
	center.add_child(card)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 24)
	card.add_child(column)
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", 48)
	column.add_child(columns)
	_content = VBoxContainer.new()
	_content.custom_minimum_size.x = LEFT_WIDTH
	_content.add_theme_constant_override("separation", 14)
	columns.add_child(_content)
	picker = LoadoutPicker.new(progress, LevelGenerator.tags_of(_stage), _stage.arrowheads)
	picker.loadout_changed.connect(refresh)  # safe: the picker is not in _content
	picker.shop_requested.connect(open_shop.bind(ShopScreen.Tab.ARROWS))
	columns.add_child(picker)
	column.add_child(_buttons())


## Redraws everything from the player's current build.
func refresh() -> void:
	briefing = LevelBriefing.compose(progress.build, _level, _stage, _difficulty, progress.reached_level())
	for child in _content.get_children():
		_content.remove_child(child)
		child.free()  # safe: none of these emits while the briefing redraws
	_content.add_child(_title_row())
	_content.add_child(_rating_row())
	_content.add_child(_power_bars())
	_content.add_child(_line("Against: %s   ·   %s" % [briefing.enemies_line(), briefing.waves_line()], "EnemiesLine", UiTokens.INK, UiTokens.TEXT_BODY))
	# Which carried arrow counters what, and which left at home would help, is on the
	# picker's tiles (the teal ticks); here is just what the carried ones add.
	if _stage.arrowheads.is_empty():  # a teaching level carries its own arrows, not the loadout
		_content.add_child(_line(briefing.counter_line(), "CounterLine", UiTokens.INK_SOFT, UiTokens.TEXT_SMALL))
	if not briefing.advice_line().is_empty():
		_content.add_child(_line(briefing.advice_line(), "AdviceLine", UiTokens.INK, UiTokens.TEXT_BODY))


func _title_row() -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 24)
	var title := UiStyle.label(briefing.headline(), UiTokens.TEXT_TITLE - 12, UiTokens.INK, true, 800)
	title.name = "Headline"
	row.add_child(title)
	var name_label := UiStyle.label(briefing.level_name, UiTokens.TEXT_BODY, UiTokens.INK_SOFT)
	name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	name_label.size_flags_vertical = Control.SIZE_SHRINK_END
	row.add_child(name_label)
	coin_chip = CoinChip.new()
	coin_chip.show_coins(briefing.coins)
	row.add_child(coin_chip)
	return row


func _rating_row() -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 24)
	var pill := PanelContainer.new()
	pill.name = "RatingPill"
	var pill_box := UiStyle.box(RATING_FILL[briefing.rating], UiTokens.INK, 28, 3)
	pill_box.content_margin_top = 8
	pill_box.content_margin_bottom = 8
	pill.add_theme_stylebox_override("panel", pill_box)
	pill.add_child(UiStyle.label(briefing.rating_label(), UiTokens.TEXT_HEADING, RATING_TEXT[briefing.rating], true, 800))
	row.add_child(pill)
	var verdict := _line(briefing.verdict(), "Verdict", UiTokens.INK, UiTokens.TEXT_BODY)
	verdict.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	verdict.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	row.add_child(verdict)
	return row


## Two bars on one scale: yours (teal) against the level's (red).
func _power_bars() -> Control:
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 8)
	var top := maxf(briefing.power, briefing.threat) * 1.05
	column.add_child(_bar("Power %d" % roundi(briefing.power), briefing.power / maxf(top, 1.0), UiTokens.TEAL, "PowerBar"))
	column.add_child(_bar("Threat %d" % roundi(briefing.threat), briefing.threat / maxf(top, 1.0), UiTokens.RED, "ThreatBar"))
	return column


func _bar(text: String, fraction: float, color: Color, bar_name: String) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 20)
	var label := UiStyle.label(text, UiTokens.TEXT_BODY, UiTokens.INK, false, 700)
	label.custom_minimum_size.x = 190
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	row.add_child(label)
	var track := Control.new()
	track.name = bar_name
	track.custom_minimum_size = Vector2(BAR_WIDTH, BAR_HEIGHT)
	var back := ColorRect.new()
	back.color = Color(UiTokens.INK, 0.12)
	back.size = Vector2(BAR_WIDTH, BAR_HEIGHT)
	track.add_child(back)
	var fill := ColorRect.new()
	fill.color = color
	fill.size = Vector2(BAR_WIDTH * clampf(fraction, 0.0, 1.0), BAR_HEIGHT)
	track.add_child(fill)
	row.add_child(track)
	return row


func _line(text: String, line_name: String, color: Color, size: int) -> Label:
	var l := UiStyle.label(text, size, color)
	l.name = line_name
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l


func _buttons() -> Control:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 32)
	var home := UiStyle.button("Home", false)
	home.name = "HomeButton"
	home.button_down.connect(Audio.ui_tap)
	home.pressed.connect(func() -> void: home_requested.emit())
	row.add_child(home)
	var shop := UiStyle.button("Shop", false)
	shop.name = "ShopButton"
	shop.button_down.connect(Audio.ui_tap)
	shop.pressed.connect(open_shop)
	row.add_child(shop)
	var go := UiStyle.button("Start", true)
	go.name = "StartButton"
	go.button_down.connect(Audio.ui_tap)
	go.pressed.connect(start)
	row.add_child(go)
	return row


func open_shop(tab := ShopScreen.Tab.GEAR) -> ShopScreen:
	var shop := ShopScreen.open(self, tab, progress)
	shop.closed.connect(_on_shop_closed)
	return shop


func _on_shop_closed(changed: bool) -> void:
	if changed:
		build_changed.emit()  # the level was built with the old stats: the stage rebuilds it
	else:
		refresh()
		picker.refresh()


## Unfreezes the level and goes away.
func start() -> void:
	if _paused_tree:
		get_tree().paused = false
		_paused_tree = false
	start_requested.emit()
	queue_free()
