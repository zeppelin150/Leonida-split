extends "res://event.gd"
## Flight 419: takes off, meets a flock of pelicans, loses its engines one after another, turns back for the beach and
## doesn't make it. Everything afloat comes out for the people in the water. The wreck stays, to be dived on.

const Flights := preload("res://flights.gd")
const ENGINES := [Vector3(11.6, 2.4, 1.5), Vector3(-11.6, 2.4, 1.5), Vector3(21.0, 2.95, -5.5), Vector3(-21.0, 2.95, -5.5)]
const WAIT := 6.0
const ABOARD := 46

var f: Dictionary
var plane: Actor
var track: Dictionary
var fly := -1000.0
var burning := 0
var dead := 0
var sinking := false
var sunk := 0.0
var souls: Array = []
var to_save: Array = []
var ashore := 0
var pilot: AudioStreamPlayer3D


func play() -> void:
	f = info.flight
	track = Flights.track(f.track)
	stage.keep("flight", [])
	stage.flights.hold_all(true)
	plane = enter("event-jumbo-0", vec(f.track[0]), turned(90))
	pilot = hum("jet", plane, 9.0)
	fly = -WAIT
	say("Flight 419 to Vice City lines up on the main runway")
	shot(plane.at + Vector3(-52, 7, 26), func(): return plane.spot(0, 7, 10))
	await wait(WAIT + 9.0)
	shot(vec(f.track[0]) + Vector3(560, 5, 74), func(): return plane.spot(0, 5, 0), 50.0)
	await until(func(): return fly > f.strike - 6.5)
	plane.title = "event-jumbo-1"          # wheels up
	cast._ready_kind(plane.title)
	await _birds()
	await _engines()
	await _down()
	await _rescue()
	await _wreck()
	stage.flights.hold_all(false)


func during(delta: float) -> void:
	if plane == null:
		return
	if not sinking:
		fly += delta
		_fly(maxf(fly, 0.0), delta)
	else:
		_sink(delta)
	for n in burning:
		var at := plane.spot(ENGINES[n].x, ENGINES[n].y, ENGINES[n].z - 3.0)
		if n >= dead and often(34.0, delta):
			puffs.flame(at, 2.6)
		if not sinking and often(24.0, delta):
			puffs.smoke(at, 2.0, 0.05, 0.4)


func _fly(t: float, delta: float) -> void:
	var before := plane.at
	plane.at = Flights.spot(track, t)
	var way := Flights.spot(track, t + 0.7) - Flights.spot(track, t - 0.3)
	if way.length() < 0.2:
		return
	_lean(way, t < f.touch, delta)
	if t >= f.track[-1][3]:
		plane.at.y = f.float + 0.25 * sin(time * 0.8)
	elif t > f.touch and before.distance_to(plane.at) > 0.05 and often(45.0, delta):
		puffs.spray(plane.spot(dice.randf_range(-16, 16), 3.2, dice.randf_range(-24, 22)), 3.4, 3)


## Points the plane the way it is going, banks it into turns and lifts or drops its nose.
func _lean(way: Vector3, dry: bool, delta: float) -> void:
	var want := atan2(-way.x, -way.z)
	var rate := wrapf(want - plane.yaw, -PI, PI) / maxf(delta, 0.001)
	plane.yaw = lerp_angle(plane.yaw, want, minf(delta * 3.0, 1.0))
	var flying := plane.at.y > 6.0
	plane.roll = lerpf(plane.roll, clampf(rate * 3.2, -0.62, 0.62) if flying else 0.0, minf(delta * 0.9, 1.0))
	var nose := atan2(way.y, Vector2(way.x, way.z).length()) + (0.07 if flying else 0.0)
	plane.pitch = lerpf(plane.pitch, nose if dry else 0.03, minf(delta * 1.6, 1.0))


func _birds() -> void:
	say("Pelicans, straight ahead")
	var meet := Flights.spot(track, f.strike)
	var flock := []
	for n in 16:
		var bird := enter("air-pelican-0" if n % 3 else "air-gull-0", meet + Vector3(n % 4 * 5 - 8 + dice.randf_range(-3, 3), 3.0 + n / 4 * 2.4, 78 + dice.randf_range(-6, 6)), 0.0)
		bird.go([bird.at, bird.at + Vector3(0, -2, -230)], 12.0)
		bird.size = 1.6
		flock.append(bird)
	shot(func(): return plane.spot(24, 12, 62), func(): return plane.spot(0, 7, 14), 66.0)
	await until(func(): return fly > f.strike)
	for bird in flock:
		if dice.randf() < 0.6:
			for k in 5:
				puffs.puff(bird.at, Vector3(dice.randf_range(20, 45), dice.randf_range(-3, 3), dice.randf_range(-4, 4)), Color(0.95, 0.93, 0.88, 0.9), 2.4, 0.5, 1.6, Vector3(-0.6, 1.4, 0))
			gone(bird)
	sounds.play("thud", plane.at, 8.0)
	burning = 1
	puffs.blast(plane.spot(ENGINES[0].x, 2.4, 2.0), 2.2)
	sounds.play("blast", plane.at, 9.0)


