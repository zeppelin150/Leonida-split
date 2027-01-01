extends "res://event.gd"
## Four swimmers land on Cayo Secreto at night, on the side with no dock. They wait for the patrol, go in by the gap in
## the wall and cut the generator. After that everybody is awake.

var f: Dictionary
var team: Array = []            # the first of them stands for Jason
var watch: Array = []           # the men on the beach and on the wall
var guards: Array = []
var heli: Actor
var hot := false
var gunship := false
var next_shot := 0.0
var bell: AudioStreamPlayer3D


func play() -> void:
	f = info.raid_secreto
	stage.life.cleared.append([vec(f.zone), f.zone[3]])
	await _swim()
	await _the_patrol_goes_by()
	await _through_the_gap()
	await _lights_out()
	await _the_alarm()
	await _the_yard()
	await _lifted_out()


## A spot measured from the gap in the wall: out toward the sea, along the wall, and up from the foot of it.
func _from(out: float, along: float, up: float) -> Vector3:
	var way := Vector3(sin(deg_to_rad(f.out)), 0, -cos(deg_to_rad(f.out)))
	return vec(f.hole) + way * out + Vector3(-way.z, 0, way.x) * along + Vector3.UP * up


func _swim() -> void:
	for n in f.swim.size():
		var one := enter("person-stand-soldier-%d" % (n % 3) if n else "person-stand-local-2", vec(f.swim[n][0]) + Vector3(0, -1.2, 0))
		one.go([one.at, vec(f.swim[n][1]) + Vector3(0, -1.2, 0)], 2.6 + n * 0.12, 14, 13)
		team.append(one)
	for n in 2:
		var one := enter("person-stand-gangster-%d" % (n * 2), vec(f.beat[0]) + Vector3(n * 1.1, 0, 0))
		one.held = "event-ak-0"
		watch.append(one)
	for spot in f.wall:
		var one := enter("person-stand-gangster-3", vec(spot), turned(f.out))
		one.held = "event-ak-0"
		watch.append(one)
	say("Cayo Secreto, half past two in the morning. Eight towers, sixty men, and a boom with one gap in it")
	shot(_from(150, -46, 34), _from(-20, 0, 6), 62.0)
	await wait(6.0)
	for n in 2:
		watch[n].go(f.beat.map(func(p): return vec(p) + Vector3(n * 1.1, 0, n * 0.4)), 1.7, 1, 0)
	say("The spikes are for hulls. Nobody planned for swimmers")
	shot(func(): return team[1].at + Vector3(0, 2.3, 0) + (_from(1, 0, 0) - _from(0, 0, 0)) * 8.0, func(): return team[0].at + Vector3(0, 2.4, 0) - (_from(1, 0, 0) - _from(0, 0, 0)) * 12.0, 66.0)
	await there(team, 40.0)


func _the_patrol_goes_by() -> void:
	for n in team.size():
		team[n].go([team[n].at, vec(f.rocks[n])], 1.6, 1, 20)
	say("They wait in the rocks until the beach patrol has gone past")
	shot(vec(f.rocks_view[0]), vec(f.rocks_view[1]), 66.0)
	await until(func(): return watch[0].left() < 52.0, 60.0)


func _through_the_gap() -> void:
	say("The trees have only been left to grow back in one place, and that is where the wall is down")
	for n in team.size():
		team[n].held = "event-rifle-0"
		team[n].go([team[n].at] + f.over[n].map(vec) + f.climb.map(vec), 3.4, 2, 20)
		await wait(0.8)
	shot(func(): return team[3].spot(1.2, 2.4, -6.5), func(): return team[0].at + Vector3.UP * 1.2, 64.0)
	await until(func(): return team[0].left() < 14.0, 40.0)
	shot(_from(19, -8, 3.4), _from(3, 2, 2.0), 60.0)
	await there(team, 25.0)
	await wait(0.8)
	for n in [2, 3]:          # quietly
		puffs.puff(team[n - 2].spot(0.07, 1.0, 1.0), Vector3.ZERO, Color(1, 0.9, 0.7, 0.5), 0.05, 0.1, 0.3)
		watch[n].fall()
		sounds.play("thud", watch[n].at, 0.8)
		await wait(0.7)
	say("Two men on the wall. Nobody hears it")
	for n in team.size():
		team[n].go([team[n].at] + f.through.map(vec) + f.cross[n].slice(1).map(vec), 3.4, 2, 20)
		await wait(0.7)
	shot(vec(f.views.gap), _from(-2, 0, 1.2), 48.0)
	await there(team, 25.0)


