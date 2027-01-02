extends "res://event.gd"
## Sharks further out: an attack on a party of divers, Martillo landing on the back of a dive boat, and Martillo coming
## for a swimmer who has speared too many fish.

const LONG := 1.9

var shark: Actor


func play() -> void:
	match part:
		"boat":
			await _jaws(info.fishing.boat)
		"hunt":
			await _hunt(info.fishing.hunt)
		_:
			await _divers(pick(info.divers))


func _crew(on: Actor, count: int) -> Array:
	var out := []
	for n in count:
		var one := aboard("person-stand-%s-%d" % [["crew", "beach", "tourist"][n % 3], n % 3], on, Vector3([0.3, -0.9, 0.9, -0.9, 0.7][n], 0.92, [2.6, -1.5, -2.4, -3.8, -5.0][n]))
		one.yaw = on.yaw + n
		out.append(one)
	return out


# ---- an attack on divers ----

func _divers(site: Dictionary) -> void:
	var middle := vec(site.at)
	taken = stage.fleet.borrow(vec(site.boat), 60.0)
	var craft := boat("event-dive_boat-0", vec(site.boat), turned(site.heading))
	_crew(craft, 2)
	stage.life.cleared.append([middle, 26.0])
	var party := []
	for n in 4:
		var one := enter("animal-diver-%d" % (n % 2), middle + Vector3(cos(n * 1.6) * 5, n * 0.5 - 1, sin(n * 1.6) * 5))
		party.append(one)
		_drift(one, middle, n)
	say("%s. Four divers down" % site.name)
	shot(func(): return middle + Vector3(cos(time * 0.09) * 12, 1.8, sin(time * 0.09) * 12), middle, 66.0)
	await wait(8.0)
	var from := middle + Vector3(46, -1.0, 24)
	shark = enter("animal-%s-0" % ("shark" if dice.randf() < 0.6 else "hammerhead"), from)
	shark.size = 1.35
	say("Something is out at the edge of the light")
	shark.go([from, middle + Vector3(16, 0.5, -12), middle + Vector3(-14, 0, -14), middle + Vector3(-18, 0.5, 8), middle + Vector3(6, 0, 16), middle + Vector3(20, 0, 4)], 5.0)
	await wait(12.0)
	var prey: Actor = pick(party)
	party.erase(prey)
	var last := prey.at
	shot(func(): return prey.at + Vector3(4.5, 1.2, 5.0), func(): return prey.at, 62.0)
	shark.go([shark.at, prey.at.lerp(shark.at, 0.4) + Vector3.DOWN, prey.at], 9.0)
	while shark.going:
		shark.line[-1] = prey.at
		await tick
	say("Shark!")
	puffs.churn(prey.at, 1.6, 12)
	prey.going = false
	prey.host = shark
	prey.seat = Vector3(0, -0.1, 2.0)
	last = shark.at
	for n in party.size():
		_surface(party[n], craft, n)
	shark.go([shark.at, last + Vector3(5, -1, 6), last + Vector3(-4, 0.5, 9), last + Vector3(-9, -0.5, 1)], 5.5)
	for k in 30:
		shark.roll = sin(k * 0.9) * 0.5
		if k % 5 == 0:
			puffs.churn(prey.at, 1.0, 3)
			puffs.bubbles(prey.at, 8)
		await wait(0.1)
	shark.roll = 0.0
	if dice.randf() < 0.55:
		prey.host = null
		say("It lets go. They get him to the boat")
		_surface(prey, craft, 1)
	else:
		say("It doesn't let go")
	shark.go([shark.at, shark.at + Vector3(-40, -2, 34), shark.at + Vector3(-110, -3, 90)], 7.0)
	await wait(7.0)
	shot(craft.spot(-9, 4.5, -10), func(): return craft.spot(0, 1, 0), 60.0)
	sounds.play("horn", craft.at, 5.0)
	await wait(7.0)
	say("The boat runs for the port")
	craft.go([craft.at, craft.at + Vector3(60, 0, -80), craft.at + Vector3(420, 0, -460)], 20.0)
	await wait(9.0)


func _drift(one: Actor, middle: Vector3, n: int) -> void:
	while one.host == null and not over:
		var a := n * 1.6 + time * 0.12
		var goal := middle + Vector3(cos(a) * 6.0, n * 0.5 - 1 + sin(time * 0.4 + n) * 0.4, sin(a) * 6.0)
		if one.going:
			return
		one.face(goal)
		one.at = one.at.lerp(goal, 1.0 - exp(-0.4 * beat))
		if often(0.5, beat):
			puffs.bubbles(one.at, 3)
		await tick


