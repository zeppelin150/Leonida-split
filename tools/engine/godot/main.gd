extends Node3D
## Both islands and the game's own map in one world, the light over them, and the player.
##
## Whichever island the viewer is nearer to sits at the middle of the world. Positions far from the middle lose
## their fine digits, and fourteen kilometres out things would tremble, so halfway across the strait the middle
## moves over to the other island and takes the viewer with it.

const Packs := preload("res://packs.gd")
const Where := preload("res://where.gd")
const Island := preload("res://island.gd")
const Player := preload("res://player.gd")
const Daytime := preload("res://daytime.gd")
const Weather := preload("res://weather.gd")
const Sounds := preload("res://sounds.gd")
const Links := preload("res://links.gd")
const Hops := preload("res://hops.gd")
const Ride := preload("res://ride.gd")
const Models := preload("res://models.gd")
const Leonida := preload("res://leonida.gd")
const LiveBoats := preload("res://live_boats.gd")
const Originals := preload("res://originals.gd")
const NUMBERS := [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_0, KEY_MINUS, KEY_EQUAL]
const ASHORE := 2500.0          # metres from an island at which its people and traffic stop, because nobody can see them
const SURE := 200.0          # how much nearer the other island must be before the middle moves

var keys := {}          # key -> what it does
var player := Player.new()
var day := Daytime.new()
var weather := Weather.new()
var sounds := Sounds.new()
var links := Links.new()          # planes between the islands
var hops := Hops.new()          # and seaplanes
var ride := Ride.new()          # the jet the viewer can board
var models := Models.new()          # files that take the place of our stand-ins
var real := Leonida.new()          # the game's own map, as a white box
var at_real := false          # whether the viewer is on it rather than on an island
var originals := Originals.new()          # where the buildings we stand in for are on it
var boats := LiveBoats.new()          # the boats the player can own
var env: Environment
var islands: Array = []
var here                        # the island the viewer is at
var away                        # the other one
var surfaces := {}          # paints both islands use
var noises := {}
var view := 0
var clock := 0.0
var place_label: Label
var prompt_label: Label
var help: Label
var camera_crew
var loaded := false


func _ready() -> void:
	_hud()
	place_label.text = "Loading Cayo Hueso and Islas del Sol..."
	set_process(false)
	set_physics_process(false)
	await get_tree().process_frame          # so that the words are on the screen while it works
	await get_tree().process_frame
	var missing := Packs.missing()
	if missing:
		place_label.text = "Can't find %s.\nPut it in the same folder as this program and start again." % " or ".join(missing)
		return
	add_child(day)
	env = day.build()
	_sea()
	add_child(sounds)
	add_child(weather)
	weather.fill(sounds)
	add_child(player)
	for folder in Where.FOLDERS:
		var island := Island.new()
		add_child(island)
		island.fill(self, folder)
		islands.append(island)
		if island.info.get("lake"):
			surfaces.sea.set_shader_parameter("lake", Vector3(island.info.world[0] + island.info.lake[0], -island.info.world[1] - island.info.lake[1], island.info.lake[2]))
	var routes: Dictionary = Where.shared("links.json")
	add_child(links)
	links.fill(routes.planes, islands[0].meshes, islands)
	add_child(hops)
	hops.fill(routes.seaplanes, islands[1].meshes)
	add_child(ride)
	ride.fill(self, islands[0].meshes, routes.ride)
	add_child(models)
	models.fill(self)
	add_child(boats)
	boats.fill(self)
	if Leonida.there():
		add_child(real)
		await real.fill(self, func(share): place_label.text = "Loading Leonida... %d%%" % roundi(share * 100.0))
	originals.fill(self)
	_set_keys()
	_be_at(Where.first())
	go_to(0)
	models.read()
	loaded = true
	set_process(true)
	set_physics_process(true)
	if "--shots" in OS.get_cmdline_user_args():
		camera_crew = load("res://shots.gd").new()          # kept, or it would be gone at its first await
		camera_crew.run(self)


## Puts one island at the middle of the world and the other where it lies from there.
func _be_at(n: int) -> void:
	boats.recenter(here, islands[n])
	here = islands[n]
	away = islands[1 - n]
	here.position = Vector3.ZERO
	away.position = away.from(here)
	here.attend(true)
	away.attend(false)
	real.shift(Vector3(-here.info.world[0], 0.0, here.info.world[1]))
	ride.come_to(n)
	day.posts = here.posts
	day.due = 0.0
	surfaces.sea.set_shader_parameter("middle", Vector2(here.info.world[0], -here.info.world[1]))
	_write_help()


## Goes back to one of the islands from the game's own map.
func step_onto(island) -> void:
	if island != here:
		_be_at(islands.find(island))
	_write_help()


