class_name Gear
extends RefCounted
## Gear slots and their price curve (docs/PROGRESSION.md §2). Pure rules: the
## numbers come from ProgressionConfig, the owned tiers from PlayerBuild.

enum Slot { BOW, HELMET, VEST }

const SLOT_NAMES := {Slot.BOW: "Bow", Slot.HELMET: "Helmet", Slot.VEST: "Vest"}


## Coins to buy `tier` (1-based) once tier - 1 is owned.
static func price(config: ProgressionConfig, tier: int) -> int:
	if tier < 1 or tier > config.gear_tier_cap:
		return -1
	var raw := config.price_base * pow(config.price_growth, tier - 1)
	return roundi(raw / float(config.price_round)) * config.price_round


## Coins to go from `from_tier` to `to_tier` (both owned-tier counts).
static func total_price(config: ProgressionConfig, from_tier: int, to_tier: int) -> int:
	var total := 0
	for tier in range(from_tier + 1, to_tier + 1):
		total += price(config, tier)
	return total


static func slot_name(slot: Slot) -> String:
	return SLOT_NAMES[slot]
