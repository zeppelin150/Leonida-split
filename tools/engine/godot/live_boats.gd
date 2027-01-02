extends Node3D
## The boats the player can own. Each needs its file, NAME_live.glb, in the models folder; without one nothing here does anything.
##
## She is bought at her sign on the jetty. On board, E works whatever one looks at, and at the wheel the helm takes the keys. She
## stays where she is left. One that isn't theirs can be tried all the same, and lies at her berth again the next time.
## Boats stand in the world itself and not on an island, so that they can sail from one to the other.

const Boat := preload("res://live_boat.gd")
const Berth := preload("res://live_berth.gd")
const Depth := preload("res://live_depth.gd")
const Screens := preload("res://live_screens.gd")
const Helm := preload("res://live_helm.gd")
const Extras := preload("res://live_extras.gd")
const Places := preload("res://places.gd")
const AWAKE := 320.0          # metres at which a boat with nobody aboard still moves
const BOARD := 5.0          # how near her boarding place one has to be
const HOLD := 1.5          # seconds E is held to service something

var saved := "user://boats.json"
var berths := Berth.BOATS.duplicate()
var world
var depth          # live_depth.gd, once there is a boat
var berth := Berth.new()
var helm := Helm.new()
var extras := Extras.new()
var boats := {}          # name -> live_boat.gd
var screens := {}          # name -> live_screens.gd
var tracks := {}          # name -> where she has been
var aboard          # the boat the player is on, or nothing
var aimed := {}          # what they look at: {part} or {point}
var prompt := ""
var act := Callable()
var held := 0.0          # seconds they have been at work on a service point
var working := false          # for the tests: as if E were held
var due := 0.0          # seconds until it is written down where she is
var ashore := Vector3.INF          # where one could step off


func fill(main) -> void:
	world = main
	process_physics_priority = -10          # she moves before the player on her deck does
	helm.world = main
	helm.yard = self
	add_child(helm)
	add_child(extras)
	extras.fill(self)


func _exit_tree() -> void:
	keep()


func name_of(key: String) -> String:
	return berths[key].name


func mine(key: String) -> bool:
	return world.here.places.mine.has(key)


## A file has been read: she comes to lie at her berth, or where she was left.
func launch(title: String, file) -> void:
	var key := title.get_basename().to_lower().trim_suffix("_live")
	if file == null or not berths.has(key):
		return
	if depth == null:
		depth = Depth.new(world)
		world.islands[0].add_child(berth)
		berth.fill()
	var again: bool = boats.has(key)
	if again:
		if aboard == boats[key]:
			helm.rise()
			aboard = null
		keep()
		boats[key].queue_free()
		screens[key].queue_free()
	var boat := Boat.new()
	add_child(boat)
	boat.fill(key, file)
	boats[key] = boat
	tracks[key] = PackedVector3Array()
	_moor(boat)
	_recall(boat)
	screens[key] = Screens.new()
	add_child(screens[key])
	screens[key].fill(boat, self)
	boat.move(0.01, depth, 0.0, 0.0, false)
	if not again:
		berth.post(key, berths[key])
		berth.fenders(berths[key].east, boat.motion.long)
		var at: Vector3 = berth.foot(berths[key])
		world.islands[0].info.views.append({"name": name_of(key), "at": [at.x + 2.2, -at.z - 0.4, at.y], "look": [at.x, berths[key].north + 3.0]})
	_letter(key)
	world._write_help()


## Alongside the jetty, as close as her beam lets her.
func _moor(boat) -> void:
	var one: Dictionary = berths[boat.key]
	boat.motion.at = world.islands[0].position + Vector3(one.east, 0.0, -(one.north + 0.32 + boat.motion.beam * 0.5))
	boat.motion.yaw = -deg_to_rad(one.heading)
	boat.motion.ahead = 0.0


func _moored(boat) -> bool:
	var one: Dictionary = berths[boat.key]
	return boat.motion.knots() < 0.4 and boat.motion.at.distance_to(world.islands[0].position + Vector3(one.east, 0.0, -one.north - 2.5)) < 9.0


func _letter(key: String) -> void:
	berth.boards[key].text = "%s\n%.1f m\n%s" % [name_of(key), berths[key].long, "PRIVATE" if mine(key) else "FOR SALE\n%s" % Places.money(berths[key].price)]


