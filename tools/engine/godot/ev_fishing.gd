extends "res://event.gd"
## The hammerhead and the fishermen. They call him Martillo. On the pier he pulls a man over the rail, who climbs out
## again; off South Beach he tows one out to sea on a surfboard, who doesn't.

const LONG := 1.9          # his model is the size of an ordinary hammerhead. He isn't

var d: Dictionary
var shark: Actor
var hooked: Actor
var bent := false


func play() -> void:
	d = info.fishing
	if part == "board":
		await _board(d.board)
	else:
		await _pier(d.pier)


func _martillo(at: Vector3) -> Actor:
	shark = enter("animal-martillo-0", at)
	shark.size = LONG
	return shark


## Keeps the shark going round a spot, fin showing.
func _round(middle: Vector3, reach: float, deep: float, speed: float) -> void:
	var ring := []
	for k in 49:
		var a := k * TAU / 16.0
		ring.append(Vector3(middle.x + cos(a) * reach, deep, middle.z + sin(a) * reach))
	shark.go([shark.at] + ring, speed)


func during(_delta: float) -> void:
	if hooked and shark:
		var tip := hooked.spot(0.05, 1.62, 2.6) if bent else hooked.spot(0.05, 2.9, 2.66)
		puffs.streak(tip, shark.spot(0, 0, 2.6), Color(0.9, 0.95, 1.0, 0.75), 0.012, 0.03)


func _pier(p: Dictionary) -> void:
	var others := _anglers(p)
	var man := enter("person-stand-local-5", vec(p.angler), turned(p.facing))
	man.act = 15
	man.held = "event-rod-0"
	say("Mile End Pier. They're biting this afternoon")
	shot(man.at + Vector3(0, 2.2, 0) + man.right() * -5.2 - man.forward() * 3.2, man.spot(0, 1.0, 5), 62.0)
	await wait(6.0)
	await _bite(p, man)
	await _over_the_rail(man, vec(p.over))
	for one in others:
		one.held = ""
		one.act = 12 if dice.randf() < 0.5 else 0
		one.face(vec(p.over))
	await _dragged(p, man)
	await _climbs_out(p, man, others)


func _anglers(p: Dictionary) -> Array:
	var others := []
	for n in p.others.size():
		var one := enter("person-stand-local-%d" % (n % 6), vec(p.others[n]), turned(p.facing + (180.0 if n > 4 else 0.0)))
		one.act = 15
		one.held = "event-rod-0"
		others.append(one)
	return others


## The rod bends double and a fin comes up at the end of the line.
func _bite(p: Dictionary, man: Actor) -> void:
	_martillo(vec(p.over) + man.forward() * 34.0 + Vector3.DOWN * 1.6)
	hooked = man
	man.held = "event-rod-1"
	bent = true
	say("That is not a snapper")
	_round(vec(p.over) + man.forward() * 30.0, 9.0, -1.3, 7.0)
	shot(man.spot(-3.4, 2.6, -3.0), func(): return man.at.lerp(shark.at, 0.35) + Vector3.UP, 60.0)
	for k in 110:
		man.phase = 0.5 + 0.5 * sin(k * 0.21)
		if k % 14 == 0:
			puffs.spray(shark.at * Vector3(1, 0, 1), 1.2, 8)
		await wait(0.075)


func _over_the_rail(man: Actor, over: Vector3) -> void:
	say("Martillo has him")
	shot(man.at + man.forward() * 13.0 + man.right() * 6.0 + Vector3.DOWN * 0.9, func(): return man.at + Vector3.UP * 0.6, 60.0)
	man.held = ""
	hooked = null
	var from := man.at
	man.act = 14
	for k in 24:
		var t := k / 23.0
		man.at = from.lerp(over, t) + Vector3.UP * sin(t * PI) * 1.7
		man.roll = t * 1.2
		await wait(0.045)
	man.roll = 0.0
	sounds.play("splash", over, 4.0)
	puffs.spray(over, 2.6, 26)


