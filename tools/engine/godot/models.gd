extends Node
## Models from the folder beside the program, standing where our stand-ins were.
##
## A file named after a building, ky_34_house_01.glb, takes the place of every ky_34_house_01 on both islands. It is centred
## on the lot and stood on the ground, and if it isn't in metres it is sized to the stand-in. The mouse then sets it right,
## for every copy at once, and fits.json beside the files remembers that. Files from our own model shop (tools/models) are in
## metres and know where they stand, so those go straight to their places.

const ModelFile := preload("res://model_file.gd")
const Reader := preload("res://model_reader.gd")
const Swaps := preload("res://shop_swaps.gd")
const Where := preload("res://where.gd")
const LiveFile := preload("res://live_file.gd")
const Lanterns := preload("res://lanterns.gd")
const FITS := "fits.json"
const NEW := {"turn": 0.0, "tip": 0.0, "size": 0.0, "lift": 0.0, "east": 0.0, "south": 0.0, "plain": false}
const SETTLE := 0.4          # seconds after the last change before the walls follow and it is written down
const METRES := 2.2          # a file this many times too big or small for the lot isn't in metres
const WHEEL := {MOUSE_BUTTON_WHEEL_UP: 1.0, MOUSE_BUTTON_WHEEL_DOWN: -1.0, MOUSE_BUTTON_WHEEL_LEFT: 1.0, MOUSE_BUTTON_WHEEL_RIGHT: -1.0}
const DARK := Color(0.22, 0.26, 0.38)
const FAR := 90.0          # metres from a model's side to where its plain version takes over
const AFLOAT := 1.2          # lowest to stand when going to see one, metres above the sea

var world
var folder := ""
var reader := Reader.new()
var swaps := Swaps.new()          # models that go inside a mesh many things share
var lanterns := Lanterns.new()          # real light for the lamps nearest the viewer
var places := {}          # model name -> every stand-in of that name
var looks := {}          # stand-in -> which look of its model it was dealt, _b or _c (tools/engine/looks.py)
var lots := {}          # file name -> the stand-ins whose place it takes: a model's own, or those of one of its looks
var standing := {}          # model name -> {file, fit, copies}
var fits := {}
var troubles: Array[String] = []
var aimed := ""          # the model in the middle of the view
var copy: Node3D          # and which one of them
var gap := 0.0
var ours := false          # the stand-ins are showing again
var due := 0.0
var alive: Array = []          # the files of boats the player can own, for live_boats.gd
var stop := -1          # which copy M went to last


func fill(main) -> void:
	world = main
	folder = _folder()
	for n in world.islands.size():
		var dealt = Where.data(Where.FOLDERS[n], "looks.json") if FileAccess.file_exists("res://newer/%s_looks.json" % Where.FOLDERS[n]) else {}
		for node: MeshInstance3D in world.islands[n].find_children("*", "MeshInstance3D", true, false):
			var title := str(node.get_meta("extras", {}).get("model", "")).to_lower()
			if title:
				places.get_or_add(title, []).append(node)
				var spot: Vector3 = world.islands[n].global_transform.affine_inverse() * node.global_position
				looks[node] = dealt.get(title, {}).get("%d %d" % [floori(spot.x + 0.5), floori(0.5 - spot.z)], "")
	swaps.fill(world.islands)
	add_child(lanterns)


func _exit_tree() -> void:
	reader.stop()


func _folder() -> String:
	for word in OS.get_cmdline_user_args():
		if word.begins_with("--models="):
			return word.get_slice("=", 1)
	return OS.get_executable_path().get_base_dir().path_join("models")


## Reads the whole folder again, so a new file shows up without starting over.
func read() -> void:
	reader.stop()
	swaps.undo()
	for title in standing:
		for one in standing[title].copies:
			one.queue_free()
		_show(title, true)
	standing.clear()
	lanterns.clear()
	troubles.clear()
	aimed = ""
	ours = false
	lanterns.visible = true
	var old = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join(FITS))) if FileAccess.file_exists(folder.path_join(FITS)) else null
	fits = old if old is Dictionary else {}
	var files := _files()
	swaps.know(files.keys())
	_deal(files)
	reader.start(folder, alive + _worth_reading(files))


## Every model file in the folder by its name. The same name as .glb and as .gltf counts once.
func _files() -> Dictionary:
	var files := {}
	alive.clear()
	for file in DirAccess.get_files_at(folder) if DirAccess.dir_exists_absolute(folder) else PackedStringArray():
		if LiveFile.live(file):
			alive.append(file)
		elif file.get_extension().to_lower() in ["glb", "gltf"]:
			files.get_or_add(file.get_basename().to_lower(), file)
	return files


