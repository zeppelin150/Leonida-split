extends Node3D
## Every boat on a timetable: dive boats, fishing boats, party boats, yachts, patrols, cruise ships and cargo ships.
##
## Where a boat should be depends only on the clock. It sails to catch up when that changes a little, and is
## simply put there when hours are skipped. In foul weather the ones that mind head for home.

const Crowd := preload("res://crowd.gd")
const HOUR := 60.0            # real seconds in a game hour
const PEOPLE_SEEN := 420.0
const SOLID := 130.0
const JUMP := 320.0

class Boat:
	var title: String
	var name: String
	var cycle: float
	var rule: String
	var passing: bool
	var legs: Array = []          # {at, from, to, speed, rest, astern, hold}: hold is a heading kept while tugs push a ship sideways
	var line := PackedVector3Array()
	var gone := PackedFloat32Array()
	var crew: Array = []
	var s := 0.0
	var yaw := 0.0
	var at := Vector3.ZERO
	var speed := 0.0
	var here := true
	var hidden := false
	var body: AnimatableBody3D
	var sway := 0.0
	var new := true

var hulls := Crowd.new()
var people := Crowd.new()
var boats: Array[Boat] = []
var meshes := {}
var shapes := {}
var clock := 0.0


func fill(data: Dictionary, found: Dictionary) -> void:
	meshes = found
	add_child(hulls)
	add_child(people)
	var fleet := {}
	var aboard := {}
	for entry in data.fleet_boats:
		var boat := _boat(entry)
		boats.append(boat)
		fleet[boat.title] = fleet.get(boat.title, 0) + 1
		for one in boat.crew:
			aboard[one[0]] = aboard.get(one[0], 0) + 1
	for title in fleet:
		hulls.add_kind(title, meshes[title], fleet[title])
	for title in aboard:
		people.add_kind(title, meshes[title], aboard[title], load("res://walk.gdshader"))
	hulls.add_kind("wake", wake(), boats.size(), load("res://wake.gdshader"))


func _boat(entry: Dictionary) -> Boat:
	var boat := Boat.new()
	boat.title = entry.title
	boat.name = entry.name
	boat.cycle = entry.cycle
	boat.rule = entry.rule
	boat.passing = entry.passing
	boat.crew = entry.crew
	boat.sway = randf() * TAU
	boat.gone.append(0.0)
	for leg in entry.legs:
		var from: float = boat.gone[-1]
		for p in leg.pts:
			_reach(boat, Vector3(p[0], 0.0, -p[1]))
		boat.legs.append({"at": float(leg.at), "from": from, "to": boat.gone[-1], "speed": float(leg.speed), "rest": leg.rest, "astern": leg.astern, "hold": leg.get("hold")})
	return boat


func _reach(boat: Boat, spot: Vector3) -> void:
	if boat.line.is_empty():
		boat.line.append(spot)
	elif boat.line[-1].distance_to(spot) > 0.05:
		boat.gone.append(boat.gone[-1] + boat.line[-1].distance_to(spot))
		boat.line.append(spot)


## A flat sheet for the shader to draw white water on.
static func wake() -> Mesh:
	var sheet := PlaneMesh.new()
	sheet.size = Vector2(1, 1)
	sheet.subdivide_depth = 6
	return sheet


## The leg a boat is on at an hour, or an empty one if it hasn't set off.
func _leg(boat: Boat, t: float) -> Dictionary:
	var now := {}
	for leg in boat.legs:
		if t >= leg.at:
			now = leg
	return now


func _clock_of(boat: Boat, hours: float) -> float:
	var first: float = boat.legs[0].at
	return first + fposmod(hours - first, boat.cycle)


## hours counts from midnight on the first day.
func move(delta: float, hours: float, eye: Vector3, wet: float, storm: float) -> void:
	clock += delta
	hulls.start()
	people.start()
	for boat in boats:
		_sail(boat, delta, hours, wet > 0.35, storm > 0.35)
		if boat.here and not boat.hidden:
			_draw(boat, eye, 1.0 + storm * 2.5)
		_stand(boat, eye)
	hulls.finish()
	people.finish()


func _sail(boat: Boat, delta: float, hours: float, raining: bool, rough: bool) -> void:
	var t := _clock_of(boat, hours)
	var leg := _leg(boat, t)
	var goal: float = minf(leg.from + (t - leg.at) * HOUR * leg.speed, leg.to)
	boat.here = not (boat.passing and leg == boat.legs[-1] and goal >= leg.to - 0.5)
	var stays_in := _stays_in(boat, raining, rough)
	if stays_in:
		goal = 0.0 if boat.s < boat.legs[0].to * 0.6 else boat.gone[-1]
	if boat.new or absf(goal - boat.s) > JUMP and not stays_in:
		_put(boat, leg, goal)
	else:
		_run(boat, leg, goal - boat.s, delta)


func _stays_in(boat: Boat, raining: bool, rough: bool) -> bool:
	return raining if boat.rule == "fair" else rough and boat.rule == "calm"


## Straight to where it should be.
func _put(boat: Boat, leg: Dictionary, goal: float) -> void:
	boat.s = goal
	boat.speed = 0.0
	_point(boat, leg, 1.0, 100.0)
	boat.new = false


