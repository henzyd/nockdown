class_name HubScreen
extends Control
## The hub, the game's first screen (approved design: Screens board, "Hub"). Left, on night
## blue: the player's archer, the active hero and Change loadout. Right: the coin chip and
## settings, one big Play for the next level, the side modes (greyed out until M2) and the
## Gear, Heroes and Arrows tabs of the shop. Coins are a read-only chip, and the shop is one
## tap away but never pushed (CLAUDE.md fair-play rules). Words come from HubModel.

const STAGE_SCENE := "res://src/gameplay/stage.tscn"
const STAGE_SCRIPT := preload("res://src/gameplay/stage.gd")
const LEFT_WIDTH := 640.0
const MARGIN := 56.0
const FIGURE_SCALE := 2.4
const MODE_NOTE := Color("#C9C2B4")

## Dev runs (godot --path . -- --level=12) skip the hub once and open that level.
static var _dev_args_used := false

## False in tests: Play then only queues the level instead of changing scene.
var navigate := true
var progress: PlayerProgress
var coin_chip: CoinChip
var play_button: Button
var hero_label: Label
var next_label: Label
var kicker_label: Label
var mode_buttons: Array[Button] = []


func _init(p_progress: PlayerProgress = null) -> void:
	progress = p_progress if p_progress != null else SaveService.progress
	name = "Hub"
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_build()
	refresh()
	progress.changed.connect(refresh)


func _ready() -> void:
	Audio.play_music(&"music_workshop")
	if navigate and not _dev_args_used:
		_dev_args_used = true
		for arg in OS.get_cmdline_user_args():
			if arg.begins_with("--stage=") or arg.begins_with("--level="):
				get_tree().change_scene_to_file.call_deferred(STAGE_SCENE)  # the stage reads the arg
				return


func _exit_tree() -> void:
	if progress.changed.is_connected(refresh):
		progress.changed.disconnect(refresh)


func _build() -> void:
	var paper := ColorRect.new()
	paper.color = UiTokens.PAPER
	paper.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(paper)
	var row := HBoxContainer.new()
	row.set_anchors_preset(Control.PRESET_FULL_RECT)
	row.add_theme_constant_override("separation", 0)
	add_child(row)
	row.add_child(_archer_panel())
	var right := MarginContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for side in ["left", "right", "top", "bottom"]:
		right.add_theme_constant_override("margin_" + side, int(MARGIN))
	row.add_child(right)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 32)
	right.add_child(column)
	column.add_child(_top_row())
	column.add_child(_play_button())
	column.add_child(_mode_grid())
	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(spacer)
	column.add_child(_shop_row())


func _archer_panel() -> Control:
	var panel := PanelContainer.new()
	panel.name = "ArcherPanel"
	panel.custom_minimum_size.x = LEFT_WIDTH
	var night := UiStyle.box(UiTokens.NIGHT, UiTokens.NIGHT, 0, 0)
	night.content_margin_bottom = MARGIN
	panel.add_theme_stylebox_override("panel", night)
	var column := VBoxContainer.new()
	column.alignment = BoxContainer.ALIGNMENT_END
	column.add_theme_constant_override("separation", 16)
	panel.add_child(column)
	var stand := Control.new()
	stand.custom_minimum_size = Vector2(LEFT_WIDTH, 560)
	stand.draw.connect(func() -> void:  # the shadow the figure stands on
		stand.draw_set_transform(Vector2(LEFT_WIDTH / 2.0, 540), 0.0, Vector2(1.0, 0.16))
		stand.draw_circle(Vector2.ZERO, 190.0, UiTokens.NIGHT.darkened(0.35))
		stand.draw_set_transform(Vector2.ZERO))
	var figure := PegFigureArt.new("player")
	figure.position = Vector2(LEFT_WIDTH / 2.0, 540)
	figure.scale = Vector2.ONE * FIGURE_SCALE
	stand.add_child(figure)
	column.add_child(stand)
	hero_label = UiStyle.label("", UiTokens.TEXT_HEADING + 8, UiTokens.PAPER, true, 700)
	hero_label.name = "HeroLabel"
	column.add_child(hero_label)
	next_label = UiStyle.label("", UiTokens.TEXT_SMALL, Color(UiTokens.PAPER, 0.75))
	next_label.name = "NextLabel"
	column.add_child(next_label)
	var loadout := UiStyle.button("Change loadout", false)
	loadout.name = "LoadoutButton"
	loadout.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	loadout.custom_minimum_size.x = 380
	loadout.add_theme_font_size_override("font_size", UiTokens.TEXT_BODY)
	UiStyle.paint_button(loadout, UiTokens.NIGHT, UiTokens.BRASS, UiTokens.PAPER, 55)
	loadout.button_down.connect(Audio.ui_tap)
	loadout.pressed.connect(open_shop.bind(ShopScreen.Tab.ARROWS))
	column.add_child(loadout)
	return panel


