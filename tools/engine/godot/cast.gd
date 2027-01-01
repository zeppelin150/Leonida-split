extends Node3D
## Moves and draws everyone and everything in the events: people on foot, cars, boats, aircraft and what they carry.

const Actor := preload("res://actor.gd")
const Crowd := preload("res://crowd.gd")
const Fleet := preload("res://fleet.gd")
const MOST := 90
const SWIMMING := [12, 13, 14, 15]          # what people do in the water, or with their feet in it

var meshes := {}
var crowd := Crowd.new()
var actors: Array = []
var clock := 0.0
var swell := 1.0


func fill(found: Dictionary) -> void:
	meshes = found
	add_child(crowd)
	crowd.add_kind("wake", Fleet.wake(), MOST, load("res://wake.gdshader"))


func enter(title: String, at: Vector3, yaw := 0.0) -> Actor:
	var one := Actor.new()
	one.title = title
	one.at = at
	one.yaw = yaw
	one.person = title.begins_with("person")
	one.sway = fposmod(at.x * 7.3 + at.z * 3.1, TAU)
	actors.append(one)
	_ready_kind(title)
	return one


func leave(one: Actor) -> void:
	actors.erase(one)


func _ready_kind(title: String) -> void:
	if crowd.kinds.has(title):
		return
	if not meshes.has(title):
		push_error("no model for " + title)
		return
	crowd.add_kind(title, meshes[title], MOST, load("res://walk.gdshader") if title.begins_with("person") else load("res://swim.gdshader") if title.begins_with("animal") and not title.contains("jet_ski") else null)


func move(delta: float) -> void:
	clock += delta
	crowd.start()
	for one: Actor in actors:
		_step(one, delta)
		if one.person and one.host == null and not one.afloat:
			_settle(one, delta)
	for one: Actor in actors:
		if one.seen and crowd.kinds.has(one.title):
			_draw(one)
	crowd.finish()


func _step(one: Actor, delta: float) -> void:
	if one.falling:
		one.phase = minf(one.phase + delta * 1.9, 1.0)
		one.falling = one.phase < 1.0
	if one.host:
		one.at = one.host.spot(one.seat.x, one.seat.y, one.seat.z)
		return
	if not one.going:
		return
	if one.person or one.title.begins_with("animal"):
		one.v = one.top
		one.phase += delta * one.top * 3.4 / sqrt(maxf(one.top, 1.0))
	else:
		_pedal(one, delta)
	one.s += one.v * delta
	if one.s >= one.gone[-1]:
		one.at = one.line[-1]
		one.stop()
		return
	var before := one.at
	one.at = one.along(one.s)
	_steer(one, before, delta)


## Stands people on what is really there. Their lines were drawn among stand-ins, and a finished model has steps and stones where its stand-in had none.
func _settle(one: Actor, delta: float) -> void:
	var off := 0.0
	if not one.act in SWIMMING:
		var ray := PhysicsRayQueryParameters3D.create(one.at + Vector3.UP * 1.3, one.at + Vector3.DOWN * 0.7, 1)
		var hit := get_world_3d().direct_space_state.intersect_ray(ray)
		off = hit.position.y - one.at.y if hit else 0.0
	one.lift = move_toward(one.lift, off, delta * 3.0)


## Speeds up, slows for bends and pulls up at the end of the line.
func _pedal(one: Actor, delta: float) -> void:
	var here := (one.along(one.s + 1.5) - one.along(maxf(one.s - 1.5, 0.0))).normalized()
	var there := (one.along(one.s + 22.0) - one.along(one.s + 17.0)).normalized()
	var bend := here.angle_to(there) if there.length_squared() > 0.5 else 0.0
	var want := lerpf(one.top, minf(one.top, 8.5), clampf(bend / 0.9, 0.0, 1.0)) if not one.afloat else one.top
	want = minf(want, sqrt(maxf(one.gone[-1] - one.s, 0.0) * (9.0 if not one.afloat else 5.0)) + 0.4)
	var pull := 3.0 if one.afloat else 7.0
	one.v = move_toward(one.v, want, (pull if want > one.v else 11.0) * delta)


func _steer(one: Actor, before: Vector3, delta: float) -> void:
	var way := one.along(one.s + (3.0 if not one.person else 0.4)) - (one.along(maxf(one.s - 2.0, 0.0)) if not one.person else before)
	if Vector2(way.x, way.z).length() < 0.01:
		return
	var want := atan2(-way.x, -way.z) + (PI if one.stern else 0.0)
	one.yaw = lerp_angle(one.yaw, want, minf(delta * (9.0 if one.person else 1.6 if one.afloat else 7.0), 1.0))
	if not one.person:
		one.pitch = lerpf(one.pitch, atan2(way.y, Vector2(way.x, way.z).length()) if not one.afloat else 0.05 * clampf(one.v / 12.0, 0.0, 1.0), minf(delta * 5.0, 1.0))


func _draw(one: Actor) -> void:
	var where := _on_the_water(one, _place(one)) if one.afloat else _place(one)
	crowd.show_one(one.title, where, Color(one.phase, float(one.act), 0, 0))
	if one.held != "":
		_carry(where, one.held, _hands(one))
	if one.pack != "":
		_carry(where, one.pack, Actor.GRIP.back)


func _place(one: Actor) -> Transform3D:
	var where := Transform3D(Basis(Vector3.UP, one.yaw), one.at) if one.host and one.person else one.place()
	if one.host == null:
		where.origin.y += one.lift
	if one.act == 13 and one.host == null:
		where.origin.y = minf(where.origin.y, -1.25)          # up to the neck
	return where


## Rocks a boat on the swell, and draws its wake if it is moving.
func _on_the_water(one: Actor, where: Transform3D) -> Transform3D:
	where.origin.y += 0.07 * swell * sin(clock * 1.7 + one.sway)
	where.basis = where.basis * Basis(Vector3.BACK, 0.02 * swell * sin(clock * 1.1 + one.sway * 2.0))
	if one.v > 1.0 and one.pitch < 0.4:
		_wake(one)
	return where


func _wake(one: Actor) -> void:
	var box: AABB = meshes[one.title].get_aabb()
	var long := box.size.z * 0.5 + 6.0 + one.v * 1.6
	var astern := Vector3(sin(one.yaw), 0, cos(one.yaw))
	var flat := Basis(Vector3.UP, one.yaw).scaled_local(Vector3(box.size.x * 1.7 + one.v * 0.25, 1.0, long))
	crowd.show_one("wake", Transform3D(flat, Vector3(one.at.x, 0.06, one.at.z) + astern * long * 0.5), Color(clampf(one.v / 12.0, 0.0, 1.0), one.sway, 0, 0))


func _hands(one: Actor) -> Transform3D:
	match one.act:
		10:
			return Actor.GRIP.aim
		20:
			return Actor.GRIP.kneel
		15:
			return Actor.GRIP.rod
		11:
			return Transform3D(Basis(Vector3.UP, 1.1), Vector3(0.7, 0.05, 0.3))
	return Actor.GRIP.run


func _carry(where: Transform3D, title: String, grip: Transform3D) -> void:
	_ready_kind(title)
	if crowd.kinds.has(title):
		crowd.show_one(title, where * grip)
