extends Node3D
## Doors that swing open when someone comes near: the hacienda's blue doors, the stash house and the trailer.

var leaves: Array = []          # {node, from, swing, reach, open, held}


func fill(list: Array, meshes: Dictionary) -> void:
	for one in list:
		var node := MeshInstance3D.new()
		node.mesh = meshes[one.title]
		node.position = Vector3(one.at[0], one.at[2], -one.at[1])
		var body := AnimatableBody3D.new()
		body.sync_to_physics = false
		var form := CollisionShape3D.new()
		form.shape = node.mesh.create_trimesh_shape()
		body.add_child(form)
		node.add_child(body)
		add_child(node)
		leaves.append({"node": node, "from": -deg_to_rad(one.heading), "swing": -deg_to_rad(one.swing), "reach": float(one.reach), "open": 0.0, "held": 0.0})
		node.rotation.y = leaves[-1].from


## Keeps the doors round a spot open for a while.
func hold(at: Vector3, seconds: float, reach := 3.0) -> void:
	for leaf in leaves:
		if leaf.node.position.distance_to(at) < reach:
			leaf.held = seconds


func move(delta: float, who: Vector3) -> void:
	for leaf in leaves:
		leaf.held -= delta
		var goal := 1.0 if leaf.held > 0.0 or leaf.node.position.distance_to(who) < leaf.reach else 0.0
		if leaf.open != goal:
			leaf.open = move_toward(leaf.open, goal, delta * 0.55)
			leaf.node.rotation.y = leaf.from + leaf.swing * smoothstep(0.0, 1.0, leaf.open)
