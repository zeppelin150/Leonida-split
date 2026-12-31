extends Node3D
## Places for sale: signs, doors that open once you own them, the goods lift and the room under the warehouse.
##
## The money is for trying things out. In the game this goes through the property system in src/leonida.

const SAVED := "user://owned.json"
const CLOSE := 4.5
const START_CASH := 2000000.0

var info: Dictionary
var player: CharacterBody3D
var cash := START_CASH
var mine := {}            # key -> true
var doors := {}           # key -> the panels that shut it
var boards := {}          # key -> Label3D on the sign
var lamps: Array[OmniLight3D] = []
var prompt := ""
var act := Callable()


func fill(data: Dictionary, who: CharacterBody3D) -> void:
	info = data
	player = who
	_load()
	for place in info.places:
		_sign(place)
		for at in place.lamps:
			_lamp(at, Color(1.0, 0.86, 0.66), 11.0)
		_show(place)
	for at in info.rooms:
		_lamp(at, Color(1.0, 0.62, 0.92), 12.0)


func spot(at: Array) -> Vector3:
	return Vector3(at[0], at[2], -at[1])


func _load() -> void:
	if FileAccess.file_exists(SAVED):
		var old = JSON.parse_string(FileAccess.get_file_as_string(SAVED))
		if old is Dictionary:
			mine = old.get("mine", {})
			cash = old.get("cash", START_CASH)


func _save() -> void:
	var file := FileAccess.open(SAVED, FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify({"mine": mine, "cash": cash}))


func _sign(place: Dictionary) -> void:
	var post := MeshInstance3D.new()
	var board := BoxMesh.new()
	board.size = Vector3(1.5, 0.9, 0.06)
	post.mesh = board
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.93, 0.92, 0.88)
	post.material_override = paint
	post.position = spot(place.sign) + Vector3.UP * 1.35
	post.rotation.y = PI - deg_to_rad(place.heading)
	var leg := MeshInstance3D.new()
	var stick := BoxMesh.new()
	stick.size = Vector3(0.08, 0.95, 0.05)
	leg.mesh = stick
	leg.position.y = -0.92
	leg.material_override = paint
	post.add_child(leg)
	var words := Label3D.new()
	words.pixel_size = 0.0042
	words.font_size = 40
	words.outline_size = 0
	words.modulate = Color(0.10, 0.16, 0.20)
	words.position.z = 0.035
	post.add_child(words)
	add_child(post)
	boards[place.key] = words


func _lamp(at: Array, colour: Color, reach: float) -> void:
	var light := OmniLight3D.new()
	light.light_color = colour
	light.omni_range = reach
	light.light_energy = 2.2
	light.position = spot(at)
	light.visible = false
	add_child(light)
	lamps.append(light)


## Shuts or opens a place and rewrites its sign.
func _show(place: Dictionary) -> void:
	var owned := mine.has(place.key)
	boards[place.key].text = "%s\n%s" % [place.name, "PRIVATE" if owned else "FOR SALE\n%s" % money(place.price)]
	for panel in doors.get(place.key, []):
		panel.queue_free()
	doors[place.key] = []
	if not owned:
		for door in place.doors:
			doors[place.key].append(_panel(place, door))


func _panel(place: Dictionary, door: Dictionary) -> StaticBody3D:
	var size := Vector3(door.wide + 0.1, door.tall + 0.05, 0.12)
	var body := StaticBody3D.new()
	var form := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	form.shape = box
	body.add_child(form)
	var skin := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	skin.mesh = mesh
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.42, 0.46, 0.48) if door.wide > 3.0 else Color(0.16, 0.24, 0.26)
	skin.material_override = paint
	body.add_child(skin)
	body.position = spot(door.at) + Vector3.UP * door.tall * 0.5
	body.rotation.y = -deg_to_rad(place.heading)
	add_child(body)
	return body


static func money(amount: float) -> String:
	var digits := str(int(amount))
	var out := ""
	for i in digits.length():
		out += digits[i]
		var left := digits.length() - 1 - i
		if left > 0 and left % 3 == 0:
			out += ","
	return "$" + out


## Whether a point is in a room below sea level that has no water in it.
func dry(at: Vector3) -> bool:
	for room in info.dry:
		var middle := spot(room.at)
		if at.y > middle.y - 1.0 and at.y < room.top and Vector2(at.x - middle.x, at.z - middle.z).length() < room.reach:
			return true
	return false


func move(night: float) -> void:
	var eye: Vector3 = player.camera.global_position
	var below := dry(eye)
	player.dry = below
	for lamp in lamps:
		lamp.visible = lamp.position.distance_squared_to(eye) < 3600.0
		lamp.light_energy = 2.2 if below else 0.5 + 1.6 * night
	_look_round()


func _look_round() -> void:
	prompt = ""
	act = Callable()
	var here := player.position
	for place in info.places:
		if here.distance_to(spot(place.sign)) < CLOSE or (not mine.has(place.key) and _at_door(place, here)):
			_offer(place)
	for link in info.links:
		if not mine.has(link.needs):
			continue
		if here.distance_to(spot(link.top)) < 2.2:
			_ride("E: take the lift down to %s" % link.label, link.bottom)
		elif here.distance_to(spot(link.bottom)) < 2.2:
			_ride("E: take the lift up to %s" % link.back, link.top)


func _at_door(place: Dictionary, here: Vector3) -> bool:
	for door in place.doors:
		if here.distance_to(spot(door.at)) < CLOSE:
			return true
	return false


func _offer(place: Dictionary) -> void:
	var terms := "makes %s a day, costs %s to run" % [money(place.income), money(place.upkeep)] if place.income > 0 else "costs %s a day to run" % money(place.upkeep)
	if mine.has(place.key):
		prompt = "%s is yours. E sells it for %s" % [place.name, money(place.price)]
	elif cash >= place.price:
		prompt = "E: buy %s for %s (%s). You have %s" % [place.name, money(place.price), terms, money(cash)]
	else:
		prompt = "%s is %s. You have %s" % [place.name, money(place.price), money(cash)]
		return
	act = _trade.bind(place)


func _trade(place: Dictionary) -> void:
	if mine.has(place.key):
		mine.erase(place.key)
		cash += place.price
	else:
		mine[place.key] = true
		cash -= place.price
	_show(place)
	_save()


func _ride(words: String, to: Array) -> void:
	prompt = words
	act = func(): player.put(spot(to), spot(to) + player.global_basis * Vector3.FORWARD)


func use() -> void:
	if act.is_valid():
		act.call()
