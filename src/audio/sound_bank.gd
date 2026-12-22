class_name SoundBank
extends Resource
## Which sound plays for each cue (data/config/sounds.tres). A cue with several
## takes is an AudioStreamRandomizer, so repeats vary in take and pitch. Edit
## the picks in the Godot inspector; no code names a file. (Same shape as
## Sandveyor's SoundBank.)

## Cue name -> stream. Missing cues are silent.
@export var cues: Dictionary[StringName, AudioStream] = {}
## Cue name -> volume in dB. Missing cues play at 0 dB.
@export var volume_db: Dictionary[StringName, float] = {}
## Cues played on the jingle player: only one plays at a time, newest wins.
@export var jingles: Array[StringName] = []
## Looping background tracks, played on the music player.
@export var music: Array[StringName] = []


func stream_for(cue: StringName) -> AudioStream:
	return cues.get(cue) as AudioStream


func volume_for(cue: StringName) -> float:
	return float(volume_db.get(cue, 0.0))
