class_name PauseControl
extends CanvasLayer
## The pause button in the level's top-right corner (the arrowhead selector sits to its
## left) and the PauseMenu it opens. The back button (Android) or Esc opens it too. The
## stage hides it when the level ends, where the result panel takes over.

signal resumed
signal retry_requested
signal home_requested

const MARGIN := Vector2(32, 24)

var level_line := ""
var button: RoundIconButton
var menu: PauseMenu


func _init(p_level_line: String) -> void:
	name = "PauseControl"
	level_line = p_level_line
	layer = 6  # over the level and the selector, under the briefing and result panel
	button = RoundIconButton.new(RoundIconButton.Icon.PAUSE, "Pause")
	button.name = "PauseButton"
	button.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE)
	button.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	button.offset_right = -MARGIN.x
	button.offset_left = -MARGIN.x - UiTokens.TOUCH_MIN
	button.offset_top = MARGIN.y
	button.offset_bottom = MARGIN.y + UiTokens.TOUCH_MIN
	button.button_down.connect(Audio.ui_tap)
	button.pressed.connect(open)
	add_child(button)


## Opens the menu (once) and freezes the level. Does nothing while hidden.
func open() -> PauseMenu:
	if menu != null or not visible:
		return menu
	menu = PauseMenu.new(level_line)
	menu.resumed.connect(resumed.emit)
	menu.retry_requested.connect(retry_requested.emit)
	menu.home_requested.connect(home_requested.emit)
	menu.tree_exited.connect(func() -> void: menu = null)
	add_child(menu)
	return menu


func _unhandled_input(event: InputEvent) -> void:
	# Paused (briefing or menu up) this node gets no input, so back only opens a menu in play.
	if visible and menu == null and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		open()