func _recall(boat) -> void:
	if not mine(boat.key) or not FileAccess.file_exists(saved):
		return
	var old = JSON.parse_string(FileAccess.get_file_as_string(saved))
	if old is Dictionary and old.has(boat.key):
		var one: Dictionary = old[boat.key]
		var middle: Array = world.here.info.world
		boat.motion.at = Vector3(one.east - middle[0], 0.0, middle[1] - one.north)
		boat.motion.yaw = one.yaw
		boat.engines.recall(one.engines)


## Writes down where the player's boats are and how they are, in metres on the map of the whole country.
func keep() -> void:
	due = 8.0
	if boats.is_empty():
		return
	var middle: Array = world.here.info.world
	var old = JSON.parse_string(FileAccess.get_file_as_string(saved)) if FileAccess.file_exists(saved) else null
	var all: Dictionary = old if old is Dictionary else {}          # with those whose files aren't there today
	for key in boats:
		all.erase(key)
		if mine(key):
			all[key] = {"east": boats[key].motion.at.x + middle[0], "north": middle[1] - boats[key].motion.at.z, "yaw": boats[key].motion.yaw, "engines": boats[key].engines.keep()}
	if all.is_empty() and not FileAccess.file_exists(saved):
		return
	var file := FileAccess.open(saved, FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify(all))


## The middle of the world has moved to another island, and everything out here with it.
func recenter(old, new) -> void:
	if old == null or old == new:
		return
	var gap: Vector3 = old.from(new)
	for key in boats:
		boats[key].motion.at += gap
		boats[key].position += gap
		for n in tracks[key].size():
			tracks[key][n] += gap


func track(boat) -> PackedVector3Array:
	return tracks[boat.key]


## The other boats round one of ours, nearest first.
func others(boat, reach: float) -> Array:
	var out := []
	for island in world.islands:
		for one in island.fleet.boats:
			if one.here and not one.hidden:
				_add_other(out, boat, reach, one.at + island.position, -one.yaw, island.fleet.meshes[one.title].get_aabb().size.z, one.name)
	for key in boats:
		if boats[key] != boat:
			_add_other(out, boat, reach, boats[key].motion.at, -boats[key].motion.yaw, boats[key].motion.long, name_of(key))
	out.sort_custom(func(a, b): return a.far < b.far)
	return out


static func _add_other(out: Array, boat, reach: float, at: Vector3, heading: float, long: float, title: String) -> void:
	var far := Vector2(at.x - boat.motion.at.x, at.z - boat.motion.at.z).length()
	if far < reach:
		out.append({"at": at, "heading": heading, "long": long, "name": title, "far": far})


## Whether an eye is inside one of them, below the sea but dry.
func dry(eye: Vector3) -> bool:
	return eye.y < 0.3 and boats.values().any(func(boat): return boat.holds(eye, 0.0))


## Whether the player sits under a roof, where no rain falls.
func indoors() -> bool:
	return extras.glass.visible


func _physics_process(delta: float) -> void:
	if boats.is_empty() or not world.loaded:
		return
	var riding: bool = world.ride.on()
	for key in boats:
		_one(boats[key], delta, riding)
	if helm.seated():
		helm.move(delta)
		helm.point()
	_find_deck(riding)
	var eye: Vector3 = world.player.camera.global_position
	extras.move(eye)
	for key in screens.keys().filter(func(one): return boats[one].position.distance_to(eye) < 60.0):
		screens[key].move(delta, eye)
	_look(delta, eye, riding)
	due -= delta
	if due < 0.0 and aboard and mine(aboard.key):
		keep()


## One boat, and whoever stands on her. One that lies still with nobody near takes its turn every fourth time.
func _one(boat, delta: float, riding: bool) -> void:
	var player = world.player
	var gap: float = boat.position.distance_to(player.position)
	if boat != aboard and boat.motion.knots() < 0.1 and gap > boat.motion.long + 8.0:
		if gap > AWAKE or Engine.get_physics_frames() % 4:
			return
		delta *= 4.0
	var was: Transform3D = boat.transform
	var turned: float = boat.motion.yaw
	boat.crew = boat == aboard
	boat.move(delta, depth, 1.0 - world.day.night, world.weather.storm, _moored(boat))
	if boat == aboard and not helm.seated() and not riding:
		player.position = boat.transform * (was.affine_inverse() * player.position)
		player.rotation.y += wrapf(boat.motion.yaw - turned, -PI, PI)
	_remember(boat)


