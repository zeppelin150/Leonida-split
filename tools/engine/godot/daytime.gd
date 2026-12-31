extends Node3D
## The clock, the sun and moon, the sky, and everything that lights up after dark.

const DAY := 24.0 * 60.0          # real seconds in a game day: one hour a minute
const NIGHT_TOP := Color(0.010, 0.020, 0.060)
const NIGHT_LOW := Color(0.05, 0.08, 0.17)
const DAY_TOP := Color(0.16, 0.38, 0.68)
const DAY_LOW := Color(0.68, 0.81, 0.88)
const DUSK_LOW := Color(0.98, 0.50, 0.24)
const DUSK_TOP := Color(0.20, 0.20, 0.42)
const LAMPS := 32
const BEAMS := 10

var hour := 9.0
var total := 9.0          # hours since midnight on the first day
var cloud := 0.0          # from weather.gd, like the next two
var wet := 0.0
var flash := 0.0
var sink := 0.0           # how deep the viewer is under water
var held := false
var env: Environment
var sun := DirectionalLight3D.new()
var moon := DirectionalLight3D.new()
var paint := ProceduralSkyMaterial.new()
var bulbs: Array[BaseMaterial3D] = []
var party: Array[BaseMaterial3D] = []
var posts := PackedVector3Array()
var lamps: Array[OmniLight3D] = []
var beams: Array[SpotLight3D] = []
var night := 0.0
var under := false
var dry := false
var due := 0.0


func build() -> Environment:
	sun.light_angular_distance = 0.0          # contact-hardening shadows speckle on small boxes in low sun
	sun.shadow_blur = 1.4
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 700.0
	add_child(sun)
	moon.light_color = Color(0.55, 0.68, 1.0)
	moon.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	moon.shadow_enabled = true
	moon.directional_shadow_max_distance = 250.0
	add_child(moon)
	paint.sky_cover = _stars()
	var sky := Sky.new()
	sky.sky_material = paint
	sky.radiance_size = Sky.RADIANCE_SIZE_128
	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_sky_contribution = 0.35
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 0.92
	env.tonemap_white = 6.0
	env.ssao_enabled = true
	env.ssao_radius = 1.6
	env.ssil_enabled = true
	env.sdfgi_cascades = 5
	env.sdfgi_min_cell_size = 0.4
	env.glow_enabled = true
	env.glow_intensity = 0.35
	env.fog_enabled = true
	env.fog_sky_affect = 0.0
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	for i in LAMPS:
		lamps.append(_lamp())
	for i in BEAMS:
		beams.append(_beam())
	return env


func _stars() -> ImageTexture:
	var picture := Image.create(2048, 1024, false, Image.FORMAT_RGB8)
	var dice := RandomNumberGenerator.new()
	dice.seed = 12
	for i in 2600:
		var bright := pow(dice.randf(), 3.0) * 0.9 + 0.1
		picture.set_pixel(dice.randi_range(0, 2047), dice.randi_range(0, 520), Color(bright, bright, bright))
	return ImageTexture.create_from_image(picture)


func _lamp() -> OmniLight3D:
	var light := OmniLight3D.new()
	light.light_color = Color(1.0, 0.78, 0.48)
	light.omni_range = 23.0
	light.omni_attenuation = 0.9
	light.visible = false
	add_child(light)
	return light


func _beam() -> SpotLight3D:
	var light := SpotLight3D.new()
	light.light_color = Color(1.0, 0.95, 0.82)
	light.light_energy = 7.0
	light.spot_range = 32.0
	light.spot_angle = 34.0
	light.visible = false
	add_child(light)
	return light


## Lamps in the imported scenes share a few materials. Keep them, to switch on at dusk.
func remember(mesh: Mesh) -> void:
	for i in mesh.get_surface_count():
		var found := mesh.surface_get_material(i) as BaseMaterial3D
		if found and found.resource_name == "lamp" and not bulbs.has(found):
			found.emission_enabled = true
			found.emission = Color(1.0, 0.82, 0.52)
			bulbs.append(found)
		elif found and found.resource_name == "party" and not party.has(found):
			found.emission_enabled = true
			found.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
			found.emission = Color.WHITE
			party.append(found)


func skip(hours: float) -> void:
	total = maxf(total + hours, 0.0)
	hour = fposmod(total, 24.0)
	due = 0.0


func between(from: float, to: float) -> bool:
	return hour >= from and hour < to if from < to else hour >= from or hour < to


func move(delta: float, eye: Vector3, cars: Array) -> void:
	if not held:
		total += delta * 24.0 / DAY
		hour = fposmod(total, 24.0)
	due -= delta if flash <= 0.0 else 1.0
	sink = 0.0 if dry else maxf(-eye.y, 0.0)
	if (eye.y < -0.05 and not dry) != under:
		under = not under
		due = 0.0
	if due <= 0.0:
		due = 0.25
		_light()
		_place_lamps(eye)
	_place_beams(eye, cars)


