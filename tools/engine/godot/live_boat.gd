extends Node3D
## One boat of the player's: her moving parts, switches and lights, her engines, and how she goes through the water.

const Motion := preload("res://live_motion.gd")
const Engines := preload("res://live_engines.gd")
const Foam := preload("res://live_foam.gd")
const PACES := {"door": 0.9, "hatch": 34.0, "platform": 0.22, "seat": 60.0, "switch": 110.0, "start": 0.03, "stop": 0.03, "throttle": 130.0, "wheel": 540.0, "joystick": 90.0, "compass": 9999.0}
const SMALL := ["switch", "start", "stop"]
const SIDED := ["throttle", "wheel", "joystick", "compass", "seat"]          # whoever looks at something behind one of these means that
const ARM := 2.0          # how far one reaches
const FAR := 99.0          # out of reach
const LIGHTS := {"nav": ["nav_lights", 2.4, 0.9], "anchor": ["nav_lights", 3.0, 0.8], "deck": ["deck_lights", 6.5, 1.5], "cabin": ["cabin_lights", 5.5, 1.4], "underwater": ["deck_lights", 9.0, 2.4]}          # switch, reach, strength
const SEEN := 260.0          # metres from which her small parts are drawn

class Part:
	var name := ""
	var node: Node3D
	var notes := {}
	var rest := Vector3.ZERO
	var axis := Vector3.UP
	var now := 0.0
	var goal := 0.0
	var box := AABB()

var key := ""
var rig := {}
var parts := {}          # name -> Part
var roles := {}          # role -> its Parts
var on := {}          # switch -> whether it is on
var motion: Motion
var engines: Engines
var foam := Foam.new()
var body := StaticBody3D.new()
var mine: Array[RID] = []          # everything of hers one can bump into
var lights: Array = []          # [light, its switch]
var horn := 0.0          # seconds it still sounds
var wheel := 0.0          # -1 to 1, to starboard
var nudge := Vector2.ZERO          # the joystick
var course := 0.0          # what the autopilot holds
var news := ""          # what she has to say, and for how long
var news_left := 0.0
var crew := false          # whether the player is aboard


func fill(title: String, file) -> void:
	key = title
	rig = file.rig
	motion = Motion.new(rig)
	engines = Engines.new(rig, motion.drag(Engines.SILENT * Motion.KNOT / motion.top), motion.kilowatts(rig.drive.mass_t))
	for piece: Dictionary in file.pieces:
		_piece(piece, file)
	_solid(body, self, file.faces)
	for light: Dictionary in rig.get("lights", []):
		_light(light)
	add_child(foam)
	foam.fill(motion)
	for what in on:
		turn_on(what, false)
	_soften()
	for name in parts:
		_put(parts[name])


func _piece(piece: Dictionary, file) -> void:
	var node := MeshInstance3D.new()
	node.name = piece.name
	node.mesh = piece.mesh
	node.position = piece.at
	var above: Node = self if piece.on < 0 else parts[file.pieces[piece.on].name].node
	above.add_child(node)
	var part := Part.new()
	part.name = piece.name
	part.node = node
	part.rest = piece.at
	part.notes = piece.notes
	parts[piece.name] = part
	roles.get_or_add(part.notes.get("role", ""), []).append(part)
	if piece.on < 0:
		_shadow(node, file)
		return
	node.visibility_range_end = SEEN
	var notes: Dictionary = piece.notes
	part.axis = vector(notes.axis).normalized()
	part.box = AABB(vector(notes.box[0]), vector(notes.box[1]) - vector(notes.box[0])) if notes.has("box") else AABB()
	if part.box.size.length() < 0.35:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if notes.role == "switch":
		on[notes.what] = false
	elif notes.kind == "show":
		node.visible = false
	elif notes.role in ["door", "hatch", "platform"]:
		_lid(part)


func _shadow(node: MeshInstance3D, file) -> void:
	if file.shade:
		var dark := MeshInstance3D.new()
		dark.mesh = file.shade
		dark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(dark)