## Toward where it should be, as fast as it can go.
func _run(boat: Boat, leg: Dictionary, gap: float, delta: float) -> void:
	var most: float = (leg.speed * 1.5 + 2.0) * delta
	var step := clampf(gap, -most, most)
	boat.s += step
	boat.speed = lerpf(boat.speed, absf(step) / maxf(delta, 0.001), minf(delta * 2.0, 1.0))
	_point(boat, leg, signf(step) if absf(step) > 0.002 else 0.0, delta * 1.3)


## Turns the bow toward where the boat is going, or to how it lies at anchor.
func _point(boat: Boat, leg: Dictionary, way: float, rate: float) -> void:
	boat.at = _along(boat, boat.s)
	var want := boat.yaw
	var moored: bool = boat.s >= leg.to - 0.6 or boat.s <= 0.6
	if leg.hold != null:
		want = -deg_to_rad(float(leg.hold))
	elif moored:
		var rest = leg.rest if boat.s > 0.6 else boat.legs[-1].rest
		if rest != null:
			want = -deg_to_rad(float(rest))
	elif way != 0.0:
		var ahead := _along(boat, boat.s + 5.0) - _along(boat, boat.s - 5.0)
		if ahead.length_squared() > 0.1:
			want = atan2(-ahead.x, -ahead.z) + (PI if (way < 0.0) != bool(leg.astern) else 0.0)
	boat.yaw = lerp_angle(boat.yaw, want, minf(rate, 1.0))


func _along(boat: Boat, s: float) -> Vector3:
	var i := clampi(boat.gone.bsearch(s) - 1, 0, boat.line.size() - 2)
	return boat.line[i].lerp(boat.line[i + 1], clampf((s - boat.gone[i]) / maxf(boat.gone[i + 1] - boat.gone[i], 0.01), 0.0, 1.0))


func place(boat: Boat, swell: float) -> Transform3D:
	var long: float = meshes[boat.title].get_aabb().size.z
	var small := clampf(14.0 / long, 0.05, 1.0)
	var turned := Basis(Vector3.UP, boat.yaw) * Basis(Vector3.RIGHT, 0.045 * clampf(boat.speed / 14.0, 0.0, 1.0) * small + 0.012 * swell * small * sin(clock * 1.1 + boat.sway)) * Basis(Vector3.BACK, 0.02 * swell * small * sin(clock * 0.9 + boat.sway * 2.0))
	return Transform3D(turned, boat.at + Vector3.UP * 0.07 * swell * small * sin(clock * 1.5 + boat.sway))


func _draw(boat: Boat, eye: Vector3, swell: float) -> void:
	var where := place(boat, swell)
	hulls.show_one(boat.title, where)
	if boat.speed > 1.2:
		var box: AABB = meshes[boat.title].get_aabb()
		var long := box.size.z * 0.5 + 6.0 + boat.speed * 1.6
		var flat := Transform3D(Basis(Vector3.UP, boat.yaw).scaled_local(Vector3(box.size.x * 1.7 + boat.speed * 0.25, 1.0, long)), Vector3(boat.at.x, 0.06, boat.at.z) + Vector3(sin(boat.yaw), 0, cos(boat.yaw)) * long * 0.5)
		hulls.show_one("wake", flat, Color(clampf(boat.speed / 12.0, 0.0, 1.0), boat.sway, 0, 0))
	if boat.at.distance_squared_to(eye) > PEOPLE_SEEN * PEOPLE_SEEN or boat.s < 0.6 or boat.s > boat.gone[-1] - 0.6:
		return
	for one in boat.crew:
		var act: int = one[6] if boat.speed < 0.8 else one[5]
		people.show_one(one[0], where * Transform3D(Basis(Vector3.UP, -deg_to_rad(one[4])), Vector3(one[1], one[3], -one[2])), Color(0, act, 0, 0))


## Boats close to the viewer can be stood on.
func _stand(boat: Boat, eye: Vector3) -> void:
	var near := boat.here and not boat.hidden and boat.at.distance_squared_to(eye) < SOLID * SOLID
	if near and boat.body == null:
		if not shapes.has(boat.title):
			shapes[boat.title] = meshes[boat.title].create_trimesh_shape()
			shapes[boat.title].backface_collision = true
		var form := CollisionShape3D.new()
		form.shape = shapes[boat.title]
		boat.body = AnimatableBody3D.new()
		boat.body.sync_to_physics = false
		boat.body.add_child(form)
		add_child(boat.body)
	elif not near and boat.body:
		boat.body.queue_free()
		boat.body = null
	if boat.body:
		boat.body.transform = Transform3D(Basis(Vector3.UP, boat.yaw), boat.at)


## Takes boats out of the way of an event. Returns them, for give_back.
func borrow(at: Vector3, reach: float) -> Array:
	var out := boats.filter(func(boat): return not boat.hidden and boat.at.distance_to(at) < reach)
	for boat in out:
		boat.hidden = true
	return out


func give_back(taken: Array) -> void:
	for boat in taken:
		boat.hidden = false


## How many of a kind are out here now, for the tests.
func count(kind: String) -> int:
	return boats.filter(func(boat): return boat.here and boat.title.contains(kind)).size()