## Halfway across, the middle of the world goes to the other island. Nothing on the screen moves.
func _settle() -> void:
	if away.distance(player.position - away.position) + SURE < here.distance(player.position):
		var gap: Vector3 = away.position
		_be_at(islands.find(away))
		player.position -= gap


## Blender's X east, Y north, Z up is Godot's X, -Z, Y.
func spot(east: float, north: float, up := 0.0) -> Vector3:
	return Vector3(east, up, -north)


## The places the number keys and the brackets go to from here.
func stops() -> Array:
	return real.info.views if at_real else here.info.views


func go_to(index: int) -> void:
	view = index
	here.stage.look_away()
	var stop: Dictionary = stops()[index]
	var from := real.position if at_real else Vector3.ZERO
	var at := spot(stop.at[0], stop.at[1], stop.at[2] + 1.2) + from
	player.put(at, spot(stop.look[0], stop.look[1], stop.look[2] if at_real else at.y) + from)
	if at_real:
		player.flying = stop.fly
	if stop.has("pitch"):
		player.camera.rotation.x = stop.pitch


## Which of the three the viewer is on: 0 and 1 are the islands, 2 the game's own map.
func _whereabouts() -> int:
	return 2 if at_real else islands.find(here)


func _title(n: int) -> String:
	return "Leonida" if n == 2 else islands[n].info.name


func _next() -> int:
	return (_whereabouts() + 1) % (3 if real.filled else 2)


## Straight to the first place on the next of them.
func _cross() -> void:
	var to := _next()
	at_real = to == 2
	if not at_real:
		_be_at(to)
		player.flying = false
	go_to(0)
	_write_help()


func _process(delta: float) -> void:
	_settle()
	ride.move(minf(delta, 0.1))
	links.position = islands[0].position
	links.move(minf(delta, 0.2), day.hour)
	hops.position = links.position
	hops.move(minf(delta, 0.2), day.hour, weather.storm)
	var eye: Vector3 = player.camera.global_position
	here.places.move(day.night)
	player.dry = player.dry or boats.dry(eye)
	day.dry = player.dry
	weather.move(delta, day.total, eye, day.under or player.dry or ride.indoors() or boats.indoors())
	day.cloud = weather.cloud
	day.wet = weather.wet
	day.flash = weather.flash
	day.move(delta, eye, here.traffic.cars)
	player.torch.visible = day.under and (day.sink > 13.0 or day.night > 0.6)
	surfaces.sea.set_shader_parameter("rough", 1.0 + weather.storm * 2.2 + weather.wet * 0.5)
	models.move(delta)
	real.move(eye)
	if here.distance(player.position) < ASHORE:
		here.move(delta, eye)
	else:
		here.drift(delta, eye)
	away.drift(delta, eye - away.position)


func noise(frequency: float, soft: bool) -> NoiseTexture2D:
	if not noises.has(frequency):
		var source := FastNoiseLite.new()
		source.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		source.frequency = frequency
		source.fractal_octaves = 3 if soft else 5
		var picture := NoiseTexture2D.new()
		picture.noise = source
		picture.width = 1024
		picture.height = 1024
		picture.seamless = true
		picture.generate_mipmaps = true
		noises[frequency] = picture
	return noises[frequency]


func _sea() -> void:
	var plane := PlaneMesh.new()
	plane.size = Vector2(80000, 80000)
	var paint := ShaderMaterial.new()
	paint.shader = load("res://sea.gdshader")
	paint.set_shader_parameter("waves", noise(0.012, true))
	paint.render_priority = -10          # before the smoke, spray and wakes that are above it
	var sea := MeshInstance3D.new()
	sea.mesh = plane
	sea.material_override = paint
	sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(sea)
	surfaces["sea"] = paint
	var floor_mesh := MeshInstance3D.new()
	floor_mesh.mesh = plane
	floor_mesh.position.y = -150.0          # below the bottom of the blue holes
	var sand := StandardMaterial3D.new()
	sand.albedo_color = Color(0.03, 0.16, 0.24)
	floor_mesh.material_override = sand
	add_child(floor_mesh)


func _hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	place_label = _text(layer, 26, Vector2(24, 18))
	help = _text(layer, 16, Vector2(24, 0))
	help.anchor_top = 1.0
	help.anchor_bottom = 1.0
	prompt_label = _text(layer, 24, Vector2.ZERO)
	prompt_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	prompt_label.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	prompt_label.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_stack(-136)


## The keys, and the places the number keys go to from here.
func _write_help() -> void:
	if boats.busy():
		help.text = boats.helm.hint()
		_stack(-44)
		return
	var names := ""
	_stack(-136 if boats.help() == "" else -160)
	for i in 12:
		names += "%s%s %s" % ["\n" if i % 6 == 0 else "   ", "1234567890-="[i], stops()[i].name]
	help.text = "WASD or arrows to move, Shift to run, Space to jump, F to fly (Space up, C down, Shift faster, same when swimming), E to use things, Esc frees the mouse\n[ and ] step through every place, Tab lists the events, V watches one, T skips an hour, P stops the clock, O changes the weather\nB goes on to %s, J takes the jet between the islands, L goes from one of the game's own buildings to where it stands in Leonida and back%s" % [_title(_next()), boats.help()] + names


