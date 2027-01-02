extends Node3D
## What goes with the boats: the sea kept out of the nearest hull, sounds, rain on the windscreen, and places to step to.

const Motion := preload("res://live_motion.gd")
const DRY := 90.0          # metres

var yard          # live_boats.gd
var world
var hums := {}          # boat -> {diesel, motor, wash, fan}
var glass := ColorRect.new()
var dot := Label.new()
var honked := {}


func fill(boats) -> void:
	yard = boats
	world = boats.world
	var layer := CanvasLayer.new()
	layer.layer = 0
	add_child(layer)
	glass.set_anchors_preset(Control.PRESET_FULL_RECT)
	glass.mouse_filter = Control.MOUSE_FILTER_IGNORE
	glass.material = ShaderMaterial.new()
	glass.material.shader = load("res://live_drops.gdshader")
	glass.visible = false
	layer.add_child(glass)
	dot.text = "·"
	dot.add_theme_font_size_override("font_size", 34)
	dot.add_theme_color_override("font_outline_color", Color(0, 0.12, 0.16))
	dot.add_theme_constant_override("outline_size", 5)
	dot.visible = false
	world.help.get_parent().add_child(dot)
	dot.set_anchors_and_offsets_preset(Control.PRESET_CENTER)


func move(eye: Vector3) -> void:
	dot.visible = yard.aboard != null
	_keep_dry(eye)
	_rain()
	for key in yard.boats:
		_sound(yard.boats[key], eye)


## Tells the sea which hull has no water in it.
func _keep_dry(eye: Vector3) -> void:
	var nearest = null
	for key in yard.boats:
		var boat = yard.boats[key]
		if boat.position.distance_to(eye) < (nearest.position.distance_to(eye) if nearest else DRY):
			nearest = boat
	var sea: ShaderMaterial = world.surfaces.sea
	sea.set_shader_parameter("hull_count", mini(nearest.motion.rim.size(), 48) if nearest else 0)
	if nearest:
		sea.set_shader_parameter("hull", Projection(nearest.global_transform.affine_inverse()))
		sea.set_shader_parameter("hull_rim", nearest.motion.rim.slice(0, 48))
		sea.set_shader_parameter("hull_size", Vector2(nearest.motion.long, nearest.motion.draught))


## Drops on the glass in front of a skipper who has a roof over them.
func _rain() -> void:
	var wet: float = world.weather.wet
	glass.visible = yard.helm.seated() and wet > 0.06 and world.player.camera.fov > 50.0 and _roofed(yard.helm.boat)
	if glass.visible:
		var camera: Camera3D = world.player.camera
		glass.material.set_shader_parameter("wet", clampf(wet * 1.4, 0.0, 1.0))
		glass.material.set_shader_parameter("wiping", 1.0 if yard.helm.boat.on.get("wipers", false) else 0.0)
		glass.material.set_shader_parameter("shape", glass.size.x / maxf(glass.size.y, 1.0))
		glass.material.set_shader_parameter("brow", 0.5 + tan(camera.rotation.x if absf(yard.helm.look.x) > 1.2 else yard.helm.look.y + 0.09) / tan(deg_to_rad(camera.fov * 0.5)) * 0.5)


func _roofed(boat) -> bool:
	var from: Vector3 = boat.to_global(boat.vector(yard.helm.station.eye))
	return not get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + Vector3.UP * 2.5, 1)).is_empty()


func _sound(boat, eye: Vector3) -> void:
	var near: bool = boat.position.distance_to(eye) < 400.0
	if not hums.has(boat.key):
		if not near:
			return
		hums[boat.key] = {"diesel": world.sounds.hum("diesel", 0.8), "motor": world.sounds.hum("motor", 0.25), "wash": world.sounds.hum("wash", 0.6), "fan": world.sounds.hum("wash", 0.15)}
	_hums(boat, near)
	if boat.on.get("horn", false) and not honked.get(boat.key, false):
		world.sounds.play("horn", boat.position + Vector3.UP * 3.0, 2.0, 1.25)
	honked[boat.key] = boat.on.get("horn", false)
	if boat.motion.knocked > 0.6:
		world.sounds.play("thud", boat.position, clampf(boat.motion.knocked * 0.5, 0.4, 2.0))


