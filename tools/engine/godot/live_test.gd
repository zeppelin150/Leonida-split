extends "res://live_test_tools.gd"
## Buys a boat, steps aboard, works everything on her, takes her to sea, runs her aground, looks after her engines and crosses to the
## other island. It prints what it finds and takes pictures. Run it with `-- --shots --helm=NAME` (see shots.gd); what the player owns
## is put back afterwards.

const Places := preload("res://places.gd")


## One boat after the other.
func run_all(main, titles: PackedStringArray, camera: Callable) -> void:
	for title in titles:
		failed = 0
		checks = 0
		await run(main, title, camera)


func run(main, title: String, camera: Callable) -> void:
	world = main
	boats = main.boats
	helm = boats.helm
	snap = camera
	if not boats.boats.has(title):
		print("helm: there is no %s_live.glb in the models folder" % title)
		return
	boat = boats.boats[title]
	var purse := FileAccess.get_file_as_string(Places.SAVED) if FileAccess.file_exists(Places.SAVED) else ""
	boats.saved = "user://boats_test.json"
	world.here.places.cash = 9.0e6
	world.here.places.mine.erase(title)
	boats._moor(boat)
	world.player.frozen = false
	await _buy(title)
	await _switches()
	await _doors()
	await _leave()
	await _sea()
	await _ashore()
	await _rain()
	await _screens()
	await _engine_room()
	await _carried()
	await _keys()
	await _across()
	helm.feigned = {}
	helm.rise()
	boat.set_levers(0.0)
	boats._moor(boat)          # out of the next one's way
	var file := FileAccess.open(Places.SAVED, FileAccess.WRITE)
	file.store_string(purse if purse else "{}")
	print("helm: %s, %d of %d checks passed" % [title, checks - failed, checks])
	print("helm: a step of all boats takes %.2f ms" % (took_most / 1000.0 / maxi(steps, 1)))


func _buy(title: String) -> void:
	var at: Vector3 = boats.berth.global_position + boats.berth.foot(boats.berths[title]) + Vector3(0, 0.05, 1.3)
	world.player.put(at, boat.position)
	step(0.05)
	await view("berth", Vector3(-9.0, 7.5, 17.0), Vector3(3.0, 1.0, -6.0))
	world.player.put(at, boat.position)
	step(0.05)
	check("buy" in boats.prompt, "at the sign: " + boats.prompt)
	await picture("sign")
	boats.use()
	check(boats.mine(title), "she is bought, %s left" % Places.money(world.here.places.cash))
	world.player.put(boat.to_global(boat.vector(boat.rig.boarding)) + Vector3(0, 0.5, boat.motion.beam * 0.5 + 1.2), boat.position)
	step(0.05)
	check("step aboard" in boats.prompt, boats.prompt)
	boats.use()
	step(0.05)
	check(boats.aboard == boat, "aboard at %s" % boat.to_local(world.player.position))
	check(boats.ashore != Vector3.INF or boats.extras.way_off(boat) != Vector3.INF, "there is a way ashore")


func _switches() -> void:
	for n in boat.rig.stations.size():
		boats.take(boat, n + 1)
		step(0.1)
		var missed := []
		for part in boat.all("switch"):
			if int(part.notes.station) != n + 1:
				continue
			var was: bool = boat.on[part.notes.what]
			if not press(part) or boat.on[part.notes.what] == was:
				missed.append(part.name)
		check(missed.is_empty(), "switches at helm %d, not working: %s" % [n + 1, missed])
	for what in boat.on:
		boat.turn_on(what, what != "horn")
	check(boat.lights.any(func(one): return one[0].visible), "lights on: %s" % [boat.on.keys().filter(func(what): return boat.on[what])])
	boats.take(boat, 1)
	world.day.skip(fposmod(21.5 - world.day.hour, 24.0))
	step(1.0)
	await picture("night")
	world.day.skip(fposmod(10.5 - world.day.hour, 24.0))
	for what in boat.on:
		boat.turn_on(what, false)
	helm.rise()


## Every door and lid, from wherever one can see it.
func _doors() -> void:
	for role in ["door", "hatch", "platform"]:
		for part in boat.all(role):
			var aimed := false
			var middle := middle_of(part)
			for way: Vector3 in [Vector3(0, 0.3, 1.4), Vector3(0, 0.3, -1.4), Vector3(1.4, 0.3, 0), Vector3(-1.4, 0.3, 0), Vector3(0.2, 1.5, 0.3)]:
				var found: Dictionary = boat.aim(boat.to_global(middle + way), boat.global_basis * -way.normalized(), false)
				aimed = aimed or found.get("part") == part
			boat.use(part)
			step(5.0)
			check(aimed and absf(part.now - float(part.notes.to)) < 0.01, "%s can be seen and goes to %.2f" % [part.name, part.now])
			if role == "hatch" and part.name == boat.rig.engines.get("hatch", ""):
				var at := middle + Vector3(0.9, 1.9, -1.9)
				await view("hatch", at, middle)
			boat.use(part)
			step(5.0)


