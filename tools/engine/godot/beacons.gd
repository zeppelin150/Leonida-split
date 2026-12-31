extends Node3D
## The reef lights, each turning two beams after dark at its own pace, and the searchlights on Cayo Secreto's towers.

const LONG := 1100.0
const SWEEP := 105.0

var turning: Array[Node3D] = []
var glows: Array[MeshInstance3D] = []
var sweeping: Array = []          # [head, the way it faces, lamp]
var dark := false          # somebody has cut the power to the searchlights
var beam := StandardMaterial3D.new()
var glow := StandardMaterial3D.new()


func fill(lights: Array) -> void:
	for paint in [beam, glow]:
		paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		paint.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		paint.disable_fog = true
	beam.cull_mode = BaseMaterial3D.CULL_DISABLED
	beam.vertex_color_use_as_albedo = true
	glow.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	glow.albedo_texture = _spot_picture()
	for at in lights:
		var head := Node3D.new()
		head.position = Vector3(at[0], at[2], -at[1])
		add_child(head)
		turning.append(head)
		for way in [0.0, PI]:
			var ray := MeshInstance3D.new()
			ray.mesh = _ray(LONG, 26.0)
			ray.material_override = beam
			ray.rotation.y = way
			ray.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			head.add_child(ray)
		var dot := MeshInstance3D.new()
		var card := QuadMesh.new()
		card.size = Vector2(17, 17)
		dot.mesh = card
		dot.material_override = glow
		dot.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		head.add_child(dot)
		glows.append(dot)


## A searchlight for each tower: a thin beam, and a spot of light where it meets the beach.
func towers(list: Array) -> void:
	for at in list:
		var head := Node3D.new()
		head.position = Vector3(at[0], at[2], -at[1])
		add_child(head)
		var ray := MeshInstance3D.new()
		ray.mesh = _ray(SWEEP, 4.6)
		ray.material_override = beam
		ray.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		head.add_child(ray)
		var lamp := SpotLight3D.new()
		lamp.spot_range = SWEEP * 1.3
		lamp.spot_angle = 3.4
		lamp.spot_attenuation = 0.4
		lamp.light_color = Color(1.0, 0.96, 0.84)
		lamp.distance_fade_enabled = true
		lamp.distance_fade_begin = 420.0
		lamp.distance_fade_length = 90.0
		head.add_child(lamp)
		sweeping.append([head, -deg_to_rad(at[3]), lamp])


func _spot_picture() -> GradientTexture2D:
	var fade := Gradient.new()
	fade.set_color(0, Color(1.0, 0.95, 0.8, 1.0))
	fade.set_color(1, Color(1.0, 0.9, 0.7, 0.0))
	fade.add_point(0.18, Color(1.0, 0.93, 0.78, 0.5))
	fade.add_point(0.5, Color(1.0, 0.9, 0.72, 0.1))
	var out := GradientTexture2D.new()
	out.gradient = fade
	out.fill = GradientTexture2D.FILL_RADIAL
	out.fill_from = Vector2(0.5, 0.5)
	out.fill_to = Vector2(0.5, 0.0)
	return out


## Crossed blades that widen and fade with distance.
func _ray(long: float, wide: float) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 4:
		var side := Vector3(cos(k * PI / 4.0), sin(k * PI / 4.0), 0.0)
		for half in [1.0, -1.0]:
			var ends := [[Vector3.ZERO, 0.16], [side * half * 0.8, 0.0], [side * half * wide + Vector3.FORWARD * long, 0.0], [Vector3.ZERO, 0.16], [side * half * wide + Vector3.FORWARD * long, 0.0], [Vector3.FORWARD * long, 0.0]]
			for point in ends:
				tool.set_color(Color(1.0, 0.94, 0.78, point[1]))
				tool.add_vertex(point[0])
	return tool.commit()


func move(night: float, clock: float) -> void:
	visible = night > 0.05
	beam.albedo_color = Color(1, 1, 1, night)
	glow.albedo_color = Color(1, 1, 1, night * 0.8)
	for n in turning.size():
		turning[n].rotation.y = clock * (0.42 + 0.07 * n) + n * 1.9
	for n in sweeping.size():
		sweeping[n][0].visible = not dark
		sweeping[n][0].rotation = Vector3(-0.17 - 0.05 * sin(clock * 0.31 + n), sweeping[n][1] + sin(clock * 0.23 + n * 1.3) * 0.95, 0.0)
		sweeping[n][2].light_energy = night * 26.0
