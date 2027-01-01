extends "res://event.gd"
## Merryweather and Jason take one block of Los Bloques off the gang. Five go down the alley from wall to wall, four climb the
## stair at the end to the roof, and the gun truck in the yard has to be dealt with before anyone can cross.

const GREEN := Color(0.10, 0.52, 0.20, 0.55)

var b: Dictionary
var alley: Array = []        # the men in the alley. The first of them stands for Jason
var roof: Array = []         # the men who climb
var gang: Array = []
var gunner: Actor
var folk: Array = []
var hot := false
var pinned := false
var next_shot := 0.0
var next_burst := 0.0
var smoking := false


func play() -> void:
	b = info.block
	stage.traffic.close(vec(b.zone), b.zone[3])
	stage.life.cleared.append([vec(b.zone), b.zone[3]])
	_the_yard()
	say("Los Bloques. The gang keeps this yard for itself, and everyone else lives round it")
	shot(_from(-6, 34, 30), _from(52, -3, 1), 62.0)
	await wait(4.5)
	_arrive()
	say("Merryweather comes in on foot, a block at a time. Jason is the one without a helmet")
	shot(func(): return alley[0].spot(1.4, 2.5, -7.5), func(): return alley[0].spot(-0.4, 1.4, 6), 64.0)
	await wait(3.0)
	_indoors()
	await there(alley, 30.0)
	await _seen()
	await _pinned_down()
	await _from_the_roof()
	await _the_yard_is_crossed()
	await _the_wounded()
	await _the_rest_leave()
	await _quiet()


## A spot in the alley's own metres: along it from the end they come in by, to the left of it, and up from the ground there.
func _from(along: float, left: float, up: float) -> Vector3:
	var way := vec(b.alley[-1]) - vec(b.alley[0])
	way.y = 0.0
	way = way.normalized()
	var at := vec(b.alley[0]) + way * along + Vector3(way.z, 0, -way.x) * left
	at.y = vec(b.zone).y + up
	return at


func _the_yard() -> void:
	gunner = enter("person-stand-gangster-1", vec(b.gunner), turned(b.truck.heading))
	for n in b.men.size():
		var one := enter("person-stand-gangster-%d" % ((n + 2) % 6), vec(b.men[n]), dice.randf() * TAU)
		one.held = "event-ak-0" if n % 3 else ""
		gang.append(one)
	for spot in b.lookouts:
		var one := enter("person-stand-gangster-4", vec(spot.at), turned(spot.heading))
		one.held = "event-ak-0"
		gang.append(one)
	for n in b.neighbors.size():
		folk.append(enter("person-stand-%s-%d" % [b.neighbors[n].role, n % 4], vec(b.neighbors[n].path[0]), dice.randf() * TAU))


func _soldier(n: int, at: Vector3) -> Actor:
	var one := enter("person-stand-soldier-%d" % (n % 3) if n else "person-stand-local-2", at)
	one.held = "event-rifle-0"
	return one


func _arrive() -> void:
	for n in b.gather.size():
		var back := Vector3(0.7 * (n % 2), 0, 1.7 * n)
		var one := _soldier(n, vec(b.come[0]) + back)
		one.go([one.at, vec(b.come[1]) + back * 0.6, vec(b.come[2]), vec(b.gather[n])], 3.7, 2, 20)
		alley.append(one)
	for n in b.roof.size():
		var one := _soldier(n + 1, vec(b.come[0]) + Vector3(-1.6, 0, 11.0 + n * 1.7))
		one.go([one.at, vec(b.come[1]) + Vector3(-1.6, 0, 0)] + b.to_stair.slice(1).map(vec) + b.stair.slice(1).map(vec) + [vec(b.roof[n])], 3.4, 2, 20)
		roof.append(one)


## Doors shut and washing left where it hangs. Everyone here knows what this is.
func _indoors() -> void:
	for n in folk.size():
		folk[n].go(b.neighbors[n].path, 4.2 + n * 0.15, 2, 0)
	await there(folk, 25.0)
	for one in folk:
		gone(one)
	folk.clear()


func _seen() -> void:
	var lookout: Actor = gang[-1]
	lookout.face(alley[0].at)
	lookout.act = 10
	say("Somebody sees them")
	shot(lookout.at + lookout.right() * 3.5 + lookout.forward() * 1.3 + Vector3.UP * 2.0, lookout.at + lookout.forward() * 0.5 + Vector3.UP * 1.3, 58.0)
	await wait(1.4)
	for n in 3:
		shoot(lookout, alley[1].at + Vector3(dice.randf_range(-2, 2), 0.3, dice.randf_range(-1.5, 1.5)))
		await wait(0.22)
	for n in gang.size() - 1:
		var one: Actor = gang[n]
		one.held = "event-ak-0"
		if n < b.men.size():
			_take_cover(one, n)
	hot = true


