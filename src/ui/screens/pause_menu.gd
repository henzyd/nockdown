class_name PauseMenu
extends CanvasLayer
## The pause menu, opened by the pause button in the level's top-right corner (approved
## design: Screens board) or the back button. It freezes the level and offers Resume, Try
## again and Home, plus the Sound and Music switches. Back or Esc resumes.

signal resumed
signal retry_requested
signal home_requested

var switches: SoundSwitches
var _paused_tree := false


func _init(level_line: String, progress: PlayerProgress = null) -> void:
	name = "PauseMenu"
	layer = 15
	process_mode = Node.PROCESS_MODE_ALWAYS  # it runs while the level is paused
	var column := UiStyle.modal(self)
	column.add_child(UiStyle.label("Paused", UiTokens.TEXT_TITLE, UiTokens.INK, true, 800))
	column.add_child(UiStyle.label(level_line, UiTokens.TEXT_BODY, UiTokens.INK_SOFT))
	switches = SoundSwitches.new(progress)
	column.add_child(switches)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 32)
	row.add_child(_button("Home", "HomeButton", false, _leave.bind(home_requested)))
	row.add_child(_button("Try again", "RetryButton", false, _leave.bind(retry_requested)))
	row.add_child(_button("Resume", "ResumeButton", true, _leave.bind(resumed)))
	column.add_child(row)


func _button(text: String, button_name: String, primary: bool, action: Callable) -> Button:
	var b := UiStyle.button(text, primary)
	b.name = button_name
	b.custom_minimum_size.x = 280
	b.button_down.connect(Audio.ui_tap)
	b.pressed.connect(action)
	return b


func _ready() -> void:
	get_tree().paused = true
	_paused_tree = true


func _exit_tree() -> void:
	_unpause()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		resume()


func resume() -> void:
	_leave(resumed)


## Unfreezes the level first, so a reload or scene change starts unpaused.
func _leave(outcome: Signal) -> void:
	_unpause()
	outcome.emit()
	queue_free()


func _unpause() -> void:
	if _paused_tree and get_tree() != null:
		get_tree().paused = false
	_paused_tree = false
