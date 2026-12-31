extends RefCounted
## The ground of each island comes as a file of its own, because it is most of the download and seldom changes.
##
## split_pack.gd makes them. In the editor everything is already in the project and there is nothing to look for.

const GROUNDS := {"island": "cayo_ground.pck", "sol": "sol_ground.pck"}          # folder -> file


## Loads whichever aren't there yet. Returns the names of the files it can't find.
static func missing() -> Array:
	var out: Array = []
	for folder in GROUNDS:
		if not ResourceLoader.exists("res://%s/terrain.glb" % folder) and not _load(GROUNDS[folder]):
			out.append(GROUNDS[folder])
	return out


## Beside the program, in the folder above it, or in any folder next to it, which is where unzipping each file by itself leaves them.
static func _load(file: String) -> bool:
	var own := OS.get_executable_path().get_base_dir()
	var above := own.get_base_dir()
	var places := [own, above]
	for folder in DirAccess.get_directories_at(above):
		places.append(above.path_join(folder))
	for place: String in places:
		if FileAccess.file_exists(place.path_join(file)):
			return ProjectSettings.load_resource_pack(place.path_join(file))
	return false
