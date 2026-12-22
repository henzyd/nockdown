class_name StageFactory
extends RefCounted
## A small valid stage as a dictionary, for tests to tweak and parse.


static func valid_dict() -> Dictionary:
	return {
		"schema": 1,
		"id": "test_stage",
		"name": "Test stage",
		"region": "workshop",
		"fall_y": 1150,
		"player": {"bow": [300, 760]},
		"statics": [
			{"kind": "tabletop", "rect": [-200, 980, 2320, 60]},
			{"kind": "perch", "rect": [200, 820, 180, 160]},
		],
		"props": [
			{"type": "crate", "pos": [1180, 935]},
			{"type": "iron_crate", "pos": [1420, 935]},
		],
		"enemies": [
			{"type": "dummy", "pos": [1180, 834]},
			{"type": "dummy", "pos": [1600, 922]},
		],
		"trick": {"type": "arrows_at_most", "count": 3, "text": "Three arrows"},
		"meta": {"hint": "A test"},
	}


static func valid() -> StageData:
	return StageData.from_dict(valid_dict())
