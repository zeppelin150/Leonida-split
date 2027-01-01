extends "res://event.gd"
## Two vans, eight men and one flat on Livestock Island. They go up both stairs, meet at the door and go in. Fewer come
## out, with bags. The police stop one van on the way to the bridge; the other goes round the block, swaps cars and is gone.

var r: Dictionary
var vans: Array[Actor] = []
var crews: Array = [[], []]
var defenders: Array = []
var leaf: MeshInstance3D
var inside := false
var next_shot := 0.0
var cops: Array = []
var guns_down := 0


func play() -> void:
	r = info.raid
	stage.traffic.close(vec(r.zone), r.zone[3])
	stage.life.cleared.append([vec(r.zone), r.zone[3]])
	leaf = prop("event-flat_door-0", vec(r.door.at), turned(r.door.heading), true)
	for n in r.rooms.size():
		var one := enter("person-stand-gangster-%d" % ((n + 3) % 6), vec(r.rooms[n]), dice.randf() * TAU)
		defenders.append(one)
	say("Livestock Island. Two vans nobody has seen before")
	for n in 2:
		var van := enter("car-van-%d" % (n * 2 + 1), vec(r.vans[n].path[0]))
		hum("engine", van, 1.2)
		vans.append(van)
		van.go(r.vans[n].path, 15.0)
		van.s = 60.0 - n * 24.0
	shot(func(): return vans[0].spot(4.4, 2.6, 13), func(): return vans[0].spot(-0.6, 1.2, -7), 62.0)
	await until(func(): return vans[0].left() < 30.0, 60.0)
	shot(_flats(-6, 21, 8.5), _flats(0, 6, 3.4), 62.0)
	await there(vans)
	await _stairs()
	await _fight()
	await _out()
	_caught()
	await _away()


## A spot in the flats' own metres: across, toward the street, up from the ground.
func _flats(across: float, out: float, up: float) -> Vector3:
	var way := Vector3(sin(deg_to_rad(r.facing)), 0, -cos(deg_to_rad(r.facing)))
	return vec(r.pos) + Vector3(-way.z, 0, way.x) * across + way * out + Vector3.UP * up


func _stairs() -> void:
	say("Four from each van, up the stairs at both ends")
	for n in 2:
		for k in 4:
			var one := enter("person-stand-gangster-%d" % ((n * 3 + k) % 6), vec(r.vans[n].side[k]))
			one.held = "event-ak-0"
			crews[n].append(one)
			_climb(one, r.vans[n].climb, k)
			await wait(0.35)
	await wait(2.2)
	shot(_flats(1.3, 13, 6.2), _flats(0.6, 5, 4.6), 64.0)          # past the post in the middle of the gallery
	await there(crews[0] + crews[1], 30.0)
	say("They meet in the middle")
	await wait(0.9)


func _climb(one: Actor, way: Array, k: int) -> void:
	var line := []
	for n in way.size():
		var p := vec(way[n])
		if n == way.size() - 1:
			p = p.lerp(vec(way[n - 1]), 0.05 + k * 0.075)
		line.append(p)
	one.go([one.at] + line, 4.4, 2, 10)


func _fight() -> void:
	var kicker: Actor = crews[0][0]
	kicker.go([kicker.at, _flats(-0.1, 6.35, 3.72)], 1.6, 1, 19)
	await there([kicker])
	kicker.yaw = turned(fposmod(r.facing + 180.0, 360.0))
	kicker.act = 19
	for kick in 2:
		for k in 14:
			kicker.phase = k / 13.0
			await wait(0.045)
		sounds.play("thud", leaf.position, 3.0)
		puffs.dust(leaf.position + Vector3.UP, 0.7)
	for k in 6:
		leaf.rotation.y += 0.30
		await wait(0.03)
	say("The door goes in")
	inside = true
	var row: Array = [crews[0][0], crews[1][0], crews[0][1], crews[1][1]]
	for n in 4:
		row[n].go([row[n].at, _flats(0, 6.0, 3.72), _flats(0, 4.6, 3.72), vec(r.inside[n])], 4.0, 2, 10)
		await wait(0.3)
	shot(_flats(-3.0, 10.5, 5.6), _flats(0.4, 6.0, 4.6), 58.0)          # at the door, not at the room behind it: nothing may stand between
	await wait(2.4)
	shot(_flats(-3.4, -3.4, 5.9), _flats(0.8, 3.4, 4.3), 80.0)
	await until(func(): return _up(defenders).size() <= 2, 24.0)
	for one in _up(row).slice(0, maxi(0, 2 - guns_down)):          # it is never clean
		one.fall()
		guns_down += 1
	await wait(1.0)
	inside = false
	say("Two or three of theirs are down, and nearly everyone in the flat")


