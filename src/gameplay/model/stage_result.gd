class_name StageResult
extends RefCounted
## How one attempt at a stage went, and its stars (docs/GDD.md §3.6):
## clear · no hits taken · the stage's trick shot. A defeat earns none.

enum Star { CLEAR, NO_HITS, TRICK }

var stage_id: String
var cleared := false
var hits_taken := 0
var trick_done := false
var arrows := 0
## 1-based level number (0 when unknown) and the coins the attempt paid.
var level := 0
var coins := 0


func _init(p_stage_id: String, p_cleared: bool, p_hits_taken: int, p_trick_done: bool, p_arrows: int) -> void:
	stage_id = p_stage_id
	cleared = p_cleared
	hits_taken = p_hits_taken
	trick_done = p_trick_done
	arrows = p_arrows


## One flag per Star, in Star order.
func stars() -> Array[bool]:
	return [cleared, cleared and hits_taken == 0, cleared and trick_done]


func star_count() -> int:
	return stars().count(true)