func _leave() -> void:
	boats.take(boat, 1)
	step(0.1)
	var lay: float = boat.motion.at.z
	if boat.engines.hybrid:
		helm.feigned = {"aside": -1.0}
		step(4.0)
		check(boat.motion.knots() > 0.3 and not boat.engines.running(), "moves off on her batteries at %.1f knots" % boat.motion.knots())
		boat.set_levers(0.5)
		step(0.6)
		await sheet_of("engine", "silent")
		boat.set_levers(0.0)
	for part in boat.all("start").filter(func(one): return int(one.notes.station) == 1):
		check(press(part), "%s" % part.name)
	step(4.0)
	check(boat.engines.sides.all(func(side): return boat.engines.each[side].running), "engines run at %d rpm, oil %.1f bar" % [boat.engines.each[boat.engines.sides[0]].rpm, boat.engines.each[boat.engines.sides[0]].oil])
	helm.look = Vector2(0, -0.18)
	await picture("seat")
	var from: Vector3 = boat.motion.at
	helm.feigned = {"aside": -1.0}
	step(14.0)
	helm.feigned = {"wheel": 0.0}
	step(2.0)
	check(boat.motion.at.distance_to(from) > 3.0, "the joystick takes her %.1f m off the jetty" % boat.motion.at.distance_to(from))
	helm.feigned = {"aside": 1.0}
	step(40.0)
	helm.feigned = {}
	check(absf(boat.motion.at.z - lay) < 1.2, "and back, where the jetty stops her %.2f m from where she lay" % absf(boat.motion.at.z - lay))


func _sea() -> void:
	var open := _open_water()
	_place(open[0], open[1])
	helm.look = Vector2(0, -0.14)
	helm.feigned = {"levers": 1.0}
	var from: Vector3 = boat.motion.at
	var rise := 0.0
	var told := []
	for second in 30:
		step(1.0)
		rise = maxf(rise, rad_to_deg(boat.motion.bow))
		if second in [4, 9, 19, 29]:
			told.append("%.1f" % boat.motion.knots())
	helm.feigned = {}
	var top: float = boat.rig.drive.top_knots
	check(boat.motion.knots() > top * 0.8 and boat.motion.knots() < top * 1.1, "knots after 5, 10, 20 and 30 s: %s, she should make %.0f" % [told, top])
	check(from.distance_to(boat.motion.at) > 60.0, "%.0f m run, bow up to %.1f degrees, now %.1f, %d rpm, %.0f degrees" % [from.distance_to(boat.motion.at), rise, rad_to_deg(boat.motion.bow), boat.engines.each[boat.engines.sides[0]].rpm, boat.engines.each[boat.engines.sides[0]].temp])
	await picture("fast")
	helm.feigned = {"away": 1.0}
	await view("wake", Vector3(boat.motion.beam * 2.5, 5.0, boat.motion.long * 1.1), Vector3(0, 1.0, 0))
	boats.take(boat, 1)
	await _turn()
	var at: Vector3 = boat.motion.at
	boat.set_levers(-0.6)
	var took := 0.0
	while boat.motion.ahead > 0.2 and took < 90.0:
		step(0.5)
		took += 0.5
	boat.set_levers(0.0)
	check(took < 60.0, "she stops in %.0f s and %.0f m" % [took, at.distance_to(boat.motion.at)])


func _turn() -> void:
	var yaw: float = boat.motion.yaw
	helm.feigned = {"wheel": 1.0}
	step(3.0)
	helm.look = Vector2(0, -0.1)
	await picture("turn")
	step(3.0)
	var round_: float = boat.motion.ahead / maxf(boat.motion.turning, 0.001)
	check(wrapf(yaw - boat.motion.yaw, -PI, PI) > 0.3, "in 6 s she turns %.0f degrees to starboard, leans %.1f, and would go round in %.0f m" % [rad_to_deg(wrapf(yaw - boat.motion.yaw, -PI, PI)), rad_to_deg(boat.motion.lean), round_ * 2.0])
	helm.feigned = {"wheel": 0.0}
	step(4.0)
	check(absf(boat.wheel) < 0.05, "the wheel comes back to the middle")
	if boat.on.has("autopilot"):
		boat.turn_on("autopilot", true)
		var course: float = boat.motion.yaw
		step(8.0)
		check(absf(wrapf(course - boat.motion.yaw, -PI, PI)) < 0.05, "the autopilot holds her course")
		boat.turn_on("autopilot", false)


