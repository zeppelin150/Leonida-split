extends Node3D
## A set of meshes drawn many times over, refilled every frame with only the copies near the player.

var kinds := {}       # title -> MultiMesh
var counts := {}
var nodes := {}
var low := {}         # title -> corners of the box round the copies being shown
var high := {}


func add_kind(title: String, mesh: Mesh, most: int, shader: Shader = null) -> void:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = shader != null
	many.mesh = dressed(mesh, shader) if shader else mesh
	many.instance_count = most
	many.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.visible = false
	add_child(node)
	kinds[title] = many
	nodes[title] = node
	counts[title] = 0
	low[title] = Vector3.INF
	high[title] = -Vector3.INF


func start() -> void:
	for title in kinds:
		counts[title] = 0
		low[title] = Vector3.INF
		high[title] = -Vector3.INF


func show_one(title: String, where: Transform3D, own := Color()) -> void:
	var many: MultiMesh = kinds[title]
	var n: int = counts[title]
	if n >= many.instance_count:
		return
	many.set_instance_transform(n, where)
	if many.use_custom_data:
		many.set_instance_custom_data(n, Color(fposmod(own.r, TAU), own.g, own.b, own.a))          # kept at half precision, so a stride counter mustn't grow
	counts[title] = n + 1
	low[title] = low[title].min(where.origin)
	high[title] = high[title].max(where.origin)


func finish() -> void:
	for title in kinds:
		kinds[title].visible_instance_count = counts[title]
		nodes[title].visible = counts[title] > 0
		if counts[title] > 0:          # a tight box, because the shadow map stretches to cover every caster
			nodes[title].custom_aabb = AABB(low[title], high[title] - low[title]).grow(16.0)


## A copy of the mesh whose paint goes through one of our shaders. Glass keeps its own colour.
static func dressed(mesh: Mesh, shader: Shader, settings := {}) -> Mesh:
	var copy: Mesh = mesh.duplicate()
	for i in copy.get_surface_count():
		var old := copy.surface_get_material(i) as BaseMaterial3D
		var paint := ShaderMaterial.new()
		paint.shader = shader
		if old and not old.vertex_color_use_as_albedo:
			paint.set_shader_parameter("tint", Vector3(old.albedo_color.r, old.albedo_color.g, old.albedo_color.b))
		for key in settings:
			paint.set_shader_parameter(key, settings[key])
		copy.surface_set_material(i, paint)
	return copy
