extends RefCounted
## How a boat moves: thrust against drag, a rudder that needs speed, a hull that lifts or pushes its wave, and what stops her.

const KNOT := 0.5144
const TOUCH := 0.05          # metres of water under the keel at which she is aground

var long := 10.0
var beam := 3.0
var draught := 0.8
var planing := false
var top := 8.0          # metres a second
var pull := 0.5          # what full thrust does to her at rest, metres a second squared
var at := Vector3.ZERO
var yaw := 0.0
var ahead := 0.0          # metres a second through the water
var aside := 0.0          # to starboard
var turning := 0.0          # radians a second to starboard
var bow := 0.0          # how far the bow is up, radians
var lean := 0.0          # to starboard
var lift := 0.0
var clock := 0.0
var aground := false
var under := 9.0          # water under the keel
var knocked := 0.0          # how hard she has just hit something, metres a second
var rim := PackedVector2Array()          # round her at the waterline: to starboard and aft
var hull := ConvexPolygonShape3D.new()


func _init(rig: Dictionary) -> void:
	long = rig.water.length
	beam = rig.water.beam
	draught = rig.water.draught
	planing = rig.drive.kind == "planing"
	top = float(rig.drive.top_knots) * KNOT
	pull = 1.55 if planing else 0.5
	var corners := PackedVector3Array()
	for p: Array in rig.water.outline:
		rim.append(Vector2(p[0], p[2]))
		corners.append_array([Vector3(p[0], -0.25, p[2]), Vector3(p[0], 0.85, p[2])])
	hull.points = corners
	clock = randf() * 60.0


## The share of full thrust that holds her at a share of her top speed. A planing hull has to climb over its own bow wave first.
func drag(x: float) -> float:
	if planing:
		return 0.55 * x + 0.45 * x * x + 0.38 * x * exp(-pow((x - 0.36) / 0.13, 2.0))
	return 0.05 * x + 0.95 * x * x * (0.4 + 0.6 * x * x * x)


## What her engines must give for that, in kilowatts.
func kilowatts(tonnes: float) -> float:
	return tonnes * pull * top / 0.55


func heading() -> float:
	return fposmod(-rad_to_deg(yaw), 360.0)


func knots() -> float:
	return Vector2(ahead, aside).length() / KNOT


func way() -> Vector3:
	return Vector3(-sin(yaw), 0, -cos(yaw))


func right() -> Vector3:
	return Vector3(cos(yaw), 0, -sin(yaw))


func pose() -> Transform3D:
	return Transform3D(Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, bow) * Basis(Vector3.BACK, -lean), at + Vector3.UP * lift)


## pushes: the share of full thrust on each shaft, port first. wheel: -1 to 1, to starboard. nudge: the joystick, to starboard and ahead.
func move(delta: float, pushes: Array, wheel: float, nudge: Vector2, held: bool) -> void:
	var push: float = pushes.reduce(func(sum, one): return sum + one, 0.0) / pushes.size()
	var was := ahead
	ahead += (push + nudge.y * 0.05) * pull * delta
	ahead -= signf(ahead) * minf(drag(absf(ahead) / top) * pull * delta, absf(ahead))
	if absf(push) < 0.002 and nudge == Vector2.ZERO:
		ahead = move_toward(ahead, 0.0, 0.03 * delta)
	if held:          # she lies to her anchor
		ahead = move_toward(ahead, 0.0, 1.2 * delta)
	var round := long * (3.0 if planing else 2.2) + absf(ahead) * (5.0 if planing else 2.0)
	var twist := float(pushes[0] - pushes[1]) * 0.5 if pushes.size() == 2 else 0.0
	var want := wheel * (ahead / round + 0.5 * maxf(push, 0.0) / (1.0 + absf(ahead))) + twist * 0.35 / (1.0 + absf(ahead) * 0.4)
	turning = lerpf(turning, want, 1.0 - exp(-delta / (0.5 + long * 0.05)))
	aside = lerpf(aside, nudge.x * 0.7 - turning * ahead * 0.55, 1.0 - exp(-delta * 0.9))
	yaw = wrapf(yaw - turning * delta, -PI, PI)
	at += (way() * ahead + right() * aside) * delta
	_sit(delta, (ahead - was) / maxf(delta, 0.0001))