func _up(who: Array) -> Array:
	return who.filter(func(one): return not one.down())


func during(_delta: float) -> void:
	if not inside or time < next_shot:
		return
	next_shot = time + dice.randf_range(0.05, 0.16)
	var ours := _up([crews[0][0], crews[1][0], crews[0][1], crews[1][1]]).filter(func(one): return not one.going)
	var theirs := _up(defenders)
	if ours.is_empty() or theirs.is_empty():
		return
	if dice.randf() < 0.6:
		_raiders_fire(ours, theirs)
	else:
		_defenders_fire(ours, theirs)


func _raiders_fire(ours: Array, theirs: Array) -> void:
	var target := _trade(ours, theirs)
	if dice.randf() < 0.065:
		target.fall()


func _defenders_fire(ours: Array, theirs: Array) -> void:
	var target := _trade(theirs, ours)
	if dice.randf() < 0.05 and guns_down < 3 and ours.size() > 1:
		target.fall()
		guns_down += 1
		_relief()


## One shot, from someone on one side at someone on the other. Returns who it was aimed at.
func _trade(shooters: Array, targets: Array) -> Actor:
	var from: Actor = pick(shooters)
	var target: Actor = pick(targets)
	from.act = 10
	from.held = "event-ak-0"
	shoot(from, target.at + Vector3(dice.randf_range(-0.8, 0.8), dice.randf_range(0.4, 1.7), dice.randf_range(-0.8, 0.8)))
	return target


## Someone from the gallery takes a fallen man's place.
func _relief() -> void:
	for crew in crews:
		for k in [2, 3]:
			var one: Actor = crew[k]
			if not one.down() and one.at.distance_to(_flats(0, 6.1, 3.72)) < 4.0 and dice.randf() < 0.5:
				one.go([one.at, _flats(0, 5.9, 3.72), _flats(dice.randf_range(-1.5, 1.5), 3.0, 3.72)], 3.6, 2, 10)
				return


func _out() -> void:
	say("Bags first. Then themselves")
	shot(_flats(8, 20, 7.0), _flats(0, 6, 3.6), 62.0)
	var living := [_up(crews[0]), _up(crews[1])]
	while living[0].size() > 2:          # the first van goes home short
		living[1].append(living[0].pop_back())
	for n in 2:
		for k in living[n].size():
			var one: Actor = living[n][k]
			one.pack = "event-duffle-0"
			var way: Array = r.vans[n].climb.duplicate()
			way.reverse()
			one.go([one.at, _flats(0, 4.8, 3.72), _flats(0, 6.1, 3.72)] + way.map(vec) + [vans[n].at + Vector3.UP * 0.0], 5.0, 2, 0)
			await wait(0.45)
	for n in 2:
		_load(living[n], vans[n])
	crews = living
	await until(func(): return crews[0].all(func(one): return one.host != null) and crews[1].all(func(one): return one.host != null), 26.0)
	sounds.play("thud", vans[0].at, 2.0)


func _load(crew: Array, van: Actor) -> void:
	for one in crew:
		await there([one], 25.0)
		one.host = van
		one.seat = Vector3(0, 0.3, 0)
		one.seen = false


