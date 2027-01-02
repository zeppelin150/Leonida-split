extends "res://event.gd"
## A yacht catches fire inside the breakwater, burns, and settles on the bottom with her upper works dry. Later the
## flat-bottomed boat that usually carries the floating signs comes to lift her and tow her away.

var y: Dictionary
var yacht: Actor
var burning := 0.0
var hoses: Array = []


func play() -> void:
	y = info.yacht
	yacht = boat("event-yacht-0", vec(y.at), turned(y.heading))
	yacht.at.y = 0.0
	var owners := []
	for n in 4:
		owners.append(aboard("person-stand-beach-%d" % n, yacht, Vector3(n % 2 * 1.6 - 1.1, 1.85, -10.3 + n * 0.45), 6 if n < 2 else 0))
	say("Inside the breakwater, a quiet afternoon")
	shot(func(): return yacht.at + Vector3(-34, 9, 30).rotated(Vector3.UP, time * 0.02), yacht.at + Vector3.UP * 2, 56.0)
	await wait(5.0)
	say("Smoke from the engine room")
	hum("fire", yacht, 3.0)
	burning = 0.12
	await wait(6.0)
	for n in owners.size():
		_jump(owners[n], n)
	say("She's alight")
	puffs.blast(yacht.spot(0, 3, -7), 2.4)
	sounds.play("blast", yacht.at, 8.0)
	burning = 0.6
	for n in y.helpers.size():
		_help(y.helpers[n], n)
	await wait(12.0)
	burning = 1.0
	shot(func(): return yacht.at + Vector3(30, 5, 26).rotated(Vector3.UP, -time * 0.02), yacht.at + Vector3.UP * 2, 60.0)
	puffs.blast(yacht.spot(0, 5, 2), 3.2)
	sounds.play("blast", yacht.at, 10.0)
	await wait(14.0)
	say("The water they pour in is what sinks her")
	for k in 180:
		var t := smoothstep(0.0, 1.0, k / 179.0)
		yacht.at.y = -3.9 * t
		yacht.pitch = 0.13 * t
		yacht.roll = 0.16 * t
		burning = lerpf(1.0, 0.0, t * t)
		await wait(0.09)
	hush(yacht)
	hoses.clear()
	burning = 0.05
	yacht.title = "event-yacht-9"          # burnt out
	cast._ready_kind(yacht.title)
	say("Aground, with her nose in the air")
	await wait(6.0)
	await _salvage()


func _jump(one: Actor, n: int) -> void:
	await wait(n * 0.8)
	var from := yacht.spot(2.2, 1.2, -11.0 + n)
	one.host = null
	one.at = Vector3(from.x, -0.9, from.z)
	sounds.play("splash", one.at, 1.4)
	puffs.spray(one.at, 1.0, 10)
	var out := yacht.spot(18.0 + n * 2.0, 0, -14.0 + n * 3.0)
	one.go([one.at, Vector3(out.x, -0.9, out.z)], 1.8, 14, 13)


func _help(path: Array, n: int) -> void:
	var one := boat("event-patrol_boat-0" if n == 0 else "event-boat-0", vec(path[0]))
	siren(one)
	one.go(path, 17.0)
	one.s = maxf(0.0, one.gone[-1] - 420.0)
	await there([one], 60.0)
	one.face(yacht.at)
	if n == 0:
		hoses.append(one)
	else:
		for soul in mine.filter(func(s): return s.act == 13 or s.act == 14):
			soul.go([soul.at, Vector3(one.at.x, -0.9, one.at.z)], 2.2, 14, 0)
			await until(func(): return soul.left() < 2.6, 14.0)
			soul.going = false
			soul.host = one
			soul.act = 0
			soul.seat = Vector3(dice.randf_range(-0.7, 0.7), 0.8, dice.randf_range(-2.5, 0.5))


func during(delta: float) -> void:
	if yacht == null:
		return
	if burning > 0.0:
		_burn(delta)
	for one in hoses:
		var nozzle: Vector3 = one.spot(0, 3.2, 3.6)
		if often(90.0, delta):
			puffs.puff(nozzle, (yacht.at + Vector3.UP * 9.0 - nozzle) * 1.05 + Vector3(dice.randfn(0, 1), dice.randfn(0, 1), dice.randfn(0, 1)), Color(0.9, 0.96, 1.0, 0.5), 1.3, 0.3, 2.6, Vector3(-9.0, 0.3, 0))


func _burn(delta: float) -> void:
	for side in [1.0, -1.0]:
		if often(burning * 44.0, delta):
			puffs.flame(yacht.spot(side * dice.randf_range(1.2, 2.7), dice.randf_range(2.2, 5.6), dice.randf_range(-10, 6)), dice.randf_range(1.6, 3.4))
	if often(burning * 34.0, delta):
		puffs.smoke(yacht.spot(dice.randf_range(-1, 1), 5.0, dice.randf_range(-7, 4)), 2.6, 0.04, 2.6)
	if burning > 0.3 and often(6.0, delta):
		puffs.light(yacht.spot(0, 5, -2), Color(1.0, 0.5, 0.18), 7.0 + dice.randf() * 4.0, 38.0, 0.12)


func _salvage() -> void:
	later(fposmod(9.0 - stage.day.hour, 24.0))
	for one in mine.duplicate():
		if one != yacht:
			hush(one)
			gone(one)
	beacons.clear()
	say("Two mornings later the sign boat comes to work")
	later(24.0)
	burning = 0.0
	puffs.clear()
	var barge := boat("event-salvage_barge-0", vec(y.barge[0]))
	hum("engine", barge, 1.6)
	barge.go(y.barge, 6.0)
	barge.s = maxf(0.0, barge.gone[-1] - 90.0)
	shot(func(): return yacht.at + Vector3(-30, 13, 32).rotated(Vector3.UP, time * 0.015), func(): return yacht.at.lerp(barge.at, 0.4) + Vector3.UP * 2, 60.0)
	await there([barge], 60.0)
	barge.face(yacht.at)
	await wait(2.0)
	say("Slings under her, and up she comes")
	for k in 200:
		var t := smoothstep(0.0, 1.0, k / 199.0)
		yacht.at.y = lerpf(-3.9, -0.6, t)
		yacht.pitch = 0.13 * (1.0 - t)
		yacht.roll = 0.16 * (1.0 - t)
		for end in [-6.0, 6.0]:
			puffs.streak(barge.spot(0, 7.6, 9.0), yacht.spot(0, 2.0, end), Color(0.1, 0.1, 0.1, 1.0), 0.05, 0.12)
		if k % 9 == 0:
			puffs.spray(yacht.spot(dice.randf_range(-3, 3), 0, dice.randf_range(-10, 10)) * Vector3(1, 0, 1), 0.8, 4)
		await wait(0.07)
	say("And away")
	barge.go(y.tow, 4.0)
	while barge.left() > maxf(barge.gone[-1] - 150.0, 1.0):
		var stern := barge.spot(0, 0, -30.0)
		yacht.at = yacht.at.lerp(Vector3(stern.x, -0.6, stern.z), 1.0 - exp(-0.6 * beat))
		yacht.yaw = lerp_angle(yacht.yaw, barge.yaw, 1.0 - exp(-0.4 * beat))
		puffs.streak(barge.spot(0, 1.4, -10.5), yacht.spot(0, 1.6, 12.5), Color(0.12, 0.12, 0.12, 1.0), 0.06, 0.05)
		await tick
	await wait(1.0)
