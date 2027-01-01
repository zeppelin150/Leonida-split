extends Node3D
## One seafront with the kitbashed models on it, each design beside its other looks, to walk along and compare.
##
## It uses the walkthrough's own loader, light and player, and needs only the models folder beside the program.
## tools/engine/street.py lays out the lots, writes them into lots.json and makes the program.

const Player := preload("res://player.gd")
const Daytime := preload("res://daytime.gd")
const Models := preload("res://models.gd")
const NUMBERS := [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9]
const GROUND := 1.4          # metres above the sea
const KERB := 0.14
const START := 1.4          # hours after nine


## What the loader expects of an island: the meshes that many things on it share. Here there are none.
class Street extends Node3D:
	var kit := {}
	var meshes := {}


var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://lots.json"))
var keys := {}
var player := Player.new()
var day := Daytime.new()
var models := Models.new()
var here := Street.new()
var islands: Array = [here]
var env: Environment
var place_label: Label
var help: Label
var pictures := {}


func _ready() -> void:
	_hud()
	add_child(day)
	env = day.build()
	day.skip(START)
	day.posts = PackedVector3Array()
	_sea()
	add_child(here)
	add_child(player)
	add_child(models)
	_ground()
	_street()
	for lot: Dictionary in plan.lots:
		here.add_child(_stand_in(lot))
	models.fill(self)
	keys = {KEY_T: day.skip.bind(1.0), KEY_P: func(): day.held = not day.held, KEY_G: func(): env.sdfgi_enabled = not env.sdfgi_enabled,
			KEY_M: models.visit, KEY_N: models.swap, KEY_F5: models.read}
	for n in plan.views.size():
		keys[NUMBERS[n]] = _go.bind(n)
	_go(0)
	models.read()
	if Array(OS.get_cmdline_user_args()).any(func(word): return word.begins_with("--look=")):
		_pictures()


func _process(delta: float) -> void:
	day.move(delta, player.camera.global_position, [])
	models.move(delta)
	models.look()
	place_label.text = "\n".join([day.reading(), _named(models.aimed) if models.aimed else models.news()])


## sol_clapboard_cottage_03_b as people would say it, and how much is in it.
func _named(title: String) -> String:
	var look := "the first look" if title[-2] != "_" else "look %s" % title[-1].to_upper()
	return "%s, %s   (%s.glb, %s triangles)" % [_lot(title).get("called", title), look, title, Models._count(models.standing[title].file.triangles)]


func _lot(title: String) -> Dictionary:
	for lot: Dictionary in plan.lots:
		if lot.model == title:
			return lot
	return {}


func _unhandled_key_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and keys.has(event.physical_keycode):
		keys[event.physical_keycode].call()


func _go(n: int) -> void:
	var view: Dictionary = plan.views[n]
	player.flying = false
	player.put(Vector3(view.at[0], GROUND + 0.2, view.at[1]), Vector3(view.look[0], GROUND + 0.9, view.look[1]))


# the ground -------------------------------------------------------------------------------------------------------

## Land from one end of the lots to the other: lawn with a road on it, pavement on both sides, and the sea wall.
func _ground() -> void:
	var west: float = plan.west
	var east: float = plan.east
	var road: Array = plan.road          # north edge and south edge
	var wall: float = plan.wall
	_slab(Vector3(west - 30.0, -3.0, -220.0), Vector3(east + 30.0, GROUND, plan.walk), _paint("lawn", 2.0, Color(0.58, 0.62, 0.50)))
	_slab(Vector3(west - 30.0, -3.0, plan.walk), Vector3(east + 30.0, GROUND + 0.02, road[0] - 0.16), _paint("concrete", 2.5, Color(0.80, 0.78, 0.74)))
	_slab(Vector3(west - 30.0, -3.0, road[0]), Vector3(east + 30.0, GROUND - KERB, road[1]), _paint("grit", 1.6, Color(0.30, 0.30, 0.31)))
	_slab(Vector3(west - 30.0, -3.0, road[1] + 0.16), Vector3(east + 30.0, GROUND + 0.02, wall), _paint("paving", 2.0, Color(0.88, 0.84, 0.78)))
	for edge: float in [road[0] - 0.16, road[1]]:
		_slab(Vector3(west - 30.0, -3.0, edge), Vector3(east + 30.0, GROUND + 0.03, edge + 0.16), _paint("concrete", 2.5, Color(0.70, 0.69, 0.66)))
	_slab(Vector3(west - 30.0, -3.0, wall), Vector3(east + 30.0, GROUND + 0.10, wall + 0.6), _paint("concrete", 2.5, Color(0.86, 0.84, 0.80)))


## The line down the middle of the road, and lamps along the sea wall.
func _street() -> void:
	var middle: float = (plan.road[0] + plan.road[1]) * 0.5
	var yellow := StandardMaterial3D.new()
	yellow.albedo_color = Color(0.72, 0.55, 0.16)
	yellow.roughness = 0.9
	var bulb := StandardMaterial3D.new()
	bulb.resource_name = "lamp"
	bulb.albedo_color = Color(0.95, 0.93, 0.86)
	var iron := StandardMaterial3D.new()
	iron.albedo_color = Color(0.11, 0.16, 0.16)
	iron.roughness = 0.6
	for n in int((plan.east - plan.west) / 6.0):
		_box(Vector3(plan.west + n * 6.0 + 1.5, GROUND - KERB + 0.003, middle), Vector3(3.0, 0.006, 0.12), yellow)
	var spot: float = plan.west + 10.0
	while spot < plan.east:
		_box(Vector3(spot, GROUND + 2.1, plan.wall - 0.6), Vector3(0.11, 4.2, 0.11), iron)
		_box(Vector3(spot, GROUND + 4.22, plan.wall - 0.6), Vector3(0.44, 0.05, 0.44), iron)
		_box(Vector3(spot, GROUND + 4.0, plan.wall - 0.6), Vector3(0.3, 0.38, 0.3), bulb)
		day.posts.append(Vector3(spot, GROUND + 3.7, plan.wall - 0.6))
		spot += 24.0


