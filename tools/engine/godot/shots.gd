extends RefCounted
## Test pictures. Run the project with `-- --shots`, then any of: names of places below, view_N, --hour=22, --weather=1,
## --event=N,M with --at=5,20,60/3,9 for the seconds into each (or event-wallets-0, a piece's name, for the moment it turns up),
## --boat=event-shrimp_boat-0 to look at a boat wherever it is (several with / between them, and :12 behind one to stand 12 m off), or --look=east,north,up,east,north,up/... for a camera anywhere.
## --ride with --at=25:2,60:0 for the seconds into the jet's flight from here and the view. --island=sol starts on the other
## island, and --clean leaves the words out. --real goes to the game's own map instead of an island, for its view_N.
## --helm=NAME,NAME buys boats the player can own (cayo_sport_62_01) and works everything on board; see live_test.gd.
## --models=FOLDER takes models from somewhere else. --mine=3 goes to the first three of them, --mine=NAME,NAME to those.

# name, then where the camera is and what it looks at: metres east, north and up
const PLACES := [
	["air_old_town", -1250, 420, 95, -1000, -60, 0], ["street_livestock", 1128, 95, 4.5, 1185, 108, 3.0], ["street_old_town", -812.1, -493.4, 7.7, -838.6, -454.0, 6.55], ["air_livestock", 1120, -90, 75, 1240, 60, 0],
	["air_base", 150, 330, 130, 300, 640, 0], ["air_airport", 520, -860, 85, 620, -650, 0], ["air_apron", 480, -590, 28, 590, -665, 2], ["air_grove", 1330, 480, 110, 1640, 690, 0], ["air_orchard", 1760, 830, 26, 1850, 890, 1],
	["police", 672, 372, 9, 703, 335, 3], ["depot", 1196, 118, 14, 1217, 86, 2], ["lot", 455, 235, 12, 457, 190, 1], ["air_harbor", -620, 210, 60, -740, 60, 0], ["helis", -60, 545, 9, -20, 575, 3], ["gate", 52, 440, 5, 50, 490, 2],
	["air_yachts", -1200, 110, 38, -1340, 260, 0], ["cruise_far", -1790, -330, 24, -1690, -170, 14], ["manatees", 1614, 706, -.7, 1625, 730, -1], ["wreck_freighter", -1872, 588, -4, -1900, 620, -9],
	["wreck_trawler", -742, -962, -5, -760, -980, -9], ["galleon", 258, -1108, -3, 240, -1130, -7], ["coast_guard", -1330, -470, 22, -1400, -400, 0], ["air_fuel", -650, 90, 45, -745, 150, 0], ["beach", -160, -790, 5, -230, -800, 2],
	["air_live", 1080, 60, 40, 1160, 180, 0], ["strip", 1286, 141, 5, 1268, 112, 3], ["fish", 250, -1122, -2.6, 240, -1112, -6], ["plaza", -1500, -86, 7, -1482, -40, 1], ["party", -1466, -58, 3.4, -1480, -34, 1.6],
	["promenade", -1440, -43, 3.2, -1380, -36, 2], ["air_front", -1420, -190, 75, -1480, -20, 0], ["air_station", -1500, -470, 80, -1375, -320, 0], ["station_gate", -1398, -190, 4, -1398, -230, 2],
	["station_yard", -1418, -236, 5, -1440, -262, 1.5], ["workout", 326, 604, 3, 322, 622, 1], ["parade", 304, 592, 4.6, 322, 608, 1.5], ["runway", 150, -330, 9, 260, -400, 3], ["landing", 70, -592, 6, -120, -554, 22],
	["prop_landing", 140, -440, 5, 60, -408, 14], ["apron", 560, -575, 9, 640, -635, 3], ["approach", -60, -395, 6, -400, -408, 30], ["hacienda_back", -2330, 20, 70, -2200, -70, 0], ["moat", -2106, -30, 5, -2118, -62, -1],
	["grate", -2136, 5, 9, -2150, 17, 1], ["party_boca", 3800, -530, 22, 3838, -472, 0], ["party_marques", 5380, -100, 26, 5420, -160, 0], ["air_boca", 3500, -900, 420, 3780, -150, 0],
	["air_marques", 4700, -1200, 900, 5750, -150, 0], ["reef_light", -840, -2420, 14, -900, -2350, 14], ["dive_statue", 4522, 233, -4.5, 4530, 220, -5], ["dive_galleon", 6712, -668, 4, 6740, -690, -1],
	["blue_hole", 6640, 100, 60, 6710, 30, -10], ["air_far", 1300, -900, 700, 4800, -100, 0], ["pier", -222, -793, 9, -215, -880, 2], ["pier_walk", -245.5, -833, 3.8, -206, -926, 3], ["rose", -190, -932, 9, -187.2, -951, 2],
	["air_pier", -130, -780, 48, -205, -900, 0], ["pagoda", -260, -776, 4, -236, -812, 5], ["air_south", 1250, -1500, 160, 1000, -900, 0], ["air_north", 400, 1700, 150, 700, 1000, 0], ["courtyard", -2200, -62, 7.5, -2196, -80, 3],
	["pool", -2222, -74, 5.5, -2240, -52, 2.5], ["guest", -2140, -52, 5, -2154, -32, 3], ["heli_pad", -2222, -92, 6, -2236, -106, 3], ["dock_manor", -2075, -98, 14, -2030, -66, 2], ["air_island", -1500, -1150, 520, -250, 0, 0],
	["tapia_front", -2116, -80, 4.6, -2200, -66, 7], ["hacienda", -2030, -150, 75, -2190, -70, 0], ["tapia_beach", -2080, -205, 9, -2150, -168, 1], ["port", -810, 430, 62, -650, 565, 0], ["port_quay", -650, 660, 4.4, -662, 560, 1.4],
	["port_dive", -654, 484, 5.4, -705, 508, 1], ["hole_ledge", 6700, 62, -9, 6712, 18, -46], ["ojo", 3650, -200, 48, 3722, -118, -4], ["ojo_deep", 3722, -96, -26, 3722, -134, -62], ["bank_street", -1092, -402, 8, -1068, -372, 6],
	["flats_stairs", 1400, 268, 8, 1424, 280, 4],
]

