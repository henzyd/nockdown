class_name ResultPanel
extends CanvasLayer
## End-of-stage panel: title, three stars with what each is for, a "New!"
## mark on first-earned stars, the attempt's numbers and the next step.
## Defeat shows no stars and only "Try again": no ads, no fees
## (CLAUDE.md fair-play rules).

signal next_requested
signal retry_requested

const STAR_LABELS := ["Clear the stage", "Take no hits"]

var result: StageResult
var trick_text := ""
## Shown on defeat: the stage's hint.
var tip := ""
var first_stars: Array[bool] = [false, false, false]
var stars: Array[StarIcon] = []
var _card: PanelContainer


func _init(p_result: StageResult, p_trick_text: String, p_first_stars: Array[bool], stage_name: String, p_tip := "") -> void:
	result = p_result
	trick_text = p_trick_text
	tip = p_tip
	first_stars = p_first_stars
	layer = 10
	_build(stage_name)


func _ready() -> void:
	_animate_in()


func _build(stage_name: String) -> void:
	var scrim := ColorRect.new()
	scrim.color = UiTokens.SCRIM
	scrim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(scrim)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	_card = PanelContainer.new()
	_card.custom_minimum_size = Vector2(980, 0)
	var card_box := UiStyle.box(UiTokens.PAPER_SOFT, UiTokens.WALNUT, 28, 6)
	card_box.set_content_margin_all(48)
	_card.add_theme_stylebox_override("panel", card_box)
	center.add_child(_card)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 20)
	_card.add_child(column)

	var title := "Stage clear!" if result.cleared else "Knocked out"
	column.add_child(UiStyle.label(title, UiTokens.TEXT_TITLE, UiTokens.INK if result.cleared else UiTokens.RED, true, 800))
	column.add_child(UiStyle.label(stage_name, UiTokens.TEXT_BODY, UiTokens.INK_SOFT))
	if result.cleared:
		column.add_child(_star_row())
	elif not tip.is_empty():
		var tip_label := UiStyle.label("Tip: " + tip, UiTokens.TEXT_BODY, UiTokens.INK)
		tip_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		column.add_child(tip_label)
	var stats := "Arrows %d   ·   Hits taken %d" % [result.arrows, result.hits_taken]
	column.add_child(UiStyle.label(stats, UiTokens.TEXT_BODY, UiTokens.INK_SOFT))
	column.add_child(_buttons())


func _star_row() -> Control:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 36)
	var earned := result.stars()
	var captions: Array[String] = [STAR_LABELS[0], STAR_LABELS[1], trick_text]
	for i in 3:
		var cell := VBoxContainer.new()
		cell.custom_minimum_size = Vector2(260, 0)
		cell.add_theme_constant_override("separation", 8)
		var icon := StarIcon.new(earned[i], 130.0)
		icon.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		stars.append(icon)
		cell.add_child(icon)
		var caption := UiStyle.label(captions[i], UiTokens.TEXT_SMALL, UiTokens.INK if earned[i] else UiTokens.INK_SOFT)
		caption.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		cell.add_child(caption)
		var tag := UiStyle.label("New!" if first_stars[i] else " ", UiTokens.TEXT_SMALL, UiTokens.RED, true, 800)
		cell.add_child(tag)
		row.add_child(cell)
	return row


func _buttons() -> Control:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 32)
	var retry := UiStyle.button("Try again" if not result.cleared else "Replay", not result.cleared)
	retry.name = "RetryButton"
	retry.button_down.connect(Audio.ui_tap)
	retry.pressed.connect(func() -> void: retry_requested.emit())
	row.add_child(retry)
	if result.cleared:
		var next := UiStyle.button("Next stage", true)
		next.name = "NextButton"
		next.button_down.connect(Audio.ui_tap)
		next.pressed.connect(func() -> void: next_requested.emit())
		row.add_child(next)
	return row


func _animate_in() -> void:
	_card.modulate.a = 0.0
	await get_tree().process_frame  # let the containers lay the card out first
	_card.pivot_offset = _card.size / 2.0
	_card.scale = Vector2(0.9, 0.9)
	var tween := create_tween().set_ignore_time_scale(true)
	tween.tween_property(_card, "modulate:a", 1.0, 0.18)
	tween.parallel().tween_property(_card, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var pitch := 1.0
	for icon in stars:
		if icon.earned:
			icon.scale = Vector2.ZERO
			tween.tween_callback(Audio.play.bind(&"star", pitch))
			tween.tween_property(icon, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			pitch += 0.12
	if result.cleared:
		tween.tween_callback(Audio.play.bind(&"applause"))