## Which file goes where. A place whose look isn't in the folder gets the model itself.
func _deal(files: Dictionary) -> void:
	lots.clear()
	for title in places:
		for lot in places[title]:
			var look: String = title + looks[lot]
			lots.get_or_add(look if files.has(look) else title, []).append(lot)


## The files that have somewhere to go, nearest first.
func _worth_reading(names: Dictionary) -> Array:
	var near := {}          # file -> how far off its nearest copy is
	for key in names:
		var file: String = names[key]
		if lots.has(key) or swaps.wanted(key):
			near[file] = lots.get(key, []).reduce(func(least, lot): return minf(least, lot.global_position.distance_to(world.player.position)), 1.0e9)
		elif not alive.any(func(one): return one.to_lower().begins_with(key + "_live")):
			troubles.append("nothing on the islands is called %s" % key)
	var files := near.keys()
	files.sort_custom(func(a, b): return near[a] < near[b])
	return files


## Puts up one file, now that it has been read.
func _stand(title: String, file: ModelFile) -> void:
	var key := title.get_basename().to_lower()
	if file == null:
		troubles.append("%s can't be read" % title)
		return
	for part in file.parts:
		world.day.remember(part[0])          # lamps, for the clock to switch on
	if file.exact:
		swaps.put(key, file.parts[0][0])
	if not lots.has(key):
		return
	var fit: Dictionary = NEW.merged(fits.get(key, {}), true)
	standing[key] = {"file": file, "fit": fit, "edge": _edge(file, fit.tip), "copies": lots[key].map(_copy.bind(key, file))}
	if fit.size <= 0.0:
		if file.exact:
			fit.size = 1.0
		else:
			_guess(key)
	_place(key)
	_walls(key)
	_light(key)
	_show(key, ours)
	_hang(key)


## A first guess: square with the lot, its long side along the lot's, and sized to it unless it's in metres already.
func _guess(title: String) -> void:
	var fit: Dictionary = standing[title].fit
	var lot: Vector3 = lots[title][0].mesh.get_aabb().size
	var has := Vector2.INF
	for turn in 90:
		var spread := _spread(standing[title].edge, turn)
		if spread.x * spread.y < has.x * has.y:
			has = spread
			fit.turn = float(turn)
	if (has.x - has.y) * (lot.x - lot.z) < 0.0:
		fit.turn += 90.0
	var ratio := maxf(maxf(has.x, has.y) / maxf(lot.x, lot.z), 0.000001)
	fit.size = 1.0 if ratio < METRES and ratio > 1.0 / METRES else 1.0 / ratio


## Its outline seen from above, in the file's own units.
func _edge(file: ModelFile, tip_over: float) -> PackedVector2Array:
	var flat := PackedVector2Array()
	for corner in Transform3D(Basis(Vector3.RIGHT, deg_to_rad(90.0 * tip_over)), Vector3.ZERO) * file.faces:
		flat.append(Vector2(corner.x, corner.z))
	return Geometry2D.convex_hull(flat)


## How far an outline reaches across and deep once it is turned.
static func _spread(edge: PackedVector2Array, turn: float) -> Vector2:
	var low := Vector2.INF
	var high := -Vector2.INF
	for point in Transform2D(-deg_to_rad(turn), Vector2.ZERO) * edge:
		low = low.min(point)
		high = high.max(point)
	return high - low


## A place for one copy to stand, turned the way the stand-in is.
func _copy(lot: MeshInstance3D, title: String, file: ModelFile) -> Node3D:
	var holder := Node3D.new()
	holder.transform = lot.transform
	holder.set_meta("extras", {"model": title, "yours": true})
	holder.add_child(_skin(file, lot.visibility_range_end))
	var body := StaticBody3D.new()
	body.add_child(CollisionShape3D.new())
	holder.add_child(body)
	lot.get_parent().add_child(holder)
	return holder


## What one sees of a copy: the model close by, its plain version from farther off, and one mesh for the shadow of both.
func _skin(file: ModelFile, until: float) -> Node3D:
	var skin := Node3D.new()
	var change := FAR + file.box.size.length() * 0.5
	var two := file.distant != null and (until <= 0.0 or until > change)
	var near := change if two else until
	for part in file.parts:
		skin.add_child(_piece(part[0], part[1], 0.0, near))
	if file.shade:
		for piece: MeshInstance3D in skin.get_children():
			piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		skin.add_child(_piece(file.shade, Transform3D(), 0.0, near))
		skin.get_child(-1).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	if two:
		skin.add_child(_piece(file.distant, Transform3D(), change, until))
		for piece: MeshInstance3D in skin.get_children():
			piece.custom_aabb = file.box          # distances are measured from the middle of this, so the two never show or hide together
	return skin