## The line she has sailed, for the chart.
func _remember(boat) -> void:
	var line: PackedVector3Array = tracks[boat.key]
	if line.is_empty() or line[-1].distance_to(boat.motion.at) > maxf(4.0, boat.motion.long * 0.5):
		line.append(boat.motion.at)
		tracks[boat.key] = line.slice(maxi(line.size() - 500, 0))


func _find_deck(riding: bool) -> void:
	if helm.seated():
		aboard = helm.boat
		return
	aboard = null
	if world.player.flying or riding:
		return
	var under := _under(world.player.position)
	for key in boats:
		if under in boats[key].mine:
			aboard = boats[key]


## What somebody stands on, or is about to land on.
func _under(feet: Vector3) -> RID:
	var ask := PhysicsRayQueryParameters3D.create(feet + Vector3.UP * 0.5, feet + Vector3.DOWN * 2.0, 1)
	return get_world_3d().direct_space_state.intersect_ray(ask).get("rid", RID())


## What E would do now.
func _look(delta: float, eye: Vector3, riding: bool) -> void:
	prompt = ""
	act = Callable()
	aimed = {}
	if riding:
		return
	if aboard:
		aimed = aboard.aim(eye, -world.player.camera.global_basis.z, helm.seated())
		_offer_aboard(delta)
		if aboard.news_left > 0.0:
			prompt = aboard.news + ("\n" + prompt if prompt else "")
	elif not world.player.flying:
		_offer_boats()
	if not aimed.has("point"):
		held = 0.0


func _offer_aboard(delta: float) -> void:
	if aimed.has("point"):
		_service(delta)
	elif aimed.has("part"):
		_offer_part(aimed.part)
	elif helm.seated():
		act = helm.rise
	else:
		_offer_way()


func _offer_part(part) -> void:
	var notes: Dictionary = part.notes
	var words: String = notes.label
	act = func(): _use_part(part)
	match notes.role:
		"switch": prompt = "E: %s %s" % [words.to_lower(), "off" if aboard.on[notes.what] else "on"]
		"start", "stop": prompt = "E: %s" % words.to_lower()
		"door", "hatch": prompt = "E: %s the %s" % ["shut" if aboard.open(part) else "open", words.to_lower()]
		"platform": prompt = "E: %s the %s" % ["raise" if aboard.open(part) else "lower", words.to_lower()]
		"screen": prompt = "E: next page on this screen     Q or wheel: range"
		_: prompt = ("E: take the wheel of %s" if mine(aboard.key) else "E: try %s out at sea") % name_of(aboard.key)
	if notes.role == "hatch" and not aboard.open(part) and part.box.grow(0.2).has_point(part.node.to_local(world.player.position + Vector3.UP * 0.05)):
		prompt = "Step off the %s to open it" % words.to_lower()
		act = Callable()


func _use_part(part) -> void:
	world.sounds.play("click", part.node.global_position, 0.3)
	if part.notes.role == "screen":
		screens[aboard.key].next_page(part.name)
	elif not aboard.use(part):
		take(aboard, int(part.notes.get("station", 1)))


func take(boat, station: int) -> void:
	aboard = boat
	helm.sit(boat, station)


func _service(delta: float) -> void:
	var engines = aboard.engines
	var point: Dictionary = aimed.point
	var job: String = engines.job(point)
	prompt = "%s: %s, %d%%" % [point.label, engines.words(point), roundi(100.0 * engines.state[engines.key(point)])]
	act = func(): pass
	if working or Input.is_physical_key_pressed(KEY_E):
		held += delta
		prompt += "\n%s...  %s%s" % [job.capitalize().substr(0, 1) + job.substr(1), "▮".repeat(int(held / HOLD * 10.0)), "▯".repeat(maxi(10 - int(held / HOLD * 10.0), 0))]
	else:
		held = 0.0
		prompt += "\nHold E: %s" % job
	if held >= HOLD:
		held = 0.0
		engines.mend(point)
		world.sounds.play("click", aboard.to_global(aboard.vector(point.at)), 0.5, 0.7)
		aboard.say("Done", 1.5)


## On board with nothing to work in view: the helm, the way out of the engine room, or the way ashore.
func _offer_way() -> void:
	var feet: Vector3 = aboard.to_local(world.player.position)
	var hatch = aboard.parts.get(aboard.rig.engines.get("hatch", ""))
	if hatch and _below(feet, hatch):
		prompt = "E: climb out of the engine room"
		act = _climb.bind(hatch)
		return
	for n in aboard.rig.stations.size():
		if feet.distance_to(aboard.vector(aboard.rig.stations[n].stand)) < 1.1:
			prompt = "E: take the wheel" if mine(aboard.key) else "E: take the wheel and try %s out at sea" % name_of(aboard.key)
			act = take.bind(aboard, n + 1)
			return
	_offer_shore(feet)


