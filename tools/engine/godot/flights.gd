extends Node3D
## Aircraft circling, landing, taxiing, parking and taking off. Each strip handles one movement at a time.
##
## A plane is always in one of five states: waiting in the hold, arriving, resting on its stand,
## backing out, or departing (which ends where the hold begins).

const NEXT := {"arrive": "rest", "back": "depart", "depart": "hold"}          # what comes after each stretch
const Crowd := preload("res://crowd.gd")

class Craft:
	var title: String
	var strip: String
	var stand: Vector3
	var arrive: Dictionary
	var depart: Dictionary
	var rest: Array
	var state := "rest"
	var time := 0.0
	var wait := 0.0
	var at := Vector3.ZERO
	var way := Vector3.FORWARD
	var bank := 0.0

var crowd := Crowd.new()
var planes: Array[Craft] = []
var strips := {}
var dice := RandomNumberGenerator.new()
var shut := false          # nobody may use the runways
var reserved := false      # someone is about to board the jet (ride.gd), so nobody else sets out
var port := 0              # which island this is
var guests: Array = []     # planes on their way to or from the other island (link_plane.gd). They use the same runways
var asked := {}            # strip -> the guest that is ready to leave. The planes that live here let it go first


func fill(data: Dictionary, meshes: Dictionary) -> void:
	dice.seed = 21
	add_child(crowd)
	for title in data.strips:
		strips[title] = {"hold": track(data.strips[title].hold), "pace": data.strips[title].pace, "quiet": 0.0}
	var most := {}
	for n in data.planes.size():
		var info: Dictionary = data.planes[n]
		var plane := Craft.new()
		plane.title = info.title
		plane.strip = info.strip
		plane.stand = Vector3(info.stand[0], info.stand[2], -info.stand[1])
		plane.arrive = {"track": track(info.arrive.path), "land": info.arrive.land, "clear": info.arrive.clear}
		plane.depart = {"back": track(info.depart.back), "track": track(info.depart.path), "enter": info.depart.enter, "clear": info.depart.clear}
		plane.rest = info.rest
		_begin(plane, n)
		planes.append(plane)
		most[plane.title] = most.get(plane.title, 0) + 1
	for title in most:
		crowd.add_kind(title, meshes[title], most[title])


## Some start in the air and some on the ground, so there is something to see at once.
func _begin(plane: Craft, n: int) -> void:
	plane.wait = dice.randf_range(6.0, 30.0) + 14.0 * n
	if n % 2 == 0:
		plane.state = "hold"
		plane.time = strips[plane.strip].hold.times[-1] * fposmod(n * 0.31, 1.0)


static func track(flat: Array) -> Dictionary:
	var points := PackedVector3Array()
	var times := PackedFloat32Array()
	for p in flat:
		points.append(Vector3(p[0], p[2], -p[1]))
		times.append(p[3])
	return {"points": points, "times": times}


static func spot(line: Dictionary, time: float) -> Vector3:
	var i := clampi(line.times.bsearch(time) - 1, 0, line.points.size() - 2)
	var part: float = clampf((time - line.times[i]) / maxf(line.times[i + 1] - line.times[i], 0.001), 0.0, 1.0)
	return line.points[i].lerp(line.points[i + 1], part)


func move(delta: float) -> void:
	for title in strips:
		strips[title].quiet -= delta
	crowd.start()
	for plane in planes:
		_step(plane, delta)
		_draw(plane, delta)
	crowd.finish()


## Clears the runways for an event.
func hold_all(on: bool) -> void:
	shut = on
	for strip in strips if on else []:
		make_way(strip)


## For someone who can't wait: whoever is landing goes round again, whoever is taxiing goes back to the stand.
func make_way(strip: String) -> void:
	for plane in planes.filter(func(one): return one.strip == strip):
		if plane.state == "arrive" and plane.time < plane.arrive.clear:
			_go(plane, "hold")
		elif plane.state == "back" or plane.state == "depart" and plane.time < plane.depart.clear:
			_go(plane, "rest")


## When each aircraft on its way in will land and be off the runway again, in seconds from now.
func _arrivals(strip: String, but = null) -> Array:
	var out: Array = []
	for plane in planes:
		if plane.strip == strip and plane.state == "arrive" and plane.time < plane.arrive.clear:
			out.append(Vector2(plane.arrive.land - plane.time, plane.arrive.clear - plane.time))
	for guest in guests:
		if guest != but:
			out.append(guest.due(port, strip))
	return out


## Seconds until the runway is wanted by an aircraft already on its way in; large when none is.
func _inbound(strip: String) -> float:
	var soonest := 1.0e6
	for one: Vector2 in _arrivals(strip):
		soonest = minf(soonest, one.x)
	return soonest


