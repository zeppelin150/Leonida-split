extends "res://event.gd"
## The dealer at the sunset dance floor. A man in a hoodie sells to the dancers until the small hours, then drives his
## jeep back to a stash house in Old Town, where the ground floor is a lab.

var d: Dictionary
var sold := 0


func play() -> void:
	d = info.dealer
	var spot := vec(d.spot)
	var dealer := enter("person-stand-hoodie-0", spot, turned(d.facing))
	var jeep := enter("car-open_jeep-1", vec(d.jeep), turned(d.jeep_heading))
	var dancers := []
	for n in d.buyers.size():
		var one := enter("person-stand-%s-%d" % [["tourist", "beach", "local"][n % 3], n % 6], vec(d.buyers[n]), n * 1.1)
		one.act = 6
		dancers.append(one)
	say("The dance floor, after ten. Look for the hood")
	shot(func(): return spot + Vector3(-6.2, 3.0, 5.4).rotated(Vector3.UP, time * 0.02), spot + Vector3.UP * 1.1, 60.0)
	await wait(6.0)
	for n in 5:
		await _sale(dancers[n % dancers.size()], dealer, spot)
	say("%d sales, and the night's nearly over" % sold)
	later(fposmod(2.2 - stage.day.hour, 24.0))
	await wait(3.0)
	say("Ten past two. He's heading home")
	dealer.go(d.to_jeep, 1.8, 1, 0)
	shot(func(): return dealer.at + Vector3(-4, 3.2, 5), func(): return dealer.at + Vector3.UP * 1.1, 60.0)
	await until(func(): return dealer.left() < 14.0, 90.0)
	shot(jeep.at + Vector3(-7, 3.4, 7), func(): return dealer.at.lerp(jeep.at, 0.6) + Vector3.UP, 60.0)
	await there([dealer], 40.0)
	dealer.host = jeep
	dealer.seat = Vector3(-0.4, 0.05, 0.1)
	dealer.act = 9
	hum("engine", jeep, 1.0)
	stage.traffic.rush.append(jeep)
	jeep.go(d.drive, 15.0)
	say("Follow the jeep")
	shot(func(): return jeep.spot(-2.6, 4.2, -11), func(): return jeep.spot(0, 1, 10), 62.0)
	await wait(14.0)
	jeep.s = maxf(jeep.s, jeep.gone[-1] - 170.0)
	await until(func(): return jeep.left() < 45.0, 60.0)
	shot(vec(d.kerb) + _street() * 9.0 + Vector3(4, 4.6, 0), func(): return jeep.at + Vector3.UP, 62.0)
	await there([jeep], 40.0)
	await _inside(dealer, jeep)


func _sale(one: Actor, dealer: Actor, spot: Vector3) -> void:
	var back := one.at
	one.go([one.at, spot + dealer.forward() * 0.95], 1.5, 1, 17)
	await there([one], 20.0)
	one.face(dealer.at)
	dealer.act = 17
	await wait(1.1)
	sold += 1
	dealer.act = 0
	one.go([one.at, back], 1.6, 1, 6)
	await wait(1.6)


## Away from the house, toward its street.
func _street() -> Vector3:
	var a := deg_to_rad(d.house_facing)
	return Vector3(sin(a), 0, -cos(a))


func _inside(dealer: Actor, jeep: Actor) -> void:
	var cooks := []
	for n in d.lab.size():
		var one := enter("person-stand-chemist-0", vec(d.lab[n]), n * 1.7)
		one.act = 17 if n % 2 else 0
		cooks.append(one)
	dealer.host = null
	dealer.at = jeep.spot(-1.5, 0, 0)
	dealer.go(d.to_door, 1.6, 1, 0)
	hush(jeep)
	stage.doors.hold(vec(d.house) + _street() * 6.0 + Vector3.UP, 60.0, 7.0)
	say("An ordinary old house in Old Town")
	await until(func(): return dealer.left() < 7.0, 60.0)
	var house := vec(d.house)
	shot(house + _street() * 1.7 + Vector3.UP * 2.5, house - _street() * 6.0 + Vector3.UP * 0.9, 76.0)
	await there([dealer], 30.0)
	say("The whole ground floor is a lab")
	await wait(7.0)
	var side := Vector3(-_street().z, 0, _street().x)
	shot(house - _street() * 6.8 + side * 3.6 + Vector3.UP * 2.6, house + side * -1.0 + Vector3.UP * 1.0, 74.0)
	say("Cash, stock and nobody who'd call the police")
	await wait(9.0)


func after() -> void:
	stage.traffic.rush = stage.traffic.rush.filter(func(car): return car.title != "car-open_jeep-1")