## Runs her at the nearest shore from deep water. A beach takes her keel, and a mole or a steep bank her bow.
func _ashore() -> void:
	var home: Vector3 = world.islands[0].position + Vector3(boats.berths[boat.key].east, 0, -30.0)
	for n in 36:
		var way := Vector3.FORWARD.rotated(Vector3.UP, n * TAU / 36.0)
		for far in range(60, 1500, 10):
			if boats.depth.ground(home + way * far) > -0.5 and boats.depth.ground(home + way * (far - 50.0)) < -boat.motion.draught - 0.6 and _clear(home + way * (far - 50.0), n * TAU / 36.0):
				_place(home + way * (far - 50.0), n * TAU / 36.0)
				boat.set_levers(0.35)
				step(30.0)
				var deep: float = -boats.depth.ground(boat.motion.at)
				check(boat.motion.aground or boat.motion.knots() < 0.5 and "hit" in boat.news, "the shore stops her with %.1f m under her middle, draught %.2f; %s" % [deep, boat.motion.draught, boat.news])
				var stuck: Vector3 = boat.motion.at
				boat.set_levers(-0.9)
				step(12.0)
				check(boat.motion.at.distance_to(stuck) > 1.0, "astern she comes off, %.1f m" % boat.motion.at.distance_to(stuck))
				boat.set_levers(0.0)
				step(3.0)
				return
	check(false, "there is no beach she could run up")


func _rain() -> void:
	world.weather.wet = 0.9
	boat.turn_on("wipers", true)
	boats.extras._rain()
	print("helm: rain on the windscreen: %s" % boats.extras.glass.visible)
	if boats.extras.glass.visible:
		helm.look = Vector2(0, -0.05)
		await picture("rain")
	boat.turn_on("wipers", false)


## Every page on every screen at the first helm: the sheets themselves, and two pictures from the seat.
func _screens() -> void:
	var mine = boats.screens[boat.key]
	var names: Array = mine.faces.keys().filter(func(one): return int(boat.parts[one].notes.station) == 1)
	boat.set_levers(0.4)
	for part in boat.all("screen").filter(func(one): return one.name in names):
		var first: String = mine.faces[part.name].name
		look_at(part.rest)
		boats.use()
		check(mine.faces[part.name].name != first, "%s goes from %s to %s" % [part.name, first, mine.faces[part.name].name])
		mine.show_page(part.name, first)
	var widest: String = names.reduce(func(a, b): return a if mine.faces[a].view.size.x >= mine.faces[b].view.size.x else b)
	for page in mine.ORDER:
		for name in [widest, names[0]]:
			var was: String = mine.faces[name].name
			mine.show_page(name, page)
			for n in 30:
				step(0.1)
			mine.draw(name)
			await picture("seat_%s" % page)
			mine.faces[name].view.get_texture().get_image().save_png("user://page_%s_%s.png" % [page, "small" if name != widest else "large"])
			mine.show_page(name, was)
	helm.feigned = {"lens": 1.0}
	look_at(boat.parts[widest].rest)
	step(0.5)
	await picture("lean_in")
	helm.feigned = {}
	boat.set_levers(0.0)
	boats._moor(boat)
	step(2.0)


func _engine_room() -> void:
	helm.rise()
	await _wear_out()
	_look_after()
	await _climb_out()


## Runs her with worn parts until the engines complain.
func _wear_out() -> void:
	var engines = boat.engines
	boat.set_levers(1.0)
	for side in engines.sides:
		engines.each[side].running = true
	var one: Dictionary = engines.each[engines.sides[0]]
	for what in ["impeller", "fuel_filter"]:
		for point in engines.state:
			engines.state[point] = 0.04 if point.begins_with(what) else 1.0
		for n in 2400:
			boat.move(STEP, boats.depth, 1.0, 0.0, false)
		check(one.temp > engines.HOT if what == "impeller" else one.rpm < engines.most() * 0.75, "a worn %s: %d degrees, %d rpm, %s" % [what, one.temp, one.rpm, engines.warnings().map(func(wrong): return wrong[0])])
		if what == "impeller":
			await sheet_of("engine", "hot")


## Opens the hatch at her berth and puts every service point right.
func _look_after() -> void:
	for point in boat.engines.state:
		boat.engines.state[point] = 0.05
	boats._moor(boat)
	boat.set_levers(0.0)
	if boat.parts.has(boat.rig.engines.get("hatch", "")):
		boat.use(boat.parts[boat.rig.engines.hatch])
	step(4.0)
	boats.working = true
	var unseen := []
	for point in boat.rig.get("service", []):
		if not _mend(point):
			unseen.append(point.label)
	boats.working = false
	check(unseen.is_empty(), "%d service points, out of reach: %s" % [boat.rig.get("service", []).size(), unseen])