func _dragged(p: Dictionary, man: Actor) -> void:
	shark.at = vec(p.over) + Vector3(3, -1.3, 0)
	shark.go([shark.at] + p.drag.map(func(q): return vec(q) + Vector3.DOWN * 0.8), 6.0)
	man.go(p.drag, 5.6, 14, 13)
	await wait(0.8)
	shot(func(): return man.spot(2.6, 2.7, -8.5), func(): return man.spot(0, 0.9, 6), 62.0)
	while man.going:
		if often(6.0, beat):
			puffs.spray(man.at * Vector3(1, 0, 1), 0.9, 5)
		await tick
	say("The line parts")
	_round(man.at, 13.0, -1.25, 4.0)
	await wait(2.4)


func _climbs_out(p: Dictionary, man: Actor, others: Array) -> void:
	man.go(p.swim, 2.1, 14, 21)
	shot(func(): return man.spot(-2.4, 2.1, 7.5), func(): return man.at.lerp(shark.at, 0.2) + Vector3.UP * 0.7, 62.0)
	await there([man], 40.0)
	say("Up the steps on his hands and knees")
	shot(vec(p.steps[2]) + Vector3.UP * 1.7, func(): return man.at + Vector3.UP * 0.4, 62.0)
	man.go(p.steps.slice(0, 2), 0.9, 21, 0)
	await there([man], 20.0)
	man.go(p.steps.slice(1), 1.3, 1, 16)
	shot(vec(p.steps[-1]) + Vector3(-5, 3.0, 5), func(): return man.at + Vector3.UP, 60.0)
	await there([man], 40.0)
	for n in 3:
		others[n].go([others[n].at, man.at + Vector3(cos(n * 2.0), 0, sin(n * 2.0)) * 1.5], 1.7, 1, 17 if n == 0 else 0)
	say("Shaken, soaked and still in one piece")
	shot(func(): return man.at + Vector3(3.2, 1.9, 3.2).rotated(Vector3.UP, time * 0.06), man.at + Vector3.UP * 0.7, 60.0)
	await wait(8.0)


func _board(b: Dictionary) -> void:
	var way: Array = b.path.map(vec)
	var board := boat("event-surfboard-0", way[0], 0.0)
	board.at.y = 0.02
	board.face(way[3])
	var man := aboard("person-sit-beach-1", board, Vector3(0, -0.28, 0))
	man.yaw = board.yaw
	man.held = "event-rod-0"
	say("Off South Beach, fishing from a surfboard. It's quiet out here")
	shot(func(): return board.spot(-4.5, 1.7, 3.8), func(): return board.spot(0, 0.8, 0), 58.0)
	await wait(7.0)
	_martillo(board.spot(0, -1.4, 26))
	man.held = "event-rod-1"
	say("Something takes the line and keeps going")
	var pull := []
	for p in way:
		pull.append(p + Vector3.DOWN * 1.3)
	shark.go(pull, 9.0)
	shark.s = 17.0
	board.go(way, 8.6)
	hooked = man
	bent = true
	while board.s < 150.0 and board.going:
		man.yaw = board.yaw
		if often(11.0, beat):
			puffs.spray(board.spot(0, 0, -1.4), 0.7, 4)
		if board.s > 60.0 and shots_left == 1:
			shots_left = 0
			shot(func(): return board.spot(6, 2.0, -10), func(): return board.spot(0, 0.6, 14), 64.0)
		await tick
	hooked = null
	man.held = ""
	board.stop()
	say("Then the line goes slack")
	shot(func(): return board.at + Vector3(9, 1.6, 8), func(): return board.at + Vector3.UP * 0.8, 56.0)
	shark.seen = false
	for k in 40:
		man.yaw += 0.05
		await wait(0.09)
	var here := board.at
	shark.seen = true
	shark.at = here + Vector3(0, -9, 0.5)
	shark.go([shark.at, here + Vector3(0, -2, 0.3), here + Vector3(0, 3.6, 0), here + Vector3(1.5, 4.4, -2.5), here + Vector3(3.0, 0.5, -6), here + Vector3(4, -6, -10)], 11.0)
	await wait(0.72)
	sounds.play("splash", here, 7.0)
	puffs.spray(here, 4.0, 44)
	gone(man)
	board.title = "event-surfboard-1"
	cast._ready_kind(board.title)
	await wait(1.4)
	sounds.play("splash", here, 6.0)
	puffs.spray(here + Vector3(3, 0, -6), 3.4, 30)
	puffs.spray(here, 2.0, 20)
	say("They found the board")
	await wait(9.0)


var shots_left := 1
