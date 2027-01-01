extends Node3D
## Runs the events: starts them from the list on Tab or by chance, tells the viewer what is happening, and
## moves the camera when the viewer wants to be shown.

const Cast := preload("res://cast.gd")
const Puffs := preload("res://puffs.gd")
const BankFront := preload("res://bank_front.gd")
# title, script, which part of it, hours it can happen by itself, chance in a day, whether it needs decent weather, hour to start at when asked for,
# and what the island must have staged for it, where that isn't the bank
const EVENTS := [
	["Flight 419 goes down", "ev_flight", "", [8, 16], 0.05, true, 9.5], ["Bank robbery in Old Town", "ev_bank", "", [10, 16], 0.12, false, 13.0], ["Raid on the Livestock flats", "ev_raid", "", [20, 4], 0.14, false, 17.4],
	["Shark attack on divers", "ev_deep", "divers", [11, 15], 0.18, true, 12.0], ["Pickpockets at the cruise port", "ev_port", "", [9, 10], 0.75, true, 10.0], ["Yacht fire in the harbor", "ev_yacht", "", [6, 22], 0.02, false, 15.5],
	["Narco boat intercepted", "ev_narco", "boat", [5, 23], 0.40, true, 14.0], ["Narco submarine passing", "ev_narco", "sub", [0, 24], 0.22, false, 16.9], ["Martillo and the pier fisherman", "ev_fishing", "pier", [8, 19], 0.14, true, 16.0],
	["Martillo and the surfboard fisherman", "ev_fishing", "board", [8, 18], 0.07, true, 15.0], ["Martillo sinks a dive boat", "ev_deep", "boat", [10, 16], 0.04, true, 14.0], ["Martillo hunts a swimmer", "ev_deep", "hunt", [9, 18], 0.06, true, 14.5],
	["The dealer at the dance floor", "ev_night", "", [21, 23], 0.80, false, 22.0], ["House parties across the island", "ev_parties", "", [19, 20], 0.70, true, 20.0],
	["Merryweather takes a block of Isla Rosa", "ev_block", "", [6, 18], 0.30, false, 7.0, "block"], ["Night raid on Cayo Secreto", "ev_fort", "", [0, 4], 0.20, true, 2.5, "raid_secreto"],
]
const STEER := [KEY_W, KEY_A, KEY_S, KEY_D, KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_SPACE, KEY_F]

var info: Dictionary
var offered: Array = []         # which of EVENTS this island has
var meshes := {}
var player
var day
var fleet
var life
var traffic
var flights
var doors
var weather
var sounds
var beacons
var overgrown: Callable         # whether leaves hang before a camera
var cast := Cast.new()
var puffs := Puffs.new()
var bank := BankFront.new()
var running: Array = []
var kept := {}                  # things that stay after an event: the wreck of Flight 419
var auto := true
var shots := {}                 # event -> [from, to, lens]
var watched = null
var fresh := false
var eye := Vector3.ZERO
var aim := Vector3.ZERO
var lens := 60.0
var open := false
var pick := 0
var list := Label.new()
var caption := Label.new()
var last_hour := -1
var hours := 0.0
var news := ""
var news_left := 0.0
var dice := RandomNumberGenerator.new()


func fill(data: Dictionary, found: Dictionary, world) -> void:
	info = data
	meshes = found
	for key in ["player", "day", "fleet", "life", "traffic", "flights", "doors", "weather", "sounds", "beacons"]:
		set(key, world.get(key))
	overgrown = world.overgrown
	add_child(cast)
	add_child(puffs)
	cast.fill(found)
	offered = range(EVENTS.size()).filter(func(n): return data.has(EVENTS[n][7] if EVENTS[n].size() > 7 else "bank"))
	if data.has("bank"):
		add_child(bank)
		bank.fill(data.bank, self)
	dice.randomize()
	_labels()


func _labels() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	for label: Label in [list, caption]:
		label.add_theme_color_override("font_outline_color", Color(0, 0.12, 0.16))
		label.add_theme_constant_override("outline_size", 8)
		layer.add_child(label)
	list.add_theme_font_size_override("font_size", 22)
	list.position = Vector2(60, 130)
	list.visible = false
	caption.add_theme_font_size_override("font_size", 26)
	caption.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	caption.grow_horizontal = Control.GROW_DIRECTION_BOTH
	caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caption.offset_top = 108          # under the two lines in the corner


## A still piece of scenery made from one of the event models.
func piece(title: String, at: Vector3, yaw := 0.0, solid := false) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = meshes[title]
	node.position = at
	node.rotation.y = yaw
	add_child(node)
	if solid:
		var body := StaticBody3D.new()
		var form := CollisionShape3D.new()
		var shape: ConcavePolygonShape3D = node.mesh.create_trimesh_shape()
		shape.backface_collision = true
		form.shape = shape
		body.add_child(form)
		node.add_child(body)
	return node


## Swaps in something that outlasts its event, taking away the last one.
func keep(key: String, nodes: Array) -> void:
	for old in kept.get(key, []):
		if is_instance_valid(old):
			old.queue_free()
	kept[key] = nodes


func start(n: int, watch: bool) -> void:
	var entry: Array = EVENTS[n]
	for old in running.filter(func(one): return one.name.begins_with("event%d_" % n)):
		_finish(old)
	if watch and fposmod(day.hour - float(entry[6]) + 0.5, 24.0) > 2.5:
		day.skip(fposmod(float(entry[6]) - day.hour, 24.0))
	if watch:
		weather.clear_up()
	var event = load("res://%s.gd" % entry[1]).new()
	event.name = "event%d_%d" % [n, Time.get_ticks_usec()]
	add_child(event)
	running.append(event)
	if watch:
		watched = event
		fresh = true
	event.begin(self, entry[2])