func _surface(one: Actor, craft: Actor, n: int) -> void:
	await wait(n * 0.4)
	var step := craft.spot(n - 1.0, -0.6, -7.4)
	one.go([one.at, one.at.lerp(step, 0.5) + Vector3.UP * 2, step], 3.2)
	await there([one], 40.0)
	gone(one)
	aboard("person-stand-beach-%d" % n, craft, Vector3(n * 0.7 - 0.7, 0.92, -4.4)).act = 16


# ---- the dive boat ----

func _jaws(b: Dictionary) -> void:
	taken = stage.fleet.borrow(vec(b.at), 200.0)
	var craft := boat("event-dive_boat-0", vec(b.at), turned(b.heading))
	var souls := _crew(craft, 5)
	say("Off %s. The divers are just back aboard" % b.name)
	shot(func(): return craft.at + Vector3(-15, 5.5, 13).rotated(Vector3.UP, time * 0.03), craft.at + Vector3.UP, 60.0)
	await wait(5.0)
	shark = enter("animal-martillo-0", craft.spot(6, -1.3, -90))
	shark.size = LONG
	shark.go([shark.at, craft.spot(3, -1.2, -52), craft.spot(-3, -1.3, -34), craft.spot(0, -5.0, -20)], 9.0)
	shot(craft.spot(4.2, 6.4, 8.5), func(): return shark.at + Vector3.UP * 0.4, 52.0)
	say("Is that a fin?")
	await there([shark], 20.0)
	shark.go([shark.at, craft.spot(0, -1.0, -13.5), craft.spot(0, 3.8, -8.6), craft.spot(0, 2.5, -4.6)], 13.0)
	shot(craft.spot(-13, 3.2, -8), func(): return craft.spot(0, 1.4, -4), 62.0)
	await wait(0.55)
	sounds.play("splash", craft.at, 8.0)
	puffs.spray(craft.spot(0, 0, -10), 4.0, 40)
	await there([shark], 5.0)
	say("Martillo is on the boat")
	sounds.play("blast", craft.at, 5.0, 1.6)
	for k in 5:
		boat("event-debris-0", craft.spot(dice.randf_range(-6, 6), 0, -8.0 - k), k * 1.4)
	for n in souls.size():
		_thrown(souls[n], craft, n)
	shark.host = craft
	shark.seat = Vector3(0, 2.0, -5.0)
	for k in 90:
		var t := k / 89.0
		craft.pitch = 0.62 * smoothstep(0.0, 1.0, t)
		craft.at.y = -1.6 * t * t
		shark.yaw = craft.yaw + sin(k * 0.8) * 0.16
		shark.pitch = craft.pitch
		if k % 4 == 0:
			puffs.spray(craft.spot(dice.randf_range(-2, 2), 0, -7), 1.4, 6)
		await wait(0.075)
	shark.host = null
	shark.go([shark.at, craft.spot(0, -3.0, -16), craft.spot(-14, -1.5, -34), craft.spot(-60, -1.3, -70), craft.spot(-210, -1.4, -160)], 7.5)
	say("She goes down by the stern")
	shot(func(): return craft.at * Vector3(1, 0, 1) + Vector3(16, 4.0, 12), func(): return craft.at * Vector3(1, 0, 1) + Vector3.UP, 60.0)
	for k in 120:
		var t := k / 119.0
		craft.pitch = lerpf(0.62, 1.25, t)
		craft.at.y = -1.6 - 9.5 * t * t
		if k % 3 == 0:
			puffs.spray(craft.at * Vector3(1, 0, 1), 1.3, 5)
		await wait(0.07)
	gone(craft)
	await _paddle(souls, vec(b.at))


func _thrown(one: Actor, craft: Actor, n: int) -> void:
	await wait(n * 0.22)
	var from := one.at
	one.host = null
	one.act = 12
	var land := craft.spot((-1.0 if n % 2 else 1.0) * (5.0 + n), -1.2, -4.0 + n * 3.0)
	land.y = -1.2
	for k in 16:
		var t := k / 15.0
		one.at = from.lerp(land, t) + Vector3.UP * sin(t * PI) * 2.4
		await wait(0.04)
	sounds.play("splash", land, 1.6)
	puffs.spray(land * Vector3(1, 0, 1), 1.2, 10)
	one.act = 13


