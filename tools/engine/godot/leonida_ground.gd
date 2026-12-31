extends Node3D
## The real ground: a flat grid for every 512 m square, bent to the heights by its shader, and solid ground near the viewer.

const SIDE := 512.0
const CELLS := 128          # to a side
const FAR := 1300.0          # metres beyond which a square is drawn with a coarser grid
const PATCH := 32          # cells to a side of a piece of solid ground
const AROUND := 1          # pieces of solid ground each way from the one the viewer is over

var map          # leonida.gd
var fine: ArrayMesh
var coarse: ArrayMesh
var shader: Shader
var heights := {}          # square -> heights, 131 to a side, from the north-west
var patches := {}          # piece -> its body


func fill(main) -> void:
	map = main
	fine = _grid(1)
	coarse = _grid(4)
	shader = load("res://leonida_ground.gdshader")


## A flat grid with a skirt round it, which hides the cracks between squares drawn with different grids.
func _grid(step: int) -> ArrayMesh:
	var count := CELLS / step + 1
	var spots := PackedVector3Array()
	var marks := PackedVector2Array()
	var skirts := PackedVector2Array()
	for row in range(-1, count + 1):
		for col in range(-1, count + 1):
			var at := Vector2(clampi(col, 0, count - 1), clampi(row, 0, count - 1)) / float(count - 1)
			spots.append(Vector3((at.x - 0.5) * SIDE, 0.0, (at.y - 0.5) * SIDE))
			marks.append(at)
			skirts.append(Vector2(1.0 if col < 0 or row < 0 or col == count or row == count else 0.0, 0.0))
	var corners := PackedInt32Array()
	var wide := count + 2
	for row in count + 1:
		for col in count + 1:
			var a := row * wide + col
			corners.append_array([a, a + 1, a + wide, a + 1, a + wide + 1, a + wide])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = spots
	arrays[Mesh.ARRAY_TEX_UV] = marks
	arrays[Mesh.ARRAY_TEX_UV2] = skirts
	arrays[Mesh.ARRAY_INDEX] = corners
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


func lay(node: Node3D, square: Dictionary) -> void:
	var entry: Dictionary = square.ground
	var raw: PackedByteArray = map.read(entry.height)
	heights[Vector2i(square.at[0], square.at[1])] = raw.to_float32_array()
	var paint := ShaderMaterial.new()
	paint.shader = shader
	paint.set_shader_parameter("heights", ImageTexture.create_from_image(Image.create_from_data(CELLS + 3, CELLS + 3, false, Image.FORMAT_RF, raw)))
	paint.set_shader_parameter("cover", _picture(entry.cover, CELLS + 2))
	paint.set_shader_parameter("streets", _picture(entry.street, CELLS * 2 + 2))
	paint.set_shader_parameter("grain", map.world.noise(0.035, false))
	for mesh in [fine, coarse]:
		var part := MeshInstance3D.new()
		part.mesh = mesh
		part.material_override = paint
		part.custom_aabb = AABB(Vector3(-SIDE / 2, entry.low - 14.0, -SIDE / 2), Vector3(SIDE, entry.high - entry.low + 15.0, SIDE))
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if mesh == fine:
			part.visibility_range_end = FAR
		else:
			part.visibility_range_begin = FAR
		node.add_child(part)


func _picture(at: Array, side: int) -> ImageTexture:
	var image := Image.create_from_data(side, side, false, Image.FORMAT_RGBA8, map.read(at))
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


func move(eye: Vector3) -> void:
	var piece := Vector2i(floori((eye.x - map.info.west) / (PATCH * 4.0)), floori((-eye.z - map.info.south) / (PATCH * 4.0)))
	for key in patches.keys():
		if maxi(absi(key.x - piece.x), absi(key.y - piece.y)) > AROUND + 1:
			patches[key].queue_free()
			patches.erase(key)
	for x in range(-AROUND, AROUND + 1):
		for y in range(-AROUND, AROUND + 1):
			var key := piece + Vector2i(x, y)
			if not patches.has(key):
				var body := _patch(key)
				if body:
					patches[key] = body
					add_child(body)


## The height of the ground at a corner of the grid, counted from the map's south-west.
func corner(col: int, row: int) -> float:
	var key := Vector2i(floori(col / float(CELLS)), floori(row / float(CELLS)))
	if not heights.has(key):
		return -300.0
	return heights[key][(1 + CELLS - (row - key.y * CELLS)) * (CELLS + 3) + 1 + col - key.x * CELLS]


## The ground, or the sea, at a spot: metres east and south.
func height(x: float, z: float) -> float:
	return maxf(corner(roundi((x - map.info.west) / 4.0), roundi((-z - map.info.south) / 4.0)), 0.0)


## A piece of ground to stand on.
func _patch(key: Vector2i) -> StaticBody3D:
	if not heights.has(Vector2i(floori(key.x / 4.0), floori(key.y / 4.0))):
		return null
	var first := key * PATCH
	var rows: Array[PackedVector3Array] = []
	for row in PATCH + 1:
		var line := PackedVector3Array()
		for col in PATCH + 1:
			line.append(Vector3(map.info.west + (first.x + col) * 4.0, corner(first.x + col, first.y + row), -(map.info.south + (first.y + row) * 4.0)))
		rows.append(line)
	var faces := PackedVector3Array()
	for row in PATCH:
		var south := rows[row]
		var north := rows[row + 1]
		for col in PATCH:
			faces.append_array([north[col], north[col + 1], south[col], north[col + 1], south[col + 1], south[col]])
	var shape := ConcavePolygonShape3D.new()
	shape.set_faces(faces)
	shape.backface_collision = true
	var form := CollisionShape3D.new()
	form.shape = shape
	var body := StaticBody3D.new()
	body.add_child(form)
	return body