func _finish(event) -> void:
	event.close()
	shots.erase(event)
	running.erase(event)
	if watched == event:
		watched = null
		player.let_go()
	event.queue_free()


## Ends whatever is going on, because the viewer has left for the other island.
func leave() -> void:
	for event in running.duplicate():
		_finish(event)
	open = false
	list.visible = false
	news_left = 0.0
	caption.text = ""


func _in_hours(span: Array, hour: float) -> bool:
	return hour >= span[0] and hour < span[1] if span[0] < span[1] else hour >= span[0] or hour < span[1]


func look(event, from, to, wide: float) -> void:
	shots[event] = [from, to, wide]
	if event == watched:
		fresh = true


func told(event, words: String) -> void:
	if event != watched:
		news = words
		news_left = 9.0


func move(delta: float, all_hours: float, at: Vector3) -> void:
	hours = all_hours
	for event in running.duplicate():
		event.move(delta)
		if event.over:
			_finish(event)
	weather.held = watched != null
	cast.swell = 1.0 + weather.storm * 2.5
	cast.move(delta)
	puffs.move(delta, at)
	if info.has("bank"):
		bank.move(hours)
	if auto and int(hours) != last_hour:
		last_hour = int(hours)
		_chance()
	_camera(delta)
	news_left -= delta
	caption.text = watched.said if watched else (news + "\nPress V to watch" if news_left > 0.0 and not running.is_empty() else "")


## Once an hour, sees whether anything happens by itself. Only one thing at a time.
func _chance() -> void:
	if not running.is_empty():
		return
	for n: int in offered:
		var span: Array = EVENTS[n][3]
		var wide := fposmod(float(span[1]) - float(span[0]), 24.0) if span[1] != 24 else 24.0
		if _in_hours(span, day.hour) and not (EVENTS[n][5] and weather.wet > 0.3) and dice.randf() < float(EVENTS[n][4]) / maxf(wide, 1.0):
			start(n, false)
			return


func _spot(where) -> Vector3:
	return where.call() if where is Callable else where


func _camera(delta: float) -> void:
	if watched == null or not shots.has(watched):
		return
	var shot: Array = shots[watched]
	var from := _spot(shot[0])
	var to := _spot(shot[1])
	if fresh:
		eye = _in_the_clear(from, to)
		aim = to
		fresh = false
	else:
		eye = eye.lerp(from, 1.0 - exp(-delta * 7.0)) if shot[0] is Callable else eye
		aim = aim.lerp(to, 1.0 - exp(-delta * 9.0))
	lens = shot[2]
	player.watch(_short_of_walls(eye, aim) if shot[0] is Callable else eye, aim, lens)


## Brings a following camera in front of whatever has come between it and its subject.
func _short_of_walls(from: Vector3, to: Vector3) -> Vector3:
	if from.y < -0.5 or from.distance_to(to) < 2.5:
		return from
	var way := (from - to).normalized()
	var hit := _between(to + way * 1.4, from)
	return from if hit.is_empty() else hit.position - way * 0.35


## Lifts or swings the camera if a building is in the way of the shot, or if it would stand among leaves. Leaves are still better than a wall.
func _in_the_clear(from: Vector3, to: Vector3) -> Vector3:
	if from.y < -0.5:
		return from
	var green := []
	for step in [[0.0, 0.0], [0.0, 4.0], [0.5, 2.0], [-0.5, 2.0], [0.0, 10.0], [1.0, 6.0], [-1.0, 6.0], [0.0, 22.0]]:
		var arm := (from - to).rotated(Vector3.UP, step[0]) + Vector3.UP * float(step[1])
		if _between(to + arm.normalized() * 1.5, to + arm).is_empty():
			if not overgrown.call(to + arm, to):
				return to + arm
			green.append(to + arm)
	return from if green.is_empty() else green[0]


## What stands between two places. The viewer's own body doesn't count: it is wherever the camera is.
func _between(a: Vector3, b: Vector3) -> Dictionary:
	var ask := PhysicsRayQueryParameters3D.create(a, b)
	ask.exclude = [player.get_rid()]
	return get_world_3d().direct_space_state.intersect_ray(ask)


## Handles its own keys. Returns whether it used the one given.
func key(event: InputEventKey) -> bool:
	var code := event.physical_keycode
	if code == KEY_TAB:
		open = not open
		_draw_list()
		return true
	if open:
		return _choose(code)
	if code == KEY_V:
		if watched:
			look_away()
		elif not running.is_empty():
			watched = running[-1]
			fresh = true
		return true
	if code in STEER:
		look_away()
	return false


## Gives the viewer their own eyes back, if they were watching an event.
func look_away() -> void:
	if watched:
		watched = null
		player.let_go()


func _choose(code: int) -> bool:
	if code in [KEY_DOWN, KEY_S]:
		pick = (pick + 1) % (offered.size() + 1)
	elif code in [KEY_UP, KEY_W]:
		pick = posmod(pick - 1, offered.size() + 1)
	elif code in [KEY_ENTER, KEY_KP_ENTER, KEY_E, KEY_SPACE]:
		if pick == offered.size():
			auto = not auto
		else:
			open = false
			start(offered[pick], true)
	elif code == KEY_ESCAPE:
		open = false
	_draw_list()
	return true


func _draw_list() -> void:
	var rows := ["Events. Up and down to pick, Enter to start, Tab to close"]
	for n in offered.size():
		rows.append("%s %s" % [">" if n == pick else "   ", EVENTS[offered[n]][0]])
	rows.append("%s Let events happen by themselves: %s" % [">" if pick == offered.size() else "   ", "on" if auto else "off"])
	list.text = "\n".join(rows)
	list.visible = open
	player.frozen = open or watched != null
