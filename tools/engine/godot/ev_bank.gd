extends "res://event.gd"
## The robbery at Banco Guardia. It goes wrong, the police start losing, and Merryweather ends it with an armoured
## carrier, along with the front of the bank.

var b: Dictionary
var robbers: Array = []
var police: Array = []
var bystanders: Array = []
var fighting := false
var ending := false
var apc: Actor
var turret: Actor
var next_shot := 0.0
var fires: Array = []


func play() -> void:
	b = info.bank
	var middle := vec(b.centre)
	stage.bank.mend()
	stage.traffic.close(middle, b.zone[3])
	stage.life.cleared.append([middle, b.zone[3]])
	_cast()
	hum("alarm", null, 2.0).position = vec(b.pos) + Vector3.UP * 5
	say("Banco Guardia, Old Town. A robbery is going wrong")
	shot(_front(-17, 4.5, 4.4), _front(2, -13, 2.6), 62.0)
	await wait(4.0)
	for n in b.police.size():
		_patrol(b.police[n], n)
	await until(func(): return police.size() >= 4, 40.0)
	fighting = true
	say("Shots fired")
	_scatter()
	await wait(8.6)
	stage.bank.clear_door()
	await wait(0.4)
	shot(vec(b.robbers[2]) + _way() * -3.4 + Vector3.UP * 2.2, _front(0, 3, 1.2), 68.0)
	await wait(8.0)
	_carrier()
	say("The police are losing")
	shot(_front(18, 3, 7.4), _front(-5, -5, 0.8), 62.0)
	await until(func(): return _up(police).size() <= 4, 26.0)
	say("Merryweather is on its way")
	shot(func(): return apc.spot(-9, 3.6, -13), func(): return apc.spot(0, 1.4, 14), 64.0)
	await wait(7.0)
	apc.s = maxf(apc.s, apc.gone[-1] - 190.0)
	shot(func(): return apc.spot(4.6, 2.3, 12.5), func(): return apc.spot(0, 1.5, 0), 64.0)
	await until(func(): return apc.left() < 1.5, 40.0)
	await _guns()
	await _aftermath()


## A spot in front of the bank: across, out from the middle of the street toward the far side, up.
func _front(across: float, out: float, up: float) -> Vector3:
	var way := _way()
	var side := Vector3(-way.z, 0, way.x)
	return vec(b.centre) + side * across + way * out + Vector3.UP * up


func _way() -> Vector3:
	return Vector3(sin(deg_to_rad(b.facing)), 0, -cos(deg_to_rad(b.facing)))


func _up(who: Array) -> Array:
	return who.filter(func(one): return not one.down())


func _cast() -> void:
	for n in b.robbers.size():
		var one := enter("person-stand-robber-%d" % (n % 3), vec(b.robbers[n]), turned(b.facing))
		one.held = "event-ak-0"
		one.act = 10
		robbers.append(one)
	robbers[-1].pack = "event-duffle-0"
	for n in b.floor.size():
		enter("person-stand-%s-%d" % [["local", "tourist"][n % 2], n % 6], vec(b.floor[n]), n * 1.3).act = 16
	for n in b.civilians.size():
		var one := enter("person-stand-%s-%d" % [["tourist", "local", "beach"][n % 3], n % 6], vec(b.civilians[n].at), dice.randf() * TAU)
		bystanders.append(one)


func _patrol(plan: Dictionary, n: int) -> void:
	await wait(plan.late)
	var car := enter("car-police_car-%d" % (n % 5), vec(plan.path[0]))
	siren(car)
	stage.traffic.rush.append(car)
	car.go(plan.path, 23.0)
	await there([car], 60.0)
	var from := car.yaw
	for k in 12:
		car.yaw = lerp_angle(from, turned(plan.heading), k / 11.0)
		await wait(0.03)
	for k in plan.crew.size():
		var one := enter("person-stand-police-%d" % ((n + k) % 3), car.spot(1.3 if k else -1.3, 0, 0.3), car.yaw)
		one.held = "event-pistol-0" if (n + k) % 3 else "event-rifle-0"
		one.go([one.at, vec(plan.crew[k])], 4.2, 2, 20 if k else 10)
		police.append(one)
	if n > 1:
		await wait(2.0)
		hush(car)


func _scatter() -> void:
	for n in bystanders.size():
		var one: Actor = bystanders[n]
		if b.civilians[n].hit:
			_hit_later(one, dice.randf_range(0.6, 14.0), b.civilians[n].flee)
		else:
			one.go(b.civilians[n].flee, dice.randf_range(4.6, 6.0), 2, 16)


func _hit_later(one: Actor, delay: float, way: Array) -> void:
	one.go(way, 4.6, 2, 16)
	await wait(delay)
	one.fall()


## The exchange of fire. The robbers are the better shots.
func during(delta: float) -> void:
	_burn(delta)
	if not fighting or time < next_shot:
		return
	next_shot = time + dice.randf_range(0.05, 0.17)
	var ours := _up(police).filter(func(one): return not one.going)
	var theirs := _up(robbers)
	if theirs.is_empty() or ours.is_empty():
		return
	if dice.randf() < 0.62:
		_robbers_fire(ours, theirs)
	else:
		_police_fire(ours, theirs)


func _burn(delta: float) -> void:
	for fire in fires:
		if often(14.0, delta):
			puffs.flame(fire, 1.4)
		if often(5.0, delta):
			puffs.smoke(fire + Vector3.UP * 1.5, 1.7, 0.05)


