extends Node
## Plays sound cues from data/config/sounds.tres. Usage: Audio.play(&"loose").
## Adapted from Sandveyor's Audio autoload.
##
## - Short sounds share a pool of players, so overlapping hits don't cut each
##   other off. Jingles (clear, defeat) get one player; music another, looping.
## - The same cue plays at most once per MIN_REPEAT_SEC, so a collapsing stack
##   of crates doesn't fire twenty thuds in one frame.
## - SFX and music go to their own buses and can be switched off. The switches are saved
##   in PlayerProgress (sound_on, music_on); `apply` reads them, at start and when changed
##   in the pause menu or the hub's settings (SoundSwitches).
## - Keeps playing while the tree is paused, so pause-menu buttons click.

const BANK_PATH := "res://data/config/sounds.tres"
const SFX_BUS := &"SFX"
const MUSIC_BUS := &"Music"
const POOL_SIZE := 10
const MIN_REPEAT_SEC := 0.05

var sfx_enabled := true
var music_enabled := true:
	set(value):
		if value == music_enabled:
			return
		music_enabled = value
		if _music == null:
			return
		if not value:
			_music.stop()
		elif _music.stream != null:
			_music.play()  # switched back on: the last track picks up again

var _bank: SoundBank
var _pool: Array[AudioStreamPlayer] = []
var _next := 0
var _jingle: AudioStreamPlayer
var _music: AudioStreamPlayer
var _music_cue: StringName = &""
var _last_played := {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_ensure_bus(MUSIC_BUS)
	_ensure_bus(SFX_BUS)
	_bank = load(BANK_PATH) as SoundBank
	if _bank == null:
		push_error("Missing or invalid sound bank: %s" % BANK_PATH)
		_bank = SoundBank.new()
	for i in POOL_SIZE:
		_pool.append(_new_player(SFX_BUS))
	_jingle = _new_player(SFX_BUS)
	_music = _new_player(MUSIC_BUS)
	apply(SaveService.progress)


## Takes the saved Sound and Music switches.
func apply(progress: PlayerProgress) -> void:
	sfx_enabled = progress.sound_on
	music_enabled = progress.music_on


func has_cue(cue: StringName) -> bool:
	return _bank.stream_for(cue) != null


## Plays a cue. `pitch` scales on top of the cue's own random pitch.
## Returns false when it was skipped (switched off, unknown, or throttled).
func play(cue: StringName, pitch := 1.0) -> bool:
	if not sfx_enabled:
		return false
	var stream := _bank.stream_for(cue)
	if stream == null:
		return false
	var now := Time.get_ticks_msec() / 1000.0
	if now - float(_last_played.get(cue, -1.0)) < MIN_REPEAT_SEC:
		return false
	_last_played[cue] = now
	var player: AudioStreamPlayer
	if cue in _bank.jingles:
		player = _jingle
	else:
		player = _pool[_next]
		_next = (_next + 1) % POOL_SIZE
	player.stream = stream
	player.volume_db = _bank.volume_for(cue)
	player.pitch_scale = pitch
	player.play()
	return true


## Starts a looping track unless it is already playing. With music off the track is only
## remembered, so switching music on starts it.
func play_music(cue: StringName) -> void:
	if _music_cue == cue and (_music.playing or not music_enabled):
		return
	var stream := _bank.stream_for(cue)
	if stream == null:
		return
	if stream is AudioStreamOggVorbis:
		(stream as AudioStreamOggVorbis).loop = true
	_music_cue = cue
	_music.stream = stream
	_music.volume_db = _bank.volume_for(cue)
	if music_enabled:
		_music.play()


## A button press. Connect it straight to `button_down`.
func ui_tap() -> void:
	play(&"ui_tap")


func stop_jingle() -> void:
	_jingle.stop()


## Stop and release everything on quit, so no stream outlives the engine.
func _exit_tree() -> void:
	for player in _pool + [_jingle, _music]:
		if player:
			player.stop()
			player.stream = null
	_bank = null


func _new_player(bus: StringName) -> AudioStreamPlayer:
	var player := AudioStreamPlayer.new()
	player.bus = bus
	add_child(player)
	return player


static func _ensure_bus(bus_name: StringName) -> void:
	if AudioServer.get_bus_index(bus_name) != -1:
		return
	AudioServer.add_bus()
	var index := AudioServer.bus_count - 1
	AudioServer.set_bus_name(index, bus_name)
	AudioServer.set_bus_send(index, &"Master")
