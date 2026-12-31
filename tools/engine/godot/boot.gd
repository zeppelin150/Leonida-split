extends Node
## Starts the walkthrough. If there is an update.pck beside the program, its files take the place of the ones built in,
## so a change to the scripts can be sent without the islands.


func _ready() -> void:
	var update := OS.get_executable_path().get_base_dir().path_join("update.pck")
	if FileAccess.file_exists(update):
		ProjectSettings.load_resource_pack(update, true)
	get_tree().change_scene_to_file.call_deferred("res://main.tscn")