func _lights_out() -> void:
	team[0].go([team[0].at, vec(f.box)], 3.0, 1, 18)
	await there([team[0]], 10.0)
	team[0].face(vec(f.generator))
	say("One generator runs the searchlights, the gate and the alarm")
	shot(vec(f.box) + Vector3(2.8, 1.8, -2.6), vec(f.generator) + Vector3(0, 1.0, 0), 56.0)
	await wait(3.4)
	for k in 7:
		puffs.flame(vec(f.generator) + Vector3(dice.randf_range(-1, 1), 1.6, dice.randf_range(-1, 1)), 0.5)
		puffs.light(vec(f.generator) + Vector3.UP * 2.0, Color(0.7, 0.85, 1.0), 6.0, 16.0, 0.1)
		await wait(0.12)
	sounds.play("thud", vec(f.generator), 3.0)
	stage.beacons.dark = true
	say("And then it doesn't")
	shot(_from(-46, -26, 19), _from(-8, 4, 4), 66.0)
	await wait(3.6)


func _the_alarm() -> void:
	var runner := enter("person-stand-gangster-5", vec(f.runner[0]))
	runner.held = "event-ak-0"
	guards.append(runner)
	runner.go(f.runner, 5.2, 2, 10)
	say("The post by the generator has a bell of its own. One man remembers that")
	shot(func(): return runner.spot(-1.6, 2.3, -5.5), func(): return runner.spot(0, 1.2, 4), 62.0)
	await there([runner], 20.0)
	bell = hum("siren", null, 2.2)
	bell.position = vec(f.alarm) + Vector3.UP * 5.0
	for one in team:
		one.face(runner.at)
	await wait(0.7)
	shoot(team[1], runner.at + Vector3.UP)
	runner.fall()
	await wait(0.8)


func _the_yard() -> void:
	say("Both barracks empty out at once")
	team[0].go([team[0].at] + f.back.slice(1).map(vec), 3.6, 2, 20)
	for n in f.guards.size():
		var one := enter("person-stand-gangster-%d" % (n % 6), vec(f.guards[n].path[0]))
		one.held = "event-ak-0"
		one.go(f.guards[n].path, 4.4 + n % 3 * 0.3, 2, 20 if n % 2 else 10)
		guards.append(one)
	hot = true
	shot(vec(f.views.door), func(): return guards[1].at + Vector3.UP, 62.0)
	await wait(3.4)
	shot(vec(f.views.yard), vec(f.guards[2].at) + Vector3.UP, 66.0)
	await wait(4.6)
	shot(func(): return team[2].spot(1.4, 1.6, -4.4), func(): return team[2].spot(-0.2, 1.0, 8), 64.0)
	await wait(5.0)
	await _the_boss_leaves()


## He goes by the front door and the dock while they are busy at the back.
func _the_boss_leaves() -> void:
	var boss := enter("person-stand-gangster-1", vec(f.boss[0]))
	var man := enter("person-stand-gangster-4", vec(f.boss[0]) + Vector3(1.2, 0, 0.8))
	var ride := boat("event-gofast-0", vec(f.boat[0]))
	ride.face(vec(f.boat[1]))
	for one in [boss, man]:
		one.go([one.at] + f.boss.slice(1).map(vec), 6.4, 2, 0)
		one.s = one.gone[-1] * 0.55
	say("The boss doesn't wait to find out who it is")
	shot(func(): return boss.spot(2.2, 2.6, 7), func(): return boss.spot(0, 1.2, -3), 58.0)
	await until(func(): return boss.left() < 5.0, 25.0)
	for one in [boss, man]:
		one.go([one.at], 1.0)
		one.host = ride
		one.seat = Vector3(0.5 if one == man else -0.4, 0.8, -1.4)
	hum("engine", ride, 2.4)
	ride.go(f.boat, 24.0)
	shot(vec(f.boat[0]) + Vector3(9, 4.0, -13), func(): return ride.at + Vector3.UP, 56.0)
	await wait(4.5)


