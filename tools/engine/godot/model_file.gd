extends RefCounted
## One .glb read while the program runs: its meshes, its size, and a light version of it to bump into.
##
## Scans are heavy, so far copies are drawn from simpler versions made here, and pictures past 4096 are shrunk.

const PICTURE := 4096
const SOLID := 24000          # triangles you can walk into, at most
const PICTURES := [BaseMaterial3D.TEXTURE_ALBEDO, BaseMaterial3D.TEXTURE_METALLIC, BaseMaterial3D.TEXTURE_ROUGHNESS, BaseMaterial3D.TEXTURE_NORMAL,
		BaseMaterial3D.TEXTURE_AMBIENT_OCCLUSION, BaseMaterial3D.TEXTURE_EMISSION]

var parts: Array = []          # [Mesh, where it sits in the file]
var distant: Mesh          # a plain version of the whole, for copies far off, if the file brought one
var shade: Mesh          # what throws its shadow, if that is less to draw than what one sees
var paints: Array[BaseMaterial3D] = []
var tints := {}          # paint -> the colour it came with
var faces := PackedVector3Array()          # corners of the triangles to bump into, in the file's own units
var box := AABB()
var triangles := 0
var lamps: Array = []          # where its lamps hang, how strong they are and their colour, seven numbers each
var exact := false          # whether it is known to be in metres and to stand on its own origin, turned the right way
var shrunk := {}          # picture -> the one to use


## Whether there was anything in it to draw.
func read(path: String) -> bool:
	var papers := GLTFDocument.new()
	var state := GLTFState.new()
	if papers.append_from_file(path, state) != OK:
		return false
	var scene := papers.generate_scene(state)
	if scene == null:
		return false
	for node: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		if node.mesh:
			_part(node.mesh, _within(node, scene))
	if scene is MeshInstance3D and scene.mesh:
		_part(scene.mesh, scene.transform)
	scene.free()
	shrunk.clear()          # it holds the pictures in their first size
	return not parts.is_empty()


## Where a node sits in the whole file.
func _within(node: Node3D, top: Node) -> Transform3D:
	var out := node.transform
	var above := node.get_parent()
	while above != null and above != top:
		if above is Node3D:
			out = above.transform * out
		above = above.get_parent()
	return (top as Node3D).transform * out if top is Node3D else out


func _part(mesh: Mesh, at: Transform3D) -> void:
	var maker := ImporterMesh.new()
	for i in mesh.get_surface_count():
		var paint := _paint(mesh.surface_get_material(i))
		maker.add_surface(mesh.surface_get_primitive_type(i), mesh.surface_get_arrays(i), [], {}, paint, "", mesh.surface_get_format(i))
	maker.generate_lods(25.0, 60.0, [])
	var made := maker.get_mesh()
	var size := at * made.get_aabb()
	box = size if parts.is_empty() else box.merge(size)
	parts.append([made, at])
	for i in maker.get_surface_count():
		_outline(maker, i, at)


## Adds one surface to what can be bumped into, from the finest version that isn't too heavy.
func _outline(maker: ImporterMesh, surface: int, at: Transform3D) -> void:
	var arrays := maker.get_surface_arrays(surface)
	var corners: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var order: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX] else PackedInt32Array(range(corners.size()))
	triangles += order.size() / 3
	for i in maker.get_surface_lod_count(surface):
		if order.size() / 3 <= SOLID:
			break
		order = maker.get_surface_lod_indices(surface, i)
	var start := faces.size()
	faces.resize(start + order.size())
	for i in order.size():
		faces[start + i] = at * corners[order[i]]


## A material that can be seen from both sides and keeps its grain when looked along.
func _paint(old: Material) -> BaseMaterial3D:
	var paint: BaseMaterial3D = old if old is BaseMaterial3D else StandardMaterial3D.new()
	if paint in paints:
		return paint
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	paint.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	for which in PICTURES:
		var picture := paint.get_texture(which)
		if picture:
			paint.set_texture(which, _picture(picture))
	paints.append(paint)
	tints[paint] = paint.albedo_color
	return paint


func _picture(old: Texture2D) -> Texture2D:
	if not shrunk.has(old):
		var image := old.get_image()
		var most := maxi(image.get_width(), image.get_height())
		if most > PICTURE:
			image.clear_mipmaps()
			image.resize(image.get_width() * PICTURE / most, image.get_height() * PICTURE / most, Image.INTERPOLATE_LANCZOS)
		if not image.has_mipmaps():
			image.generate_mipmaps()
		shrunk[old] = ImageTexture.create_from_image(image)
	return shrunk[old]
