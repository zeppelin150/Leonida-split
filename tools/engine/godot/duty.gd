extends Node3D
## Soldiers and coast guard crew following their day, and patrol boats on their rounds.
##
## Where someone is depends only on the clock, so skipping hours puts everyone where they belong.

const Crowd := preload("res://crowd.gd")
const SEEN := 700.0
const HOUR := 60.0            # real seconds in a game hour
const PACE := 2.6

var crowd := Crowd.new()
var boats := Crowd.new()
var people: Array = []
var rounds: Array = []
var clock := 0.0


func fill(data: Dictionary, meshes: Dictionary) -> void:
	add_child(crowd)
	add_child(boats)
	var most := {}
	for person in data.routines:
		for stop in person.day:
			_measure(stop)
		people.append(person)
		most[person.title] = most.get(person.title, 0) + 1
	for title in most:
		crowd.add_kind(title, meshes[title], most[title], load("res://walk.gdshader"))
	var hulls := {}
	var fish := {}
	for round in data.boats:
		_measure_round(round)
		rounds.append(round)
		hulls[round.title] = hulls.get(round.title, 0) + round.starts.size()
		if round.get("swims", false):
			fish[round.title] = true
	for title in hulls:
		boats.add_kind(title, meshes[title], hulls[title], load("res://swim.gdshader") if fish.has(title) else null)


func _measure(stop: Dictionary) -> void:
	var line := PackedVector3Array()
	var gone := PackedFloat32Array([0.0])
	for p in stop.path:
		line.append(Vector3(p[0], p[2], -p[1]))
		if line.size() > 1:
			gone.append(gone[-1] + line[-1].distance_to(line[-2]))
	stop["line"] = line
	stop["gone"] = gone


func _measure_round(round: Dictionary) -> void:
	round["path"] = round.pts + [round.pts[0]]
	var stop := {"path": round.path}
	_measure(stop)
	round["line"] = stop.line
	round["gone"] = stop.gone


func move(delta: float, hour: float, eye: Vector3) -> void:
	clock += delta
	crowd.start()
	for n in people.size():
		_person(n, people[n], hour, eye)
	crowd.finish()
	boats.start()
	for round in rounds:
		for start in round.starts:
			_boat(round, float(start))
	boats.finish()


func _stop_at(day: Array, hour: float) -> Dictionary:
	var now: Dictionary = day[-1]
	for stop in day:
		if hour >= stop.hour:
			now = stop
	return now


func _person(n: int, person: Dictionary, hour: float, eye: Vector3) -> void:
	var stop := _stop_at(person.day, hour)
	var whole: float = stop.gone[-1]
	var walked := (hour - float(stop.hour)) * HOUR - (n % 10) * 0.35
	var pace := maxf(PACE, whole / 44.0)
	if walked * pace >= whole:
		var spot: Vector3 = stop.line[-1]
		if stop.act >= 0 and spot.distance_squared_to(eye) < SEEN * SEEN:
			crowd.show_one(person.title, Transform3D(Basis(Vector3.UP, -deg_to_rad(stop.heading)), spot), Color(0, stop.act, 0, 0))
		return
	var s := maxf(walked, 0.0) * pace
	var i := clampi(stop.gone.bsearch(s) - 1, 0, stop.line.size() - 2)
	var way: Vector3 = stop.line[i + 1] - stop.line[i]
	var at: Vector3 = stop.line[i].lerp(stop.line[i + 1], (s - stop.gone[i]) / maxf(stop.gone[i + 1] - stop.gone[i], 0.01))
	way.y = 0.0
	if way.length_squared() > 0.001 and at.distance_squared_to(eye) < SEEN * SEEN:
		way = way.normalized()
		at += Vector3(-way.z, 0, way.x) * ((n % 2) * 0.9 - 0.45)
		crowd.show_one(person.title, Transform3D(Basis.looking_at(way), at), Color(s * 3.4 / sqrt(pace), 2.0 if pace > 3.2 else 1.0, 0, 0))


func _boat(round: Dictionary, start: float) -> void:
	var whole: float = round.gone[-1]
	var s := fposmod(start * whole + clock * float(round.speed), whole)
	var at := _along(round, s)
	var way := _along(round, fposmod(s + 6.0, whole)) - _along(round, fposmod(s - 6.0, whole))
	if way.length_squared() < 0.01:
		return
	if round.get("swims", false):
		var turn := Basis.looking_at(way.normalized()).scaled(Vector3.ONE * float(round.size))
		at.y += 0.12 * sin(clock * 0.31 + start * 40.0)
		boats.show_one(round.title, Transform3D(turn, at), Color(start * 37.0, 0, 0, 0))
	else:
		var pitch := Basis(Vector3.RIGHT, 0.05 + 0.02 * sin(clock * 2.0 + start * 20.0))
		boats.show_one(round.title, Transform3D(Basis.looking_at(way.normalized()) * pitch, at + Vector3.UP * 0.05 * sin(clock * 1.7 + start * 9.0)))


func _along(round: Dictionary, s: float) -> Vector3:
	var i := clampi(round.gone.bsearch(s) - 1, 0, round.line.size() - 2)
	return round.line[i].lerp(round.line[i + 1], (s - round.gone[i]) / maxf(round.gone[i + 1] - round.gone[i], 0.01))
