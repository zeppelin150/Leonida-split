extends Node3D
## Grass round the player, wherever the ground map says there is some.
##
## Two rings follow the camera: thick tufts close by and bigger, sparser ones further out. The
## shader places them, so walking costs nothing here.

const Where := preload("res://where.gd")
const RINGS := [[38.0, 0.40, 1.0, 7, 0.17], [120.0, 1.15, 1.25, 8, 0.42]]          # width, spacing, height, blades, how far a tuft spreads

var fields: Array = []
var paints: Array[ShaderMaterial] = []
var now := -1


func fill(noise: Texture2D, folder: String) -> void:
	var bytes := FileAccess.get_file_as_bytes(Where.file(folder, "ground.bin"))
	for info in Where.data(folder, "ground.json"):
		var count := int(info.cols) * int(info.rows)
		var tall := Image.create_from_data(int(info.cols), int(info.rows), false, Image.FORMAT_RH, bytes.slice(int(info.heights), int(info.heights) + count * 2))
		var cover := Image.create_from_data(int(info.cols), int(info.rows), false, Image.FORMAT_RG8, bytes.slice(int(info.grass), int(info.grass) + count * 2))
		fields.append({"at": Vector2(info.at[0], -info.at[1]), "size": Vector2(info.size[0], info.size[1]), "samples": Vector2(info.cols, info.rows),
				"heights": ImageTexture.create_from_image(tall), "cover": ImageTexture.create_from_image(cover)})
	for ring in RINGS:
		_ring(ring, noise)
	move(Vector3.ZERO)          # so that it knows its ground from the start, or a patch of it follows whoever comes to the island over the sea


func _ring(ring: Array, noise: Texture2D) -> void:
	var paint := ShaderMaterial.new()
	paint.shader = load("res://grass.gdshader")
	paint.set_shader_parameter("grain", noise)
	paint.set_shader_parameter("span", ring[0])
	paint.set_shader_parameter("tall", ring[2])
	paints.append(paint)
	var side := int(float(ring[0]) / float(ring[1]))
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = _tuft(ring[3], ring[4])
	many.instance_count = side * side
	for i in side * side:
		var at: Vector3 = Vector3(i % side, 0, i / side) * float(ring[1])
		many.set_instance_transform(i, Transform3D(Basis(Vector3.UP, fposmod(i * 2.399, TAU)), at))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.material_override = paint
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-10000, -50, -10000), Vector3(20000, 300, 20000))          # the shader moves it, so it must never be culled
	add_child(node)


## A few narrow blades leaning out from one root, a metre tall before the shader shrinks them.
func _tuft(blades: int, spread: float) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in blades:
		var a := i * 2.399
		var out := Vector3(cos(a), 0, sin(a))
		var side := Vector3(-out.z, 0, out.x) * spread * 0.16
		var root := out * spread * (0.25 + 0.5 * fposmod(i * 0.618, 1.0))
		var bend := root + out * spread * 0.35 + Vector3.UP * 0.6
		var tip := root + out * spread * (0.8 + 0.4 * fposmod(i * 0.37, 1.0)) + Vector3.UP * (0.8 + 0.2 * fposmod(i * 0.71, 1.0))
		for p in [root - side, root + side, bend - side * 0.7, root + side, bend + side * 0.7, bend - side * 0.7, bend - side * 0.7, bend + side * 0.7, tip]:
			tool.add_vertex(p)
	return tool.commit()


## Picks the map the camera is over. Nothing to do while it stays the same.
func move(eye: Vector3) -> void:
	var found := 0
	for i in fields.size():
		var off: Vector2 = (Vector2(eye.x, eye.z) - fields[i].at).abs()
		if off.x < fields[i].size.x * 0.5 and off.y < fields[i].size.y * 0.5:
			found = i
	visible = eye.y < 140.0 and eye.y > -0.5
	if found == now:
		return
	now = found
	for paint in paints:
		paint.set_shader_parameter("heights", fields[now].heights)
		paint.set_shader_parameter("cover", fields[now].cover)
		paint.set_shader_parameter("middle", fields[now].at)
		paint.set_shader_parameter("size", fields[now].size)
		paint.set_shader_parameter("samples", fields[now].samples)
