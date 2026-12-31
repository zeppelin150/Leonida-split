extends "res://event.gd"
## Well offshore: a race boat full of cocaine with a helicopter and two cutters after it, or a homemade submarine
## going by with only its cockpit showing.

var d: Dictionary


func play() -> void:
	d = info.smugglers
	if part == "sub":
		await _submarine()
	else:
		await _chase()


func _chase() -> void:
	var runner := boat("event-narco_boat-0", vec(d.chase[0]))
	hum("engine", runner, 3.0).pitch_scale = 2.2
	var crew := []
	for n in 3:
		crew.append(aboard("person-stand-gangster-%d" % n, runner, Vector3(n % 2 * 1.1 - 0.55, 0.78, -1.4 - n * 0.9)))
	runner.go(d.chase, 27.0)
	runner.v = 27.0
	say("Eight miles out, and in a hurry")
	shot(func(): return runner.spot(6.5, 3.0, 14), func(): return runner.spot(0, 0.8, -2), 62.0)
	await wait(5.0)
	var heli := enter("event-valkyrie-0" if dice.randf() < 0.4 else "event-rescue_heli-0", runner.spot(40, 46, -170))
	hum("rotor", heli, 4.0)
	_follow(heli, runner)
	say("A helicopter has them")
	shot(func(): return heli.spot(6.5, 3.8, -16), func(): return runner.spot(0, 0, 6), 64.0)
	await wait(6.0)
	say("They start throwing the cargo over the side")
	shot(func(): return runner.spot(9, 3.6, -15), func(): return runner.spot(0, 0.8, 3), 62.0)
	for n in 7:
		_overboard(runner, n)
		await wait(0.9)
	_warning(heli, runner)
	shot(func(): return runner.spot(-9, 3.4, 20), func(): return runner.spot(0, 4.0, -8), 64.0)
	await wait(9.0)
	runner.s = maxf(runner.s, runner.gone[-1] - 230.0)
	heli.at = runner.spot(-14, 15, -30)
	await _closed_in(runner, crew, _cutters(runner))


func _cutters(runner: Actor) -> Array:
	var out := []
	for n in 2:
		var one := boat("event-patrol_boat-0", vec(d.cutters[n][0]))
		siren(one)
		one.go(d.cutters[n], 24.0)
		one.s = maxf(0.0, one.gone[-1] - runner.left() * 0.8)
		one.v = 22.0
		out.append(one)
	return out


func _closed_in(runner: Actor, crew: Array, cutters: Array) -> void:
	say("Two cutters close the gap")
	shot(func(): return cutters[0].spot(-5, 6.0, -17), func(): return runner.at + Vector3.UP, 62.0)
	await until(func(): return runner.left() < 110.0, 30.0)
	runner.top = 13.0
	await until(func(): return runner.left() < 25.0, 40.0)
	if dice.randf() < 0.25:
		await _slips_away(runner)
		return
	runner.stop()
	for n in 2:
		var beside: Vector3 = runner.spot(8.0 if n else -8.0, 0, 2)
		cutters[n].go([cutters[n].at, Vector3(beside.x, 0, beside.z)], 9.0)
	for one in crew:
		one.act = 12
	say("Engines off, hands up. Cocaine, and a lot of it")
	shot(func(): return runner.at + Vector3(15, 5.5, 12).rotated(Vector3.UP, time * 0.05), runner.at + Vector3.UP * 0.8, 58.0)
	await there(cutters, 14.0)
	for n in 3:
		aboard("person-stand-coastguard-%d" % (n % 2), cutters[n % 2], Vector3(0.6 - n * 0.5, 1.1, 0.5 - n)).act = 10
	await wait(9.0)
	say("Towed in to the Coast Guard station")
	cutters[0].go(d.home, 9.0)
	runner.go([runner.at] + d.home, 9.0)
	await wait(9.0)


## A bale goes over the rail, keeps the boat's speed for a moment and is left behind.
func _overboard(runner: Actor, n: int) -> void:
	var one := enter("event-bale-0", runner.spot(0, 1.6, -4.0), dice.randf() * TAU)
	var from := one.at
	var land := runner.spot(3.4 if n % 2 else -3.4, 0, 9.0)
	for k in 11:
		one.at = from.lerp(Vector3(land.x, 0.05, land.z), k / 10.0) + Vector3.UP * sin(k / 10.0 * PI) * 1.3
		one.pitch = k * 0.5
		await wait(0.05)
	one.afloat = true
	one.pitch = 0.0
	puffs.spray(one.at, 0.8, 8)
	sounds.play("splash", one.at, 0.8)


func _follow(heli: Actor, runner: Actor) -> void:
	while true:
		var step := (runner.spot(-14, 15, 6) - heli.at) * (1.0 - exp(-0.9 * beat))
		heli.at += step.limit_length(62.0 * beat)
		heli.face(runner.at)
		heli.pitch = -0.09
		await tick


func _warning(heli: Actor, runner: Actor) -> void:
	for burst in 4:
		for k in 5:
			var ahead := runner.spot(dice.randf_range(-4, 4), 0, 16.0 + k * 1.6)
			puffs.shot(heli.spot(1.6, 1.4, 2.0), Vector3(ahead.x, 0.0, ahead.z), true)
			sounds.play("cannon", heli.at, 3.0, 1.5)
			await wait(0.11)
		await wait(1.8)


## One time in four they get clean away.
func _slips_away(runner: Actor) -> void:
	say("One cutter fouls a line, and they slip through the gap")
	var on := runner.spot(0, 0, 1500)
	runner.go([runner.at, on], 30.0)
	shot(runner.at + Vector3(10, 8, 14), func(): return runner.at, 50.0)
	await wait(12.0)


func _submarine() -> void:
	var sub := boat("event-narco_sub-0", vec(d.sub[0]))
	hum("engine", sub, 0.8).pitch_scale = 0.6
	sub.go(d.sub, 5.2)
	sub.v = 5.2
	sub.s = dice.randf_range(0.0, sub.gone[-1] * 0.4)
	say("Something low in the water, heading northeast")
	shot(func(): return sub.spot(-30, 9, 34), func(): return sub.spot(0, 0, 4), 50.0)
	await wait(11.0)
	shot(func(): return sub.spot(7, 1.5, 11), func(): return sub.spot(0, 0.4, -3), 58.0)
	say("A narco sub. Sixteen metres of fibreglass with three men inside")
	await wait(11.0)
	shot(func(): return sub.spot(-6, -4.5, 9), func(): return sub.spot(0, -0.4, -1), 66.0)
	await wait(11.0)
	shot(sub.at + Vector3(-14, 5.0, 20), func(): return sub.at, 52.0)
	say("Nobody saw it but you")
	await wait(12.0)


func during(delta: float) -> void:
	for one in mine:
		if one.title == "event-narco_boat-0" and one.v > 8.0 and often(40.0, delta):
			puffs.spray(one.spot(dice.randf_range(-0.8, 0.8), 0, -6.6), 0.9, 2)
