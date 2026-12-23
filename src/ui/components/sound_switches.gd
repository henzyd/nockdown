class_name SoundSwitches
extends HBoxContainer
## The Sound and Music switches, in the pause menu and the hub's settings. A switch is teal
## when on. Each tap saves the choice (PlayerProgress.sound_on / music_on) and applies it to
## Audio at once.

const WIDTH := 340.0

var progress: PlayerProgress
var sound_button: Button
var music_button: Button


func _init(p_progress: PlayerProgress = null) -> void:
	progress = p_progress if p_progress != null else SaveService.progress
	name = "SoundSwitches"
	alignment = BoxContainer.ALIGNMENT_CENTER
	add_theme_constant_override("separation", 24)
	sound_button = _switch("SoundSwitch")
	sound_button.pressed.connect(func() -> void:
		progress.set_sound(not progress.sound_on)
		_changed())
	music_button = _switch("MusicSwitch")
	music_button.pressed.connect(func() -> void:
		progress.set_music(not progress.music_on)
		_changed())
	refresh()


func _switch(switch_name: String) -> Button:
	var b := UiStyle.button("", false)
	b.name = switch_name
	b.custom_minimum_size = Vector2(WIDTH, UiTokens.TOUCH_MIN)
	b.button_down.connect(Audio.ui_tap)
	add_child(b)
	return b


func _changed() -> void:
	Audio.apply(progress)
	refresh()


func refresh() -> void:
	sound_button.text = "Sound: %s" % ("On" if progress.sound_on else "Off")
	music_button.text = "Music: %s" % ("On" if progress.music_on else "Off")
	UiStyle.style_button(sound_button, progress.sound_on)
	UiStyle.style_button(music_button, progress.music_on)