func _robbers_fire(ours: Array, theirs: Array) -> void:
	var target: Actor = pick(ours)
	shoot(pick(theirs), target.at + Vector3(dice.randf_range(-1, 1), dice.randf_range(0.3, 1.6), dice.randf_range(-1, 1)))
	_break_glass(0.22)
	if dice.randf() < 0.035 and ours.size() > 3:
		target.fall()


func _police_fire(ours: Array, theirs: Array) -> void:
	var target: Actor = pick(theirs)
	shoot(pick(ours), target.at + Vector3(dice.randf_range(-1.6, 1.6), dice.randf_range(0.4, 2.6), dice.randf_range(-0.6, 0.6)))
	_break_glass(0.12)
	if dice.randf() < 0.008 and theirs.size() > 4:
		target.fall()


func _break_glass(chance: float) -> void:
	var left: Array = stage.bank.left()
	if left.size() > 1 and dice.randf() < chance * 0.2:
		stage.bank.smash(pick(left))


func _carrier() -> void:
	apc = enter("event-apc-0", vec(b.apc[0]))
	turret = aboard("event-apc_turret-0", apc, Vector3(0, 2.1, -0.4))
	turret.yaw = 0.0
	hum("engine", apc, 2.0)
	stage.traffic.rush.append(apc)
	apc.go(b.apc, 19.0)
	while turret.act == 0 and apc.going:
		turret.yaw = apc.yaw
		await tick


## The turret comes round and takes the front off the building.
func _guns() -> void:
	turret.act = 1
	say("Merryweather opens fire")
	shot(func(): return apc.spot(0, 6.4, 0) + _way() * 5.4, _front(0, -16, 2.2), 74.0)
	var start := turret.yaw
	var way := vec(b.pos) - turret.at
	for k in 40:
		turret.yaw = lerp_angle(start, atan2(-way.x, -way.z), smoothstep(0.0, 1.0, k / 39.0))
		await wait(0.04)
	for burst in 7:
		if burst == 2:
			shot(_front(-16, 4, 4.2), _front(2, -14, 3.2), 64.0)
		for k in 6:
			_round(burst)
			await wait(0.13)
		if burst == 3:
			_front_goes()
		if burst > 1:
			_cut_down(2 if burst % 2 else 1)
		await wait(0.55)
	_cut_down(robbers.size())
	fighting = false


## The front of the building comes down, and what is behind it catches fire.
func _front_goes() -> void:
	puffs.blast(_front(1, -13, 3.0), 2.6)
	sounds.play("blast", _front(0, -14, 3), 8.0)
	stage.bank.wreck()
	for k in 14:
		puffs.dust(_front(dice.randf_range(-8, 8), -13.0, dice.randf_range(0.5, 9)), 4.0)
	fires = [_front(-5, -17, 1.0), _front(5.5, -18, 1.2), _front(2, -16, 6.2)]


func _cut_down(most: int) -> void:
	for one in _up(robbers).slice(0, most):
		one.fall()


func _round(burst: int) -> void:
	var goal := _front(dice.randf_range(-8, 8), -13.2 if burst < 4 else -17.0, dice.randf_range(0.8, 5.0 + burst * 0.6))
	var muzzle := turret.spot(0, 0.32, 3.7)
	puffs.shot(muzzle, goal, true)
	sounds.play("cannon", muzzle, 4.0)
	var left: Array = stage.bank.left()
	if not left.is_empty() and dice.randf() < 0.5:
		stage.bank.smash(left[0])


func _aftermath() -> void:
	say("It's over. There isn't much left of the bank")
	hush(null)
	shot(_front(17, 9, 9.0), _front(-1, -8, 1.5), 62.0)
	for n in 4:
		var one := enter("person-stand-soldier-%d" % (n % 3), apc.spot((n % 2) * 1.2 - 0.6, 0, -4.4 - n / 2 * 1.1))
		one.go([one.at, apc.spot(-4.5, 0, -4), _front(-2.0 + n * 1.3, -9.0, 0), _front(-0.4 + n * 0.3, -16.0, 0.2) + Vector3.UP * (vec(b.pos).y - vec(b.centre).y)], 3.4, 2, 10)
		await wait(0.8)
	for n in b.ambulances.size():
		_medics(b.ambulances[n].path, n)
	await wait(14.0)
	shot(_front(-8, 4.5, 2.3), _front(3, -11, 2.2), 62.0)
	await wait(12.0)


func _medics(path: Array, n: int) -> void:
	var van := enter("event-ambulance-0", vec(path[0]))
	siren(van)
	van.go(path, 19.0)
	await there([van], 40.0)
	var hurt := (police + bystanders).filter(func(one): return one.down())
	for k in 2:
		var one := enter("person-stand-medic-%d" % k, van.spot(1.8, 0, -3.0 - k))
		if n * 2 + k < hurt.size():
			one.go([one.at, hurt[n * 2 + k].at + Vector3(0.8, 0, 0)], 3.8, 2, 16)


func after() -> void:
	stage.traffic.reopen(vec(b.centre))
	stage.life.cleared = stage.life.cleared.filter(func(zone): return zone[0] != vec(b.centre))
	stage.traffic.rush = stage.traffic.rush.filter(func(car): return car != apc and not car.title.begins_with("car-police"))
