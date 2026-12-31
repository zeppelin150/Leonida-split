extends Node3D
## The small things on the real map: lamps, poles, fences, bins, benches, containers, rocks. Each is a plain shape at its
## real size, brought in by 128 m squares round the viewer, and solid close by.

const NEAR := 460.0          # metres within which squares are brought in
const FAR := 580.0          # and beyond which they are dropped
const SOLID := 110.0
const HIGH := 420.0          # from higher up than this nobody sees them
const FORMS := 5          # box, fence, post, stone, round: see props.py

var map          # leonida.gd
var meshes: Array[Mesh] = []
var paint := StandardMaterial3D.new()
var cells := {}          # square -> {nodes, buffers, names, body, shapes}
var middle := Vector2i(99999, 0)
var wanted: Array = []          # squares still to bring in, nearest last
var lit := {}          # the names of lamps, by number
var glow := PackedVector3Array()
var glow_from := Vector2i(99999, 0)          # the square the viewer was in when the lamps were last counted, and how many squares there were
var glow_count := 0


func fill(main) -> void:
	map = main
	for n in map.info.names.size():
		if map.info.names[n].begins_with("prop_am_streetlight"):
			lit[n] = true
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.roughness = 0.9
	var box := BoxMesh.new()
	var stone := SphereMesh.new()
	stone.radial_segments = 7
	stone.rings = 3
	var round_one := CylinderMesh.new()
	round_one.top_radius = 0.5
	round_one.bottom_radius = 0.5
	round_one.height = 1.0
	round_one.radial_segments = 10
	round_one.rings = 0
	meshes = [box, _fence(box), box, stone, round_one]


## Posts and rails that fill a block one metre each way.
func _fence(box: BoxMesh) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for x in [-0.485, 0.0, 0.485]:
		tool.append_from(box, 0, Transform3D(Basis.from_scale(Vector3(0.03, 1.0, 0.8)), Vector3(x, 0.0, 0.0)))
	for y in [-0.42, -0.14, 0.14, 0.47]:
		tool.append_from(box, 0, Transform3D(Basis.from_scale(Vector3(1.0, 0.035, 0.5)), Vector3(0.0, y, 0.0)))
	return tool.commit()


func move(eye: Vector3) -> void:
	var side: float = map.info.cell
	var here := Vector2i(floori(eye.x / side), floori(-eye.z / side))
	if here != middle:
		middle = here
		_plan(eye)
	if wanted.size() and eye.y < HIGH:
		_bring(wanted.pop_back())
	for key in cells:
		var near := _gap(key, eye) < SOLID and eye.y < 60.0
		if near and not cells[key].body.is_valid():
			_harden(cells[key], key)
			break          # one square a frame is enough


## How far a square is from the viewer.
func _gap(key: Vector2i, eye: Vector3) -> float:
	var side: float = map.info.cell
	return Vector2(maxf(maxf(key.x * side - eye.x, eye.x - (key.x + 1) * side), 0.0), maxf(maxf(key.y * side + eye.z, -eye.z - (key.y + 1) * side), 0.0)).length()


func _plan(eye: Vector3) -> void:
	for key in cells.keys():
		if _gap(key, eye) > FAR:
			_drop(key)
	wanted.clear()
	var reach := ceili(NEAR / map.info.cell)
	for x in range(-reach, reach + 1):
		for y in range(-reach, reach + 1):
			var key := middle + Vector2i(x, y)
			if not cells.has(key) and map.info.cells.has("%d,%d" % [key.x, key.y]) and _gap(key, eye) < NEAR:
				wanted.append(key)
	wanted.sort_custom(func(a, b): return _gap(a, eye) > _gap(b, eye))


func _bring(key: Vector2i) -> void:
	var side: float = map.info.cell
	var cell := {nodes = [], buffers = [], names = [], body = RID(), shapes = []}
	var entry: Dictionary = map.info.cells["%d,%d" % [key.x, key.y]]
	for form in entry:
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.use_colors = true
		many.mesh = meshes[int(form)]
		var buffer: PackedFloat32Array = map.read(entry[form][0]).to_float32_array()
		many.instance_count = buffer.size() / 16
		many.buffer = buffer
		var node := MultiMeshInstance3D.new()
		node.multimesh = many
		node.material_override = paint
		node.position = Vector3((key.x + 0.5) * side, 0.0, -(key.y + 0.5) * side)
		add_child(node)
		cell.nodes.append(node)
		cell.buffers.append(buffer)
		cell.names.append(map.read(entry[form][1]).to_int32_array())
	cells[key] = cell


