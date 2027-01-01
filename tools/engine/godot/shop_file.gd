extends "res://model_file.gd"
## A file from our own model shop: one mesh in metres, standing on its own origin. Its materials come from shop_paints.gd, and it
## says itself which of its triangles are worth bumping into.

const MARK := 0x46546C67          # "glTF"
const TANGENTS := 8          # have the reader work out which way the bumps lie, though the file names no pictures by then
const LOOKS := Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
const FLAT := ["chips", "spall", "spallbrick", "spallraw", "rustspots", "wallpaint", "atlas_relief"]          # cut-outs that lie on a wall throw no shadow of their own


## What a file says about itself, or nothing if the shop didn't make it.
static func told(data: PackedByteArray) -> Dictionary:
	if data.size() < 20 or data.decode_u32(0) != MARK:
		return {}
	var doc = JSON.parse_string(data.slice(20, 20 + data.decode_u32(12)).get_string_from_utf8())
	return doc if doc is Dictionary and doc.get("nodes", [{}])[0].get("extras", {}).get("made", "") == "shop" else {}


func open(data: PackedByteArray, doc: Dictionary, shop) -> bool:
	var specs: Array = doc.materials.duplicate(true)
	var files: Array = doc.get("textures", []).map(func(t): return doc.images[int(t.source)].uri)
	var papers := GLTFDocument.new()
	var state := GLTFState.new()
	if papers.append_from_buffer(_bare(data, doc), "", state, TANGENTS) != OK or state.get_meshes().is_empty():
		return false
	var maker: ImporterMesh = state.get_meshes()[0].mesh
	var pieces: Array = doc.meshes[0].primitives
	for i in maker.get_surface_count():
		maker.set_surface_material(i, shop.paint(specs[int(pieces[i].material)], files))
		triangles += int(doc.accessors[int(pieces[i].indices)].count) / 3
	maker.generate_lods(25.0, 60.0, [])
	var made := maker.get_mesh()
	box = made.get_aabb()
	lamps = doc.nodes[0].extras.get("lamps", [])
	exact = true
	parts.append([made, Transform3D()])
	_bump(data, doc)
	_far(data, doc, maker, shop.far())
	_shade(maker, pieces.map(func(piece): return specs[int(piece.material)]))
	return true


## The same file without its pictures, which would otherwise be read again for every model.
func _bare(data: PackedByteArray, doc: Dictionary) -> PackedByteArray:
	var less := doc.duplicate(true)
	for paint in less.materials:
		for key in ["normalTexture", "occlusionTexture", "emissiveTexture"]:
			paint.erase(key)
		for key in ["baseColorTexture", "metallicRoughnessTexture"]:
			paint.pbrMetallicRoughness.erase(key)
	for key in ["images", "textures", "samplers"]:
		less.erase(key)
	var head := JSON.stringify(less).to_utf8_buffer()
	while head.size() % 4:
		head.append(32)
	var out := data.slice(0, 20)
	out.append_array(head)
	out.append_array(data.slice(20 + data.decode_u32(12)))
	out.encode_u32(8, out.size())
	out.encode_u32(12, head.size())
	return out


## Collects the triangles that are worth bumping into.
func _bump(data: PackedByteArray, doc: Dictionary) -> void:
	var from := 20 + data.decode_u32(12) + 8
	var pieces: Array = doc.meshes[0].primitives
	var solid: Array = doc.nodes[0].extras.get("solid", [])
	for i in solid.size():
		if int(solid[i]) < 0:
			continue
		var order := _view(data, doc.bufferViews[int(solid[i])], from).to_int32_array()
		var corners := _view(data, doc.bufferViews[int(doc.accessors[int(pieces[i].attributes.POSITION)].bufferView)], from).to_vector3_array()
		var start := faces.size()
		faces.resize(start + order.size())
		for n in order.size():
			faces[start + n] = corners[order[n]]


## The plain version, if the file has one: everything solid in one piece, and the few parts that look like themselves from any distance.
func _far(data: PackedByteArray, doc: Dictionary, maker: ImporterMesh, paint: Material) -> void:
	var notes: Dictionary = doc.nodes[0].extras.get("far", {})
	if notes.is_empty():
		return
	var take := func(what: String) -> PackedByteArray: return _view(data, doc.bufferViews[int(notes[what])], 20 + data.decode_u32(12) + 8)
	var ways: PackedByteArray = take.call("ways")
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = take.call("points").to_vector3_array()
	arrays[Mesh.ARRAY_CUSTOM0] = take.call("looks")
	arrays[Mesh.ARRAY_INDEX] = take.call("corners").to_int32_array()
	var normals := PackedVector3Array()
	normals.resize(arrays[Mesh.ARRAY_VERTEX].size())
	for n in normals.size():
		normals[n] = Vector3(ways.decode_s8(3 * n), ways.decode_s8(3 * n + 1), ways.decode_s8(3 * n + 2)).normalized()
	arrays[Mesh.ARRAY_NORMAL] = normals
	var plain := ImporterMesh.new()
	plain.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, paint, "far", LOOKS)
	for i: int in notes.stays:
		plain.add_surface(Mesh.PRIMITIVE_TRIANGLES, maker.get_surface_arrays(i), [], {}, maker.get_surface_material(i), "", maker.get_surface_format(i))
	plain.generate_lods(25.0, 60.0, [])
	distant = plain.get_mesh()


## What throws the shadow: everything solid in one piece without its looks, and the cut-outs that stand free as they are. That is one or two things to draw for
## each step of the shadow map instead of some thirty, and half the corners.
func _shade(maker: ImporterMesh, specs: Array) -> void:
	var solid: Array = range(specs.size()).filter(func(i): return specs[i].get("alphaMode", "OPAQUE") == "OPAQUE")
	if solid.size() < 3:
		return
	var paint := StandardMaterial3D.new()
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	var whole := ImporterMesh.new()
	whole.add_surface(Mesh.PRIMITIVE_TRIANGLES, _fused(maker, solid), [], {}, paint)
	for i in specs.size():
		if specs[i].get("alphaMode", "OPAQUE") == "MASK" and not specs[i].get("name", "") in FLAT:
			whole.add_surface(Mesh.PRIMITIVE_TRIANGLES, maker.get_surface_arrays(i), [], {}, maker.get_surface_material(i), "", maker.get_surface_format(i))
	shade = whole.get_mesh()


## Several surfaces as one, each place in it only once.
static func _fused(maker: ImporterMesh, surfaces: Array) -> Array:
	var known := {}
	var points := PackedVector3Array()
	var order := PackedInt32Array()
	for i: int in surfaces:
		var arrays := maker.get_surface_arrays(i)
		var went := PackedInt32Array()
		for corner: Vector3 in arrays[Mesh.ARRAY_VERTEX]:
			if not known.has(corner):
				known[corner] = points.size()
				points.append(corner)
			went.append(known[corner])
		for corner: int in arrays[Mesh.ARRAY_INDEX]:
			order.append(went[corner])
	var out := []
	out.resize(Mesh.ARRAY_MAX)
	out[Mesh.ARRAY_VERTEX] = points
	out[Mesh.ARRAY_INDEX] = order
	return out


static func _view(data: PackedByteArray, view: Dictionary, from: int) -> PackedByteArray:
	var start := from + int(view.byteOffset)
	return data.slice(start, start + int(view.byteLength))

