extends "res://event.gd"
## One long night. The party starts at a house on Livestock Island and moves across the island four times, picking up
## people as it goes, until it ends at a big house in Old Town.

const Party := preload("res://party.gd")
const EACH := 23.0

var guests: Array = []
var cars: Array = []
var lights: Node3D
var on := false


func play() -> void:
	var venues: Array = info.parties
	for n in 4:
		var car := enter("car-%s-%d" % [["open_jeep", "sedan", "suv", "pickup"][n], n], vec(venues[0].cars[n].at), turned(venues[0].cars[n].heading))
		cars.append(car)
		stage.traffic.rush.append(car)
	lights = Party.new()
	add_child(lights)
	for n in venues.size():
		await _stop(venues[n], n)
		if n < venues.size() - 1:
			await _move_on(venues[n], venues[n + 1])
	on = false
	say("And that's the sun coming up")
	later(fposmod(6.4 - stage.day.hour, 24.0))
	await wait(8.0)


func during(_delta: float) -> void:
	if lights:
		lights.move(on, stage.day.night)


func _stop(venue: Dictionary, n: int) -> void:
	lights.position = vec(venue.music)
	on = true
	say("%s. Party number %d" % [venue.name.replace("House party, ", ""), n + 1])
	var eye := vec(venue.view)
	shot(func(): return eye + Vector3(sin(time * 0.1) * 1.2, 0, cos(time * 0.1) * 1.2), vec(venue.music) + Vector3.UP * 0.8, 66.0)
	for k in venue.guests.size():
		var spot := vec(venue.guests[k])
		if k < guests.size():
			_arrive(guests[k], venue.ways[k], k)
		else:
			var one := enter("person-stand-%s-%d" % [["beach", "tourist", "local"][k % 3], k % 6], spot, dice.randf() * TAU)
			one.act = 6 if k % 5 else 0
			guests.append(one)
	await wait(EACH)


## From the car to where they'll stand, on a line that was worked out round the houses.
func _arrive(one: Actor, way: Array, k: int) -> void:
	one.seen = true
	one.host = null
	one.go(way, dice.randf_range(1.8, 2.8), 1, 6 if k % 5 else 0)
	one.s = one.gone[-1] * dice.randf_range(0.35, 0.8)          # some of the way in already


func _move_on(venue: Dictionary, next: Dictionary) -> void:
	say("Everybody in the cars")
	for k in guests.size():
		var one: Actor = guests[k]
		var back: Array = venue.ways[k].slice(0, -1)
		back.reverse()
		one.go([one.at] + back.map(vec), dice.randf_range(2.6, 3.8), 2, 0)
	await wait(5.0)
	on = false
	for one in guests:
		one.going = false
		one.seen = false
	for n in 4:
		var line: Array = [cars[n].at] + venue.drive.slice(2).map(vec) + [vec(next.cars[3 - n].at)]
		cars[n].go(line, 17.0)
		await wait(1.0)
	shot(func(): return cars[3].spot(-3, 5.4, -14), func(): return cars[0].at + Vector3.UP, 64.0)
	say("On to %s" % next.district)
	await wait(8.0)
	for n in 4:
		cars[n].s = maxf(cars[n].s, cars[n].gone[-1] - 60.0 - n * 9.0)
	await there(cars, 30.0)


func after() -> void:
	stage.traffic.rush = stage.traffic.rush.filter(func(car): return not car in cars)