func _engines() -> void:
	say("Bird strike. Number three is on fire")
	shot(func(): return plane.spot(44, 9, 6), func(): return plane.spot(6, 5, -4), 58.0)
	await until(func(): return fly > f.first_out)
	burning = 3
	dead = 1
	puffs.blast(plane.spot(ENGINES[1].x, 2.4, 2.0), 1.8)
	sounds.play("blast", plane.at, 9.0)
	await until(func(): return fly > f.all_out - 1.0)
	burning = 4
	dead = 4
	pilot.pitch_scale = 0.5
	pilot.volume_db = -14.0
	say("Flameout. All four engines are gone, and they are turning back")
	shot(func(): return plane.spot(-46, 20, -78), func(): return plane.spot(0, 6, 40), 62.0)


func _down() -> void:
	await until(func(): return fly > f.touch - 9.5)
	say("Brace, brace, brace")
	var end := vec(f.rest)
	shot(Vector3(end.x + 74, 6.5, end.z - 84), func(): return plane.spot(0, 5, 0), 62.0)
	await until(func(): return fly > f.touch)
	hush(plane)
	sounds.play("splash", plane.at, 14.0)
	sounds.play("blast", plane.at, 7.0, 0.7)
	puffs.spray(plane.spot(0, 2, -18), 6.0, 40)
	await until(func(): return fly > f.track[-1][3] + 1.0)


func _rescue() -> void:
	say("She's in one piece, and she's floating. Doors open")
	shot(func(): return plane.at + Vector3(sin(time * 0.05) * 92, 42, cos(time * 0.05) * 92), plane.at + Vector3(0, 2, 0), 62.0)
	_overboard()
	for n in f.boats.size():
		_boat(f.boats[n], n)
	_helicopter()
	_ambulances()
	await wait(7.0)
	shot(plane.spot(31, 5.0, 33), plane.spot(7, 1.0, 13), 58.0)
	await wait(9.0)
	say("Every boat on this side of the island is on its way")
	shot(func(): return plane.at + Vector3(sin(time * 0.05) * 84, 30, cos(time * 0.05) * 84), plane.at + Vector3(0, 2, 0), 62.0)
	await wait(20.0)
	shot(func(): return Vector3(plane.at.x - 70, 3.2, plane.at.z - 46), plane.at + Vector3(0, 3, 4), 58.0)
	sinking = true
	await wait(18.0)
	say("Taking them back to the beach")
	var sand := _middle(f.beach)
	var out := (_middle(f.boats.map(func(b): return b.to_shore[-1])) - sand) * Vector3(1, 0, 1)
	shot(sand + out.normalized() * 58.0 + Vector3.UP * 8.0, sand + Vector3.UP * 1.0, 62.0)
	await until(func(): return ashore >= ABOARD - 4, 55.0)
	await wait(5.0)


func _middle(spots: Array) -> Vector3:
	var sum := Vector3.ZERO
	for p in spots:
		sum += vec(p)
	return sum / spots.size()


## Out of four doors, onto the wings and into the water.
func _overboard() -> void:
	for n in ABOARD:
		var side := 1.0 if n % 2 else -1.0
		var door := plane.spot(side * 3.4, 4.4, [20.6, 10.0, -2.0, -13.5][n / 2 % 4])
		var one := enter("person-stand-passenger-%d" % (n % 6), door)
		one.seen = false
		souls.append(one)
		to_save.append(one)
		_swim_out(one, side, 0.6 + n * 0.32)
	for k in 4:
		var side := 1.0 if k % 2 else -1.0
		var slide := boat("event-slide-0", plane.spot(side * 9.0, 0, 18.0 - k / 2 * 30.0), plane.yaw + PI / 2)
		slide.at.y = 0.0


func _swim_out(one: Actor, side: float, delay: float) -> void:
	await wait(delay)
	one.seen = true
	var away := plane.spot(side * dice.randf_range(12, 34), 0, dice.randf_range(-26, 30))
	sounds.play("splash", one.at, 0.7)
	puffs.spray(Vector3(one.at.x, 0, one.at.z), 0.6, 5)
	one.at = Vector3(one.at.x, -0.85, one.at.z)
	one.go([one.at, Vector3(away.x, -0.85, away.z)], 1.5, 14, 13)
	await there([one], 40.0)
	one.at.y = -1.28