func _solid(shell: StaticBody3D, on_what: Node, faces: PackedVector3Array) -> void:
	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision = true
	shape.set_faces(faces)
	_wear(shell, on_what, shape, Vector3.ZERO)


## A door or a lid is a box that goes with it.
func _lid(part: Part) -> void:
	var shape := BoxShape3D.new()
	shape.size = part.box.size
	_wear(StaticBody3D.new(), part.node, shape, part.box.get_center())


func _wear(shell: StaticBody3D, on_what: Node, shape: Shape3D, at: Vector3) -> void:
	var form := CollisionShape3D.new()
	form.shape = shape
	form.position = at
	shell.add_child(form)
	on_what.add_child(shell)
	mine.append(shell.get_rid())


func _light(one: Dictionary) -> void:
	var how: Array = LIGHTS.get(one.what, LIGHTS.cabin)
	var light := OmniLight3D.new()
	light.light_color = Color(one.tint)
	light.omni_range = how[1]
	light.light_energy = how[2]
	light.omni_attenuation = 1.3
	light.position = vector(one.at)
	light.visible = false
	light.distance_fade_enabled = true
	light.distance_fade_begin = 120.0
	add_child(light)
	lights.append([light, how[0]])


## Many lamps in one cabin share the light of a few, or its walls would burn out.
func _soften() -> void:
	var cabin := lights.filter(func(one): return one[1] == "cabin_lights")
	for one in cabin:
		one[0].light_energy *= minf(1.0, 2.2 / sqrt(cabin.size() * 2.0))


static func vector(from: Array) -> Vector3:
	return Vector3(from[0], from[1], from[2])


## The name of something at a helm: part_name("throttle", 1, "port") is throttle_1_port.
static func part_name(role: String, station: int, side := "") -> String:
	return "%s_%d_%s" % [role, station, side] if side else "%s_%d" % [role, station]


func all(role: String) -> Array:
	return roles.get(role, [])


func _put(part: Part) -> void:
	match part.notes.get("kind", ""):
		"turn": part.node.transform = Transform3D(Basis(part.axis, deg_to_rad(part.now)), part.rest)
		"slide", "press": part.node.position = part.rest + part.axis * part.now


## Moves whatever is on its way somewhere, and the struts that hold it up.
func _work(delta: float) -> void:
	for name in parts:
		var part: Part = parts[name]
		if part.notes.has("steps"):
			_strut(part)
		elif part.now != part.goal:
			part.now = move_toward(part.now, part.goal, delta * (80.0 if part.notes.role == "door" and part.notes.kind == "turn" else PACES.get(part.notes.role, 1.0)))
			_put(part)
			if part.node.get_child_count():
				part.node.propagate_call("force_update_transform")
		elif part.notes.get("role", "") in ["start", "stop"] and part.goal != 0.0:
			part.goal = 0.0


func _strut(part: Part) -> void:
	var lid: Part = parts[part.notes.follows]
	var share := clampf(lid.now / float(lid.notes.to), 0.0, 1.0) * 10.0
	var low := mini(int(share), 9)
	part.now = lerpf(part.notes.steps[low], part.notes.steps[low + 1], share - low)
	_put(part)


func open(part: Part) -> bool:
	return absf(part.goal) > 0.001


func turn_on(what: String, yes: bool) -> void:
	on[what] = yes
	for part: Part in all("switch").filter(func(one): return one.notes.what == what):
		part.goal = float(part.notes.to if yes else part.notes.from)
		_glow(part, yes)
	for one in lights.filter(func(light): return light[1] == what):
		one[0].visible = yes
	match what:
		"autopilot": course = motion.yaw
		"horn": horn = 1.5 if yes else 0.0
		"windlass" when yes: say("The anchor goes down" if anchored() else "Too deep for the anchor, or she is moving too fast", 4.0)


## The little lamp that belongs to a switch or a button.
func _glow(part: Part, yes: bool) -> void:
	if parts.has(part.notes.get("light", "")):
		parts[part.notes.light].node.visible = yes


