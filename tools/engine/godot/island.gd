extends Node3D
## One island and everything on it: ground, streets, buildings, plants, people, traffic, boats, aircraft and events.
##
## Positions in here are metres from the island's own middle. While the viewer is at this island that is also the
## middle of the world (see main.gd), so the scripts it runs never have to tell the two apart.

const Where := preload("res://where.gd")
const Life := preload("res://life.gd")
const Traffic := preload("res://traffic.gd")
const Flights := preload("res://flights.gd")
const Duty := preload("res://duty.gd")
const Party := preload("res://party.gd")
const Places := preload("res://places.gd")
const Beacons := preload("res://beacons.gd")
const Grass := preload("res://grass.gd")
const Fleet := preload("res://fleet.gd")
const Doors := preload("res://doors.gd")
const Stage := preload("res://stage.gd")
const SHADERS := {"glass": "window", "tile": "tile", "lawn": "lawn"}
const GROWS := ["palm", "royal_palm", "shade", "mango", "banana", "mangrove", "bush", "seagrape", "hedge", "bougainvillea"]          # what has leaves that could hang before a camera
const FINEST := 450.0          # a building is drawn until it is this many times its own size away, about two pixels

var folder: String
var info: Dictionary
var world                       # main.gd: the clock, the weather, the player and the paints both islands use
var player
var day
var weather
var sounds
var life := Life.new()
var traffic := Traffic.new()
var flights := Flights.new()
var duty := Duty.new()
var places := Places.new()
var beacons := Beacons.new()
var grass := Grass.new()
var fleet := Fleet.new()
var doors := Doors.new()
var stage := Stage.new()
var parties: Array = []          # [Party, the hours it runs]
var meshes := {}          # people, animals, vehicles and whatever the events use
var kit := {}          # plants, rocks and small props
var posts := PackedVector3Array()          # street lamps
var crowns := {}          # the leaves of everything that grows, in squares of 20 m: where they are and how far they reach
var shapes := {}
var seen := {}
var moved := {}          # parked cars that make_room.py takes out of our models: where they stand in the island's file, and how far they go


func fill(main, from: String) -> void:
	world = main
	folder = from
	info = Where.data(folder, "island.json")
	for key in ["player", "day", "weather", "sounds"]:
		set(key, world.get(key))
	var copies: Dictionary = Where.data(folder, "scatter.json")
	var moves: Array = copies.get("moved", [])
	for i in range(0, moves.size(), 5):
		moved[_spot(moves[i], moves[i + 1])] = Vector3(moves[i + 2], moves[i + 4], -moves[i + 3])
	for part in ["terrain", "roads", "town"]:
		var scene: Node3D = (load(Where.file(folder, part + ".glb")) as PackedScene).instantiate()
		add_child(scene)
		_prepare(scene, part)
	kit = _scatter("kit", copies)
	_living()
	add_child(places)
	places.fill(info.owned, player)
	add_child(grass)
	grass.fill(world.noise(0.035, false), folder)
	add_child(beacons)
	beacons.fill(info.beacons)
	beacons.towers(info.search)


## Where it lies from another island: metres east and north.
func from(other) -> Vector3:
	return Vector3(info.world[0] - other.info.world[0], 0.0, other.info.world[1] - info.world[1])


## How far a spot is from this island's ground, the far keys included. The spot is in the island's own metres.
func distance(at: Vector3) -> float:
	var span: Array = info.span
	return Vector2(maxf(maxf(span[0] - at.x, at.x - span[1]), 0.0), maxf(maxf(span[2] + at.z, -at.z - span[3]), 0.0)).length()


## People, animals, boats, aircraft and traffic.
func _living() -> void:
	var data: Dictionary = Where.data(folder, "life.json")
	meshes = _scatter("life", data.still)
	add_child(life)
	life.fill(data, meshes)
	add_child(traffic)
	traffic.fill(data, meshes)
	add_child(flights)
	flights.fill(data.flights, meshes)
	add_child(duty)
	duty.fill(data, meshes)
	add_child(fleet)
	fleet.fill(data, meshes)
	var events: Dictionary = Where.data(folder, "events.json")
	add_child(doors)
	doors.fill(events.get("doors", []), meshes)
	add_child(stage)
	stage.fill(events, meshes, self)
	for at in info.lamps:
		posts.append(Vector3(at[0], at[2], -at[1]))
	for one in info.parties:
		var party := Party.new()
		party.position = Vector3(one.at[0], one.at[2], -one.at[1])
		add_child(party)
		parties.append([party, life.hours[one.hours]])


## Everything, while the viewer is here.
func move(delta: float, eye: Vector3) -> void:
	life.move(delta, eye, day.hour, weather.wet)
	traffic.move(delta, player.position, day.hour)
	duty.move(delta, day.hour, eye)
	doors.move(delta, player.position)
	stage.move(minf(delta, 0.1), day.total, eye)
	stage.caption.visible = not world.ride.on()          # V changes the view up there, so nothing should say it does something else
	for one in parties:
		one[0].move(Life.open(one[1], day.hour) and weather.wet < 0.35, day.night)
	grass.move(eye)
	drift(delta, eye)