## How she lies in the water at her speed.
func _sit(delta: float, gain: float) -> void:
	var x := clampf(absf(ahead) / top, 0.0, 1.0)
	var rise := 0.0
	var trim := clampf(gain, -1.0, 1.5) * 0.9
	if planing:
		trim += 4.6 * exp(-pow((x - 0.40) / 0.17, 2.0)) + 1.7 * smoothstep(0.5, 0.9, x)
		rise = 0.30 * smoothstep(0.35, 0.85, x)
	else:
		trim += 1.5 * x * x
		rise = -0.06 * x * x
	var heel := clampf(turning * ahead / 9.81 * (1.25 if planing else 0.5), -0.24, 0.24)
	bow = lerpf(bow, deg_to_rad(trim), 1.0 - exp(-delta * 1.1))
	lean = lerpf(lean, heel, 1.0 - exp(-delta * 1.4))
	lift = lerpf(lift, rise, 1.0 - exp(-delta * 1.1))


## The sea under her: small and slow for a big boat in fair weather.
func rock(delta: float, storm: float) -> Transform3D:
	clock += delta
	var size := (1.0 + storm * 4.0) * clampf(13.0 / long, 0.5, 1.2)
	var roll := 0.010 * size * (sin(clock * 0.93) + 0.5 * sin(clock * 1.51 + 2.0))
	var nod := 0.006 * size * (sin(clock * 0.71 + 1.0) + 0.5 * sin(clock * 1.17))
	var heave := 0.022 * size * sin(clock * 0.83 + 0.7)
	var still := pose()
	return Transform3D(still.basis * Basis(Vector3.RIGHT, nod) * Basis(Vector3.BACK, roll), still.origin + Vector3.UP * heave)


## Keeps her off the bottom and out of quays and other boats. from: where she was a moment ago.
func stopped_by(depth, space: PhysicsDirectSpaceState3D, mine: Array[RID], from: Vector3, turned: float) -> void:
	knocked = 0.0
	_bottom(depth, from, turned)
	_walls(space, mine)


func _bottom(depth, from: Vector3, turned: float) -> void:
	under = _clearance(depth, at, yaw)
	var before := _clearance(depth, from, turned)
	var touches := under < TOUCH
	if touches and under < before - 0.0005:
		if not aground:
			knocked = Vector2(ahead, aside).length()
		at = from
		yaw = turned
		under = before
		ahead *= 0.2
		aside = 0.0
		turning = 0.0
	aground = touches


func _clearance(depth, where: Vector3, turned: float) -> float:
	var least := 99.0
	var stand := Transform3D(Basis(Vector3.UP, turned), where)
	for n in range(0, rim.size(), maxi(rim.size() / 12, 1)):
		var deep := draught * (0.55 if rim[n].y < -long * 0.3 else 1.0)          # the bow draws less
		least = minf(least, -depth.ground(stand * Vector3(rim[n].x * 0.8, 0.0, rim[n].y * 0.94)) - deep)
	return maxf(minf(least, -depth.ground(where) - draught), -9.0)


func _walls(space: PhysicsDirectSpaceState3D, mine: Array[RID]) -> void:
	var ask := PhysicsShapeQueryParameters3D.new()
	ask.shape = hull
	ask.transform = Transform3D(Basis(Vector3.UP, yaw), at)
	ask.collision_mask = 1
	ask.exclude = mine
	var found := space.collide_shape(ask, 16)
	var push := Vector3.ZERO
	var where := Vector3.ZERO
	for n in range(0, found.size(), 2):
		var gap: Vector3 = found[n + 1] - found[n]
		gap.y = 0.0
		if gap.dot(at - found[n]) < 0.0:
			gap = -gap
		where += found[n] * 2.0 / found.size()
		if gap.length() > push.length():
			push = gap
	if push.length() < 0.0005:
		return
	var out := push.normalized()
	at += out * minf(push.length(), 0.25)
	yaw += clampf((where - at).cross(out).y * push.length() * 0.01, -0.01, 0.01)
	var speed := way() * ahead + right() * aside
	var into := -speed.dot(out)
	if into > 0.0:
		knocked = maxf(knocked, into)
		speed += out * into * 1.1
		ahead = speed.dot(way()) * 0.985
		aside = speed.dot(right())
		turning *= 0.9
