class_name PlayerStats
extends RefCounted
## The player's final stats: base + gear + active hero (docs/PROGRESSION.md §2).
## Built by PlayerBuild.stats(); the game reads these, never the raw tiers.

var bite_mult := 1.0
var shove_mult := 1.0
var speed_mult := 1.0
var sight_mult := 1.0
var focus_mult := 1.0
var max_health := 3.0
## Share of enemy damage that lands (1 = all of it).
var damage_taken_mult := 1.0
var coin_mult := 1.0
var special_extra_uses := 0
var quiver_tier := 0


static func compose(config: ProgressionConfig, bow: int, helmet: int, vest: int, quiver: int,
		hero: HeroSpec, base_health: float) -> PlayerStats:
	var s := PlayerStats.new()
	var h := hero if hero != null else HeroSpec.new()
	s.bite_mult = (1.0 + config.bow_bite_per_tier * bow) * (1.0 + h.bonus("bite"))
	s.shove_mult = (1.0 + config.bow_shove_per_tier * bow) * (1.0 + h.bonus("shove"))
	s.speed_mult = (1.0 + config.bow_speed_per_tier * bow) * (1.0 + h.bonus("speed"))
	s.sight_mult = (1.0 + config.bow_sight_per_tier * bow) * (1.0 + h.bonus("sight"))
	s.focus_mult = 1.0 + h.bonus("focus")
	s.max_health = base_health + config.vest_hearts_per_tier * vest + h.bonus("hearts")
	var reduction := minf(config.reduction_cap, config.helmet_reduction_per_tier * helmet + h.bonus("reduction"))
	s.damage_taken_mult = 1.0 - reduction
	s.coin_mult = 1.0 + minf(config.hero_coin_cap, h.bonus("coin"))
	s.special_extra_uses = quiver
	s.quiver_tier = quiver
	return s


## The single number that sums the build up (docs/PROGRESSION.md §5).
func power(config: ProgressionConfig, base_health: float) -> float:
	var offense := bite_mult * (0.5 + 0.5 * shove_mult) * sqrt(speed_mult)
	var defense := (max_health / base_health) / damage_taken_mult
	var utility := 1.0 + config.sight_weight * (sight_mult - 1.0) + config.focus_weight * (focus_mult - 1.0)
	return (config.power_base * pow(offense, config.offense_exponent) * pow(defense, config.defense_exponent)
			* utility * (1.0 + config.quiver_power_per_tier * quiver_tier))
