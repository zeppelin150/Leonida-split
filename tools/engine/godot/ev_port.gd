extends "res://event.gd"
## A day at the cruise port. Five pickpockets work the crowd while the police watch. Most get caught. Whoever is left at
## the end of the day drives the wallets back to a trailer on Livestock Island.

const THIEVES := 5
const GET_AWAY := 2

var d: Dictionary
var crowd: Array = []
var police: Array = []
var thieves: Array = []
var wallets := 0
var caught := 0
var closing := false
var marked: Array = []        # who has been robbed lately


func play() -> void:
	d = info.pickpockets
	for n in d.marks.size():
		crowd.append(enter("person-stand-%s-%d" % [["tourist", "tourist", "beach"][n % 3], n % 6], vec(d.marks[n]), dice.randf() * TAU))
	for n in d.posts.size():
		var one := enter("person-stand-police-%d" % (n % 3), vec(d.posts[n]), dice.randf() * TAU)
		police.append(one)
	for n in d.squad.size():
		enter("car-police_car-%d" % n, vec(d.squad[n].at), turned(d.squad[n].heading))
	enter("car-compact-2", vec(d.car), turned(d.car_heading)).seen = true
	for n in THIEVES:
		var one := enter("person-stand-hoodie-%d" % (n % 2), vec(d.start[n % 2]) + Vector3(n, 0, n % 3))
		thieves.append(one)
		_work(one, n)
	say("The cruise port, mid-morning. Not everyone here got off a ship")
	shot(func(): return thieves[0].at + Vector3(-3.4, 3.0, 4.6), func(): return thieves[0].at + Vector3.UP * 1.2, 60.0)
	await until(func(): return caught >= 1, 70.0)
	await wait(4.0)
	var next: Actor = thieves[0]
	shot(func(): return next.at + Vector3(4.2, 3.6, 4.8), func(): return next.at + Vector3.UP * 1.1, 60.0)
	await until(func(): return caught >= THIEVES - GET_AWAY, 150.0)
	say("Three caught. Two still working")
	await wait(9.0)
	await _home()


## One pickpocket's day: up to a mark, brush past, move on.
func _work(one: Actor, n: int) -> void:
	await wait(n * 1.6)
	var lifted := 0
	var luck := 1 + n if n < THIEVES - GET_AWAY else 99
	while not closing and one in thieves:
		var mark := _mark(one)
		var beside := mark.at + mark.right() * 0.55
		one.go(round_about(one.at, beside), 1.5, 1, 0)
		await there([one], 40.0)
		if closing:
			return
		one.yaw = mark.yaw
		one.act = 17
		await wait(0.8)
		one.act = 0
		lifted += 1
		wallets += 1
		if one == thieves[0] or one == thieves[-1]:
			say("%d wallet%s so far" % [wallets, "" if wallets == 1 else "s"])
		if lifted >= luck:
			await _arrest(one, mark)
			return
		await wait(dice.randf_range(0.6, 2.0))


## Someone nearby who isn't being robbed already.
func _mark(one: Actor) -> Actor:
	var near := crowd.filter(func(c): return c.act == 0 and not marked.has(c))
	near.sort_custom(func(a, b): return a.at.distance_to(one.at) < b.at.distance_to(one.at))
	var choice: Actor = near[dice.randi_range(0, mini(4, near.size() - 1))]
	marked.append(choice)
	if marked.size() > crowd.size() / 2:
		marked.pop_front()
	return choice


func _arrest(one: Actor, mark: Actor) -> void:
	thieves.erase(one)
	mark.face(one.at)
	mark.act = 12
	say("Stop! Thief!")
	var free := police.filter(func(p): return p.act == 0)
	if free.is_empty():
		free = police
	free.sort_custom(func(a, b): return a.at.distance_to(one.at) < b.at.distance_to(one.at))
	var officer: Actor = free[0]
	var away := one.at + (one.at - officer.at).normalized() * 16.0
	away = away.lerp(vec(d.posts[0]), 0.3)
	one.go([one.at, Vector3(away.x, one.at.y, away.z)], 4.2, 2, 12)
	officer.act = 2
	while officer.at.distance_to(one.at) > 1.3 and time < 100000.0:
		officer.go([officer.at, one.at], 5.6, 2, 10)
		await wait(0.25)
	one.stop()
	one.act = 12
	officer.stop()
	officer.act = 17
	officer.face(one.at)
	caught += 1
	await wait(2.0)
	mark.act = 0
	var way: Array = d.to_squad[crowd.find(mark)].slice(1).map(vec)
	one.go([one.at] + way, 1.4, 1, 0)
	one.act = 12
	officer.go([officer.at] + way, 1.4, 1, 0)
	await there([one], 40.0)
	gone(one)


func _home() -> void:
	closing = true
	var evening := fposmod(18.2 - stage.day.hour, 24.0)
	later(evening if evening < 12.0 else 0.0)
	say("Closing time. The last two take the day's work home")
	var car := mine.filter(func(one): return one.title == "car-compact-2")[0] as Actor
	for n in thieves.size():
		thieves[n].go([thieves[n].at] + d.to_car.map(vec), 1.7 + n * 0.2, 1, 0)
	var last: Actor = thieves[0]
	shot(func(): return last.at + Vector3(-4, 3.4, 5), func(): return last.at + Vector3.UP * 1.1, 60.0)
	await wait(9.0)
	for one in thieves:
		one.s = maxf(one.s, one.gone[-1] - 24.0)
	await until(func(): return last.left() < 16.0, 60.0)
	shot(vec(d.car) + Vector3(-7, 3.6, 8), func(): return car.at + Vector3.UP * 0.8, 60.0)
	await there(thieves, 40.0)
	for one in thieves:
		one.seen = false
	await wait(0.8)
	car.go(d.drive, 16.0)
	stage.traffic.rush.append(car)
	shot(func(): return car.spot(-2.4, 4.0, -11), func(): return car.spot(0, 1, 10), 62.0)
	await wait(12.0)
	car.s = maxf(car.s, car.gone[-1] - 130.0)
	shot(vec(d.kerb) + Vector3(9, 4.4, 9), func(): return car.at + Vector3.UP, 62.0)
	await there([car], 40.0)
	for n in thieves.size():
		var one: Actor = thieves[n]
		one.seen = true
		one.at = vec(d.to_door[0]) + Vector3(n, 0, 0)
		one.go(d.to_door, 1.7 - n * 0.15, 1, 17 if n == 0 else 0)
	stage.doors.hold(vec(d.trailer) + Vector3.UP, 45.0, 6.0)
	shot(vec(d.trailer) + Vector3.UP * 3.4 + _side() * 9.0, vec(d.table), 56.0)
	await there(thieves, 40.0)
	prop("event-wallets-0", vec(d.table), 0.4)
	say("%d wallets, in a trailer on Livestock Island" % wallets)
	shot(vec(d.table) + _side() * 1.15 + Vector3(0, 0.75, 0.7), vec(d.table), 70.0)
	await wait(9.0)


func _side() -> Vector3:
	var a := deg_to_rad(d.trailer_heading)
	return Vector3(cos(a), 0, sin(a))


func after() -> void:
	stage.traffic.rush = stage.traffic.rush.filter(func(car): return car.title != "car-compact-2")
