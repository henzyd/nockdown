class_name PowerModel
extends RefCounted
## Compares the player's Power with a level's Threat (docs/PROGRESSION.md §5).

enum Rating { EASY, FAIR, HARD, WALL }

const LABELS := {Rating.EASY: "Easy", Rating.FAIR: "Fair", Rating.HARD: "Hard", Rating.WALL: "Wall"}


## Power on one level: the build's Power, plus the counter bonus for carried
## specials that match the enemies (`matching`, capped by the config).
static func effective_power(stats: PlayerStats, config: ProgressionConfig, base_health: float, matching: int) -> float:
	var matched := clampi(matching, 0, config.counter_cap)
	return stats.power(config, base_health) * (1.0 + config.counter_bonus * matched)


static func ratio(effective: float, threat: float) -> float:
	return effective / maxf(threat, 0.001)


static func rating_for(value: float, config: ProgressionConfig) -> Rating:
	if value >= config.rating_easy:
		return Rating.EASY
	if value >= config.rating_fair:
		return Rating.FAIR
	if value >= config.rating_hard:
		return Rating.HARD
	return Rating.WALL


static func label(rating: Rating) -> String:
	return LABELS[rating]


## The build's rating on a level with these tags.
static func rate(build: PlayerBuild, difficulty: LevelDifficulty, tags: PackedStringArray) -> Dictionary:
	var matching := build.specials.matches(build.equipped, tags)
	var effective := effective_power(build.stats(), build.config, build.base_health, matching)
	var value := ratio(effective, difficulty.threat)
	return {"power": effective, "threat": difficulty.threat, "ratio": value,
			"rating": rating_for(value, build.config), "matching": matching}