func _boat(plan: Dictionary, n: int) -> void:
	var one := boat(plan.title, vec(plan.come[0]))
	one.go(plan.come, 24.0 if plan.holds == 2 else 19.0)
	if n < 2:
		siren(one)
	await there([one], 140.0)
	await wait(2.0 + dice.randf() * 3.0)
	var seats := 0
	while seats < plan.holds and not to_save.is_empty():
		to_save.sort_custom(func(a, b): return a.at.distance_to(one.at) < b.at.distance_to(one.at))
		var soul: Actor = to_save.pop_front()
		soul.go([soul.at, Vector3(one.at.x, -0.85, one.at.z)], 2.6, 14, 0)
		await until(func(): return soul.left() < 3.5, 14.0)
		soul.going = false
		soul.act = 0
		soul.host = one
		soul.seat = Vector3((seats % 2) * 1.1 - 0.55, 1.0 if plan.holds > 2 else 0.7, -1.4 - seats / 2 * 1.2)
		seats += 1
		await wait(0.7)
	one.go(plan.to_shore, 17.0)
	await there([one], 140.0)
	for soul in souls.filter(func(s): return s.host == one):
		_land(soul)
		await wait(0.6)
	await wait(5.0)
	one.go(plan.to_shore.duplicate(), 12.0)
	one.line.reverse()
	one.going = true


func _land(soul: Actor) -> void:
	var spot := vec(f.beach[ashore % f.beach.size()])
	ashore += 1
	soul.host = null
	soul.go([soul.at, spot], 2.0, 1, 0 if ashore % 3 else 16)


func _helicopter() -> void:
	var heli := enter("event-rescue_heli-0", plane.at + Vector3(-700, 60, -400))
	hum("rotor", heli, 4.0)
	heli.go([heli.at, plane.at + Vector3(-40, 26, -30)], 38.0)
	await there([heli], 60.0)
	while true:
		heli.yaw += 0.08 * beat
		heli.at.y = 26.0 + sin(time * 0.6)
		if often(12.0, beat):
			puffs.puff(Vector3(heli.at.x, 0.2, heli.at.z) + Vector3(dice.randf_range(-8, 8), 0, dice.randf_range(-8, 8)), Vector3(dice.randf_range(-6, 6), 0.5, dice.randf_range(-6, 6)), Color(0.9, 0.95, 0.97, 0.35), 1.1, 0.8, 3.5, Vector3(0, 1, 0))
		await tick


func _ambulances() -> void:
	for n in f.ambulances.size():
		var van := enter("event-ambulance-0", vec(f.ambulances[n].path[0]))
		siren(van)
		van.go(f.ambulances[n].path, 20.0)
		for k in 2:
			_medic(van, n * 2 + k)
		await wait(3.0)


func _medic(van: Actor, n: int) -> void:
	await there([van], 90.0)
	var one := enter("person-stand-medic-%d" % (n % 2), van.spot(1.8, 0, -3))
	one.go([one.at, vec(f.beach[(n * 5) % f.beach.size()]) + Vector3(1, 0, 0)], 3.4, 2, 16)


func _sink(delta: float) -> void:
	sunk = minf(sunk + delta / 34.0, 1.0)
	var t := smoothstep(0.0, 1.0, sunk)
	plane.at.y = lerpf(f.float, f.rest[2] - 0.6, t)
	plane.pitch = lerpf(0.03, 0.035, t) - 0.16 * sin(t * PI)
	plane.roll = -0.10 * t
	if sunk < 1.0 and often(12.0, delta):
		puffs.puff(plane.spot(dice.randf_range(-3, 3), 0, dice.randf_range(-28, 26)) * Vector3(1, 0, 1), Vector3(0, 1.0, 0), Color(0.92, 0.97, 0.98, 0.6), 1.4, 0.8, 3.5, Vector3(0, 1, 0))


## Leaves the wreck on the sand, solid enough to swim through, with a buoy over it.
func _wreck() -> void:
	var rest := vec(f.rest)
	sunk = 1.0
	var wreck: MeshInstance3D = stage.piece("event-wreck_jumbo-0", rest, turned(f.heading), true)
	var buoy: MeshInstance3D = stage.piece("event-dive_buoy-0", Vector3(rest.x + 40, 0, rest.z - 16))
	stage.keep("flight", [wreck, buoy])
	gone(plane)
	plane = null
	say("Everyone got out. The wreck of Flight 419 is now a dive site")
	var eye := vec(f.dive)
	var arm := (eye - rest) * Vector3(1.5, 1, 1.5)
	shot(func(): return rest + arm.rotated(Vector3.UP, time * 0.03), rest + Vector3(0, 4, 0), 72.0)
	for k in 12:
		puffs.bubbles(rest + Vector3(dice.randf_range(-20, 20), 6, dice.randf_range(-4, 4)), 8)
		await wait(1.0)


func after() -> void:
	stage.flights.hold_all(false)
