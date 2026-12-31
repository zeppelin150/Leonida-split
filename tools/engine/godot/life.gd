extends Node3D
## People and animals. Those that hold still are drawn like plants (see main.gd); this moves the rest.

const Crowd := preload("res://crowd.gd")
const NEAR := 320.0
const FAIR := ["beach", "sandbar", "diving", "workout", "boarding", "coffee"]          # who stays in when it rains

var meshes := {}
var lines: Array[PackedVector3Array] = []
var lengths: Array[PackedFloat32Array] = []
var centres := PackedVector3Array()
var close: Array[bool] = []
var walkers: Array = []
var crowd := Crowd.new()
var clock := 0.0
var look_again := 0.0
var groups := {}          # opening hours -> batches of people who hold still
var hours := {}
var cleared: Array = []          # [middle, reach]: streets emptied by an event


func fill(data: Dictionary, found: Dictionary) -> void:
	meshes = found
	add_child(crowd)
	for title in data.moving:
		_circles(title, data.moving[title])
	for flat in data.walk_lines:
		_line(flat)
	hours = data.hours
	for key in data.crowds:
		for title in data.crowds[key]:
			_standing(key.get_slice("-", 0), int(key.get_slice("-", 1)), title, data.crowds[key][title])
	walkers = data.walkers
	var most := {}
	for w in walkers:
		most[w[3]] = most.get(w[3], 0) + 1
	for title in most:
		crowd.add_kind(title, meshes[title], most[title], load("res://walk.gdshader"))


## People in one place, in batches by 200 m square, shown only in their hours.
func _standing(when: String, act: int, title: String, list: Array) -> void:
	var still := title.begins_with("person-sit") or title.begins_with("person-lie")
	var mesh := Crowd.dressed(meshes[title], load("res://walk.gdshader"), {"fixed_act": 9 if still else act})
	var cells := {}
	for i in range(0, list.size(), 5):
		var cell := Vector2i(floori(list[i] / 200.0), floori(list[i + 1] / 200.0))
		if not cells.has(cell):
			cells[cell] = []
		cells[cell].append(Transform3D(Basis(Vector3.UP, -deg_to_rad(list[i + 3])).scaled(Vector3.ONE * float(list[i + 4])), Vector3(list[i], list[i + 2], -list[i + 1])))
	for cell in cells:
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.mesh = mesh
		many.instance_count = cells[cell].size()
		var middle: Vector3 = cells[cell][0].origin
		for n in many.instance_count:
			many.set_instance_transform(n, cells[cell][n].translated(-middle))
		var node := MultiMeshInstance3D.new()
		node.multimesh = many
		node.position = middle
		node.visibility_range_end = 420.0
		add_child(node)
		if not groups.has(when):
			groups[when] = []
		groups[when].append(node)


static func open(span: Array, hour: float) -> bool:
	return hour >= span[0] and hour < span[1] if span[0] < span[1] else hour >= span[0] or hour < span[1]


## How busy the sidewalks are, from 0 to 1.
static func bustle(hour: float) -> float:
	return clampf(smoothstep(5.0, 9.0, hour) - 0.45 * smoothstep(20.0, 23.5, hour) + 0.55 * (1.0 - smoothstep(0.0, 2.5, hour)), 0.07, 1.0)


## Groups that go round, in batches by 400 m square.
func _circles(named: String, entry: Dictionary) -> void:
	var title := named.get_slice("@", 0)
	var when := named.get_slice("@", 1) if named.contains("@") else ""
	var mesh := Crowd.dressed(meshes[title], load("res://circle.gdshader"), {"motion": Vector2(entry.motion[0], entry.motion[1]), "leap": 1.0 if entry.leap else 0.0})
	var cells := {}
	var list: Array = entry.items
	for i in range(0, list.size(), 7):
		var cell := Vector2i(floori(list[i] / 400.0), floori(list[i + 1] / 400.0))
		if not cells.has(cell):
			cells[cell] = []
		cells[cell].append(i)
	for cell in cells:
		var node := _batch(title, mesh, list, cells[cell])
		if when != "":
			groups[when] = groups.get(when, []) + [node]