func _slab(low: Vector3, high: Vector3, paint: Material) -> void:
	var one := _box((low + high) * 0.5, high - low, paint)
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = high - low
	body.add_child(shape)
	one.add_child(body)


func _box(at: Vector3, size: Vector3, paint: Material) -> MeshInstance3D:
	var one := MeshInstance3D.new()
	one.mesh = BoxMesh.new()
	one.mesh.size = size
	one.mesh.material = paint
	one.position = at
	add_child(one)
	day.remember(one.mesh)
	return one


## One of the models' own pictures, laid over the ground at its true size in metres.
func _paint(title: String, size: float, tint := Color.WHITE) -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.albedo_color = tint
	paint.albedo_texture = _picture(title + "_c")
	paint.normal_enabled = true
	paint.normal_texture = _picture(title + "_n")
	paint.roughness = 0.95
	paint.uv1_triplanar = true
	paint.uv1_world_triplanar = true
	paint.uv1_scale = Vector3.ONE / size
	paint.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return paint


func _picture(title: String) -> Texture2D:
	var path := models._folder().path_join("textures/%s.jpg" % title)
	if not pictures.has(path) and FileAccess.file_exists(path):
		var image := Image.load_from_file(path)
		image.generate_mipmaps()
		pictures[path] = ImageTexture.create_from_image(image)
	return pictures.get(path)


func _sea() -> void:
	var source := FastNoiseLite.new()
	source.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	source.frequency = 0.012
	source.fractal_octaves = 3
	var waves := NoiseTexture2D.new()
	waves.noise = source
	waves.width = 1024
	waves.height = 1024
	waves.seamless = true
	waves.generate_mipmaps = true
	var paint := ShaderMaterial.new()
	paint.shader = load("res://sea.gdshader")
	paint.set_shader_parameter("waves", waves)
	var plane := PlaneMesh.new()
	plane.size = Vector2(40000, 40000)
	for depth: float in [0.0, -6.0]:
		var sheet := MeshInstance3D.new()
		sheet.mesh = plane
		sheet.position.y = depth
		sheet.material_override = paint if depth == 0.0 else _sand()
		sheet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(sheet)


func _sand() -> StandardMaterial3D:
	var sand := StandardMaterial3D.new()
	sand.albedo_color = Color(0.42, 0.46, 0.40)
	return sand


# the lots ---------------------------------------------------------------------------------------------------------

## A grey box of the size in the list, which the loader puts the model in the place of. N shows it again.
func _stand_in(lot: Dictionary) -> MeshInstance3D:
	var box := BoxMesh.new()
	box.size = Vector3(lot.size[0], lot.size[2], lot.size[1])
	var knife := SurfaceTool.new()
	knife.append_from(box, 0, Transform3D(Basis(), Vector3.UP * lot.size[2] * 0.5))
	var grey := StandardMaterial3D.new()
	grey.albedo_color = Color(0.62, 0.63, 0.62)
	knife.set_material(grey)
	var one := MeshInstance3D.new()
	one.mesh = knife.commit()
	one.position = Vector3(lot.at[0], 0.0 if lot.afloat else GROUND + 0.02, lot.at[1])
	one.rotation_degrees.y = lot.turn
	one.set_meta("extras", {"model": lot.model})
	return one


# words and pictures -----------------------------------------------------------------------------------------------

func _hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	place_label = _text(layer, 24, Vector2(24, 18))
	help = _text(layer, 16, Vector2(24, 0))
	help.anchor_top = 1.0
	help.anchor_bottom = 1.0
	help.offset_top = -78
	var stops: Array = range(plan.views.size()).map(func(n): return "%d %s" % [n + 1, plan.views[n].name])
	help.text = "%s\nWASD or arrows to move, Shift to run, Space to jump, F to fly (Space up, C down), T an hour later, P stops the clock, M the next model,\nN plain boxes and back, G softer light from all sides (slower), Esc frees the mouse, Alt+F4 ends it" % "   ".join(stops)


func _text(layer: CanvasLayer, size: int, at: Vector2) -> Label:
	var label := Label.new()
	label.position = at
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_outline_color", Color(0, 0.12, 0.16))
	label.add_theme_constant_override("outline_size", 7)
	layer.add_child(label)
	return label


## --look=x,y,z,x,y,z/... takes a picture from each of these places to the other, into --to=FOLDER, and ends. --hour=17.5 sets the clock.
func _pictures() -> void:
	var words := {}
	for word in OS.get_cmdline_user_args():
		words[word.get_slice("=", 0)] = word.get_slice("=", 1)
	day.held = true
	day.skip(float(words.get("--hour", day.hour)) - day.hour)
	help.visible = false
	place_label.visible = false
	player.frozen = true
	get_viewport().disable_3d = true          # nothing needs drawing until everything is up
	while models.reader.left > 0:
		await get_tree().process_frame
	get_viewport().disable_3d = false
	for view: String in words["--look"].split("/"):
		var n := view.split_floats(",")
		player.watch(Vector3(n[0], n[1], n[2]), Vector3(n[3], n[4], n[5]), 60.0)
		for frame in 8:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/street_%02d.png" % [words["--to"], get_meta("taken", 0)])
		set_meta("taken", int(get_meta("taken", 0)) + 1)
	get_tree().quit()
