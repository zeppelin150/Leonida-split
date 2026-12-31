extends RefCounted
## Where the game's own copy of a building stands in Leonida. L takes the viewer from one of our stand-ins to it, and back.

const Where := preload("res://where.gd")

var world
var known: Dictionary = {}          # model name -> east, north, ground, bearing of its front, frontage, depth, height, place
var left := {}          # where the viewer was before


func fill(main) -> void:
	world = main
	known = Where.shared("originals.json")


## What to add to the words about a stand-in: how big the real one is, and where.
func words(title: Variant) -> String:
	if not known.has(title):
		return ""
	var it: Array = known[title]
	var way := ". L goes to the real one, in %s" % it[7] if world.real.filled else ""
	return ", %.1f x %.1f m and %.1f m high in the game%s" % [it[4], it[5], it[6], way]


func go() -> void:
	if world.at_real:
		_back()
		return
	var title: Variant = world.player.aim().get("model", "")
	if world.real.filled and known.has(title):
		left = {"on": world.here, "at": world.player.position, "turn": world.player.rotation.y, "tilt": world.player.camera.rotation.x, "flying": world.player.flying}
		_visit(known[title])


## In the air, far enough off to see all of it: in front if nothing is in the way, else from another side, else from above.
func _visit(it: Array) -> void:
	var off: float = it[5] * 0.5 + maxf(it[4], it[6] * 1.6) + 5.0
	var middle: Vector3 = world.real.position + world.spot(it[0], it[1], it[2] + it[6] * 0.5)
	var eye: Vector3 = middle + _way(it[3]) * off * 0.7 + Vector3.UP * (it[6] + off * 0.7)
	for turn in [0.0, 90.0, -90.0, 180.0]:
		var side: Vector3 = middle + _way(it[3] + turn) * off + Vector3.UP
		if _sees(side, middle, Vector2(it[4], it[5]).length() * 0.5 + 1.5):
			eye = side
			break
	world.player.flying = true
	world.player.put(eye - Vector3.UP * world.player.camera.position.y, middle - Vector3.UP * world.player.camera.position.y)


func _way(bearing: float) -> Vector3:
	return world.spot(sin(deg_to_rad(bearing)), cos(deg_to_rad(bearing)))


## Whether a building can be seen from a spot out in the open: the first thing in the way is part of it, and there's sky overhead.
func _sees(eye: Vector3, middle: Vector3, reach: float) -> bool:
	var room: PhysicsDirectSpaceState3D = world.player.get_world_3d().direct_space_state
	var ahead := room.intersect_ray(PhysicsRayQueryParameters3D.create(eye, middle, 1))
	var over := room.intersect_ray(PhysicsRayQueryParameters3D.create(eye, eye + Vector3.UP * 90.0, 1))
	return over.is_empty() and (ahead.is_empty() or ahead.position.distance_to(middle) < reach)


func _back() -> void:
	if left.is_empty():
		return
	world.at_real = false
	world.step_onto(left.on)
	world.player.put(left.at, left.at - Basis(Vector3.UP, left.turn).z)
	world.player.camera.rotation.x = left.tilt
	world.player.flying = left.flying
	left = {}