func _climb_out() -> void:
	var low := float(boat.rig.water.low)
	var hatch = boat.parts.get(boat.rig.engines.get("hatch", ""))
	var middle: Vector3 = hatch.rest + hatch.box.get_center() if hatch else boat.vector(boat.rig.service[0].at)
	boat.turn_on("cabin_lights", true)
	await view("engine_room", Vector3(middle.x, low + 1.55, middle.z), Vector3(middle.x - 1.2, low + 0.35, middle.z + 1.0))
	world.player.put(boat.to_global(Vector3(middle.x, low + 0.1, middle.z)), boat.to_global(Vector3(middle.x, low, middle.z - 2.0)))
	boats._find_deck(false)
	boats._look(STEP, world.player.camera.global_position + Vector3.UP * 30.0, false)
	check(boats.dry(boat.to_global(Vector3(middle.x, minf(low + 0.7, -0.1), middle.z))), "the engine room is dry")
	boats._offer_way()
	check("climb out" in boats.prompt, boats.prompt)
	boats.use()
	check(boat.to_local(world.player.position).y > low + 0.9, "out on deck at %s" % boat.to_local(world.player.position))


## Looks at a service point from anywhere one could crouch or stand, and holds E.
func _mend(point: Dictionary) -> bool:
	var at: Vector3 = boat.vector(point.at)
	for up in [0.5, 0.2, 0.9, 1.2]:
		for n in 12:
			for far in [0.5, 0.8, 1.1]:
				var eye: Vector3 = at + Vector3(0, up, 0) + Vector3.FORWARD.rotated(Vector3.UP, n * TAU / 12.0) * float(far)
				var found: Dictionary = boat.aim(boat.to_global(eye), boat.global_basis * (at - eye).normalized(), false)
				if found.get("point") == point:
					boats.aboard = boat
					boats.aimed = found
					for k in 100:
						boats._service(STEP)
					return boat.engines.state[boat.engines.key(point)] > 0.9
	return false


## The same with real keys: E at the wheel, W for a moment, X and Esc.
func _keys() -> void:
	helm.feigned = {}
	boat.set_levers(0.0)
	world.player.put(boats.extras.free_spot(boat, boat.vector(boat.rig.stations[0].stand)) + Vector3.UP * 0.02, boat.to_global(Vector3(0, 30, -20)))
	await world.get_tree().physics_frame
	await world.get_tree().physics_frame
	await _tap(KEY_E, true)
	await _tap(KEY_E, false)
	check(helm.seated(), "E takes the wheel %s" % boats.prompt)
	await _tap(KEY_W, true)
	var far: float = boat.all("throttle")[0].now
	await _tap(KEY_W, false)
	await _tap(KEY_X, true)
	await _tap(KEY_X, false)
	check(far > 5.0 and absf(boat.all("throttle")[0].now) < far, "W pushes the throttles to %.0f degrees, X brings them back" % far)
	await _tap(KEY_ESCAPE, true)
	await _tap(KEY_ESCAPE, false)
	check(not helm.seated() and not world.player.frozen, "Esc gets up")


## Stands on deck while she runs on, in real time, and sees whether the deck carries them.
func _carried() -> void:
	helm.rise()
	boat.set_levers(0.0)
	step(1.0)
	var open := _open_water()
	_place(open[0], open[1])
	world.player.put(boats.extras.free_spot(boat, boat.vector(boat.rig.stations[0].stand)) + Vector3.UP * 0.02, boat.to_global(Vector3(0, 2, -50)))
	boats._find_deck(false)
	for side in boat.engines.sides:
		boat.engines.start(side)
	boat.set_levers(0.7)
	var local: Vector3 = boat.to_local(world.player.position)
	var from: Vector3 = boat.motion.at
	for n in 360:
		await world.get_tree().physics_frame
	check(boats.aboard == boat and boat.to_local(world.player.position).distance_to(local) < 0.5, "carried %.0f m on deck at %.1f knots, from %s to %s on it" % [from.distance_to(boat.motion.at), boat.motion.knots(), local, boat.to_local(world.player.position)])
	boat.set_levers(0.0)
	await picture("deck")


## Over to the other island and back. Half way the middle of the world moves there, and she has to go with it.
func _across() -> void:
	if world.islands.size() < 2:
		return
	boats.take(boat, 1)
	for there in [1, 0]:
		_place(world.away.position * 0.7, 0.0)
		var lay := _on_map()
		for n in 4:
			await world.get_tree().process_frame
			await world.get_tree().physics_frame
		var off: float = _on_map().distance_to(lay)
		check(world.here == world.islands[there] and off < 3.0 and world.player.position.distance_to(boat.position) < 30.0, "the world turns to %s, and she lies %.2f m from where she was" % [world.here.info.name, off])
		check(boats.mine(boat.key), "she is still the player's there")


func _on_map() -> Vector2:
	return Vector2(world.here.info.world[0] + boat.motion.at.x, world.here.info.world[1] - boat.motion.at.z)
