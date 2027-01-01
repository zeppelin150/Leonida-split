extends Node3D
## One event, written as a script that waits for things to happen. stage.gd runs it.
##
## play() is the story. It pauses with wait() and until(), which resume on the event's own ticks, so an event can be
## run faster than real time, stopped at any point, or thrown away without leaving anything behind.

signal tick

const Actor := preload("res://actor.gd")
const RED := Color(1.0, 0.08, 0.05, 0.9)
const BLUE := Color(0.10, 0.25, 1.0, 0.9)

var stage
var cast
var puffs
var sounds
var info: Dictionary
var part := ""              # which version, for scripts that hold several
var time := 0.0
var beat := 0.0            # how long the last tick was, for anything that moves a bit each tick
var over := false
var said := ""
var mine: Array = []        # everyone and everything this event brought in
var pieces: Array = []      # still things
var hums: Array = []        # [sound player, the actor it follows]
var beacons: Array = []     # actors with flashing lights
var taken: Array = []       # boats borrowed from the fleet
var dice := RandomNumberGenerator.new()


func begin(director, which: String) -> void:
	stage = director
	cast = director.cast
	puffs = director.puffs
	sounds = director.sounds
	info = director.info
	part = which
	dice.randomize()
	_run()


func _run() -> void:
	await play()
	over = true


func play() -> void:
	pass


func during(_delta: float) -> void:
	pass


## Moves the clock on to the next part of the story, but only for someone who is being shown it. Otherwise the clock
## is theirs, and the story carries on without it.
func later(hours: float) -> void:
	if stage.watched == self:
		stage.day.skip(hours)


func move(delta: float) -> void:
	time += delta
	beat = delta
	during(delta)
	for pair in hums:
		if pair[1]:
			pair[0].position = pair[1].at
	_flash()
	tick.emit()


func wait(seconds: float) -> void:
	var end := time + seconds
	while time < end:
		await tick


## Waits for something to be true, but not for ever.
func until(test: Callable, most := 120.0) -> void:
	var end := time + most
	while time < end and not test.call():
		await tick


func there(who: Array, most := 120.0) -> void:
	await until(func(): return who.all(func(one): return not one.going), most)


func enter(title: String, at: Vector3, yaw := 0.0) -> Actor:
	var one: Actor = cast.enter(title, at, yaw)
	mine.append(one)
	return one


func boat(title: String, at: Vector3, yaw := 0.0) -> Actor:
	var one := enter(title, at, yaw)
	one.afloat = true
	return one


func aboard(title: String, host: Actor, seat: Vector3, act := 0) -> Actor:
	var one := enter(title, host.at, host.yaw)
	one.host = host
	one.seat = seat
	one.act = act
	return one


func gone(one: Actor) -> void:
	cast.leave(one)
	mine.erase(one)


func vec(p: Array) -> Vector3:
	return Vector3(p[0], p[2] if p.size() > 2 else 0.0, -p[1])


func turned(heading: float) -> float:
	return -deg_to_rad(heading)


## A way on foot between two spots: straight there, or round one side of whatever is in between.
func round_about(from: Vector3, to: Vector3) -> Array:
	if _open(from, to):
		return [from, to]
	var way := to - from
	var side := Vector3(-way.z, 0, way.x).normalized()
	for out in [3.0, 5.0, 8.0, 11.0, 15.0, 20.0]:
		for s in [0.5, 0.2, 0.8]:
			for turn in [1.0, -1.0]:
				var corner: Vector3 = _foot(from + way * s + side * out * turn)
				if absf(corner.y - from.y) < 1.5 and _open(from, corner) and _open(corner, to):
					return [from, corner, to]
	return [from, to]


func _open(from: Vector3, to: Vector3) -> bool:
	var space: PhysicsDirectSpaceState3D = stage.get_world_3d().direct_space_state
	return space.intersect_ray(PhysicsRayQueryParameters3D.create(from + Vector3.UP, to + Vector3.UP, 1)).is_empty()


## The ground under a spot, or the spot itself where there is none to be found.
func _foot(at: Vector3) -> Vector3:
	var space: PhysicsDirectSpaceState3D = stage.get_world_3d().direct_space_state
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3.UP * 3.0, at + Vector3.DOWN * 6.0, 1))
	return hit.position if hit else at


func pick(list: Array):
	return list[dice.randi_range(0, list.size() - 1)]


func say(words: String) -> void:
	said = words
	stage.told(self, words)


## Points the watching camera. Either end can be a spot or a function that gives one.
func shot(from, to, lens := 60.0) -> void:
	stage.look(self, from, to, lens)


## A still thing that belongs to the event, solid if someone might walk into it.
func prop(title: String, at: Vector3, yaw := 0.0, solid := false) -> MeshInstance3D:
	var node: MeshInstance3D = stage.piece(title, at, yaw, solid)
	pieces.append(node)
	return node


## True this many times a second on average, however fast the game runs.
func often(times: float, delta: float) -> bool:
	return dice.randf() < times * delta


func hum(title: String, on: Actor, loud := 1.0) -> AudioStreamPlayer3D:
	var voice: AudioStreamPlayer3D = sounds.hum(title, loud)
	hums.append([voice, on])
	voice.position = on.at if on else Vector3.ZERO
	return voice


func hush(on: Actor) -> void:
	for pair in hums.filter(func(p): return p[1] == on):
		pair[0].queue_free()
	hums = hums.filter(func(p): return p[1] != on)


func siren(car: Actor) -> void:
	beacons.append(car)
	hum("siren", car, 1.1)


## Red and blue lights on top of anything with a siren.
func _flash() -> void:
	if beacons.is_empty() or fposmod(time, 0.16) > 0.05:
		return
	for n in beacons.size():
		var car: Actor = beacons[n]
		var side := -1.0 if fposmod(time * 3.1 + n * 0.37, 1.0) < 0.5 else 1.0
		var colour := RED if side < 0.0 else BLUE
		var at := car.spot(0.4 * side, 3.6 if car.afloat else 1.75, -0.2)
		puffs.puff(at, Vector3.ZERO, colour, 0.16, 0.7, 0.5, Vector3(0, 1, 3))
		if stage.day.night > 0.3 and n < 2:
			puffs.light(at, colour, 4.0, 14.0, 0.08)


func shoot(who: Actor, at: Vector3, heavy := false) -> void:
	who.face(at)
	var from := who.spot(0.07, 1.36 if who.act != 20 else 1.0, 1.05)
	puffs.shot(from, at, heavy)
	sounds.play("shot" if not heavy else "cannon", from, 1.6 if not heavy else 4.0)


func close() -> void:
	for one in mine.duplicate():
		cast.leave(one)
	mine.clear()
	for node in pieces:
		if is_instance_valid(node):
			node.queue_free()
	for pair in hums:
		pair[0].queue_free()
	hums.clear()
	stage.fleet.give_back(taken)
	after()


## Anything else to put right when the event is cleared away.
func after() -> void:
	pass