func _lifted_out() -> void:
	var over := vec(f.pickup) + Vector3(0, 13, 0)
	heli = enter("event-valkyrie-0", over + Vector3(-330, 46, -120))
	hum("rotor", heli, 4.0)
	say("The Valkyrie comes in off the sea with its lights out")
	shot(func(): return heli.spot(9, 2.4, -19), func(): return heli.at.lerp(over, 0.4), 60.0)
	_fly_to(over)
	await until(func(): return heli.at.distance_to(over) < 90.0, 30.0)
	gunship = true
	shot(_from(-30, -44, 17), over + Vector3(0, -5, 0), 62.0)
	await until(func(): return heli.at.distance_to(over) < 5.0, 20.0)
	for n in team.size():
		team[n].go([team[n].at] + f.board[n].slice(1).map(vec), 5.6, 2, 0)
		await wait(0.5)
	await there(team, 20.0)
	for one in team:
		gone(one)
	team.clear()
	hot = false
	gunship = false
	say("In at the back, out over the roof. The boss got away this time")
	_fly_to(over + Vector3(-460, 60, -260))
	await wait(1.2)
	shot(func(): return heli.spot(8, 3.5, 25), func(): return heli.spot(-2, -2.5, -10), 62.0)
	await wait(8.0)


func _fly_to(there_: Vector3) -> void:
	while heli.at.distance_to(there_) > 1.5:
		var way := there_ - heli.at
		heli.at += way * (1.0 - exp(-0.55 * beat)) if way.length() < 80.0 else way.normalized() * 44.0 * beat
		if Vector2(way.x, way.z).length() > 14.0:
			heli.yaw = lerp_angle(heli.yaw, atan2(-way.x, -way.z), minf(beat * 1.6, 1.0))
		heli.pitch = lerpf(heli.pitch, -clampf(way.length() / 400.0, 0.0, 0.16), minf(beat * 1.4, 1.0))
		await tick


func _up(who: Array) -> Array:
	return who.filter(func(one): return not one.down() and not one.going)


func during(delta: float) -> void:
	if gunship and often(5.0, delta) and not _up(guards).is_empty():
		_door_gun()
	if hot and time > next_shot:
		next_shot = time + dice.randf_range(0.07, 0.26)
		_trade()


func _door_gun() -> void:
	var target: Actor = pick(_up(guards))
	puffs.shot(heli.spot(1.6, 1.4, 2.0), target.at + Vector3(dice.randf_range(-2, 2), 0.1, dice.randf_range(-2, 2)), true)
	sounds.play("cannon", heli.at, 3.0, 1.5)
	if dice.randf() < 0.16:
		target.fall()


func _trade() -> void:
	var ours := _up(team)
	var theirs := _up(guards)
	if ours.is_empty() or theirs.is_empty():
		return
	var away := Vector3(dice.randf_range(-1.1, 1.1), dice.randf_range(0.2, 1.7), dice.randf_range(-1.1, 1.1))
	if dice.randf() < 0.5:
		var target: Actor = pick(theirs)
		shoot(pick(ours), target.at + away)
		if dice.randf() < 0.05:
			target.fall()
	else:
		shoot(pick(theirs), pick(ours).at + away)


func after() -> void:
	stage.beacons.dark = false
	stage.life.cleared = stage.life.cleared.filter(func(zone): return zone[0] != vec(f.zone))