## Whether an aircraft that would land and clear the runway after so many seconds would be in anyone's way.
func free_to_land(strip: String, land: float, clear: float, who = null) -> bool:
	if shut or who == null and asked.has(strip):
		return false
	var close := func(one: Vector2): return land < one.y + 8.0 and one.x < clear + 8.0
	return not _arrivals(strip, who).any(close) and _last_out(strip) < land - 10.0


## Seconds until everyone who is setting out has left the runway.
func _last_out(strip: String) -> float:
	var longest := 0.0
	for plane in planes:
		if plane.strip == strip:
			longest = maxf(longest, _still_to_go(plane))
	for guest in guests:
		longest = maxf(longest, guest.leaving(port, strip))
	return longest


## Whether one that needs so many seconds to be off the ground may set out.
func free_to_leave(strip: String, needs: float, who = null) -> bool:
	if who == null and (reserved or asked.has(strip)):
		return false
	return not shut and not _taxiing(strip) and _inbound(strip) > needs + 5.0


## True while someone is taxiing, in either direction.
func _taxiing(strip: String) -> bool:
	return guests.any(func(guest): return guest.rolling(port, strip)) or planes.any(func(plane): return plane.strip == strip and _rolling(plane))


func _rolling(plane: Craft) -> bool:
	match plane.state:
		"depart":
			return plane.time < plane.depart.clear
		"arrive":
			return plane.time >= plane.arrive.clear
	return plane.state == "back"


func _step(plane: Craft, delta: float) -> void:
	plane.time += delta
	if plane.state == "hold":
		_hold(plane)
	elif plane.state == "rest":
		_rest(plane)
	elif plane.time >= _length(plane):
		_go(plane, NEXT[plane.state])
		if plane.state == "rest":
			plane.wait = dice.randf_range(plane.rest[0], plane.rest[1])


## Round and round until the runway is free and it's time to come in.
func _hold(plane: Craft) -> void:
	var strip: Dictionary = strips[plane.strip]
	if plane.time < strip.hold.times[-1]:
		return
	plane.time -= strip.hold.times[-1]
	if strip.quiet <= 0.0 and free_to_land(plane.strip, plane.arrive.land, plane.arrive.clear):
		plane.state = "arrive"
		strip.quiet = strip.pace


## On its stand until it has waited long enough and nothing is on the taxiway or about to land.
func _rest(plane: Craft) -> void:
	if plane.time > plane.wait and free_to_leave(plane.strip, plane.depart.clear + plane.depart.back.times[-1]):
		_go(plane, "back")


## How long the stretch it is on takes.
func _length(plane: Craft) -> float:
	var on: Dictionary = {"arrive": plane.arrive.track, "back": plane.depart.back, "depart": plane.depart.track}[plane.state]
	return on.times[-1]


## Seconds until an aircraft that is leaving has cleared the runway; none if it isn't leaving.
func _still_to_go(plane: Craft) -> float:
	if plane.state == "back":
		return plane.depart.back.times[-1] - plane.time + plane.depart.clear
	return maxf(plane.depart.clear - plane.time, 0.0) if plane.state == "depart" else 0.0


func _go(plane: Craft, state: String) -> void:
	plane.state = state
	plane.time = 0.0


func _line(plane: Craft) -> Dictionary:
	match plane.state:
		"hold":
			return strips[plane.strip].hold
		"arrive":
			return plane.arrive.track
		"back":
			return plane.depart.back
		"depart":
			return plane.depart.track
	return {}


func _draw(plane: Craft, delta: float) -> void:
	if plane.state == "rest":
		plane.at = plane.stand
		plane.way = plane.way.lerp(Vector3.BACK, minf(delta, 1.0)).normalized() if plane.way.dot(Vector3.BACK) > -0.9 else Vector3.BACK
	else:
		_follow(plane, delta)
	var face := Basis.looking_at(plane.way) * Basis(Vector3.BACK, plane.bank)
	crowd.show_one(plane.title, Transform3D(face, plane.at))


func _follow(plane: Craft, delta: float) -> void:
	var line := _line(plane)
	plane.at = spot(line, plane.time)
	var ahead := spot(line, plane.time + 0.5) - spot(line, plane.time - 0.2)
	if ahead.length_squared() < 0.0004:
		return
	ahead = ahead.normalized()
	if plane.state == "back":
		plane.way = Vector3.BACK
		return
	var before := plane.way
	plane.way = plane.way.lerp(ahead, minf(delta * 4.0, 1.0)).normalized() if plane.way.dot(ahead) > -0.95 else ahead
	if plane.at.y > plane.stand.y + 6.0:
		var rate := before.cross(plane.way).y / maxf(delta, 0.001)
		plane.bank = lerpf(plane.bank, clampf(rate * 5.0, -0.55, 0.55), minf(delta * 2.0, 1.0))
	else:
		plane.bank = lerpf(plane.bank, 0.0, minf(delta * 3.0, 1.0))
