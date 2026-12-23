class_name SettingsScreen
extends CanvasLayer
## The hub's settings: the Sound and Music switches (saved at once) and Back.

signal closed

var switches: SoundSwitches


func _init(progress: PlayerProgress = null) -> void:
	name = "SettingsScreen"
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	var column := UiStyle.modal(self)
	column.add_child(UiStyle.label("Settings", UiTokens.TEXT_TITLE, UiTokens.INK, true, 800))
	switches = SoundSwitches.new(progress)
	column.add_child(switches)
	var back := UiStyle.button("Back", true)
	back.name = "CloseButton"
	back.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	back.button_down.connect(Audio.ui_tap)
	back.pressed.connect(close)
	column.add_child(back)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()


func close() -> void:
	closed.emit()
	queue_free()
