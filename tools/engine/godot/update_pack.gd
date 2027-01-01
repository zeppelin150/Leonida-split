extends SceneTree
## Takes the scripts and shaders out of an exported project, and the newer lists of people, and packs them by themselves. make_update.py runs it.
## With them go the pieces of the islands in MENDED, out of the project itself: that list is empty again once the islands have been sent anew.
##
##     godot --headless --main-pack whole.pck --script res://update_pack.gd -- OUT/update.pck PROJECT

const KINDS := ["gd", "gdc", "remap", "uid", "gdshader"]
const MENDED := []          # such as "island/roads.glb"


func _init() -> void:
	var to: String = OS.get_cmdline_user_args()[0]
	var packer := PCKPacker.new()
	packer.pck_start(to)
	var count := 0
	for file in DirAccess.get_files_at("res://"):
		if file.get_extension() in KINDS and not file.begins_with("boot.") and not file.ends_with(".tscn.remap"):
			packer.add_file("res://" + file, "res://" + file)
			count += 1
	for file in DirAccess.get_files_at("res://newer") if DirAccess.dir_exists_absolute("res://newer") else PackedStringArray():
		packer.add_file("res://newer/" + file, "res://newer/" + file)
		count += 1
	for piece: String in MENDED:
		for path in _imported(OS.get_cmdline_user_args()[1].path_join(piece + ".import")):
			packer.add_file("res://" + path, OS.get_cmdline_user_args()[1].path_join(path))
			count += 1
	packer.flush()
	print("update.pck: %d files, %d KB" % [count, FileAccess.open(to, FileAccess.READ).get_length() / 1000])
	quit()


## A note of the engine's about something it has imported, and the file that the note names, both as they lie in the project.
func _imported(note: String) -> Array:
	var out := [note.trim_prefix(OS.get_cmdline_user_args()[1]).trim_prefix("/")]
	for line in FileAccess.get_file_as_string(note).split("\n"):
		if line.begins_with("path"):
			out.append(line.get_slice("\"", 1).trim_prefix("res://"))
	return out
