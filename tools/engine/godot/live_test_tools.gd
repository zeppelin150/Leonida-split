extends RefCounted
## What live_test.gd works with: its count of checks, time that goes by undrawn, pictures, the skipper's eyes and hands, and places at sea.

const STEP := 1.0 / 60.0

var world
var boats
var boat
var helm
var snap: Callable
var failed := 0
var checks := 0
var steps := 0
var took_most := 0          # microseconds for all of them


func check(fine: bool, words: String) -> void:
	checks += 1
	failed += 0 if fine else 1
	print("helm: %s %s" % ["ok  " if fine else "FAIL", words])


## Lets time go by without drawing it.
func step(seconds: float) -> void:
	var begun := Time.get_ticks_usec()
	for n in roundi(seconds / STEP):
		boats._physics_process(STEP)
	took_most += Time.get_ticks_usec() - begun
	steps += roundi(seconds / STEP)


func picture(title: String) -> void:
	world._physics_process(1.0)
	await snap.call("helm_%s_%s" % [boats.name_of(boat.key).to_snake_case(), title])


## Turns the seated player's head to a place of hers.
func look_at(local: Vector3) -> void:
	for n in 3:
		var eye: Vector3 = boat.vector(helm.station.eye)
		var way := (local - eye).normalized()
		helm.look = Vector2(atan2(-way.x, -way.z), asin(way.y))
		helm.point()
	boats._look(STEP, world.player.camera.global_position, false)


func middle_of(part) -> Vector3:
	return boat.to_local(part.node.to_global(part.box.get_center()))


func press(part) -> bool:
	look_at(middle_of(part))
	if not boats.aimed.has("part") or boats.aimed.part != part:
		return false
	boats.use()
	step(0.4)
	return true


## A picture from a place on board or beside her, in her own metres.
func view(title: String, from: Vector3, to: Vector3) -> void:
	world.player.frozen = true
	world.player.put(boat.to_global(from) - Vector3.UP * 1.68, boat.to_global(to) - Vector3.UP * 1.68)
	await picture(title)
	world.player.frozen = false


## A place and a course with deep water for a long way ahead.
func _open_water() -> Array:
	for far in range(300, 3000, 150):
		for n in 24:
			var at: Vector3 = boat.motion.at + Vector3.FORWARD.rotated(Vector3.UP, n * TAU / 24.0) * far
			for m in 8:
				var way := Vector3.FORWARD.rotated(Vector3.UP, m * TAU / 8.0)
				if range(-4, 34).all(func(k): return boats.depth.ground(at + way * k * 25.0) < -4.0 and boats.depth.ground(at + way * k * 25.0 + way.cross(Vector3.UP) * 60.0) < -4.0):
					return [at, m * TAU / 8.0]
	return [boat.motion.at, boat.motion.yaw]


func _place(at: Vector3, yaw: float) -> void:
	boat.motion.at = at
	boat.motion.yaw = yaw
	boat.motion.ahead = 0.0
	boat.motion.aside = 0.0
	boat.motion.turning = 0.0
	step(0.1)


## Whether nothing stands where she would begin 50 m off a beach, nor in her way until the bottom rises.
func _clear(at: Vector3, yaw: float) -> bool:
	var ask := PhysicsShapeQueryParameters3D.new()
	ask.shape = boat.motion.hull
	ask.exclude = boat.mine
	for n in int((42.0 - boat.motion.long * 0.5) / 5.0) + 1:
		ask.transform = Transform3D(Basis(Vector3.UP, yaw), at + Vector3.FORWARD.rotated(Vector3.UP, yaw) * n * 5.0)
		if world.get_world_3d().direct_space_state.intersect_shape(ask, 1):
			return false
	return true


## A page as it is now, on the widest screen of the first helm.
func sheet_of(page: String, title: String) -> void:
	var mine = boats.screens[boat.key]
	var names: Array = mine.faces.keys().filter(func(one): return int(boat.parts[one].notes.station) == 1)
	var widest: String = names.reduce(func(a, b): return a if mine.faces[a].view.size.x >= mine.faces[b].view.size.x else b)
	var was: String = mine.faces[widest].name
	mine.show_page(widest, page)
	mine.draw(widest)
	await picture(title)
	mine.faces[widest].view.get_texture().get_image().save_png("user://page_%s.png" % title)
	mine.show_page(widest, was)


func _tap(code: Key, down: bool) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.keycode = code
	event.pressed = down
	Input.parse_input_event(event)
	for n in 20 if down else 3:
		await world.get_tree().physics_frame