static func _below(feet: Vector3, hatch) -> bool:
	return feet.y < hatch.rest.y - 0.75 and Vector2(feet.x - hatch.rest.x, feet.z - hatch.rest.z).length() < 4.0


func _offer_shore(feet: Vector3) -> void:
	if Engine.get_physics_frames() % 15 == 0:
		ashore = extras.way_off(aboard)
	if ashore != Vector3.INF and feet.distance_to(aboard.vector(aboard.rig.boarding)) < 2.2:
		prompt = "E: step ashore"
		act = func(): world.player.put(ashore + Vector3.UP * 0.1, ashore + (ashore - aboard.position).slide(Vector3.UP).normalized() * 3.0 + Vector3.UP * 0.1)


func _climb(hatch) -> void:
	if not aboard.open(hatch):
		hatch.goal = float(hatch.notes.to)
		aboard.say("The hatch opens", 1.5)
	var spot: Vector3 = extras.beside_hatch(aboard, hatch)
	if spot != Vector3.INF:
		world.player.put(spot + Vector3.UP * 0.08, spot + Vector3.UP * 0.08 - aboard.transform.basis.z)


## From the jetty, another boat or the water.
func _offer_boats() -> void:
	var feet: Vector3 = world.player.position
	for key in boats:
		var boat = boats[key]
		var step: Vector3 = boat.to_global(boat.vector(boat.rig.boarding))
		if feet.distance_to(world.islands[0].position + berth.foot(berths[key])) < 2.6:
			_offer_sale(key)
			return
		if feet.distance_to(step) < BOARD or boat.beside(feet):
			prompt = "E: step aboard %s" % name_of(key)
			act = func(): world.player.put(step + Vector3.UP * 0.15, step + Vector3.UP * 0.15 - boat.transform.basis.z)


func _offer_sale(key: String) -> void:
	var places = world.here.places
	var price: int = berths[key].price
	if mine(key):
		prompt = "%s is yours. E sells her for %s" % [name_of(key), Places.money(price)]
	elif places.cash >= price:
		prompt = "E: buy %s for %s. You have %s" % [name_of(key), Places.money(price), Places.money(places.cash)]
	else:
		prompt = "%s is %s. You have %s. Step aboard to try her for nothing" % [name_of(key), Places.money(price), Places.money(places.cash)]
		return
	act = trade.bind(key)


func trade(key: String) -> void:
	var places = world.here.places
	if mine(key):
		places.mine.erase(key)
		places.cash += berths[key].price
		_moor(boats[key])
	else:
		places.mine[key] = true
		places.cash -= berths[key].price
	places._save()
	_letter(key)
	keep()


## What E does. Gives back whether there was anything to do.
func use() -> bool:
	if not act.is_valid():
		return false
	act.call()
	return true


## The range of the chart or radar one looks at; at the wheel, of the first one if it is none. Q goes round, the mouse wheel stops at the ends.
func zoom(by: int, round_ := false) -> void:
	if aboard == null:
		return
	var which: String = aimed.part.name if _at_screen() else _chart() if helm.seated() else ""
	if which:
		screens[aboard.key].zoom(which, by, round_)


func _at_screen() -> bool:
	return aimed.has("part") and aimed.part.notes.role == "screen"


## The screen with the chart at the helm in use.
func _chart() -> String:
	for name in screens[aboard.key].faces:
		if screens[aboard.key].faces[name].name == "chart" and int(aboard.parts[name].notes.station) == helm.number:
			return name
	return ""


## Whether the keys and the mouse belong to a boat now.
func busy() -> bool:
	return helm.seated()


func key(event: InputEventKey) -> bool:
	if event.physical_keycode == KEY_Q and aboard and not helm.seated() and _at_screen():
		zoom(1, true)
		return true
	return helm.key(event)


## For the keys on the screen, once there are boats.
func help() -> String:
	return "" if boats.is_empty() else "\nBoats to own or to try lie at the promenade ([ goes there): E buys at the sign, steps aboard, opens, switches and takes the wheel. Hold E in the engine room to service her"


func reading() -> String:
	return helm.reading()
