class_name ResultPanel
extends CanvasLayer
## End-of-level panel: title, three stars with what each is for, a "New!"
## mark on first-earned stars, the attempt's numbers and the next step.
## Defeat shows no stars and only "Try again": no ads, no fees
## (CLAUDE.md fair-play rules).

signal next_requested
signal retry_requested
signal home_requested

const STAR_LABELS := ["Clear the level", "Take no hits"]
## Up to four buttons (Home, Try again, Shop, Next level) share one row.
const BUTTON_WIDTH := 280.0
const HOME_WIDTH := 220.0

var result: StageResult
var trick_text := ""
## Shown on defeat: the stage's hint.
var tip := ""
## Defeat: the best next purchase (UpgradeAdvisor.hint), or empty.
var advice := ""
## Coins in the wallet after this attempt.
var wallet := 0
## Called after the shop closes to refresh the advice line (UpgradeAdvisor.hint).
var advice_provider: Callable
var first_stars: Array[bool] = [false, false, false]
var stars: Array[StarIcon] = []
var _card: PanelContainer
var _wallet_label: Label
var _advice_label: Label


func _init(p_result: StageResult, p_trick_text: String, p_first_stars: Array[bool], stage_name: String, p_tip := "",
		p_advice := "", p_wallet := 0) -> void:
	result = p_result
	advice = p_advice
	wallet = p_wallet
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

	var title := "Level clear!" if result.cleared else "Knocked out"
	column.add_child(UiStyle.label(title, UiTokens.TEXT_TITLE, UiTokens.INK if result.cleared else UiTokens.RED, true, 800))
	var heading := "Level %d   ·   %s" % [result.level, stage_name] if result.level > 0 else stage_name
	column.add_child(UiStyle.label(heading, UiTokens.TEXT_BODY, UiTokens.INK_SOFT))
	if result.cleared:
		column.add_child(_star_row())
	elif not tip.is_empty():
		var tip_label := UiStyle.label("Tip: " + tip, UiTokens.TEXT_BODY, UiTokens.INK)
		tip_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		column.add_child(tip_label)
	var stats := "Arrows %d   ·   Hits taken %d" % [result.arrows, result.hits_taken]
	column.add_child(UiStyle.label(stats, UiTokens.TEXT_BODY, UiTokens.INK_SOFT))
	if result.cleared:
		_wallet_label = UiStyle.label("", UiTokens.TEXT_BODY, UiTokens.INK, true, 800)
		_wallet_label.name = "WalletLabel"
		column.add_child(_wallet_label)
		_show_wallet()
	else:
		_advice_label = UiStyle.label(advice, UiTokens.TEXT_BODY, UiTokens.INK)
		_advice_label.name = "AdviceLabel"
		_advice_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_advice_label.visible = not advice.is_empty()
		column.add_child(_advice_label)
	column.add_child(_buttons())


func _show_wallet() -> void:
	_wallet_label.text = "+%s   ·   Purse: %s" %[ShopModel.coins_text(result.coins), ShopModel.coins_text(wallet)]


## Opens the shop over this panel; when it closes the purse and the advice show the new state.
func open_shop() -> ShopScreen:
	var shop := ShopScreen.open(get_parent() if get_parent() != null else self)
	shop.closed.connect(_on_shop_closed)
	return shop


func _on_shop_closed(_changed: bool) -> void:
	wallet = SaveService.progress.build.coins
	if _wallet_label != null:
		_show_wallet()
	if _advice_label != null and advice_provider.is_valid():
		advice = str(advice_provider.call())
		_advice_label.text = advice
		_advice_label.visible = not advice.is_empty()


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
	var home := UiStyle.button("Home", false)
	home.name = "HomeButton"
	home.custom_minimum_size.x = HOME_WIDTH
	home.button_down.connect(Audio.ui_tap)
	home.pressed.connect(func() -> void: home_requested.emit())
	row.add_child(home)
	var retry := UiStyle.button("Try again" if not result.cleared else "Replay", not result.cleared)
	retry.name = "RetryButton"
	retry.custom_minimum_size.x = BUTTON_WIDTH
	retry.button_down.connect(Audio.ui_tap)
	retry.pressed.connect(func() -> void: retry_requested.emit())
	row.add_child(retry)
	var shop := UiStyle.button("Shop", false)
	shop.name = "ShopButton"
	shop.custom_minimum_size.x = BUTTON_WIDTH
	shop.button_down.connect(Audio.ui_tap)
	shop.pressed.connect(open_shop)
	row.add_child(shop)
	if result.cleared:
		var next := UiStyle.button("Next level", true)
		next.name = "NextButton"
		next.custom_minimum_size.x = BUTTON_WIDTH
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
