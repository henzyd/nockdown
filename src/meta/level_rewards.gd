class_name LevelRewards
extends RefCounted
## Coins for finishing a level (docs/PROGRESSION.md §8).


## `stars` is 0 to 3 (a defeat has none and pays nothing).
static func coins(level: int, stars: int, first_clear: bool, coin_mult: float, config: ProgressionConfig) -> int:
	if stars < 1:
		return 0
	var base := config.reward_base + config.reward_scale * pow(float(maxi(1, level)), config.reward_exponent)
	var value := base * (1.0 + config.star_bonus * float(stars - 1)) * coin_mult
	if not first_clear:
		value *= config.replay_fraction
	return roundi(value)