## The keys begin this far from the bottom of the window, and what E would do stands above them in up to two lines.
func _stack(top: int) -> void:
	help.offset_top = top
	prompt_label.offset_top = top - 72
	prompt_label.offset_bottom = top


func _text(layer: CanvasLayer, size: int, at: Vector2) -> Label:
	var label := Label.new()
	label.position = at
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_outline_color", Color(0, 0.12, 0.16))
	label.add_theme_constant_override("outline_size", 7)
	layer.add_child(label)
	return label


func _physics_process(delta: float) -> void:
	clock += delta
	if clock < 0.15:
		return
	clock = 0.0
	prompt_label.text = ride.hint() if ride.on() else ride.prompt if ride.prompt else boats.prompt if boats.prompt else here.places.prompt
	help.visible = here.stage.watched == null and not ride.on()
	_look_round()
	var area: String = real.place(player.position - real.position) if at_real else here.district(player.position.x, -player.position.z)
	if boats.busy():
		models.aimed = ""
	else:
		models.look()
	place_label.text = "\n".join(["%s   %s   %s" % [day.reading(), weather.reading(day.total), area], _second_line()])


## Under the time and the place: the jet or the boat one drives, or what one looks at.
func _second_line() -> String:
	if ride.on():
		return ride.reading()
	return boats.reading() if boats.busy() else _below() if help.visible else ""


## The line under the clock: what the viewer is looking at, or the way to the other island from the air.
func _below() -> String:
	if models.aimed:
		return models.words()
	var seen: String = real.looking_at(player.camera) if at_real else player.looking_at()
	if seen and not at_real:
		seen += originals.words(player.aim().get("model", ""))
	var line: String = seen if seen or not player.flying else _way_over()
	return "\n".join([line, models.news()].filter(func(words): return words != ""))


## Whether the viewer has reached the game's own map or left it, and the lamps to light there.
func _look_round() -> void:
	var there: bool = real.filled and real.distance(player.position - real.position) + 1.0 < here.distance(player.position)
	if there != at_real:
		at_real = there
		_write_help()
	day.posts = real.lamps() if at_real else here.posts


## How far off the other two are and which way to turn for them.
func _way_over() -> String:
	var ways: Array = []
	for n in 3 if real.filled else 2:
		if n != _whereabouts():
			var town: Array = [-600, -300] if n == 2 else islands[n].info.views[0].at
			ways.append(_way(_title(n), (real.position if n == 2 else islands[n].position) + spot(town[0], town[1]) - player.position))
	return ", ".join(ways)


func _way(title: String, gap: Vector3) -> String:
	var turn := wrapf(rad_to_deg(player.rotation.y - atan2(-gap.x, -gap.z)), -180.0, 180.0)
	var side := "ahead" if absf(turn) < 20.0 else "behind you" if absf(turn) > 155.0 else "to your right" if turn > 0.0 else "to your left"
	return "%s is %.1f km away, %s" % [title, Vector2(gap.x, gap.z).length() / 1000.0, side]


func _unhandled_key_input(event: InputEvent) -> void:
	if not loaded or not event is InputEventKey or not event.pressed or event.echo:
		return
	if ride.key(event) or boats.key(event) or here.stage.key(event):
		get_viewport().set_input_as_handled()
	elif keys.has(event.physical_keycode):
		keys[event.physical_keycode].call()


## What each key does.
func _set_keys() -> void:
	keys = {KEY_O: weather.change, KEY_T: day.skip.bind(1.0), KEY_B: _cross, KEY_J: ride.call_for_it, KEY_E: _use, KEY_L: originals.go, KEY_BRACKETRIGHT: _step_view.bind(1), KEY_BRACKETLEFT: _step_view.bind(-1),
			KEY_G: func(): env.sdfgi_enabled = not env.sdfgi_enabled, KEY_P: func(): day.held = not day.held,
			KEY_U: models.own_light, KEY_R: models.tip, KEY_N: models.swap, KEY_M: models.visit, KEY_F5: _read_models}
	for n in NUMBERS.size():
		keys[NUMBERS[n]] = go_to.bind(n)


func _read_models() -> void:
	place_label.text = "Reading the models folder..."
	await get_tree().process_frame
	await get_tree().process_frame
	models.read()


func _use() -> void:
	if ride.prompt:
		ride.board()
	elif boats.use():
		pass
	elif not player.flying:
		here.places.use()


func _step_view(by: int) -> void:
	go_to(posmod(view + by, stops().size()))