## Only what can be made out from the other island or from the air between them.
func drift(delta: float, eye: Vector3) -> void:
	flights.move(minf(delta, 0.2))
	fleet.move(delta, day.total, eye, weather.wet, weather.storm)
	beacons.move(day.night, Time.get_ticks_msec() * 0.001)


## The viewer has come here from the other island, or gone there.
func attend(on: bool) -> void:
	for part in [life, traffic, duty, grass]:
		part.visible = on
	if on:
		places._load()
		return
	stage.leave()
	for one in parties:
		one[0].move(false, 0.0)


func _prepare(node: Node, part: String) -> void:
	if node is MeshInstance3D:
		_prepare_mesh(node, part, node.mesh.resource_name.trim_prefix(part + "_"))      # Godot puts the file name in front
	for child in node.get_children():
		if not child is StaticBody3D:
			_prepare(child, part)


## How far off it's drawn, whether it throws a shadow, its paint, and something to walk into.
func _prepare_mesh(node: MeshInstance3D, part: String, kind: String) -> void:
	if kind.begins_with("car_"):
		node.visibility_range_end = 600.0
		node.position += moved.get(_spot(node.position.x, -node.position.z), Vector3.ZERO)
	elif kind == "wires":
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF          # too thin for the shadow map: they come out as dashes
	elif part == "town":
		node.visibility_range_end = maxf(node.mesh.get_aabb().size.length() * FINEST, 3500.0)
	if part == "terrain":
		_ground(node)
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_dress(node.mesh, kind)
	if kind != "wires" and kind != "lot_lines":
		_solid(node)


func _spot(east: float, north: float) -> Vector2i:
	return Vector2i(roundi(east * 100.0), roundi(north * 100.0))


## Lit windows on buildings, tile and grass on the promenade, and lamps for the clock to switch on.
func _dress(mesh: Mesh, kind: String) -> void:
	if seen.has(mesh):
		return
	seen[mesh] = true
	day.remember(mesh)
	for i in mesh.get_surface_count():
		var old := mesh.surface_get_material(i)
		var paint := _special(old.resource_name if old else "", kind)
		if paint:
			mesh.surface_set_material(i, paint)


## The material to use instead of a plain one, or null to leave it.
func _special(title: String, kind: String) -> Material:
	if title == "glass" and (kind.begins_with("home_") or kind.begins_with("owned_")):
		return _clear_glass()
	if not SHADERS.has(title) or kind.begins_with("car_"):
		return null
	var file: String = SHADERS[title]
	var surfaces: Dictionary = world.surfaces
	if not surfaces.has(file):
		surfaces[file] = ShaderMaterial.new()
		surfaces[file].shader = load("res://%s.gdshader" % file)
		if file == "lawn":
			surfaces[file].set_shader_parameter("grain", world.noise(0.035, false))
	return surfaces[file]


## Swaps the plain picture for a shader that adds grain up close.
func _ground(node: MeshInstance3D) -> void:
	var picture := (node.mesh.surface_get_material(0) as BaseMaterial3D).albedo_texture
	if not seen.has(picture):
		var paint := ShaderMaterial.new()
		paint.shader = load("res://ground.gdshader")
		paint.set_shader_parameter("island", picture)
		paint.set_shader_parameter("grain", world.noise(0.035, false))
		paint.set_shader_parameter("concrete", 1.0 if folder == "sol" else 0.0)
		seen[picture] = paint
	node.material_override = seen[picture]


## Windows you can see through, for the buildings you can walk into.
func _clear_glass() -> StandardMaterial3D:
	if not world.surfaces.has("clear"):
		var pane := StandardMaterial3D.new()
		pane.albedo_color = Color(0.55, 0.72, 0.76, 0.18)
		pane.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		pane.roughness = 0.05
		world.surfaces["clear"] = pane
	return world.surfaces["clear"]


## Plants and small props: one mesh each, drawn in batches by 200 m square.
func _scatter(file: String, copies: Dictionary) -> Dictionary:
	var scene: Node3D = (load(Where.file(folder, file + ".glb")) as PackedScene).instantiate()
	var made := {}
	for kind: Array in _kinds(scene, file, copies):
		var title: String = kind[0]
		var mesh: Mesh = kind[1]
		var list: Array = kind[2]
		made[title] = mesh
		day.remember(mesh)
		var cells := {}
		var crown := _crown(title, mesh.get_aabb())
		for i in range(0, list.size(), 5):
			var cell := Vector2i(floori(list[i] / 200.0), floori(list[i + 1] / 200.0))
			var turn := Basis(Vector3.UP, -deg_to_rad(list[i + 3])).scaled(Vector3.ONE * float(list[i + 4]))
			if not cells.has(cell):
				cells[cell] = []
			cells[cell].append(Transform3D(turn, Vector3(list[i], list[i + 2], -list[i + 1])))
			if crown.w > 0.0:
				_grown(cells[cell][-1], crown)
			if title.begins_with("street_light"):
				var lamp: AABB = mesh.get_aabb()          # at the end of its arm, a little below the top
				posts.append(cells[cell][-1] * Vector3(0, lamp.end.y * 0.91, lamp.position.z * 0.86))
			elif title.begins_with("prop_utility_pole"):
				posts.append(cells[cell][-1] * Vector3(0, 6.1, -1.7))
		for cell in cells:
			_batch(mesh, title, cells[cell])
	scene.free()
	return made


