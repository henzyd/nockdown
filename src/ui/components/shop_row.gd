class_name ShopRow
extends PanelContainer
## One row of the shop: a heading, up to three lines of detail, and one big
## action button on the right (always at least 48 dp tall: UiTokens.TOUCH_MIN).

signal action_pressed

const BUTTON_WIDTH := 300.0

var action: Button
var _text_column: VBoxContainer


## `highlight` gives the row a thick teal edge (the active hero, a carried arrow).
func _init(heading: String, tag := "", highlight := false) -> void:
	var box := UiStyle.box(UiTokens.PAPER_SOFT, UiTokens.TEAL if highlight else UiTokens.WALNUT, 20, 8 if highlight else 3)
	box.set_content_margin_all(20)
	add_theme_stylebox_override("panel", box)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 24)
	add_child(row)
	_text_column = VBoxContainer.new()
	_text_column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_text_column.add_theme_constant_override("separation", 4)
	row.add_child(_text_column)
	var head_row := HBoxContainer.new()
	head_row.add_theme_constant_override("separation", 16)
	_text_column.add_child(head_row)
	var title := UiStyle.label(heading, UiTokens.TEXT_HEADING, UiTokens.INK, true, 800)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	head_row.add_child(title)
	if not tag.is_empty():
		var tag_label := UiStyle.label(tag, UiTokens.TEXT_SMALL, UiTokens.TEAL_DARK, false, 700)
		tag_label.size_flags_vertical = Control.SIZE_SHRINK_END
		head_row.add_child(tag_label)
	action = UiStyle.button("", false)
	action.custom_minimum_size = Vector2(BUTTON_WIDTH, UiTokens.TOUCH_MIN)
	action.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	action.button_down.connect(Audio.ui_tap)
	action.pressed.connect(func() -> void: action_pressed.emit())
	row.add_child(action)


func add_line(text: String, color := UiTokens.INK_SOFT, size := UiTokens.TEXT_SMALL) -> Label:
	var l := UiStyle.label(text, size, color)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text_column.add_child(l)
	return l


## `primary` makes the button teal (a buy you can afford, a select); `enabled` false greys it
## out (Active, Maxed, Locked). A paper button that is still enabled answers with a message.
func set_action(text: String, primary: bool, enabled := true) -> void:
	action.text = text
	var fill := UiTokens.TEAL if primary else UiTokens.PAPER_SOFT
	var edge := UiTokens.TEAL_DARK if primary else UiTokens.WALNUT
	action.disabled = not enabled
	if not enabled:
		fill = Color(UiTokens.PAPER, 0.7)
		edge = UiTokens.INK_SOFT
		action.add_theme_stylebox_override("disabled", UiStyle.box(fill, edge))
		action.add_theme_color_override("font_disabled_color", UiTokens.INK_SOFT)
