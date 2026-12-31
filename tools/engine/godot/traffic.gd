extends Node3D
## Cars and buses. Each follows its lane, keeps its distance, waits its turn at junctions and stops for the player.

const Crowd := preload("res://crowd.gd")
const SEEN := 1100.0
const PATIENCE := 12.0

class Car:
	var title: String
	var lane: int
	var s: float
	var v := 0.0
	var size: float
	var next := -1
	var wait := 0.0
	var stuck := 0.0
	var route: Array = []
	var leg := 0
	var stops: Array = []
	var last := -1
	var at := Vector3.INF
	var way := Vector3.ZERO
	var shown := false
	var rank := 0.0
	var asleep := false
	var aside := 0.0


var crowd := Crowd.new()
var points: Array[PackedVector3Array] = []
var gone: Array[PackedFloat32Array] = []
var lanes: Array = []
var queue: Array = []          # cars on each lane, the one in front first
var cars: Array[Car] = []
var dice := RandomNumberGenerator.new()
var closed: Array = []          # [middle, reach]: streets shut for an event
var rush: Array = []            # event vehicles to pull over for


func fill(data: Dictionary, meshes: Dictionary) -> void:
	dice.seed = 7
	add_child(crowd)
	lanes = data.lanes
	for lane in lanes:
		_lane(lane.pts)
	var fleet: Array = data.fleet
	fleet.sort_custom(func(a, b): return a[2] > b[2])
	for car in fleet:
		_enter_road(car[0], int(car[1]), float(car[2]) * gone[int(car[1])][-1], 5.4)
	for line in data.buses:
		for part in 3:
			_bus(line, data.bus, part / 3.0)
	var most := {}
	for car in cars:
		most[car.title] = most.get(car.title, 0) + 1
	for title in most:
		crowd.add_kind(title, meshes[title], most[title])


func _lane(flat: Array) -> void:
	var line := PackedVector3Array()
	var far := PackedFloat32Array([0.0])
	for p in flat:
		line.append(Vector3(p[0], p[2], -p[1]))
		if line.size() > 1:
			far.append(far[-1] + line[-1].distance_to(line[-2]))
	points.append(line)
	gone.append(far)
	queue.append([])


func _enter_road(title: String, lane: int, s: float, size: float) -> Car:
	var ahead: Array = queue[lane]
	if not ahead.is_empty() and ahead[-1].s - s < size + 5.0:
		return null
	var car := Car.new()
	car.title = title
	car.lane = lane
	car.s = s
	car.size = size
	car.rank = dice.randf()
	car.next = _choose(car)
	ahead.append(car)
	cars.append(car)
	return car


func _bus(line: Dictionary, title: String, part: float) -> void:
	for n in line.lanes.size():
		var leg: int = (int(part * line.lanes.size()) + n) % line.lanes.size()
		var lane := int(line.lanes[leg])
		if queue[lane].is_empty() and gone[lane][-1] > 30.0:
			var bus := _enter_road(title, lane, 15.0, 12.0)
			bus.route = line.lanes
			bus.leg = leg
			bus.stops = line.stops
			bus.next = _choose(bus)
			return


func _choose(car: Car) -> int:
	if not car.route.is_empty():
		return int(car.route[(car.leg + 1) % car.route.size()])
	var ways: Array = lanes[car.lane].next
	return int(ways[dice.randi_range(0, ways.size() - 1)]) if not ways.is_empty() else -1


## Shuts a stretch of town. Cars in it carry on from somewhere else.
func close(at: Vector3, reach: float) -> void:
	closed.append([at, reach])
	for car in cars:
		if not car.asleep and car.at.distance_to(at) < reach + 6.0:
			_start_over(car)


func reopen(at: Vector3) -> void:
	closed = closed.filter(func(zone): return zone[0] != at)


## Distance to the edge of the nearest shut stretch ahead.
func _barrier(car: Car) -> float:
	var room := 100.0
	for zone in closed:
		var to: Vector3 = zone[0] - car.at
		if to.dot(car.way) > 0.0:
			room = minf(room, to.length() - float(zone[1]))
	return room


## Moves over for anything with a siren.
func _yield(car: Car, delta: float) -> float:
	var near := false
	for other in rush:
		if other.at.distance_squared_to(car.at) < 1600.0:
			near = true
	car.aside = move_toward(car.aside, 2.1 if near else 0.0, delta * 2.4)
	return 0.25 if near else 1.0


func move(delta: float, walker: Vector3, hour: float) -> void:
	var step := minf(delta, 0.1)
	var busy := clampf(smoothstep(4.5, 8.0, hour) - 0.7 * smoothstep(19.5, 23.5, hour), 0.22, 1.0)
	for car in cars:
		_turn_in(car, busy, walker)
		if not car.asleep:
			_drive(car, step, walker)
	crowd.start()
	for car in cars:
		_draw(car, walker)
	crowd.finish()


