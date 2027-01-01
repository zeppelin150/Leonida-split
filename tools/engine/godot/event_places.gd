extends SceneTree
## Plays every story event of both islands without drawing anything and writes down where its people stand and walk, twice a second of story time.
## forge.py people and make_room.py read the file, so that nobody ends up inside one of our models in the middle of a raid.
##
##     godot --headless --fixed-fps 8 --path tools/engine/godot --script res://event_places.gd -- --models=AN_EMPTY_FOLDER --out=build/terrain/event_places.json
##
## It takes about twenty minutes. --only=3,112 plays just those: the number of the event, and a hundred more for the ones on Islas del Sol.

const STEP := 1.0 / 8.0
const LONGEST := 420.0
const IN_THE_WATER := [12, 13, 14, 15]          # what actors do there, see actor.gd
const LOW := [9, 11, 20, 21]          # sitting, lying and crawling

var world
var rows := []
var known := {}          # one line is enough for somebody who stays where they are
var orders := {}


func _initialize() -> void:
	for word in OS.get_cmdline_user_args():
		if word.contains("="):
			orders[word.get_slice("=", 0).trim_prefix("--")] = word.get_slice("=", 1)
	world = load("res://main.tscn").instantiate()
	root.add_child(world)
	_all()


func _all() -> void:
	while not world.loaded:
		await process_frame
	for which in world.islands.size():
		if world.here != world.islands[which]:
			world._be_at(which)
		var stage = world.here.stage
		stage.auto = false
		for n: int in stage.offered:
			if not orders.has("only") or str(which * 100 + n) in orders.only.split(","):
				await _play(which, n, stage)
	quit()


func _play(which: int, n: int, stage) -> void:
	var title: String = stage.EVENTS[n][0]
	var before := rows.size()
	var t := 0.0
	stage.start(n, true)
	while not stage.running.is_empty() and t < LONGEST:
		await process_frame
		t += STEP
		if fmod(t, 0.5) < STEP * 0.5:
			_note(["kw", "sol"][which], "%s, second %d" % [title, t], stage.cast.actors)
	while not stage.running.is_empty():
		stage._finish(stage.running[0])
	var f := FileAccess.open(orders.get("out", "user://event_places.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(rows))
	f.close()
	print("%d %s: %.0f seconds, %d places" % [which * 100 + n, title, t, rows.size() - before])


## Where everybody is who stands or walks on something, each place once.
func _note(isle: String, what: String, actors: Array) -> void:
	for one in actors.filter(_on_foot):
		var pose := "low" if one.act in LOW else "walk" if one.going else "stand"
		var place := "%s %s %s %d %d %d" % [isle, pose, what.get_slice(",", 0), roundi(one.at.x * 3), roundi(one.at.z * 3), roundi(one.at.y * 3)]
		if known.has(place):
			continue
		known[place] = true
		rows.append({"pose": pose, "what": what, "isle": isle, "at": [snappedf(one.at.x, 0.01), snappedf(-one.at.z, 0.01), snappedf(one.at.y, 0.01)]})


## Not in a car, a boat or the water.
func _on_foot(one) -> bool:
	return one.person and one.host == null and not one.afloat and one.seen and not one.act in IN_THE_WATER
