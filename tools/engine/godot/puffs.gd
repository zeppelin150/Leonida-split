extends Node3D
## Smoke, flames, spray, dust, muzzle flashes and tracer. Old ones are written over as new ones appear.

# what a shot looks like: the flash's life and its size at either end, the tracer's width and life, the dust, the light and its reach
const RIFLE := {"flash": 0.07, "from": 0.35, "to": 0.6, "streak": 0.03, "lasts": 0.05, "dust": 0.35, "light": 3.0, "reach": 9.0}
const CANNON := {"flash": 0.12, "from": 1.5, "to": 2.4, "streak": 0.09, "lasts": 0.09, "dust": 1.5, "light": 9.0, "reach": 24.0}
const ROOM := 7000

var many := MultiMesh.new()
var paint := ShaderMaterial.new()
var next := 0
var now := 0.0
var dice := RandomNumberGenerator.new()
var lines := ImmediateMesh.new()
var streaks: Array = []          # [from, to, colour, width, gone at]
var flashes: Array[OmniLight3D] = []
var fading := PackedFloat32Array()


func _ready() -> void:
	dice.seed = 5
	var card := QuadMesh.new()
	card.size = Vector2.ONE
	paint.shader = load("res://puff.gdshader")
	card.material = paint
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.use_custom_data = true
	many.mesh = card
	many.instance_count = ROOM
	for i in ROOM:
		many.set_instance_transform(i, Transform3D(Basis(Vector3.ZERO, Vector3.ZERO, Vector3(-1000.0, 1.0, 0.0)), Vector3.ZERO))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.custom_aabb = AABB(Vector3(-20000, -300, -20000), Vector3(40000, 3000, 40000))
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	var drawn := MeshInstance3D.new()
	drawn.mesh = lines
	drawn.custom_aabb = node.custom_aabb
	drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var bright := StandardMaterial3D.new()
	bright.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	bright.vertex_color_use_as_albedo = true
	bright.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	bright.cull_mode = BaseMaterial3D.CULL_DISABLED
	drawn.material_override = bright
	add_child(drawn)
	for i in 6:
		var light := OmniLight3D.new()
		light.visible = false
		add_child(light)
		flashes.append(light)
		fading.append(0.0)


## One puff: where, how it is thrown, colour, seconds, size at first and at the end, and (rise, drag, glow).
func puff(at: Vector3, thrown: Vector3, colour: Color, lasts: float, small: float, large: float, kind := Vector3(0.2, 0.8, 0.0)) -> void:
	many.set_instance_transform(next, Transform3D(Basis(thrown, kind, Vector3(now, lasts, 0.0)), at))
	many.set_instance_color(next, colour)
	many.set_instance_custom_data(next, Color(small, large, 0.0, 0.0))
	next = (next + 1) % ROOM


## Lets everything in the air die out at once, for when hours are skipped.
func clear() -> void:
	now += 60.0


func _any(spread: float) -> Vector3:
	return Vector3(dice.randfn(0.0, spread), dice.randfn(0.0, spread), dice.randfn(0.0, spread))


func smoke(at: Vector3, big := 1.0, dark := 0.08, lift := 1.6) -> void:
	var shade := dark + dice.randf() * 0.05
	puff(at + _any(0.3 * big), Vector3(dice.randfn(0, 0.5), lift + dice.randf() * 0.8, dice.randfn(0, 0.5)) * big, Color(shade, shade, shade * 1.05, 0.62), 5.0 + dice.randf() * 3.0 * big, 0.9 * big, 5.5 * big, Vector3(0.25, 0.5, 0.0))


func flame(at: Vector3, big := 1.0) -> void:
	puff(at + _any(0.28 * big), Vector3(dice.randfn(0, 0.4), 2.2 + dice.randf(), dice.randfn(0, 0.4)) * big, Color(1.0, 0.22 + dice.randf() * 0.26, 0.03, 0.9), 0.55 + dice.randf() * 0.45, 1.3 * big, 0.45 * big, Vector3(1.5, 0.6, 1.9))