## Runs a line that was worked out beforehand, from wherever he is now.
func _follow(one: Actor, line: Array, speed: float, after_it: int) -> void:
	one.go([one.at] + line.slice(1).map(vec), speed, 2, after_it)


## The gang get down on the far side of the truck.
func _take_cover(one: Actor, n: int) -> void:
	_follow(one, b.dug[n], 4.6, 20 if n % 2 else 10)


func _bound(n: int, who: Array) -> void:
	for one: Actor in who:
		if not one.down():
			_follow(one, b.runs[n][alley.find(one)], 5.4, 20)
			await wait(0.35)


func _pinned_down() -> void:
	pinned = true
	next_burst = time + 0.6
	say("The truck has the whole alley")
	_bound(0, alley)
	shot(func(): return gunner.spot(1.5, 2.3, -3.6), func(): return alley[0].at + Vector3.UP * 0.5, 62.0)
	await wait(4.4)
	shot(func(): return alley[1].spot(1.3, 1.0, -3.8), func(): return gunner.at, 64.0)
	await wait(3.6)


func _from_the_roof() -> void:
	say("Four men on the stair at the end. Three floors, two flights to each")
	shot(func(): return roof[0].at + Vector3(-9, 2.4, -6), func(): return roof[1].at + Vector3.UP, 60.0)
	await until(func(): return roof[0].left() < 9.0, 40.0)
	shot(vec(b.roof[-1]) + Vector3(-3.6, 2.5, -4.6), func(): return vec(b.truck.at).lerp(roof[0].at, 0.45) + Vector3.UP, 62.0)
	await there(roof, 25.0)
	for one in roof:
		one.face(gunner.at)
	say("From up there they can see behind everything")
	await wait(1.6)
	for n in 7:
		shoot(roof[n % roof.size()], gunner.at + Vector3(dice.randf_range(-0.5, 0.5), dice.randf_range(0.6, 1.5), dice.randf_range(-0.5, 0.5)))
		await wait(0.16)
	gunner.fall()
	gunner.at = vec(b.truck.at) + Vector3(1.5, 0.05, 1.4)
	pinned = false
	for one: Actor in gang.slice(b.men.size()):          # the lookouts on the other roofs
		await wait(0.3)
		shoot(roof[-1], one.at + Vector3.UP * 1.2)
		one.fall()
	await wait(1.4)


func _the_yard_is_crossed() -> void:
	say("Two move, the others keep heads down. Wall to tank, tank to shed")
	shot(func(): return alley[0].spot(1.7, 2.6, -6.4), func(): return alley[0].spot(-0.4, 1.1, 1.2), 66.0)
	await _bound(1, [alley[0], alley[2], alley[4]])
	await there(alley, 9.0)
	await _bound(1, [alley[1], alley[3]])
	await there(alley, 9.0)
	shot(_from(40, 22, 13), _from(44, -2, 1), 58.0)
	await _bound(2, [alley[1], alley[3], alley[0]])
	await wait(2.6)
	shot(func(): return alley[0].spot(1.3, 1.9, -4.2), func(): return vec(b.dug[2][-1]) + Vector3.UP, 62.0)
	await until(func(): return _up(gang).size() <= 5, 9.0)


## Somewhere to film a man on the ground from, on a side with no shed or tank next to him.
func _open_side(at: Vector3) -> Vector3:
	var space: PhysicsDirectSpaceState3D = stage.get_world_3d().direct_space_state
	for n in 10:
		var eye := at + Vector3(-4.2, 3.0, 3.4).rotated(Vector3.UP, n * TAU / 10.0)
		if space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3.UP * 0.4, eye, 1)).is_empty() and space.intersect_ray(PhysicsRayQueryParameters3D.create(eye, at + Vector3.UP * 0.4, 1)).is_empty():
			return eye
	return at + Vector3(-1.6, 6.5, 1.4)


## One of them is hit. The syringe stops the bleeding and that is all it does; the rest waits for the clinic.
func _the_wounded() -> void:
	var one: Actor = alley[2]
	_follow(one, b.hit, 5.4, 20)
	await there([one], 6.0)
	one.fall()
	say("One of theirs goes down in the open")
	var mate: Actor = alley[4]
	_follow(mate, b.help, 5.8, 18)
	shot(_open_side(one.at), one.at + Vector3.UP * 0.5, 54.0)
	await there([mate], 9.0)
	mate.held = ""
	mate.face(one.at)
	mate.act = 18
	await wait(2.8)
	say("The syringe stops the bleeding. Everything else waits for the clinic")
	await wait(2.4)
	one.act = 20
	one.phase = 0.0
	await wait(1.4)
	mate.held = "event-rifle-0"
	mate.act = 20