## At night most cars are off the road. They come and go only where nobody is looking.
func _turn_in(car: Car, busy: float, walker: Vector3) -> void:
	var off := car.rank > busy and car.route.is_empty()
	if off == car.asleep or car.at.distance_squared_to(walker) < 90000.0:
		return
	if off:
		queue[car.lane].erase(car)
		car.asleep = true
		car.shown = false
	elif queue[car.lane].is_empty():
		car.s = 0.0
		car.v = 0.0
		car.stuck = 0.0
		car.way = Vector3.ZERO
		car.next = _choose(car)
		queue[car.lane].append(car)
		car.asleep = false


func _drive(car: Car, delta: float, walker: Vector3) -> void:
	if car.wait > 0.0:
		car.wait -= delta
		return
	var gap := minf(_gap(car), minf(_person(car, walker), _barrier(car)))
	var top: float = minf(lanes[car.lane].speed, sqrt(maxf(gap - 1.2, 0.0) * 5.0))
	if not rush.is_empty() or car.aside > 0.0:
		top *= _yield(car, delta)
	var left: float = gone[car.lane][-1] - car.s
	if left < 22.0:
		top = minf(top, 5.0 + left * 0.35)
	car.v = maxf(move_toward(car.v, top, (2.4 if top > car.v else 7.0) * delta), 0.0)
	car.stuck = car.stuck + delta if car.v < 0.3 else 0.0
	car.s += car.v * delta
	if car.s >= gone[car.lane][-1]:
		_hand_over(car)
	if not car.stops.is_empty():
		_pull_in(car)


## Clear road ahead: to the car in front, or to the junction if it's someone else's turn.
func _gap(car: Car) -> float:
	var ahead: Array = queue[car.lane]
	var place := ahead.find(car)
	if place > 0:
		return ahead[place - 1].s - car.s - (ahead[place - 1].size + car.size) * 0.5
	var left: float = gone[car.lane][-1] - car.s
	if left > 45.0 or car.next < 0:
		return 100.0
	if not _open(car):
		return left + 0.6
	var beyond: Array = queue[car.next]
	return 100.0 if beyond.is_empty() else left + beyond[-1].s - (beyond[-1].size + car.size) * 0.5


func _open(car: Car) -> bool:
	if car.stuck > PATIENCE:
		return true
	for other in lanes[car.next].against:
		if not queue[int(other)].is_empty():
			return false
	return lanes[car.next].next.is_empty() or _room(int(lanes[car.next].next[0]), car.size) or not _is_turn(car.next)


func _is_turn(lane: int) -> bool:
	return gone[lane][-1] < 45.0


func _room(lane: int, size: float) -> bool:
	return queue[lane].is_empty() or queue[lane][-1].s > size + 3.0


func _hand_over(car: Car) -> void:
	if car.next < 0:
		_start_over(car)
		return
	if not _open(car):
		car.s = gone[car.lane][-1]
		car.v = 0.0
		return
	var over: float = car.s - gone[car.lane][-1]
	queue[car.lane].erase(car)
	car.lane = car.next
	car.s = over
	car.leg += 1
	queue[car.lane].append(car)
	car.next = _choose(car)


## Where a street runs out, the car carries on from some other street with room at its start.
func _start_over(car: Car) -> void:
	for attempt in 40:
		var lane := dice.randi_range(0, lanes.size() - 1)
		if queue[lane].is_empty() and not _is_turn(lane) and points[lane][0].distance_to(car.at) > 250.0:
			queue[car.lane].erase(car)
			car.lane = lane
			car.s = 0.0
			car.way = Vector3.ZERO
			queue[lane].append(car)
			car.next = _choose(car)
			return
	car.s = gone[car.lane][-1]


## Stops short of anyone standing in the road.
func _person(car: Car, walker: Vector3) -> float:
	if car.at.distance_squared_to(walker) > 400.0:
		return 100.0
	var to: Vector3 = walker - car.at
	var ahead: float = to.dot(car.way)
	return ahead - car.size * 0.5 - 1.5 if ahead > 0.0 and (to - car.way * ahead).length() < 1.9 else 100.0


func _pull_in(bus: Car) -> void:
	for n in bus.stops.size():
		if n != bus.last and Vector2(bus.at.x - bus.stops[n][0], -bus.at.z - bus.stops[n][1]).length() < 7.0:
			bus.last = n
			bus.wait = 7.0
			bus.v = 0.0


func _draw(car: Car, eye: Vector3) -> void:
	if car.asleep:
		return
	var line := points[car.lane]
	var far := gone[car.lane]
	var i := clampi(far.bsearch(car.s) - 1, 0, line.size() - 2)
	var part: float = (car.s - far[i]) / maxf(far[i + 1] - far[i], 0.01)
	car.at = line[i].lerp(line[i + 1], part)
	var way := (line[i + 1] - line[i]).normalized()
	car.way = car.way.lerp(way, 0.2).normalized() if car.way != Vector3.ZERO else way
	car.shown = car.at.distance_squared_to(eye) < SEEN * SEEN and car.way.length_squared() > 0.5
	if car.shown:
		crowd.show_one(car.title, Transform3D(Basis.looking_at(car.way), car.at + Vector3(-car.way.z, 0, car.way.x) * car.aside))
