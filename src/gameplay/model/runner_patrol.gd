class_name RunnerPatrol
extends RefCounted
## A runner walks back and forth between two x positions, starting toward
## the player (-x).

var min_x: float
var max_x: float
var direction := -1.0


func _init(p_min_x: float, p_max_x: float) -> void:
	min_x = minf(p_min_x, p_max_x)
	max_x = maxf(p_min_x, p_max_x)


## Direction to walk (-1 or 1) from position x; turns at the patrol ends.
func step(x: float) -> float:
	if x <= min_x:
		direction = 1.0
	elif x >= max_x:
		direction = -1.0
	return direction
