extends RefCounted
## One plane that flies between the islands: which end it's at, what it's doing, and when it needs a runway.
##
## Everything here is in the first island's metres, wherever the plane is (see tools/terrain/air_link.py).

const Flights := preload("res://flights.gd")
const NEVER := 1.0e6

var title := ""
var name := ""
var homes: Array = []          # at each island: {strip, stand, way}
var trips: Array = []          # from each island: {back, track, ring, enter, lift, clear, wait, land, off}
var from := 0                  # the island it's at, or has just left
var state := "rest"            # rest, back, fly, circle
var time := 0.0
var sure := false              # has the runway to itself at the other end
var at := Vector3.ZERO
var way := Vector3.FORWARD
var bank := 0.0


func _init(data: Dictionary) -> void:
	title = data.title
	name = data.name
	for home in data.homes:
		var a := deg_to_rad(home.heading)
		homes.append({"strip": home.strip, "stand": Vector3(home.stand[0], home.stand[2], -home.stand[1]), "way": Vector3(sin(a), 0.0, -cos(a))})
	for flight in data.flights:
		var trip: Dictionary = flight.duplicate()
		for line in ["back", "track", "ring"]:
			trip[line] = Flights.track(flight[line])
		trips.append(trip)
	settle(0)


## On its stand at one of the islands.
func settle(island: int) -> void:
	from = island
	go("rest")
	at = homes[from].stand
	way = homes[from].way
	bank = 0.0


func go(to: String) -> void:
	state = to
	time = 0.0


func trip() -> Dictionary:
	return trips[from]


static func length(line: Dictionary) -> float:
	return line.times[-1]


## Whether an airport's runway is the one it's leaving, or the one it's bound for.
func _leaves(island: int, strip: String) -> bool:
	return island == from and homes[from].strip == strip


func _makes_for(island: int, strip: String) -> bool:
	return island != from and homes[island].strip == strip and state in ["fly", "circle"]


## Seconds until it lands on a runway and until it's off it again.
func due(island: int, strip: String) -> Vector2:
	if not _makes_for(island, strip) or (state == "fly" and time > trip().off):
		return Vector2(NEVER, NEVER)
	var gone: float = time if state == "fly" else trip().wait - (length(trip().ring) - time)
	return Vector2(trip().land - gone, trip().off - gone)


## Whether it's on the taxiways, going out or coming in.
func rolling(island: int, strip: String) -> bool:
	if _leaves(island, strip):
		return state == "back" or state == "fly" and time < trip().clear
	return _makes_for(island, strip) and state == "fly" and time >= trip().off


## Seconds until it's off the ground and out of the way; none if it isn't leaving.
func leaving(island: int, strip: String) -> float:
	if not _leaves(island, strip):
		return 0.0
	if state == "back":
		return length(trip().back) - time + trip().clear
	return maxf(trip().clear - time, 0.0) if state == "fly" else 0.0


## Where it is now, which way it points and how it leans. It goes back tail first.
func follow(delta: float) -> void:
	if state == "rest":
		return
	var line: Dictionary = trip()[{"back": "back", "fly": "track", "circle": "ring"}[state]]
	at = Flights.spot(line, time)
	var ahead := Flights.spot(line, time + 0.6) - Flights.spot(line, time - 0.6)
	if ahead.length_squared() < 0.0025:
		return
	ahead = ahead.normalized() * (-1.0 if state == "back" else 1.0)
	var before := way
	way = way.lerp(ahead, minf(delta * 5.0, 1.0)).normalized() if way.dot(ahead) > -0.9 else ahead
	var high: bool = at.y > homes[from].stand.y + 9.0
	var rate := before.cross(way).y / maxf(delta, 0.001)
	bank = lerpf(bank, clampf(rate * 6.0, -0.6, 0.6) if high else 0.0, minf(delta * 1.6, 1.0))


func pose() -> Transform3D:
	return Transform3D(Basis.looking_at(way) * Basis(Vector3.BACK, bank), at)
