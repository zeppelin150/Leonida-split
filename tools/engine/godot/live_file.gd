extends "res://shop_file.gd"
## A boat of our own shop for the player who owns her, NAME_live.glb: every moving part is a node of its own, and the file says what
## each of them does. What it says is written down in docs/gta6/live-boats.md.

var pieces: Array = []          # {name, on (the piece it rides on, or -1), mesh, at, notes}; the first is the boat herself
var rig := {}          # her helms, lights, engines and what there is to service


static func live(title: String) -> bool:
	return title.get_basename().to_lower().ends_with("_live")


func open(data: PackedByteArray, doc: Dictionary, shop) -> bool:
	var specs: Array = doc.materials.duplicate(true)
	var files: Array = doc.get("textures", []).map(func(t): return doc.images[int(t.source)].uri)
	var papers := GLTFDocument.new()
	var state := GLTFState.new()
	rig = doc.scenes[0].get("extras", {}).get("rig", {})
	if rig.is_empty() or papers.append_from_buffer(_bare(data, doc), "", state, TANGENTS) != OK:
		return false
	var made := state.get_meshes()
	for node: Dictionary in doc.nodes:
		var at: Array = node.get("translation", [0, 0, 0])
		pieces.append({"name": node.name, "on": -1, "mesh": null, "at": Vector3(at[0], at[1], at[2]), "notes": node.get("extras", {})})
		if node.has("mesh"):
			pieces[-1].mesh = _dressed(made[int(node.mesh)].mesh, doc.meshes[int(node.mesh)].primitives, doc, specs, files, shop)
	for n in doc.nodes.size():
		for child in doc.nodes[n].get("children", []):
			pieces[int(child)].on = n
	box = pieces[0].mesh.get_aabb()
	exact = true
	_bump(data, doc)
	_shade(made[int(doc.nodes[0].mesh)].mesh, doc.meshes[int(doc.nodes[0].mesh)].primitives.map(func(piece): return specs[int(piece.material)]))
	return true


func _dressed(maker: ImporterMesh, surfaces: Array, doc: Dictionary, specs: Array, files: Array, shop) -> Mesh:
	for i in maker.get_surface_count():
		maker.set_surface_material(i, shop.paint(specs[int(surfaces[i].material)], files))
		triangles += int(doc.accessors[int(surfaces[i].indices)].count) / 3
	maker.generate_lods(25.0, 60.0, [])
	return maker.get_mesh()
