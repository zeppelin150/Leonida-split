extends Node3D
## The game's own Leonida as a white box: its real ground, streets, lakes, buildings and street furniture, each at its
## real place and size and under its real name, but as plain blocks. tools/leonida/pack.py writes what this reads.
##
## Positions in here are the game's own metres: X east, Z south, with the game's zero at this node.

const Ground := preload("res://leonida_ground.gd")
const Things := preload("res://leonida_things.gd")
const Marks := preload("res://leonida_marks.gd")
const FOLDER := "res://leonida/"
const LAND := Rect2(-8300, -9900, 11200, 17100)          # east and south: where the viewer is on this map rather than on an island
const SIGHT := 700.0          # metres at which a building can still be named
const KINDS := {2: "pier or deck", 3: "mast", 4: "tank", 5: "boat or ship", 6: "roof", 8: "sign"}
const NEAR_STREET := 24.0

var info: Dictionary
var file: FileAccess
var world
var ground := Ground.new()
var things := Things.new()
var marks := Marks.new()
var paints := {}
var filled := false


static func there() -> bool:
	return FileAccess.file_exists(FOLDER + "leonida.json")


## Reads everything. `tell` is called with how far it is, from 0 to 1.
func fill(main, tell := Callable()) -> void:
	world = main
	info = JSON.parse_string(FileAccess.get_file_as_string(FOLDER + "leonida.json"))
	file = FileAccess.open(FOLDER + "leonida.bin", FileAccess.READ)
	_paints()
	add_child(ground)
	ground.fill(self)
	add_child(things)
	things.fill(self)
	for n in info.squares.size():
		_square(info.squares[n])
		if n % 24 == 0 and tell.is_valid():
			tell.call(float(n) / info.squares.size())
			await get_tree().process_frame
	add_child(marks)
	marks.fill(self)
	filled = true


## One packed block of the file.
func read(at: Array) -> PackedByteArray:
	file.seek(int(at[0]))
	return file.get_buffer(int(at[1])).decompress(int(at[2]), FileAccess.COMPRESSION_ZSTD)


func _paints() -> void:
	for title in ["blocks", "water"]:
		var paint := ShaderMaterial.new()
		paint.shader = load("res://leonida_%s.gdshader" % title)
		paints[title] = paint
	paints.water.set_shader_parameter("waves", world.noise(0.012, true))


func _square(square: Dictionary) -> void:
	var node := Node3D.new()
	node.position = Vector3(square.middle[0], 0.0, -square.middle[1])
	add_child(node)
	if square.has("ground"):
		ground.lay(node, square)
	for title in ["blocks", "decks"]:
		if square.has(title):
			_solid(_mesh(node, square[title], paints.blocks), square[title])
	for title in ["water", "pools"]:
		if square.has(title):
			_mesh(node, square[title], paints.water).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _mesh(node: Node3D, entry: Dictionary, paint: Material) -> MeshInstance3D:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = read(entry.spots).to_vector3_array()
	arrays[Mesh.ARRAY_NORMAL] = read(entry.faces).to_vector3_array()
	arrays[Mesh.ARRAY_TEX_UV] = read(entry.marks).to_vector2_array()
	arrays[Mesh.ARRAY_INDEX] = read(entry.corners).to_int32_array()
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(0, paint)
	var out := MeshInstance3D.new()
	out.mesh = mesh
	node.add_child(out)
	return out


## Something to walk into, which also knows the names of the blocks it is made of.
func _solid(node: MeshInstance3D, entry: Dictionary) -> void:
	var body := StaticBody3D.new()
	var form := CollisionShape3D.new()
	var shape: ConcavePolygonShape3D = node.mesh.create_trimesh_shape()
	shape.backface_collision = true
	form.shape = shape
	body.add_child(form)
	node.add_child(body)
	if entry.has("table"):
		body.set_meta("first", read(entry.first).to_int32_array())
		body.set_meta("table", read(entry.table).to_float32_array())
	body.set_meta("real", true)


func move(from: Vector3) -> void:
	if not filled:
		return
	var eye := from - position
	if distance(eye) < 1500.0:
		ground.move(eye)
		things.move(eye)
	marks.visible = world.player.flying
	if marks.visible:
		marks.move(eye)


## The middle of the world has moved, and this map with it.
func shift(to: Vector3) -> void:
	position = to
	things.soften()


## Where the lamps are near the viewer, for the lights that come on at dusk.
func lamps() -> PackedVector3Array:
	return things.lamps() if world.day.night > 0.1 else PackedVector3Array()


## How far a spot is from this map's land.
func distance(at: Vector3) -> float:
	var near := Vector2(clampf(at.x, LAND.position.x, LAND.end.x), clampf(at.z, LAND.position.y, LAND.end.y))
	return near.distance_to(Vector2(at.x, at.z))


## The street the viewer is on, if it has a name, and the town or district.
func place(at: Vector3) -> String:
	var street := ""
	var best := NEAR_STREET
	var key := "%d,%d" % [floori((at.x - info.west) / info.chunk), floori((-at.z - info.south) / info.chunk)]
	for spot in info.streets.get(key, []):
		var far := Vector2(spot[1] - at.x, -spot[2] - at.z).length()
		if far < best:
			best = far
			street = spot[0]
	var town := ""
	best = 2600.0
	for spot in info.places:
		var far := Vector2(spot[2] - at.x, -spot[3] - at.z).length() * (0.6 if spot[0] in ["town", "city"] else 1.0)
		if far < best:
			best = far
			town = spot[1]
	return ", ".join([street, town if town else "Leonida"].filter(func(word): return word != ""))


## What the middle of the view is on: a building by its name in the game, or the nearest small thing to the line of sight.
func looking_at(camera: Camera3D) -> String:
	var from := camera.global_position
	var ahead := -camera.global_basis.z
	var hit := camera.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + ahead * SIGHT, 1, [world.player.get_rid()]))
	var far := SIGHT if hit.is_empty() else from.distance_to(hit.position)
	var small := things.nearest(from - position, ahead, minf(far + 1.0, 45.0))
	if small:
		return small
	if hit.is_empty() or not hit.collider or not hit.collider.has_meta("table"):
		return ""
	return _block(hit.collider, hit.face_index, far)


func _block(body: Node, face: int, far: float) -> String:
	var n: int = (body.get_meta("first") as PackedInt32Array).bsearch(face, false) - 1
	var row: PackedFloat32Array = body.get_meta("table").slice(n * 10, n * 10 + 10)
	var title: String = info.names[int(row[7])]
	var called: String = info.names[int(row[8])]
	var what: String = title if title else "a building with no known name" if int(row[6]) == 1 else "a building the game's list doesn't have as one piece"
	var size := "%.1f x %.1f m, %.1f m high" % [row[4], row[5], row[3] - maxf(row[2], row[9])]
	return "  ".join([called, what, KINDS.get(int(row[6]), ""), size, "%d m away" % far].filter(func(word): return word != ""))
