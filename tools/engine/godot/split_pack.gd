extends SceneTree
## Splits the exported game into a small file with everything that changes often and one for the ground of each island.
##
##     godot --headless --main-pack whole.pck --script split_pack.gd -- OUT_DIR NAME

const Packs := preload("res://packs.gd")


func _init() -> void:
	var to: Array = OS.get_cmdline_user_args()
	var rest := _files("res://")
	for folder in Packs.GROUNDS:
		var ground := rest.filter(func(path): return path.begins_with("res://%s/terrain" % folder) or path == "res://%s/ground.bin" % folder)
		for path: String in ground.duplicate():
			ground.append_array(_made_from(path).filter(func(made): return made in rest))
		rest = rest.filter(func(path): return not path in ground)
		_pack(to[0].path_join(Packs.GROUNDS[folder]), ground)
	_pack(to[0].path_join(to[1] + ".pck"), rest)
	quit()


func _files(folder: String) -> Array:
	var out: Array = []
	var here := DirAccess.open(folder)
	here.include_hidden = true
	for file in here.get_files():
		out.append(folder.path_join(file))
	for below in here.get_directories():
		out.append_array(_files(folder.path_join(below)))
	return out


## What the engine turned an imported file into, from the note it leaves beside it.
func _made_from(path: String) -> Array:
	var out: Array = []
	if path.ends_with(".import"):
		for line in FileAccess.get_file_as_string(path).split("\n"):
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