func anchored() -> bool:
	return on.get("windlass", false) and motion.under < 24.0 and absf(motion.ahead) < 2.5


func say(words: String, seconds: float) -> void:
	news = words
	news_left = seconds


## What E does to a part. Gives back whether it was something that works here; taking the helm isn't.
func use(part: Part) -> bool:
	match part.notes.role:
		"switch": turn_on(part.notes.what, not on[part.notes.what])
		"door", "hatch", "platform": part.goal = 0.0 if open(part) else float(part.notes.to)
		"start": _start(part)
		"stop":
			part.goal = float(part.notes.to)
			engines.stop(part.notes.get("side", ""))
		_: return false
	return true


func _start(part: Part) -> void:
	part.goal = float(part.notes.to)
	var trouble := engines.start(part.notes.get("side", ""))
	if trouble:
		say(trouble, 5.0)


## What one is looking at: {part} or {point}, or nothing.
func aim(from: Vector3, look: Vector3, seated: bool) -> Dictionary:
	var best := {}
	var least := FAR
	for name in parts:
		var cost := _cost(parts[name], from, look, seated)
		if cost < least:
			least = cost
			best = {"part": parts[name]}
	var near := to_local(from)
	var ahead := global_basis.inverse() * look
	for point: Dictionary in rig.get("service", []):
		var cost := _cost_of_point(vector(point.at) - near, ahead)
		if cost < least and _in_sight(from, point):
			least = cost
			best = {"point": point}
	return best


## How likely it is that a part is meant, the nearer the less. FAR if it isn't there to be used, or out of reach.
func _cost(part: Part, from: Vector3, look: Vector3, seated: bool) -> float:
	var sided: bool = part.notes.get("role", "") in SIDED
	if part.notes.get("label", "") == "" or (seated and sided):
		return FAR
	var gap := _gap(part, from, look)
	return FAR if gap >= ARM else gap + (0.9 if sided else 0.0)


## The same for a service point, which is a spot without a box.
static func _cost_of_point(off: Vector3, ahead: Vector3) -> float:
	var along := off.dot(ahead)
	var beside := (off - ahead * along).length()
	return along + beside * 6.0 if along > 0.1 and along < ARM and beside < 0.12 else FAR


## How far along the look a part's box is, or a long way.
func _gap(part: Part, from: Vector3, look: Vector3) -> float:
	var into := part.node.global_transform.affine_inverse()
	var start := into * from
	var box := part.box.grow(0.003 if part.notes.role in SMALL else 0.0)
	if box.has_point(start):
		return FAR
	var hit = box.intersects_ray(start, into.basis * look)
	return FAR if hit == null else (hit as Vector3).distance_to(start)


## Whether nothing of hers is between an eye and a service point: the deck, or a hatch that is shut.
func _in_sight(from: Vector3, point: Dictionary) -> bool:
	var to := to_global(vector(point.at))
	var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, 1))
	return hit.is_empty() or hit.position.distance_to(to) < 0.34


## Whether somebody at a place is next to her, near enough to step across.
func beside(where: Vector3) -> bool:
	var near := to_local(where)
	return near.y > -3.0 and near.y < 4.0 and _off(Vector2(near.x, near.z)) < 2.4


## Whether a place in the world is in her hull, or nearly.
func holds(where: Vector3, spare := 0.3) -> bool:
	var near := to_local(where)
	if near.y < float(rig.water.low) - 0.4 or near.y > 9.0:
		return false
	var flat := Vector2(near.x, near.z)
	return Geometry2D.is_point_in_polygon(flat, motion.rim) or motion.rim.size() > 0 and _off(flat) < spare


func _off(flat: Vector2) -> float:
	var least := 99.0
	for n in motion.rim.size():
		least = minf(least, flat.distance_to(Geometry2D.get_closest_point_to_segment(flat, motion.rim[n], motion.rim[(n + 1) % motion.rim.size()])))
	return least