## One mesh of a copy, seen between two distances.
static func _piece(mesh: Mesh, at: Transform3D, from: float, until: float) -> MeshInstance3D:
	var piece := MeshInstance3D.new()
	piece.mesh = mesh
	piece.transform = at
	piece.visibility_range_begin = from
	piece.visibility_range_end = until
	return piece


## From the file's own numbers to metres on the lot.
func _setting(title: String) -> Transform3D:
	var fit: Dictionary = standing[title].fit
	var tip := Basis(Vector3.RIGHT, deg_to_rad(90.0 * fit.tip))
	if standing[title].file.exact:
		return Transform3D(Basis(Vector3.UP, deg_to_rad(fit.turn)).scaled(Vector3.ONE * fit.size) * tip, Vector3(fit.east, fit.lift, fit.south))
	var lying: AABB = Transform3D(tip, Vector3.ZERO) * standing[title].file.box
	var foot := Vector3(lying.get_center().x, lying.position.y, lying.get_center().z)
	var middle: Vector3 = lots[title][0].mesh.get_aabb().get_center()
	var way := Basis(Vector3.UP, deg_to_rad(fit.turn)).scaled(Vector3.ONE * fit.size)
	return Transform3D(way, Vector3(middle.x + fit.east, fit.lift, middle.z + fit.south)) * Transform3D(tip, -foot)


func _place(title: String) -> void:
	var setting := _setting(title)
	for one in standing[title].copies:
		one.get_child(0).transform = setting


func _walls(title: String) -> void:
	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision = true
	shape.set_faces(_setting(title) * (standing[title].file.faces as PackedVector3Array))
	for one in standing[title].copies:
		one.get_child(1).get_child(0).shape = shape


## Real light for its lamps, wherever a copy stands.
func _hang(title: String) -> void:
	for one in standing[title].copies:
		lanterns.hang(standing[title].file.lamps, one.global_transform * one.get_child(0).transform)


## Lit by our sun, or shown exactly as its pictures are, for scans that have the game's own light in them.
func _light(title: String) -> void:
	for paint: BaseMaterial3D in standing[title].file.paints:
		paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED if standing[title].fit.plain else BaseMaterial3D.SHADING_MODE_PER_PIXEL
		paint.albedo_color = Color.WHITE if standing[title].fit.plain else standing[title].file.tints[paint]


## Shows our stand-ins of a name, or the models that took their place.
func _show(title: String, stand_in: bool) -> void:
	for lot: MeshInstance3D in lots[title]:
		lot.visible = stand_in
		for child in lot.get_children():
			if child is StaticBody3D:
				child.collision_layer = 1 if stand_in else 0
	for one in standing[title].copies:
		one.visible = not stand_in
		one.get_child(1).collision_layer = 0 if stand_in else 1


## Which model the viewer is looking at. It stays the same while it is being dragged.
func look() -> void:
	if aimed and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		return
	var seen: Dictionary = world.player.aim()
	aimed = seen.model if seen.has("yours") else ""
	copy = seen.thing if aimed else null
	gap = seen.get("gap", 0.0)


func move(delta: float) -> void:
	lanterns.move(delta, world.player.position, world.day.night)
	_take_one()
	for title in standing:
		if standing[title].fit.plain:
			for paint: BaseMaterial3D in standing[title].file.paints:
				paint.albedo_color = Color.WHITE.lerp(DARK, world.day.night)
	if due > 0.0:
		due -= delta
		if due <= 0.0:
			_settle()


## The next file that has been read, if there is one.
func _take_one() -> void:
	var one := reader.take()
	if not one:
		return
	if LiveFile.live(one[0]):
		world.boats.launch(one[0], one[1])
	else:
		_stand(one[0], one[1])
	if reader.left == 0 and reader.shop.missing:
		troubles.append("there is no %s" % ", no ".join(reader.shop.missing))


## The mouse has let go: the walls and the lamps follow, and it is written down.
func _settle() -> void:
	lanterns.clear()
	for title in standing:
		_hang(title)
		if fits.get(title) != standing[title].fit:
			fits[title] = standing[title].fit.duplicate()
			_walls(title)
	_save()


func _save() -> void:
	var file := FileAccess.open(folder.path_join(FITS), FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify(fits, "  "))


func _input(event: InputEvent) -> void:
	if aimed and not ours and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and _hands_on(event):
		get_viewport().set_input_as_handled()