## What stands about in a file: how each kind is called, its mesh, and where the copies are. Rocks lie about by the thousand in only two shapes, so each
## of those is shared out among three meshes. That makes room for every look of our own rock (see shop_swaps.gd).
func _kinds(scene: Node3D, file: String, copies: Dictionary) -> Array:
	var out: Array = []
	for node: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		var title: String = node.mesh.resource_name.trim_prefix(file + "_")
		var list: Array = copies.get(title, [])
		var shares := 3 if title.begins_with("sea_rock_") else 1
		for k in shares:
			var part: Array = []
			for i in range(k * 5, list.size(), shares * 5):
				part.append_array(list.slice(i, i + 5))
			out.append(["sea_rock_%02d" % (title.to_int() + 2 * k) if shares > 1 else title, node.mesh.duplicate() if k else node.mesh, part if shares > 1 else list])
	return out


## Where a plant's leaves are, above its foot, and how far they reach. Nothing for what doesn't grow.
func _crown(title: String, size: AABB) -> Vector4:
	if not GROWS.any(func(kind: String): return title.begins_with(kind)):
		return Vector4.ZERO
	var reach := maxf(size.size.x, size.size.z) * 0.55
	var middle := size.get_center()          # a leaning palm has its crown beside its foot
	return Vector4(middle.x, maxf(size.end.y - reach * 0.7, reach * 0.5), middle.z, reach)


func _grown(spot: Transform3D, crown: Vector4) -> void:
	var at := spot * Vector3(crown.x, crown.y, crown.z)
	var square := Vector2i(floori(at.x / 20.0), floori(at.z / 20.0))
	if not crowns.has(square):
		crowns[square] = []
	crowns[square].append(Vector4(at.x, at.y, at.z, crown.w * spot.basis.get_scale().x))


## Whether leaves hang before somebody who looks from one place to another: in the first six metres of the way.
func overgrown(from: Vector3, to: Vector3) -> bool:
	var ahead := from + (to - from).limit_length(6.0)
	var square := Vector2i(floori(from.x / 20.0), floori(from.z / 20.0))
	for i in range(-1, 2):
		for j in range(-1, 2):
			for crown: Vector4 in crowns.get(square + Vector2i(i, j), []):
				var at := Vector3(crown.x, crown.y, crown.z)
				if Geometry3D.get_closest_point_to_segment(at, from, ahead).distance_to(at) < crown.w:
					return true
	return false


func _batch(mesh: Mesh, title: String, spots: Array) -> void:
	var middle := Vector3.ZERO
	for spot: Transform3D in spots:
		middle += spot.origin / spots.size()
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = mesh
	many.instance_count = spots.size()
	for i in spots.size():
		many.set_instance_transform(i, (spots[i] as Transform3D).translated(-middle))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.position = middle
	node.visibility_range_end = _reach(title)
	if title.begins_with("prop_") or _reach(title) < 500.0:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if title.contains("fence") or title.contains("light") else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	add_child(node)


## How far away a small thing is still drawn.
func _reach(title: String) -> float:
	for tall in ["palm", "shade", "mangrove", "mango"]:
		if title.contains(tall):
			return 1500.0
	if title.contains("coral") or title.contains("seagrass") or title.begins_with("sponge") or title.begins_with("person-lie"):
		return 160.0
	for middling in ["street_light", "utility_pole", "fence", "traffic", "seagrape"]:
		if title.contains(middling):
			return 550.0
	return 300.0


func _solid(node: MeshInstance3D) -> void:
	if not shapes.has(node.mesh):
		var shape: ConcavePolygonShape3D = node.mesh.create_trimesh_shape()
		shape.backface_collision = true
		shapes[node.mesh] = shape
	var body := StaticBody3D.new()
	var form := CollisionShape3D.new()
	form.shape = shapes[node.mesh]
	body.add_child(form)
	node.add_child(body)


func district(east: float, north: float) -> String:
	for i in range(info.districts.size() - 1, -1, -1):
		for ring in info.districts[i].rings:
			var line := PackedVector2Array()
			for p in ring:
				line.append(Vector2(p[0], p[1]))
			if Geometry2D.is_point_in_polygon(Vector2(east, north), line):
				return info.districts[i].name
	return "At sea"