func _drop(key: Vector2i) -> void:
	for node in cells[key].nodes:
		node.queue_free()
	if cells[key].body.is_valid():
		PhysicsServer3D.free_rid(cells[key].body)
	for shape in cells[key].shapes:
		PhysicsServer3D.free_rid(shape)
	cells.erase(key)


## Makes a square's things solid, apart from the ones that are too small to notice.
func _harden(cell: Dictionary, key: Vector2i) -> void:
	var side: float = map.info.cell
	cell.body = PhysicsServer3D.body_create()
	PhysicsServer3D.body_set_mode(cell.body, PhysicsServer3D.BODY_MODE_STATIC)
	PhysicsServer3D.body_set_space(cell.body, get_world_3d().space)
	PhysicsServer3D.body_set_state(cell.body, PhysicsServer3D.BODY_STATE_TRANSFORM, Transform3D(Basis.IDENTITY, global_position + Vector3((key.x + 0.5) * side, 0.0, -(key.y + 0.5) * side)))
	for buffer: PackedFloat32Array in cell.buffers:
		for i in range(0, buffer.size(), 16):
			var place := _place(buffer, i)
			var size := place.basis.get_scale()
			if size.y > 0.6 and maxf(size.x, size.z) > 0.15 and place.basis.determinant() > 1e-6:
				var shape := PhysicsServer3D.box_shape_create()
				PhysicsServer3D.shape_set_data(shape, size * 0.5)
				PhysicsServer3D.body_add_shape(cell.body, shape, Transform3D(place.basis.orthonormalized(), place.origin))
				cell.shapes.append(shape)


func _place(buffer: PackedFloat32Array, i: int) -> Transform3D:
	return Transform3D(Vector3(buffer[i], buffer[i + 4], buffer[i + 8]), Vector3(buffer[i + 1], buffer[i + 5], buffer[i + 9]), Vector3(buffer[i + 2], buffer[i + 6], buffer[i + 10]), Vector3(buffer[i + 3], buffer[i + 7], buffer[i + 11]))


## Lets go of everything solid, so that it's made again where this map is now.
func soften() -> void:
	glow_count = 0
	for key in cells:
		if cells[key].body.is_valid():
			PhysicsServer3D.free_rid(cells[key].body)
			for shape in cells[key].shapes:
				PhysicsServer3D.free_rid(shape)
			cells[key].body = RID()
			cells[key].shapes = []


## The name and size of the small thing nearest to a line of sight, or nothing.
func nearest(from: Vector3, ahead: Vector3, reach: float) -> String:
	var best := 0.05          # how far off the line it may be for each metre away
	var found := ""
	var side: float = map.info.cell
	for key in cells:
		if _gap(key, from) > reach:
			continue
		var cell: Dictionary = cells[key]
		var eye := from - Vector3((key.x + 0.5) * side, 0.0, -(key.y + 0.5) * side)
		for n in cell.buffers.size():
			var buffer: PackedFloat32Array = cell.buffers[n]
			for i in range(0, buffer.size(), 16):
				var gap := Vector3(buffer[i + 3], buffer[i + 7], buffer[i + 11]) - eye
				var along := gap.dot(ahead)
				if along > 0.5 and along < reach:
					var off := (gap - ahead * along).length() / along
					if off < best:
						best = off
						found = _say(cell, n, i, along)
	return found


func _say(cell: Dictionary, n: int, i: int, far: float) -> String:
	var size := _place(cell.buffers[n], i).basis.get_scale()
	return "%s  %.1f x %.1f m, %.1f m high  %d m away" % [map.info.names[cell.names[n][i / 16]], maxf(size.x, size.z), minf(size.x, size.z), size.y, far]


## Where the lamps are in the squares round the viewer. Counted again only when those change.
func lamps() -> PackedVector3Array:
	if glow_from == middle and glow_count == cells.size():
		return glow
	glow_from = middle
	glow_count = cells.size()
	glow = PackedVector3Array()
	var side: float = map.info.cell
	for key in cells:
		var cell: Dictionary = cells[key]
		var corner := global_position + Vector3((key.x + 0.5) * side, -0.3, -(key.y + 0.5) * side)
		for n in cell.buffers.size():
			for i in cell.names[n].size():
				if lit.has(cell.names[n][i]) and cell.buffers[n][i * 16 + 5] < 0.5:          # the arm, not the pole
					glow.append(corner + Vector3(cell.buffers[n][i * 16 + 3], cell.buffers[n][i * 16 + 7], cell.buffers[n][i * 16 + 11]))
	return glow