func _hums(boat, near: bool) -> void:
	var engines = boat.engines
	var revs := 0.0
	var pull := 0.0
	for side in engines.sides:
		revs = maxf(revs, engines.each[side].rpm / engines.most())
		pull = maxf(pull, absf(engines.each[side].push))
	var all: Dictionary = hums[boat.key]
	_hum(all.diesel, boat, near and revs > 0.02, 0.55 + revs * 1.3, revs)
	_hum(all.motor, boat, near and engines.silent() and pull > 0.003, 0.6 + 2.0 * sqrt(pull), sqrt(pull) * 2.0)
	_hum(all.wash, boat, near and boat.motion.knots() > 0.5, 1.0, boat.motion.knots() / 16.0)
	_hum(all.fan, boat, near and boat.on.get("blower", false), 1.7, 0.8)


func _hum(voice: AudioStreamPlayer3D, boat, yes: bool, pitch: float, loud: float) -> void:
	voice.stream_paused = not yes
	if yes:
		voice.position = boat.to_global(Vector3(0, 0.2, boat.motion.long * 0.28))
		voice.pitch_scale = pitch
		voice.volume_db = linear_to_db(clampf(0.25 + loud, 0.05, 1.3))


## Somewhere to step to from her boarding place: a jetty, a quay or another boat, or INF.
func way_off(boat) -> Vector3:
	var from: Vector3 = boat.to_global(boat.vector(boat.rig.boarding))
	var space := get_world_3d().direct_space_state
	for far in [1.6, 2.4, 3.2, 4.2, 5.2]:
		for n in 16:
			var at := from + Vector3.FORWARD.rotated(Vector3.UP, n * TAU / 16.0) * float(far)
			if boat.holds(at, 0.25):
				continue
			var ask := PhysicsRayQueryParameters3D.create(at + Vector3.UP * 2.2, at + Vector3.DOWN * 1.6, 1, boat.mine)
			var hit := space.intersect_ray(ask)
			if hit and hit.position.y > 0.2 and hit.normal.y > 0.7:
				return hit.position
	return Vector3.INF


## A dry place on deck beside a hatch, for whoever climbs out of it.
func beside_hatch(boat, hatch) -> Vector3:
	var box: AABB = hatch.box
	var middle: Vector3 = hatch.rest + box.get_center()
	var space := get_world_3d().direct_space_state
	for way: Vector3 in [Vector3.FORWARD, Vector3.BACK, Vector3.LEFT, Vector3.RIGHT]:
		for spare in [0.45, 0.7, 1.0]:
			var at: Vector3 = boat.to_global(middle + way * (box.size.dot(way.abs()) * 0.5 + spare) + Vector3.UP * 1.5)
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(at, at + Vector3.DOWN * 2.2, 1))
			if hit and absf(boat.to_local(hit.position).y - hatch.rest.y) < 0.35 and _room(space, hit.position):
				return hit.position
	return Vector3.INF


## Where there is room to stand at a place on board, or beside it, in the world.
func free_spot(boat, place: Vector3) -> Vector3:
	var space := get_world_3d().direct_space_state
	for off: Vector2 in [Vector2.ZERO, Vector2(0, 0.25), Vector2(0.5, 0), Vector2(-0.5, 0), Vector2(0.8, 0), Vector2(-0.8, 0), Vector2(0, 0.6), Vector2(0.6, 0.6), Vector2(-0.6, 0.6), Vector2(0, 1.0)]:
		var at: Vector3 = boat.to_global(place + Vector3(off.x, 0.9, off.y))
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(at, at + Vector3.DOWN * 1.5, 1))
		if hit and absf(boat.to_local(hit.position).y - place.y) < 0.3 and _room(space, hit.position):
			return hit.position
	return boat.to_global(place)


func _room(space: PhysicsDirectSpaceState3D, at: Vector3) -> bool:
	var ask := PhysicsShapeQueryParameters3D.new()
	var form := CapsuleShape3D.new()
	form.radius = 0.3
	form.height = 1.6
	ask.shape = form
	ask.transform.origin = at + Vector3.UP * 0.95
	ask.collision_mask = 1
	return space.intersect_shape(ask, 1).is_empty()
