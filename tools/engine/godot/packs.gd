extends RefCounted
## The ground of each island comes as a file of its own, because it is most of the download and seldom changes.
##
## split_pack.gd makes them. In the editor everything is already in the project and there is nothing to look for.
## Islands that were made anew after the program was exported come as the files in NEWER, which islands_pack.gd makes. A single piece of them that
## was mended later still comes in UPDATE, like the scripts: update_pack.gd names those.

const GROUNDS := {"island": "cayo_ground.pck", "sol": "sol_ground.pck"}          # folder -> file
const NEWER := ["islands_1.pck", "islands_2.pck", "islands_3.pck"]
const UPDATE := "update.pck"


## Loads whichever aren't there yet. Returns the names of the files it can't find.
static func missing() -> Array:
	var out := _renewed()
	for folder in GROUNDS:
		if not ResourceLoader.exists("res://%s/terrain.glb" % folder) and not _load(GROUNDS[folder]):
			out.append(GROUNDS[folder])
	return out


## Newer islands take the place of the ones in the program, but only all together: a new town on the old ground would stand in the air.
static func _renewed() -> Array:
	var gone := NEWER.filter(func(file): return _find(file) == "")
	if gone.size() == NEWER.size():
		return []
	if gone.is_empty():
		NEWER.map(_load)
		_load(UPDATE)          # boot.gd has read it already, but what came last counts
	return gone


static func _load(file: String) -> bool:
	var path := _find(file)
	return path != "" and ProjectSettings.load_resource_pack(path)


## Beside the program, in the folder above it, or in any folder next to it, which is where unzipping each file by itself leaves them.
static func _find(file: String) -> String:
	var own := OS.get_executable_path().get_base_dir()
	var above := own.get_base_dir()
	var places := [own, above]
	for folder in DirAccess.get_directories_at(above):
		places.append(above.path_join(folder))
	for place: String in places:
		if FileAccess.file_exists(place.path_join(file)):
			return place.path_join(file)
	return ""