## Two of them get hold of a piece of the deck and paddle for home.
func _paddle(souls: Array, middle: Vector3) -> void:
	var raft := boat("event-raft_plank-0", middle + Vector3(7, 0.05, 5), 0.6)
	raft.size = 1.5
	for n in 2:
		souls[n].go([souls[n].at, Vector3(raft.at.x, -1.0, raft.at.z)], 1.9, 14, 0)
	for n in range(2, souls.size()):
		souls[n].seen = n % 2 == 0
	await there(souls.slice(0, 2), 20.0)
	for n in 2:
		souls[n].host = raft
		souls[n].seat = Vector3(0, 0.03, 0.5 - n * 1.0)
		souls[n].act = 18
	say("Two of them paddle away on what's left. Martillo gets away too")
	raft.go([raft.at, raft.at + Vector3(12, 0, -20), raft.at + Vector3(20, 0, -80)], 0.9)
	shot(func(): return raft.spot(-4.2, 2.2, -5.6), func(): return raft.spot(0, 0.6, 3), 60.0)
	for k in 160:
		for n in 2:
			souls[n].yaw = raft.yaw
		await wait(0.08)


# ---- the swimmer ----

func _hunt(h: Dictionary) -> void:
	var middle := vec(h.at)
	var fish := []
	for n in 9:
		var one := enter("animal-shark-0", middle)
		one.size = 0.16
		one.at = middle + Vector3(cos(n * 0.7) * 5, -1.2 - n % 3 * 0.5, sin(n * 0.7) * 5)
		fish.append(one)
	var man := enter("person-stand-beach-3", middle + Vector3(4, 0.4, 3))
	man.act = 14
	say("A swimmer with a spear, off the beach")
	shot(func(): return man.at + Vector3(-5, -0.6, 5.5), func(): return man.at + Vector3.DOWN * 0.4, 64.0)
	for n in 5:
		var one: Actor = fish[n]
		man.go([man.at, one.at + Vector3(0, 0.5, 0.8)], 2.6, 14, 13)
		await there([man], 8.0)
		puffs.churn(one.at, 0.4, 4)
		gone(one)
		say("%d fish" % (n + 1))
		await wait(0.7)
	shark = enter("animal-martillo-0", middle + Vector3(70, -0.75, 90))
	shark.size = LONG
	say("That's more than Martillo likes to share")
	shark.go([shark.at, middle + Vector3(26, -0.75, 34), man.at + Vector3(10, -1.3, 10)], 8.0)
	shot(func(): return shark.spot(0, 2.6, -9), func(): return shark.spot(0, 0.3, 12), 66.0)
	await wait(5.0)
	var beach := vec(h.beach)
	man.go([man.at, Vector3(beach.x, -0.9, beach.z)], 4.2, 14, 21)
	shot(func(): return man.at + Vector3(0, 2.4, -6), func(): return man.at.lerp(shark.at, 0.3), 64.0)
	var makes_it := dice.randf() < 0.5
	while man.going:
		var gap := shark.at.distance_to(man.at)
		var to := man.at + (man.at - shark.at).normalized() * 2.0
		shark.go([shark.at, Vector3(to.x, minf(man.at.y - 0.2, -1.2), to.z)], 8.6 if gap > 14.0 else 4.9 if not makes_it else 4.05)
		if gap < 2.6 and not makes_it:
			await _eaten(man)
			return
		await tick
	man.go([man.at, beach + Vector3(-1, 0.4, -10)], 3.6, 2, 16)
	say("He makes the sand with nothing to spare")
	shark.go([shark.at, shark.at + Vector3(8, -0.2, 12), shark.at + Vector3(60, -1, 90)], 6.0)
	await wait(7.0)


func _eaten(man: Actor) -> void:
	sounds.play("splash", man.at, 6.0)
	puffs.spray(man.at * Vector3(1, 0, 1), 3.4, 34)
	puffs.churn(man.at, 2.0, 12)
	gone(man)
	shark.go([shark.at, shark.at + Vector3(4, 2.6, -4), shark.at + Vector3(10, -2, -9), shark.at + Vector3(60, -3, 60)], 9.0)
	say("He doesn't")
	await wait(7.0)


func after() -> void:
	stage.life.cleared = stage.life.cleared.filter(func(zone): return zone[1] != 26.0)