func _top_row() -> Control:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_END
	row.add_theme_constant_override("separation", 20)
	coin_chip = CoinChip.new()
	coin_chip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(coin_chip)
	var settings := RoundIconButton.new(RoundIconButton.Icon.GEAR, "Settings")
	settings.name = "SettingsButton"
	settings.button_down.connect(Audio.ui_tap)
	settings.pressed.connect(open_settings)
	row.add_child(settings)
	return row


func _play_button() -> Control:
	play_button = Button.new()
	play_button.name = "PlayButton"
	play_button.focus_mode = Control.FOCUS_NONE
	play_button.custom_minimum_size.y = 300
	UiStyle.paint_button(play_button, UiTokens.RED, UiTokens.RED_DARK, UiTokens.PAPER_SOFT, 40)
	play_button.button_down.connect(Audio.ui_tap)
	play_button.pressed.connect(play)
	var column := VBoxContainer.new()
	column.set_anchors_preset(Control.PRESET_FULL_RECT)
	column.offset_left = 56
	column.offset_right = -56
	column.alignment = BoxContainer.ALIGNMENT_CENTER
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	play_button.add_child(column)
	kicker_label = UiStyle.label("", UiTokens.TEXT_BODY, UiTokens.PAPER_SOFT, false, 600)
	kicker_label.name = "Kicker"
	kicker_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	kicker_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	column.add_child(kicker_label)
	var big := UiStyle.label("Play", 132, UiTokens.PAPER_SOFT, true, 800)
	big.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	column.add_child(big)
	for label: Label in [kicker_label, big]:
		label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return play_button


func _mode_grid() -> Control:
	var grid := GridContainer.new()
	grid.name = "Modes"
	grid.columns = HubModel.SIDE_MODES.size()
	grid.add_theme_constant_override("h_separation", 20)
	for mode: Dictionary in HubModel.SIDE_MODES:
		var b := Button.new()
		b.name = "Mode_%s" % mode.id
		b.disabled = true  # PLACEHOLDER: side modes arrive in M2 (docs/ROADMAP.md)
		b.focus_mode = Control.FOCUS_NONE
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size.y = 190
		b.modulate.a = 0.6
		UiStyle.paint_button(b, UiTokens.INK, UiTokens.INK, UiTokens.PAPER, 28)
		var column := VBoxContainer.new()
		column.set_anchors_preset(Control.PRESET_FULL_RECT)
		column.offset_left = 28
		column.offset_right = -20
		column.alignment = BoxContainer.ALIGNMENT_CENTER
		column.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(column)
		var title := UiStyle.label(mode.name, UiTokens.TEXT_HEADING, UiTokens.PAPER, true, 700)
		var note := UiStyle.label(mode.note, UiTokens.TEXT_SMALL, MODE_NOTE)
		var soon := UiStyle.label(HubModel.COMING_SOON, UiTokens.TEXT_SMALL, UiTokens.BRASS, false, 700)
		for label: Label in [title, note, soon]:
			label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
			label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			label.mouse_filter = Control.MOUSE_FILTER_IGNORE
			column.add_child(label)
		grid.add_child(b)
		mode_buttons.append(b)
	return grid


func _shop_row() -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 20)
	for tab: ShopScreen.Tab in ShopScreen.TAB_NAMES:
		var b := UiStyle.button(ShopScreen.TAB_NAMES[tab], false)
		b.name = "%sButton" % ShopScreen.TAB_NAMES[tab]
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size.x = 0
		b.button_down.connect(Audio.ui_tap)
		b.pressed.connect(open_shop.bind(tab))
		row.add_child(b)
	return row


## Redraws the coins, the hero and the level Play opens.
func refresh() -> void:
	coin_chip.show_coins(progress.build.coins)
	hero_label.text = HubModel.hero_name(progress.build)
	var level := HubModel.next_level(progress)
	next_label.text = "Next up: level %d" % level
	kicker_label.text = HubModel.play_kicker(level, LevelCatalog.load_level(level).name)


## Queues the next level and, outside tests, opens it. Returns its id.
func play() -> String:
	var id := LevelCatalog.id_for(HubModel.next_level(progress))
	STAGE_SCRIPT.queued_stage_id = id
	if navigate:
		get_tree().change_scene_to_file(STAGE_SCENE)
	return id


func open_shop(tab: ShopScreen.Tab = ShopScreen.Tab.GEAR) -> ShopScreen:
	return ShopScreen.open(self, tab, progress)


func open_settings() -> SettingsScreen:
	var screen := SettingsScreen.new(progress)
	add_child(screen)
	return screen
