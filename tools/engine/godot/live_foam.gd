extends Node3D
## The white water round a boat under way: a strip along her bow and sides, and her wake behind her.

var strip := MeshInstance3D.new()
var paint := ShaderMaterial.new()
var wake := MeshInstance3D.new()
var trail := ShaderMaterial.new()
var long := 10.0
var beam := 3.0


func fill(motion) -> void:
	long = motion.long
	beam = motion.beam
	paint.shader = load("res://live_foam.gdshader")
	strip.mesh = _strip(motion.rim)
	strip.material_override = paint
	strip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var sheet := PlaneMesh.new()
	sheet.size = Vector2.ONE
	wake.mesh = sheet
	trail.shader = load("res://live_wake.gdshader")
	trail.set_shader_parameter("beam", beam)
	wake.material_override = trail
	wake.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for one in [strip, wake]:
		one.top_level = true          # the sea doesn't lean when she does
		add_child(one)


## A ribbon round her waterline that gets wider toward her stern. Its u goes outward and its v from bow to stern.
func _strip(rim: PackedVector2Array) -> Mesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var middle := 0.0
	for p in rim:
		middle += p.y / rim.size()
	for n in rim.size():
		var a := rim[n]
		var b := rim[(n + 1) % rim.size()]
		var ring := [[a, 0.0], [b, 0.0], [b, 1.0], [a, 0.0], [b, 1.0], [a, 1.0]]
		for corner in ring:
			var p: Vector2 = corner[0]
			var share := clampf((p.y - middle) / long + 0.5, 0.0, 1.0)
			var out := Vector2(p.x, (p.y - middle) * 0.25).normalized() * lerpf(0.35, 1.9, share)
			tool.set_uv(Vector2(corner[1], share))
			var spot: Vector2 = p * (1.0 if corner[1] > 0.0 else 0.985) + out * corner[1]
			tool.add_vertex(Vector3(spot.x, 0.0, spot.y))
	return tool.commit()


func move(motion) -> void:
	var speed: float = absf(motion.ahead)
	var flat := Basis(Vector3.UP, motion.yaw)
	var origin: Vector3 = get_parent().get_parent().global_transform * motion.at
	strip.visible = speed > 0.4
	strip.global_transform = Transform3D(flat, origin + Vector3.UP * 0.05)
	paint.set_shader_parameter("strong", clampf(speed / 7.0, 0.0, 1.0))
	wake.visible = speed > 1.0
	var tail: float = 10.0 + speed * 6.0
	var wide := beam * 1.4 + tail * 0.42
	var way := 1.0 if motion.ahead >= 0.0 else -1.0
	var aft: Vector3 = flat * Vector3(0, 0, (long * 0.47 + tail * 0.5) * way)
	wake.global_transform = Transform3D(flat.scaled_local(Vector3(wide, 1.0, tail * way)), origin + Vector3.UP * 0.06 + aft)
	trail.set_shader_parameter("size", Vector2(wide, tail))
	trail.set_shader_parameter("strong", clampf(speed / 8.0, 0.0, 1.0))
