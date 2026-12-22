class_name HitZones
extends RefCounted
## Where an arrow struck a peg figure, from the hit point in the figure's own
## (unrotated) frame: origin at the body centre, y down, the figure faces -x
## (toward the player). docs/GDD.md §3.2: head = most damage, chest = most
## shove, legs = trip.

enum Zone { HEAD, CHEST, LEGS, SHIELD }

## Above this line is the head (the drawn head spans y -58..-18).
const HEAD_LINE := -18.0
## Below this line are the legs.
const LEGS_LINE := 25.0
## A shield covers the front (x below this) from SHIELD_TOP down; the head
## stays exposed, so lobbed shots can beat it.
const SHIELD_FRONT_X := -18.0
const SHIELD_TOP := -18.0


static func zone_for(local: Vector2, has_shield: bool) -> Zone:
	if has_shield and local.x <= SHIELD_FRONT_X and local.y >= SHIELD_TOP:
		return Zone.SHIELD
	if local.y < HEAD_LINE:
		return Zone.HEAD
	if local.y > LEGS_LINE:
		return Zone.LEGS
	return Zone.CHEST


static func damage_multiplier(zone: Zone, config: EnemyConfig) -> float:
	match zone:
		Zone.HEAD:
			return config.head_multiplier
		Zone.CHEST:
			return config.chest_multiplier
		Zone.LEGS:
			return config.legs_multiplier
	return 0.0  # shield blocks the damage; the shove still lands