var world
var wanted: Array = []
var orders := {}


func run(main) -> void:
	world = main
	world.player.frozen = true
	world.here.stage.auto = false
	_read_orders()
	_set_scene()
	await _models()
	await _take()
	world.get_tree().quit()


func _read_orders() -> void:
	for word in OS.get_cmdline_user_args():
		if word.contains("="):
			orders[word.get_slice("=", 0).trim_prefix("--")] = word.get_slice("=", 1)
		elif not word.begins_with("--"):
			wanted.append(word)


## The hour, the weather and where the planes are.
func _set_scene() -> void:
	if "--clean" in OS.get_cmdline_user_args():
		world.help.get_parent().visible = false          # no words over the picture
	if orders.has("hour"):
		world.day.skip(float(orders.hour) - world.day.hour)
	if orders.has("weather"):
		world.weather.change()
	for n in int(orders.get("ahead", 0)) * 10:
		world.here.flights.move(0.1)


## The models folder is read while the program runs, so a picture has to wait for it.
func _models() -> void:
	var begun := Time.get_ticks_msec()
	RenderingServer.render_loop_enabled = false
	while world.models.reader.left > 0:
		await world.get_tree().process_frame
		world.models.move(0.0)
	RenderingServer.render_loop_enabled = true
	print("models %d, read in %.1f s, troubles %s" % [world.models.standing.size(), (Time.get_ticks_msec() - begun) / 1000.0, world.models.troubles])


func _take() -> void:
	if orders.has("helm"):
		await load("res://live_test.gd").new().run_all(world, orders.helm.split(","), _snap)
	elif orders.has("event"):
		var times: PackedStringArray = orders.get("at", "5,20,40").split("/")
		var numbers: PackedStringArray = orders.event.split(",")
		for n in numbers.size():
			await _event(int(numbers[n]), times[mini(n, times.size() - 1)])
	elif orders.has("look"):
		await _looks(orders.look.split("/"))
	elif orders.has("mine"):
		await _mine(orders.mine)
	elif orders.has("boat"):
		for one in orders.boat.split("/"):
			await _boat(one)
	elif "--ride" in OS.get_cmdline_user_args():
		await _ride(orders.get("at", "25:2,60:0,80:3").split(","))
	else:
		await _places()