## Whether the mouse did something to the model in view.
func _hands_on(event: InputEvent) -> bool:
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_RIGHT:
		_slide(event.relative)
	elif event is InputEventMouseButton and event.pressed and WHEEL.has(event.button_index):
		_wheel(WHEEL[event.button_index], event)
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_MIDDLE:
		standing[aimed].fit.turn = fposmod(standing[aimed].fit.turn + 90.0, 360.0)
	else:
		return false
	_changed()
	return true


func _changed() -> void:
	due = SETTLE
	_place(aimed)


## The wheel turns it five degrees a click, or one with Shift. With Ctrl it changes the size, with Alt the height.
func _wheel(by: float, event: InputEventMouseButton) -> void:
	var fit: Dictionary = standing[aimed].fit
	if event.ctrl_pressed:
		fit.size *= pow(1.02, by)
	elif event.alt_pressed:
		fit.lift += 0.05 * by
	else:
		fit.turn = fposmod(fit.turn + by * (1.0 if event.shift_pressed else 5.0), 360.0)


## Along the ground, the way the mouse goes as the viewer sees it.
func _slide(by: Vector2) -> void:
	var way: Vector3 = world.player.global_basis * Vector3(by.x, 0.0, by.y) * maxf(gap, 4.0) * 0.0011
	var local: Vector3 = copy.global_basis.inverse() * way
	standing[aimed].fit.east += local.x
	standing[aimed].fit.south += local.z


## R: lays it on its next side, for files whose up is somewhere else, and guesses again.
func tip() -> void:
	if aimed:
		var one: Dictionary = standing[aimed]
		one.fit.tip = fposmod(one.fit.tip + 1.0, 4.0)
		one.edge = _edge(one.file, one.fit.tip)
		_guess(aimed)
		_changed()


## U: our light or its own.
func own_light() -> void:
	if aimed:
		standing[aimed].fit.plain = not standing[aimed].fit.plain
		_light(aimed)
		_changed()


## N: the stand-ins and back, to compare.
func swap() -> void:
	ours = not ours
	lanterns.visible = not ours
	swaps.show(ours)
	for title in standing:
		_show(title, ours)


## M: to the street in front of the next one on this island, or over the water beside a boat. Only of one name, if given.
func visit(only := "") -> void:
	var here: Array = []
	for title in standing.keys().filter(func(name): return only in ["", name]):
		here.append_array(standing[title].copies.filter(func(one): return world.here.is_ancestor_of(one)).map(func(one): return [title, one]))
	if here.is_empty():
		return
	stop = (stop + 1) % here.size()
	var size := _size(here[stop][0])
	var foot: Vector3 = here[stop][1].global_position
	var at: Vector3 = foot - here[stop][1].global_basis.z * (maxf(size.x, size.z) * 0.9 + 6.0)
	var ray := PhysicsRayQueryParameters3D.create(at + Vector3.UP * 4.0, at + Vector3.DOWN * 6.0, 1, [world.player.get_rid()])
	var hit: Dictionary = world.player.get_world_3d().direct_space_state.intersect_ray(ray)
	at = hit.get("position", at) + Vector3.UP * 0.2
	if at.y < AFLOAT:
		at.y = AFLOAT
		world.player.flying = true
	world.player.put(at, Vector3(foot.x, maxf(at.y, foot.y) + size.y * 0.5 - 1.7, foot.z))


## How big it stands: across, up and deep.
func _size(title: String) -> Vector3:
	var fit: Dictionary = standing[title].fit
	var flat := _spread(standing[title].edge, fit.turn)
	var tall: float = (Transform3D(Basis(Vector3.RIGHT, deg_to_rad(90.0 * fit.tip)), Vector3.ZERO) * (standing[title].file.box as AABB)).size.y
	return Vector3(flat.x, tall, flat.y) * float(fit.size)


## What to say while files are still being read, and afterwards about those that gave trouble.
func news() -> String:
	if reader.left > 0:
		return "Putting up the models, %d to go" % reader.left
	return "In the models folder, %s" % ", and ".join(troubles) if troubles else ""


func words() -> String:
	var size := _size(aimed)
	return "%s.glb, in %d places: %.1f x %.1f m, %.1f m tall, %s triangles\nMiddle button turns it a quarter, wheel a little, Ctrl+wheel sizes it, Alt+wheel lifts it, right button slides it\nU %s, R tips it over, N shows ours, M goes to the next one, F5 reads the folder again" % [
			aimed, standing[aimed].copies.size(), size.x, size.z, size.y, _count(standing[aimed].file.triangles),
			"goes back to our light" if standing[aimed].fit.plain else "shows it in its own light"]


static func _count(n: int) -> String:
	return "%.1f million" % (n / 1.0e6) if n >= 1000000 else "%d thousand" % roundi(n / 1000.0) if n >= 10000 else str(n)