func _batch(title: String, mesh: Mesh, list: Array, picks: Array) -> MultiMeshInstance3D:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = mesh
	many.instance_count = picks.size()
	var middle := Vector3(list[picks[0]], list[picks[0] + 2], -list[picks[0] + 1])
	var box := AABB(Vector3.ZERO, Vector3.ZERO)
	for n in picks.size():
		var i: int = picks[n]
		var at := Vector3(list[i], list[i + 2], -list[i + 1]) - middle
		var reach := Vector3.ONE * (float(list[i + 3]) + 12.0)
		many.set_instance_transform(n, Transform3D(Basis().scaled(Vector3.ONE * float(list[i + 6])), at))
		many.set_instance_custom_data(n, Color(list[i + 3], list[i + 4], list[i + 5], 0))
		box = box.merge(AABB(at - reach, reach * 2.0))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.position = middle
	node.custom_aabb = box
	node.visibility_range_end = box.size.length() * 0.5 + _reach(title)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if middle.y > 0.5 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	return node


func _reach(title: String) -> float:
	var kind := title.get_slice("-", 1)
	if title.begins_with("air") or kind in ["valkyrie", "light_plane", "rescue_heli", "patrol_boat", "gofast", "boat", "jet_ski"]:
		return 1500.0
	return 420.0 if kind in ["diver", "dolphin", "manatee", "shark", "hammerhead", "eagle_ray", "sea_turtle"] else 170.0


func _line(flat: Array) -> void:
	var points := PackedVector3Array()
	var gone := PackedFloat32Array([0.0])
	for p in flat:
		points.append(Vector3(p[0], p[2], -p[1]))
		if points.size() > 1:
			gone.append(gone[-1] + points[-1].distance_to(points[-2]))
	lines.append(points)
	lengths.append(gone)
	centres.append(points[points.size() / 2])
	close.append(false)


## Walkers go up and down their stretch of sidewalk. Only those nearby are worked out.
func move(delta: float, eye: Vector3, hour: float, wet := 0.0) -> void:
	clock += delta
	look_again -= delta
	if look_again < 0.0:
		look_again = 0.4
		_look_round(eye, hour, wet)
	var busy := bustle(hour) * (1.0 - 0.6 * wet)
	crowd.start()
	for n in walkers.size():
		var w: Array = walkers[n]
		if close[w[0]] and _walking(n, w[5], busy, hour):
			_step(n, w)
	crowd.finish()


## People on ordinary sidewalks come and go with the bustle; the rest keep to their hours.
func _walking(n: int, when: String, busy: float, hour: float) -> bool:
	if when == "town":
		return fposmod(n * 0.618034, 1.0) < busy
	return when == "always" or open(hours[when], hour)


## Who is out at this hour and in this weather, and which stretches of sidewalk are near enough to matter.
func _look_round(eye: Vector3, hour: float, wet: float) -> void:
	for when in groups:
		var out: bool = open(hours[when], hour) and not (wet > 0.35 and when in FAIR)
		for node in groups[when]:
			node.visible = out and not emptied(node.position, 60.0)
	for i in lines.size():
		close[i] = centres[i].distance_to(eye) < NEAR + lengths[i][-1] * 0.5


func emptied(at: Vector3, spare: float) -> bool:
	for zone in cleared:
		if at.distance_to(zone[0]) < float(zone[1]) + spare:
			return true
	return false


func _step(n: int, w: Array) -> void:
	var points := lines[w[0]]
	var gone := lengths[w[0]]
	var whole := gone[-1]
	var s := fposmod(float(w[1]) * 2.0 * whole + clock * float(w[4]), 2.0 * whole)
	var back := s > whole
	if back:
		s = 2.0 * whole - s
	var i := clampi(gone.bsearch(s) - 1, 0, points.size() - 2)
	var part := (s - gone[i]) / maxf(gone[i + 1] - gone[i], 0.01)
	var way := points[i + 1] - points[i]
	way.y = 0.0
	way = way.normalized() * (-1.0 if back else 1.0)
	if way.length_squared() < 0.5:
		return
	var aside := Vector3(-way.z, 0, way.x) * (0.25 + (n % 5) * 0.09)
	if not cleared.is_empty() and emptied(points[i], 0.0):
		return
	crowd.show_one(w[3], Transform3D(Basis.looking_at(way), points[i].lerp(points[i + 1], part) + aside), Color(clock * float(w[4]) * 4.2 + n, 1, 0, 0))
