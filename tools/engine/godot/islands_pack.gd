extends SceneTree
## Packs both islands by themselves, to send them without the program: the shape of each one's ground in a file of its own, because it is the largest part,
## and everything else in a third. packs.gd puts them in the place of the ones in the program.
##
##     godot --headless --path tools/engine/godot --script res://islands_pack.gd -- OUT_DIR

const Packs := preload("res://packs.gd")
const Where := preload("res://where.gd")


func _init() -> void:
	var to: String = OS.get_cmdline_user_args()[0]
	var shares: Array = Where.FOLDERS.map(func(folder): return _files(folder, true))
	shares.append(Where.FOLDERS.reduce(func(all, folder): return all + _files(folder, false), []))
	for n in shares.size():
		_pack(to.path_join(Packs.NEWER[n]), shares[n])
	quit()


## What the program reads of one island, either the shape of its ground or all the rest. Of a file that the engine has imported that is the note beside it,
## and what the note names.
func _files(folder: String, ground: bool) -> Array:
	var out: Array = []
	for file in DirAccess.get_files_at("res://" + folder):
		var path := "res://%s/%s" % [folder, file]
		if file.begins_with("terrain.glb") != ground or file.ends_with(".uid") or FileAccess.file_exists(path + ".import"):
			continue
		out.append(path)
		for line in FileAccess.get_file_as_string(path).split("\n") if file.ends_with(".import") else PackedStringArray():
			if line.begins_with("path"):
				out.append(line.get_slice("\"", 1))
	return out


func _pack(file: String, paths: Array) -> void:
	var packer := PCKPacker.new()
	packer.pck_start(file)
	for path: String in paths:
		packer.add_file(path, path)
	packer.flush()
	print("%s  %d files  %.0f MB" % [file.get_file(), paths.size(), FileAccess.open(file, FileAccess.READ).get_length() / 1.0e6])
