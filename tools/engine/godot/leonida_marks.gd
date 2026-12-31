extends Node3D
## Names over the towns, the bridge our highway still needs, and the edge of the game's hidden film set. Seen from the air only.

const REACH := {"city": 40.0, "town": 11.0, "island": 6.0, "suburb": 2.6, "neighbourhood": 1.3}          # how far off each kind of place shows its name, for each metre the viewer is up
const LEAST := 700.0          # and how far at least
const CLEAR := 90.0          # metres over the ground for a name
const DECK := 9.0
const ORANGE := Color(1.0, 0.55, 0.25)

var map          # leonida.gd
var names: Array = []          # [label, reach]


func fill(main) -> void:
	map = main
	for place in map.info.places:
		_name(place[1], Vector3(place[2], map.ground.height(place[2], -place[3]) + (330.0 if place[0] == "city" else CLEAR), -place[3]), REACH[place[0]])
	for island in map.world.islands:
		_name(island.info.name, Vector3(island.info.world[0], 160.0, -island.info.world[1]), 60.0, Color(1.0, 0.87, 0.47))
	_bridge()
	_film_set()


func _name(words: String, at: Vector3, reach: float, colour := Color.WHITE) -> void:
	var label := Label3D.new()
	label.text = words
	label.position = at
	label.modulate = colour
	label.outline_modulate = Color(0.0, 0.12, 0.16)
	label.font_size = 40
	label.outline_size = 12
	label.pixel_size = 0.0007
	label.fixed_size = true
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.no_depth_test = true
	add_child(label)
	names.append([label, reach])


## The higher the viewer is, the more names there are: low down only the ones close by, or they'd lie on top of each other along the horizon.
func move(eye: Vector3) -> void:
	for one in names:
		var gap: Vector3 = one[0].position - eye
		one[0].visible = Vector2(gap.x, gap.z).length() < LEAST + maxf(eye.y, 0.0) * one[1]


## A see-through deck from the end of our highway to the nearest land the game has.
func _bridge() -> void:
	var ends: Array = map.info.bridge
	var from := Vector3(ends[0][0], DECK, -ends[0][1])
	var to := Vector3(ends[1][0], DECK, -ends[1][1])
	var deck := BoxMesh.new()
	deck.size = Vector3(13.0, 1.4, from.distance_to(to))
	var node := MeshInstance3D.new()
	node.mesh = deck
	node.material_override = _ghost()
	add_child(node)
	node.look_at_from_position(global_position + (from + to) / 2.0, global_position + to)
	_name("Bridge to build, %.1f km" % (from.distance_to(to) / 1000.0), (from + to) / 2.0 + Vector3.UP * 40.0, 30.0, ORANGE)


## Low walls round the hills that the game keeps out at sea for its television shows.
func _film_set() -> void:
	var edge: Array = map.info.film_set
	var wide := Vector2(edge[1] - edge[0], edge[3] - edge[2])
	var middle := Vector3((edge[0] + edge[1]) / 2.0, 12.0, -(edge[2] + edge[3]) / 2.0)
	for side in [[Vector3(0, 0, wide.y / 2), Vector3(wide.x, 24, 4)], [Vector3(0, 0, -wide.y / 2), Vector3(wide.x, 24, 4)], [Vector3(wide.x / 2, 0, 0), Vector3(4, 24, wide.y)], [Vector3(-wide.x / 2, 0, 0), Vector3(4, 24, wide.y)]]:
		var wall := BoxMesh.new()
		wall.size = side[1]
		var node := MeshInstance3D.new()
		node.mesh = wall
		node.material_override = _ghost()
		node.position = middle + side[0]
		add_child(node)
	_name("The game's hidden film set", middle + Vector3.UP * 80.0, 14.0, ORANGE)


func _ghost() -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(ORANGE, 0.38)
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	return paint
