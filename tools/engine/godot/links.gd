extends Node3D
## Connectors and private jets that fly between the two airports, taking their turn on the runways with everyone else.
##
## links.json is in the first island's metres, so this node sits wherever that island does.

const Crowd := preload("res://crowd.gd")
const LinkPlane := preload("res://link_plane.gd")
const RESTS := {"Connector": [60.0, 110.0], "Private jet": [45.0, 150.0]}          # seconds on the stand
const FLYING_HOURS := [5.5, 23.0]

var planes: Array = []
var waits := {}          # plane -> how long it stays where it is
var ports: Array = []          # the flights of each island
var crowd := Crowd.new()
var dice := RandomNumberGenerator.new()


func fill(list: Array, meshes: Dictionary, islands: Array) -> void:
	dice.seed = 5
	add_child(crowd)
	for n in islands.size():
		ports.append(islands[n].flights)
		islands[n].flights.port = n
	var most := {}
	for n in list.size():
		var plane := LinkPlane.new(list[n])
		plane.settle(n % 2)
		waits[plane] = 12.0 + 18.0 * n
		planes.append(plane)
		most[plane.title] = most.get(plane.title, 0) + 1
		for port in ports:
			port.guests.append(plane)
	for title in most:
		crowd.add_kind(title, meshes[title], most[title])


func move(delta: float, hour: float) -> void:
	crowd.start()
	for plane in planes:
		plane.time += delta
		_step(plane, hour)
		plane.follow(delta)
		crowd.show_one(plane.title, plane.pose())
	crowd.finish()


func _step(plane: LinkPlane, hour: float) -> void:
	match plane.state:
		"rest":
			_rest(plane, hour)
		"back":
			if plane.time >= LinkPlane.length(plane.trip().back):
				plane.go("fly")
				plane.sure = false
		"circle":
			if plane.time >= LinkPlane.length(plane.trip().ring):
				plane.time = 0.0
				if _may_land(plane):
					_on_in(plane)
		"fly":
			_fly(plane)


func _rest(plane: LinkPlane, hour: float) -> void:
	if hour < FLYING_HOURS[0] or hour > FLYING_HOURS[1]:
		ports[plane.from].asked.clear()          # nobody else has to wait all night for the first flight out
	elif plane.time > waits[plane]:
		_ask_to_leave(plane)


func _fly(plane: LinkPlane) -> void:
	if not plane.sure and plane.time >= plane.trip().wait:
		if _may_land(plane):
			plane.sure = true
		else:
			plane.go("circle")
	elif plane.time >= LinkPlane.length(plane.trip().track):
		plane.settle(1 - plane.from)
		var span: Array = RESTS[plane.name]
		waits[plane] = dice.randf_range(span[0], span[1])


## Out of the circle and on toward the runway.
func _on_in(plane: LinkPlane) -> void:
	plane.go("fly")
	plane.time = plane.trip().wait
	plane.sure = true


## Waits its turn. While it does, nobody else sets out or starts an approach.
func _ask_to_leave(plane: LinkPlane) -> void:
	var port = ports[plane.from]
	var strip: String = plane.homes[plane.from].strip
	if port.asked.get(strip, plane) != plane or port.reserved:
		return
	port.asked[strip] = plane
	if port.free_to_leave(strip, LinkPlane.length(plane.trip().back) + float(plane.trip().clear), plane):
		port.asked.erase(strip)
		plane.go("back")


func _may_land(plane: LinkPlane) -> bool:
	var trip: Dictionary = plane.trip()
	return ports[1 - plane.from].free_to_land(plane.homes[1 - plane.from].strip, trip.land - trip.wait, trip.off - trip.wait, plane)
