extends RefCounted
## How deep the water is, out of the ground maps of both islands and of the game's own map.

const OPEN := -40.0          # where no map reaches
const LEONIDA := 4.0          # metres between two heights of the game's own map

var world
var fields: Array = []          # {island, at, size, samples, picture, heights}: a later one lies on top of an earlier one


func _init(main) -> void:
	world = main
	for island in main.islands:
		for field: Dictionary in island.grass.fields:
			fields.append({"island": island, "at": field.at, "size": field.size, "samples": field.samples, "picture": field.heights, "heights": field.heights.get_image()})


## The height of the ground at a place in the world, below zero where there is water over it.
func ground(at: Vector3) -> float:
	for n in range(fields.size() - 1, -1, -1):
		var field: Dictionary = fields[n]
		var off := Vector2(at.x - field.island.position.x, at.z - field.island.position.z) - (field.at as Vector2)
		var share := off / (field.size as Vector2) + Vector2(0.5, 0.5)
		if share.x >= 0.0 and share.y >= 0.0 and share.x <= 1.0 and share.y <= 1.0:
			return _read(field, share)
	return _real(at)


## Between the four heights round it.
func _read(field: Dictionary, share: Vector2) -> float:
	var spot := share * ((field.samples as Vector2) - Vector2.ONE)
	var low := Vector2i(mini(int(spot.x), int(field.samples.x) - 2), mini(int(spot.y), int(field.samples.y) - 2))
	var part := spot - Vector2(low)
	var heights: Image = field.heights
	var north := lerpf(heights.get_pixel(low.x, low.y).r, heights.get_pixel(low.x + 1, low.y).r, part.x)
	var south := lerpf(heights.get_pixel(low.x, low.y + 1).r, heights.get_pixel(low.x + 1, low.y + 1).r, part.x)
	return lerpf(north, south, part.y)


func _real(at: Vector3) -> float:
	if not world.real.filled:
		return OPEN
	var off: Vector3 = at - world.real.position
	return maxf(world.real.ground.corner(roundi((off.x - world.real.info.west) / LEONIDA), roundi((-off.z - world.real.info.south) / LEONIDA)), OPEN)
