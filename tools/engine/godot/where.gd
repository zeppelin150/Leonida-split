extends RefCounted
## Where the islands' files are, and which island to start on.

const FOLDERS := ["island", "sol"]          # Cayo Hueso, Islas del Sol


static func file(folder: String, title: String) -> String:
	return "res://%s/%s" % [folder, title]


## What lies between the islands rather than on one of them.
static func shared(title: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string("res://" + title))


## A list that came with the update (see make_room.py) goes before the one that came with the island.
static func data(folder: String, title: String) -> Variant:
	var newer := "res://newer/%s_%s" % [folder, title]
	return JSON.parse_string(FileAccess.get_file_as_string(newer if FileAccess.file_exists(newer) else file(folder, title)))


## The first one, or the one named in `-- --island=sol`.
static func first() -> int:
	for n in FOLDERS.size():
		if "--island=%s" % FOLDERS[n] in OS.get_cmdline_user_args():
			return n
	return 0
