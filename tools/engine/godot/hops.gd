extends Node3D
## The seaplanes that fly to Isla Rosa. No runway to wait for: each just goes back and forth between its two docks
## by day, as long as the sea is calm.
##
## Like links.gd, this works in the first island's metres and sits wherever that island does.

const Crowd := preload("res://crowd.gd")
const LinkPlane := preload("res://link_plane.gd")
const HOURS := [6.4, 18.3]          # none leaves outside these
const REST := [40.0, 95.0]          # seconds at the dock
const TOO_ROUGH := 0.35

var planes: Array = []
var waits := {}          # plane -> how long it stays at the dock this time
var crowd := Crowd.new()
var dice := RandomNumberGenerator.new()


func fill(list: Array, meshes: Dictionary) -> void:
	dice.seed = 11
	add_child(crowd)
	for n in list.size():
		var plane := LinkPlane.new(list[n])
		plane.settle(n % 2)
		waits[plane] = 20.0 + 25.0 * n
		planes.append(plane)
		crowd.add_kind(plane.title, meshes[plane.title], 1)


func move(delta: float, hour: float, storm: float) -> void:
	crowd.start()
	for plane in planes:
		plane.time += delta
		if plane.state == "rest":
			if plane.time > waits[plane] and hour > HOURS[0] and hour < HOURS[1] and storm < TOO_ROUGH:
				plane.go("fly")
		elif plane.time >= LinkPlane.length(plane.trip().track):
			plane.settle(1 - plane.from)
			waits[plane] = dice.randf_range(REST[0], REST[1])
		plane.follow(delta)
		crowd.show_one(plane.title, plane.pose())
	crowd.finish()