## Models of our own: so many, or the ones named.
func _mine(which: String) -> void:
	var named: PackedStringArray = which.split(",") if not which.is_valid_int() else PackedStringArray()
	for n in named.size() if named else int(which):
		world.models.visit(named[n] if named else "")
		await _snap("mine_%d" % (n + 1))


func _places() -> void:
	world.at_real = "--real" in OS.get_cmdline_user_args()
	for i in world.stops().size():
		if wanted.is_empty() or "view_%d" % (i + 1) in wanted:
			world.go_to(i)
			_bring_things()
			await _snap("view_%d" % (i + 1))
	for shot in PLACES if world.here.folder == "island" and not world.at_real else []:
		if wanted.is_empty() or shot[0] in wanted:
			world.player.put(world.spot(shot[1], shot[2], shot[3]), world.spot(shot[4], shot[5], shot[6]))
			await _snap(shot[0])


func _looks(wants: PackedStringArray) -> void:
	for n in wants.size():
		var v := wants[n].split_floats(",")
		world.player.put(world.spot(v[0], v[1], v[2]), world.spot(v[3], v[4], v[5]))
		world.player.flying = true
		_bring_things()
		await _snap("look_%d" % (n + 1))


## The real map brings in its small things a square at a time. A picture wants them all.
func _bring_things() -> void:
	for n in 80:
		world.real.move(world.player.position)


## Plays an event and takes a picture at each of the times asked for.
func _event(n: int, times: String) -> void:
	var stage = world.here.stage
	stage.start(n, true)
	var event = stage.running[-1]
	var clock := 0.0
	for mark in times.split(","):
		RenderingServer.render_loop_enabled = false          # nothing to see until the next picture
		while stage.running.has(event) and not (clock >= float(mark) if mark.is_valid_float() else _lies(event, stage.meshes.get(mark))):
			world._process(0.05)
			clock += 0.05
			if fmod(clock, 4.0) < 0.05:
				await world.get_tree().physics_frame
		RenderingServer.render_loop_enabled = true
		await _snap("event_%d_%s" % [n, mark])
	if stage.running.has(event):
		stage._finish(event)


## Whether an event has put a piece of this kind somewhere.
func _lies(event, mesh: Mesh) -> bool:
	return event.pieces.any(func(piece): return is_instance_valid(piece) and piece.mesh == mesh)


## The jet at moments of its flight, each with the view asked for.
func _ride(marks: PackedStringArray) -> void:
	var ride = world.ride
	ride.board()
	while ride.act != "flying" or ride.veil.color.a > 0.0:
		world._process(0.05)
	for mark in marks:
		ride.plane.go("fly")
		ride.plane.time = float(mark.get_slice(":", 0))
		ride.view = int(mark.get_slice(":", 1))
		ride._show()
		for n in 40:
			world._process(0.02)
		world._physics_process(1.0)
		await _snap("ride_%d_%s" % [ride.plane.from, mark.replace(":", "_")])


func _boat(words: String) -> void:
	var title := words.get_slice(":", 0)
	world._process(0.05)
	for boat in world.here.fleet.boats:
		if boat.title == title:
			var at: Vector3 = boat.at
			var gap := float(words.get_slice(":", 1)) if ":" in words else float(orders.get("gap", 60.0))
			world.player.put(at + Vector3(gap, gap * 0.4, gap * 0.8), at + Vector3.UP * 2.0)
			await _snap(title)
			return


func _snap(title: String) -> void:
	for n in 4:
		await world.get_tree().physics_frame
		await RenderingServer.frame_post_draw
	world.get_viewport().get_texture().get_image().save_png("user://%s.png" % title)
	var view: RID = world.get_viewport().get_viewport_rid()
	var shade := RenderingServer.viewport_get_render_info(view, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
	print("shot ", title, " ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), " triangles, ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " draws, ", shade, " of them for shadows")
