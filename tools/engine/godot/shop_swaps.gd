extends RefCounted
## Boats, rocks, planters and swinging doors are each drawn many times from one mesh, so there is no lot to put a model on.
## Instead the model goes inside that mesh, and every copy changes with it.

# our model -> how the meshes it replaces are called. Where two designs share them, they take turns: every so many, starting where.
const TITLES := {
	"cayo_sea_rock_01": ["sea_rock_"], "cayo_tiled_planter_01": ["prop_planter_"],
	"cayo_yacht_burnt_01": ["event-yacht-"], "cayo_yacht_01": ["event-yacht-", 2, 0], "cayo_yacht_02": ["event-yacht-", 2, 1], "cayo_mega_yacht_01": ["event-mega_yacht-"],
	"cayo_shrimp_boat_01": ["event-shrimp_boat-"], "cayo_lobster_boat_01": ["event-lobster_boat-"],
	"cayo_pontoon_party_01": ["event-party_boat-", 2, 0], "cayo_pontoon_party_02": ["event-party_boat-", 2, 1],
	"cayo_dive_boat_01": ["event-dive_boat-"], "cayo_dive_buoy_01": ["event-dive_buoy-"],
	"cayo_container_ship_aft_01": ["event-container_aft-"], "cayo_container_ship_fwd_01": ["event-container_fwd-"], "cayo_feeder_ship_fwd_01": ["event-feeder_fwd-"],
	"cayo_narco_sub_01": ["event-narco_sub-"], "cayo_wreck_narco_sub_01": ["event-wreck_narco_sub-"], "cayo_wreck_jet_419_01": ["event-wreck_jumbo-"],
	"cayo_hacienda_door_01": ["event-door_leaf-"],
	"cayo_flat_door_01": ["event-flat_door-", 3, 0], "cayo_flat_door_02": ["event-flat_door-", 3, 1], "cayo_flat_door_03": ["event-flat_door-", 3, 2],
	"cayo_banco_guardia_front_01": ["event-bank_front-", 2, 0], "cayo_banco_guardia_front_02": ["event-bank_front-", 2, 1],
	"cayo_banco_guardia_window_01": ["event-bank_pane-"], "cayo_banco_guardia_door_01": ["event-bank_door-"],
	"cayo_window_glass_01": ["event-shards-"], "cayo_wallet_pile_01": ["event-wallets-"],
	"cayo_life_raft_01": ["event-liferaft-"], "cayo_jet_escape_slide_01": ["event-slide-"],
	"cayo_fishing_board_01": ["event-surfboard-", 2, 1], "cayo_fishing_board_02": ["event-surfboard-", 2, 0],
}
# and those among them that only one model may have: the yacht that burnt out
const ALONE := {"event-yacht-9": "cayo_yacht_burnt_01"}

var meshes: Array = []          # [what it's called, the mesh] on both islands
var changed := {}          # mesh -> [what was in it, what we put in]
var turns := {}          # model -> itself and its other looks, as far as they are in the folder; the meshes go round among them


func fill(islands: Array) -> void:
	for island in islands:
		for titles: Dictionary in [island.kit, island.meshes]:
			for title in titles:
				meshes.append([title, titles[title]])


## Which files there are, by name without an ending.
func know(files: Array) -> void:
	turns.clear()
	files.sort()
	for file: String in files:
		if TITLES.has(_own(file)):
			turns.get_or_add(_own(file), []).append(file)


## The model that one is a look of: cayo_lobster_boat_01 for cayo_lobster_boat_01_b.
static func _own(model: String) -> String:
	return model.left(-2) if model.length() > 2 and model[-2] == "_" and not model[-1].is_valid_int() else model


## The meshes a model goes into.
func wanted(model: String) -> Array:
	var rule: Array = TITLES.get(_own(model), [])
	var out: Array = []
	for one in meshes if rule else []:
		if (ALONE[one[0]] == model) if ALONE.has(one[0]) else (not ALONE.values().has(model) and _turn(one[0], rule, turns.get(_own(model), [model]), model)):
			out.append(one[1])
	return out


func _turn(title: String, rule: Array, among: Array, model: String) -> bool:
	var number := title.trim_prefix(rule[0])
	if not title.begins_with(rule[0]) or not number.is_valid_int():
		return false
	var every: int = rule[1] if rule.size() > 1 else 1
	var start: int = rule[2] if rule.size() > 1 else 0
	return int(number) % every == start and int(number) / every % among.size() == among.find(model)


func put(model: String, made: Mesh) -> void:
	var inside = made.get("_surfaces")
	for mesh: ArrayMesh in wanted(model):
		changed[mesh] = [changed[mesh][0] if changed.has(mesh) else mesh.get("_surfaces"), inside]
		mesh.set("_surfaces", inside)


## Our stand-ins again, or the models.
func show(stand_in: bool) -> void:
	for mesh: ArrayMesh in changed:
		mesh.set("_surfaces", changed[mesh][0 if stand_in else 1])


func undo() -> void:
	show(true)
	changed.clear()