func _the_rest_leave() -> void:
	await until(func(): return _up(gang).size() <= 4, 12.0)
	var car := enter("car-pickup-3", vec(b.away[0]), 0.0)
	car.face(vec(b.away[1]))
	say("What's left of them runs for the street")
	var running := _up(gang)
	shot(_from(vec(b.alley[0]).distance_to(vec(b.alley[-1])) - 5.0, -1.4, 1.6), func(): return running[0].at + Vector3.UP if running.size() else vec(b.alley[-1]), 60.0)
	hot = false
	for one: Actor in running:
		_follow(one, b.leave[gang.find(one)], 6.6, 0)
		await wait(0.3)
	await until(func(): return running.all(func(one): return one.left() < 40.0), 16.0)
	shot(vec(b.away[0]) + Vector3(-7, 4.5, 8), car.at, 60.0)
	await there(running, 14.0)
	for one in running:
		gone(one)
	gang = gang.filter(func(one): return one.down())
	hum("engine", car, 1.4)
	car.go(b.away, 19.0)
	shot(vec(b.away[0]) + Vector3(-7, 4.5, 8), func(): return car.at, 58.0)
	await wait(4.5)


func _quiet() -> void:
	say("Green smoke means the block is clear. The next one has heard everything")
	smoking = true
	_follow(alley[2], b.on[0], 2.4, 0)
	_follow(alley[4], b.on[1], 3.0, 0)
	for one in roof:
		one.act = 0
	shot(_from(8, 26, 24), _from(50, 0, 1), 60.0)
	await wait(6.0)
	for one in alley:
		if not one.going:
			one.act = 0
	say("By noon the washing is dry and there's a line at the water again")
	for n in mini(5, b.neighbors.size()):
		var way: Array = b.neighbors[n].path.duplicate()
		way.reverse()
		var one := enter("person-stand-%s-%d" % [b.neighbors[n].role, n % 4], vec(way[0]))
		one.go(way, 1.3, 1, 0)
	shot(func(): return _from(30, 14, 7) + Vector3(sin(time * 0.1), 0, 0), _from(48, 2, 1), 60.0)
	await wait(9.0)


func _up(who: Array) -> Array:
	return who.filter(func(one): return not one.down())


func during(delta: float) -> void:
	if smoking and often(26.0, delta):
		puffs.puff(vec(b.bounds[-1][0]) + Vector3(0, 0.3, 0), Vector3(dice.randf_range(-0.5, 0.5), dice.randf_range(1.2, 2.2), dice.randf_range(-0.5, 0.5)), GREEN, 5.0, 0.8, 4.6)
	if not hot:
		return
	if pinned and time > next_burst:
		_burst()
	if time > next_shot:
		next_shot = time + dice.randf_range(0.06, 0.22)
		_trade()


## The heavy gun: a dozen rounds down the alley, a breath, and again.
func _burst() -> void:
	var target: Actor = pick(alley)
	shoot(gunner, target.at + Vector3(dice.randf_range(-1.6, 1.6), dice.randf_range(0.0, 1.5), dice.randf_range(-1.6, 1.6)), true)
	puffs.dust(target.at + Vector3(dice.randf_range(-2, 2), 0.2, dice.randf_range(-2, 2)), 0.6)
	next_burst = time + (0.10 if dice.randf() < 0.92 else dice.randf_range(0.9, 1.6))


## One shot, from someone on one side at someone on the other. The men on the roof don't miss much.
func _trade() -> void:
	var ours := _at_rest(alley + roof).filter(func(one): return one.act in [10, 20])
	var theirs := _at_rest(gang)
	if ours.is_empty() or theirs.is_empty():
		return
	if dice.randf() < 0.55:
		var from: Actor = pick(ours)
		var target := _aim(from, theirs)
		if not pinned and _up(gang).size() > 3 and dice.randf() < (0.11 if from in roof else 0.045):
			target.fall()
	else:
		_aim(pick(theirs), ours)


## Those of them who are on their feet and not on the move.
func _at_rest(who: Array) -> Array:
	return _up(who).filter(func(one): return not one.going)


## A shot at one of the other side, give or take. Returns who it was meant for.
func _aim(from: Actor, others: Array) -> Actor:
	var target: Actor = pick(others)
	from.act = 20 if from.act == 20 else 10
	shoot(from, target.at + Vector3(dice.randf_range(-0.8, 0.8), dice.randf_range(0.3, 1.6), dice.randf_range(-0.8, 0.8)))
	return target


func after() -> void:
	stage.traffic.reopen(vec(b.zone))
	stage.life.cleared = stage.life.cleared.filter(func(zone): return zone[0] != vec(b.zone))