func height() -> float:
	return sin((hour - 6.2) / 12.0 * PI) if hour > 6.2 and hour < 18.2 else -sin(fposmod(hour - 18.2, 24.0) / 12.0 * PI)


func _light() -> void:
	var up := height()
	var day := smoothstep(-0.10, 0.22, up)
	var dusk := clampf(1.0 - absf(up - 0.03) / 0.26, 0.0, 1.0)
	night = 1.0 - smoothstep(-0.06, 0.10, up)
	RenderingServer.global_shader_parameter_set("night", night)
	var swing := (hour - 12.2) / 12.0 * PI
	sun.look_at_from_position(Vector3(-sin(swing), maxf(cos(swing), 0.02), 0.55).normalized(), Vector3.ZERO)
	var deep := exp(-sink / 42.0)
	sun.light_energy = 1.35 * smoothstep(-0.02, 0.25, up) * (1.0 - 0.80 * cloud) * deep
	sun.light_color = Color(1.0, 0.95, 0.86).lerp(Color(1.0, 0.52, 0.24), dusk)
	sun.visible = up > -0.02
	moon.look_at_from_position(Vector3(-0.4, 0.8, 0.35), Vector3.ZERO)
	moon.light_energy = 0.42 * night * (1.0 - 0.7 * cloud) * deep + flash * 2.2
	moon.visible = night > 0.05 or flash > 0.0
	var pall := Color(0.40, 0.44, 0.48) * lerpf(0.05, 1.0, day) * (1.0 - 0.35 * wet) + Color(0.7, 0.75, 0.9) * flash * 0.5
	paint.sky_top_color = NIGHT_TOP.lerp(DAY_TOP, day).lerp(DUSK_TOP, dusk * 0.6).lerp(pall * 0.8, cloud)
	paint.sky_horizon_color = NIGHT_LOW.lerp(DAY_LOW, day).lerp(DUSK_LOW, dusk * 0.75).lerp(pall, cloud)
	paint.ground_horizon_color = paint.sky_horizon_color
	paint.ground_bottom_color = NIGHT_TOP.lerp(Color(0.10, 0.32, 0.40), day)
	paint.sky_cover_modulate = Color(1, 1, 1, night * (1.0 - cloud))
	env.ambient_light_color = Color(0.30, 0.38, 0.60).lerp(Color(0.80, 0.82, 0.84), day)
	env.ambient_light_energy = 0.35 if dry else lerpf(0.75, 0.95, day) * (1.0 - 0.22 * cloud) * exp(-sink / 30.0) + flash * 0.6
	env.fog_light_color = Color(0.03, 0.33, 0.40) * lerpf(0.06, 1.0, day) * exp(-sink / 34.0) if under else paint.sky_horizon_color
	env.fog_density = lerpf(0.022, 0.013, clampf(sink / 40.0, 0.0, 1.0)) if under else lerpf(0.00006, 0.0016, wet * wet)
	env.fog_sky_affect = 1.0 if under else 0.0
	for bulb in bulbs:
		bulb.emission_energy_multiplier = night * 5.0
	var beat := 1.2 + 1.8 * absf(sin(Time.get_ticks_msec() * 0.0066))
	for light in party:
		light.emission_energy_multiplier = night * beat


## A pool of real lights that sits at whichever street lamps are nearest.
func _place_lamps(eye: Vector3) -> void:
	var near := []
	if night > 0.15:
		for post in posts:
			var far := post.distance_squared_to(eye)
			if far < 22500.0:
				near.append([far, post])
		near.sort_custom(func(a, b): return a[0] < b[0])
	for i in LAMPS:
		lamps[i].visible = i < near.size()
		if lamps[i].visible:
			lamps[i].position = near[i][1]
			lamps[i].light_energy = 7.5 * night * clampf(2.0 - sqrt(near[i][0]) / 75.0, 0.0, 1.0)


func _place_beams(eye: Vector3, cars: Array) -> void:
	var near := []
	if night > 0.15:
		for car in cars:
			if car.shown and car.at.distance_squared_to(eye) < 10000.0:
				near.append([car.at.distance_squared_to(eye), car])
		near.sort_custom(func(a, b): return a[0] < b[0])
	for i in BEAMS:
		beams[i].visible = i < near.size()
		if beams[i].visible:
			var car = near[i][1]
			beams[i].look_at_from_position(car.at + car.way * (car.size * 0.45) + Vector3.UP * 0.75, car.at + car.way * 24.0)


func reading() -> String:
	return "%02d:%02d" % [int(hour), int(fmod(hour, 1.0) * 60.0)]