func _patrol(n: int, speed: float, start := 0.0) -> Actor:
	var car := enter("car-police_car-%d" % n, vec(r.police[n][0]))
	car.go(r.police[n], speed)
	car.s = start
	siren(car)
	stage.traffic.rush.append(car)
	cops.append(car)
	return car


## The van with fewer men in it.
func _caught() -> void:
	var van := vans[0]
	stage.traffic.rush.append(van)
	van.go(r.caught, 25.0)
	for n in 2:
		var car := enter("car-police_car-%d" % n, vec(r.caught[0]))
		car.go(r.caught, 27.0)
		car.s = 0.0
		siren(car)
		cops.append(car)
		_tail(car, van, 34.0 + n * 11.0)
	_patrol(2, 22.0)
	_patrol(3, 22.0)
	await until(func(): return van.left() < 26.0, 60.0)
	van.top = 6.0
	await there([van], 20.0)
	for crew in crews[0]:
		crew.host = null
		crew.seen = true
		crew.held = ""
		crew.pack = ""
		crew.at = van.spot(1.7 + crews[0].find(crew) * 1.2, 0, 1.0 - crews[0].find(crew))
		crew.then = 12
		crew.act = 12
	for n in 4:
		var one := enter("person-stand-police-%d" % (n % 3), van.spot(5.0 + n % 2 * 1.5, 0, -4.0 + n * 2.6))
		one.act = 10
		one.held = "event-pistol-0"
		one.face(van.at)


func _tail(car: Actor, van: Actor, gap: float) -> void:
	while car.going:
		car.v = minf(car.v, 1.0) if car.s > van.s - gap and van.going else car.v
		if not van.going and car.gone[-1] - car.s < gap:
			car.stop()
		await tick


## The other one goes round the block, changes cars and leaves.
func _away() -> void:
	var van := vans[1]
	stage.traffic.rush.append(van)
	van.go(r.loop, 23.0)
	say("Two vans, two ways out")
	shot(func(): return vans[0].spot(2.6, 3.3, 11.5), func(): return vans[0].spot(-1.0, 0.8, -16), 64.0)
	await until(func(): return vans[0].left() < 60.0, 40.0)
	shot(vec(r.caught[-1]) + Vector3(-13, 5, 11), func(): return vans[0].at + Vector3.UP, 62.0)
	await until(func(): return not vans[0].going, 25.0)
	say("One doesn't make it past the bridge")
	await wait(6.0)
	var car := enter("car-sedan-1", vec(r.yard) + Vector3(4.2, 0, 0), turned(r.yard_heading))
	if van.going and van.left() > 70.0:
		van.s = van.gone[-1] - 70.0
	var mid := vec(r.yard) + Vector3(2.1, 0, 0)
	var way_out := ((vec(r.away[2]) - vec(r.away[0])) * Vector3(1, 0, 1)).normalized()
	shot(mid + way_out * 9.5 + Vector3.UP * 4.2, func(): return van.at.lerp(mid, 0.6) + Vector3.UP * 0.9, 66.0)
	await there([van], 40.0)
	say("The other had a car waiting")
	for k in crews[1].size():
		var one: Actor = crews[1][k]
		one.host = null
		one.seen = true
		one.at = van.spot(1.7, 0, 1.5 - k)
		one.go([one.at, car.at], 3.6, 2, 0)
		await wait(0.4)
	await there(crews[1], 12.0)
	for one in crews[1]:
		gone(one)
	await wait(0.8)
	car.go(r.away, 12.0)
	await wait(4.0)
	car.top = 17.0
	shot(func(): return car.spot(-3, 4.2, -12), func(): return car.spot(0, 1, 12), 62.0)
	say("And they're gone")
	await wait(13.0)


func after() -> void:
	stage.traffic.reopen(vec(r.zone))
	stage.life.cleared = stage.life.cleared.filter(func(zone): return zone[0] != vec(r.zone))
	stage.traffic.rush = stage.traffic.rush.filter(func(car): return not car in cops and not car in vans)
