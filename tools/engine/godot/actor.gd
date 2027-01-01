extends RefCounted
## One person, vehicle, boat or thing in an event. Events tell it where to go; cast.gd moves and draws it.

const GRIP := {
	"run": Transform3D(Basis(Vector3(0.80, 0.30, 0.52), Vector3(-0.35, 0.94, 0.0), Vector3(-0.49, -0.18, 0.85)), Vector3(0.12, 1.12, -0.24)),
	"aim": Transform3D(Basis(), Vector3(0.07, 1.33, -0.40)),
	"kneel": Transform3D(Basis(), Vector3(0.07, 0.98, -0.40)),
	"rod": Transform3D(Basis(), Vector3(0.05, 0.98, -0.42)),
	"back": Transform3D(Basis(), Vector3(0.0, 1.22, 0.30)),
}
const LYING := 11

var title: String
var at := Vector3.ZERO
var yaw := 0.0
var pitch := 0.0
var roll := 0.0
var act := 0
var phase := 0.0
var seen := true
var size := 1.0
var person := false
var afloat := false
var held := ""            # what is in their hands
var pack := ""            # what is on their back
var host = null           # the actor this one rides on
var seat := Vector3.ZERO  # where on it, in its own metres
var line := PackedVector3Array()
var gone := PackedFloat32Array()
var s := 0.0
var v := 0.0
var top := 0.0
var gait := 1
var going := false
var stern := false        # moving backward
var then := 0             # what to do on arriving
var turn := 0.0           # turret, or anything else that turns on top
var falling := false
var sway := 0.0
var lift := 0.0           # how far the floor they are on lies above or below their line


func forward() -> Vector3:
	return Vector3(-sin(yaw), 0.0, -cos(yaw))


func right() -> Vector3:
	return Vector3(cos(yaw), 0.0, -sin(yaw))


## A spot in this actor's own metres: to its right, up, ahead.
func spot(across: float, up: float, ahead: float) -> Vector3:
	return place() * Vector3(across, up, -ahead)


func place() -> Transform3D:
	var turned := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch) * Basis(Vector3.BACK, roll)
	return Transform3D(turned.scaled(Vector3.ONE * size), at)


func face(there: Vector3) -> void:
	var way := there - at
	if Vector2(way.x, way.z).length() > 0.05:
		yaw = atan2(-way.x, -way.z)


## Sets off along a line of points, on foot (gait 1 walks, 2 runs, 14 swims, 21 crawls) or at the wheel.
func go(points: Array, speed: float, how := 1, after := 0) -> void:
	line = PackedVector3Array()
	gone = PackedFloat32Array([0.0])
	for p in points:
		var here: Vector3 = p if p is Vector3 else Vector3(p[0], p[2], -p[1])
		if line.size() and line[-1].distance_to(here) < 0.02:
			continue
		line.append(here)
		if line.size() > 1:
			gone.append(gone[-1] + line[-1].distance_to(line[-2]))
	s = 0.0
	top = speed
	gait = how
	then = after
	going = line.size() > 1
	stern = false
	if person:
		act = how


func stop() -> void:
	going = false
	v = 0.0
	if person:
		act = then


func left() -> float:
	return gone[-1] - s if going else 0.0


## Drops where they are. Way is where the blow came from.
func fall() -> void:
	if act == LYING:
		return
	going = false
	host = null
	act = LYING
	phase = 0.0
	falling = true


func along(where: float) -> Vector3:
	var i := clampi(gone.bsearch(where) - 1, 0, line.size() - 2)
	return line[i].lerp(line[i + 1], clampf((where - gone[i]) / maxf(gone[i + 1] - gone[i], 0.001), 0.0, 1.0))


func down() -> bool:
	return act == LYING