## One step of everything about her. daylight feeds the panels on her roof.
func move(delta: float, depth, daylight: float, storm: float, moored: bool) -> void:
	news_left = maxf(news_left - delta, 0.0)
	horn = maxf(horn - delta, 0.0)
	if on.get("horn", false) and horn <= 0.0:
		turn_on("horn", false)
	_run(delta, daylight, moored)
	_steer(delta)
	_sail(delta, depth)
	transform = motion.rock(delta, storm)
	body.force_update_transform()          # or whoever walks on her would meet her where she was a moment ago
	_work(delta)
	foam.move(motion)


## What goes on in the engine room.
func _run(delta: float, daylight: float, moored: bool) -> void:
	for side: String in engines.sides:
		engines.each[side].lever = lever(side)
		for part: Part in all("start"):
			if part.notes.get("side", "") == side:
				_glow(part, engines.each[side].running)
	engines.move(delta, daylight, on.get("blower", false), moored)
	if on.get("bilge", false):
		engines.water = maxf(engines.water - delta * 0.006 * lerpf(0.1, 1.0, engines.good("bilge")), 0.0)


## Where that takes her, and what stops her.
func _sail(delta: float, depth) -> void:
	var from := motion.at
	var turned := motion.yaw
	if crew or motion.knots() > 0.05 or engines.sides.any(func(side): return engines.each[side].push != 0.0):
		motion.move(delta, engines.sides.map(func(side): return engines.each[side].push), wheel, nudge, anchored())
		motion.stopped_by(depth, get_world_3d().direct_space_state, mine, from, turned)
		_felt()


## A hard knock is written down by the engine room.
func _felt() -> void:
	if motion.knocked > 1.2:
		engines.knock(clampf(motion.knocked / 12.0, 0.05, 0.6))
		say("Aground! Go astern to get her off" if motion.aground else "She has hit something", 5.0)


## The autopilot holds her course until somebody takes the wheel.
func _steer(delta: float) -> void:
	if on.get("autopilot", false):
		wheel = move_toward(wheel, clampf(wrapf(motion.yaw - course, -PI, PI) * 2.5 - motion.turning * 3.0, -0.6, 0.6), delta)
	for part: Part in all("wheel"):
		part.goal = wheel * float(part.notes.to) * 0.75
	for part: Part in all("compass"):
		part.goal = motion.heading()
		part.now = part.goal
		_put(part)
	for part: Part in all("joystick"):
		var tilt := Basis(part.axis, deg_to_rad(nudge.y * float(part.notes.to))) * Basis(vector(part.notes.sideways).normalized(), deg_to_rad(nudge.x * float(part.notes.to)))
		part.node.basis = part.node.basis.slerp(tilt, minf(delta * 8.0, 1.0))


## Where a throttle stands: -1 to 1, and 0 while it is out of gear.
func lever(side: String) -> float:
	for part: Part in all("throttle"):
		if part.notes.get("side", "") == side:
			var gear := float(part.notes.get("ahead", 0.0))
			if absf(part.now) <= gear:
				return 0.0
			var end := float(part.notes.to) if part.now > 0.0 else -float(part.notes.from)
			return signf(part.now) * (absf(part.now) - gear) / (end - gear)
	return 0.0


## Pushes every throttle on. She has one pair of levers, so those of a second helm go along.
func push_levers(by: float) -> void:
	for part: Part in all("throttle"):
		part.goal = clampf(part.goal + by, part.notes.from, part.notes.to)
		part.now = part.goal
		_put(part)


func set_levers(share: float) -> void:
	for part: Part in all("throttle"):
		part.goal = 0.0 if share == 0.0 else lerpf(float(part.notes.get("ahead", 0.0)), float(part.notes.to), share) if share > 0.0 else -lerpf(float(part.notes.get("ahead", 0.0)), -float(part.notes.from), -share)


func compass_point() -> String:
	return "%03d" % (roundi(motion.heading()) % 360)