## Thrown water: plenty of small drops, and a little mist that hangs about.
func spray(at: Vector3, big := 1.0, count := 14) -> void:
	var push := sqrt(big)
	for i in count * 2:
		var up := (2.0 + dice.randf() * 5.5) * push
		puff(at + Vector3(dice.randfn(0, 0.45) * big, 0.05, dice.randfn(0, 0.45) * big), Vector3(dice.randfn(0, 1.9), up, dice.randfn(0, 1.9)) * push, Color(0.93, 0.98, 1.0, 0.8), 0.7 + dice.randf() * 0.6 * push, 0.10 + 0.07 * big, 0.08 + 0.10 * big, Vector3(-9.0, 0.3, 0.0))
	for i in maxi(1, count / 3):
		puff(at + Vector3(dice.randfn(0, 0.6) * big, 0.15, dice.randfn(0, 0.6) * big), Vector3(dice.randfn(0, 1.0), 1.0 + dice.randf() * 1.6, dice.randfn(0, 1.0)) * push, Color(0.90, 0.96, 0.98, 0.20), 0.9 + dice.randf() * 0.6, 0.7 * big, 2.3 * big, Vector3(-1.6, 0.9, 0.0))


func dust(at: Vector3, big := 1.0, colour := Color(0.62, 0.57, 0.48, 0.6)) -> void:
	for i in 4:
		puff(at + _any(0.15 * big), _any(1.3 * big) + Vector3.UP * big, colour, 1.2 + dice.randf() * 1.2, 0.3 * big, 2.3 * big, Vector3(-0.4, 1.8, 0.0))


func blast(at: Vector3, big := 1.0) -> void:
	for i in 16:
		puff(at + _any(0.4 * big), _any(4.5 * big) + Vector3.UP * 3.0 * big, Color(1.0, 0.55, 0.12, 0.95), 0.45 + dice.randf() * 0.5, 1.4 * big, 3.2 * big, Vector3(0.0, 2.6, 5.0))
	for i in 12:
		smoke(at + _any(1.0 * big), big * 1.3, 0.06, 3.0)
	light(at + Vector3.UP * big, Color(1.0, 0.6, 0.25), 12.0 * big, 30.0 * big, 0.35)


## A cloud of churned-up water and sand, under the surface.
func churn(at: Vector3, big := 1.0, count := 8) -> void:
	for i in count:
		puff(at + _any(0.4 * big), _any(0.5 * big), Color(0.72, 0.84, 0.86, 0.34), 4.0 + dice.randf() * 3.0, 0.5 * big, 3.0 * big, Vector3(0.02, 0.7, 0.0))


func bubbles(at: Vector3, count := 6) -> void:
	for i in count:
		puff(at + _any(0.3), Vector3(dice.randfn(0, 0.2), 1.0 + dice.randf(), dice.randfn(0, 0.2)), Color(0.75, 0.92, 0.95, 0.7), 1.6 + dice.randf(), 0.08, 0.28, Vector3(0.6, 0.6, 0.0))


## A shot: flash at the muzzle, tracer, and dust or spray where it lands.
func shot(from: Vector3, to: Vector3, heavy := false) -> void:
	var way := (to - from).normalized()
	var gun: Dictionary = CANNON if heavy else RIFLE
	puff(from + way * 0.3, way * 2.0, Color(1.0, 0.75, 0.3, 1.0), gun.flash, gun.from, gun.to, Vector3(0.0, 2.0, 6.0))
	streak(from, to, Color(1.0, 0.85, 0.45, 0.8), gun.streak, gun.lasts)
	if to.y > 0.3:
		dust(to, gun.dust)
	else:
		spray(to, 0.3, 4)
	if heavy or dice.randf() < 0.25:
		light(from, Color(1.0, 0.75, 0.4), gun.light, gun.reach, 0.06)


func streak(from: Vector3, to: Vector3, colour: Color, wide: float, lasts: float) -> void:
	streaks.append([from, to, colour, wide, now + lasts])


func light(at: Vector3, colour: Color, strength: float, reach: float, lasts: float) -> void:
	var best := 0
	for i in flashes.size():
		if fading[i] < fading[best]:
			best = i
	flashes[best].position = at
	flashes[best].light_color = colour
	flashes[best].light_energy = strength
	flashes[best].omni_range = reach
	flashes[best].visible = true
	fading[best] = now + lasts


func move(delta: float, eye: Vector3) -> void:
	now += delta
	paint.set_shader_parameter("now", now)
	for i in flashes.size():
		if flashes[i].visible and now > fading[i]:
			flashes[i].visible = false
	lines.clear_surfaces()
	streaks = streaks.filter(func(one): return one[4] > now - 0.0001 or one[4] < 0.0)
	if streaks.is_empty():
		return
	lines.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for one in streaks:
		_ribbon(one, eye)
	lines.surface_end()


func _ribbon(one: Array, eye: Vector3) -> void:
	var a: Vector3 = one[0]
	var b: Vector3 = one[1]
	var side := (b - a).cross(eye - a).normalized() * float(one[3])
	lines.surface_set_color(one[2])
	for corner in [a - side, a + side, b + side, a - side, b + side, b - side]:
		lines.surface_add_vertex(corner)
