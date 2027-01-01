extends Node3D
## Real light for the lamps on models of our own. The files say where their lamps hang, and there are thousands of those, far
## more than a graphics card takes. So a few dozen lights go to whichever lamps are nearest the viewer.

const MANY := 40
const SQUARE := 48.0          # metres; only lamps in the nine squares round the viewer are looked at
const REACH := 72.0          # from here on a lamp is a bright dot and lights nothing
const OFTEN := 0.25          # seconds between looking again
const UNDERGROUND := -1.0          # a lamp lower than this hangs in a room without daylight, and is lit at noon too

var squares := {}          # square of the map -> [[where, colour, strength, whether it burns by day], …]
var pool: Array[OmniLight3D] = []
var due := 0.0


func _init() -> void:
	for i in MANY:
		var light := OmniLight3D.new()
		light.omni_attenuation = 1.4
		light.light_specular = 0.4
		light.visible = false
		pool.append(light)
		add_child(light)


## The lamps of one copy of a model, as its file lists them: three numbers for where, one for how strong, three for the colour.
func hang(lamps: Array, at: Transform3D) -> void:
	for lamp: Array in lamps:
		var where := at * Vector3(lamp[0], lamp[1], lamp[2])
		squares.get_or_add(_square(where), []).append([where, Color(lamp[4], lamp[5], lamp[6]), float(lamp[3]), where.y < UNDERGROUND])


func clear() -> void:
	squares.clear()
	due = 0.0


func move(delta: float, eye: Vector3, night: float) -> void:
	due -= delta
	if due > 0.0:
		return
	due = OFTEN
	var near := _near(eye, night > 0.05) if visible else []
	for i in MANY:
		pool[i].visible = i < near.size()
		if i < near.size():
			_light(pool[i], near[i], night)


## The nearest lamps that are lit, nearest first, each with how far off it is.
func _near(eye: Vector3, dark: bool) -> Array:
	var found := []
	var here := _square(eye)
	for x in range(-1, 2):
		for z in range(-1, 2):
			for lamp: Array in squares.get(here + Vector2i(x, z), []):
				var far: float = eye.distance_to(lamp[0])
				if far < REACH and (dark or lamp[3]):
					found.append([far, lamp])
	found.sort_custom(func(a, b): return a[0] < b[0])
	return found.slice(0, MANY)


static func _light(light: OmniLight3D, one: Array, night: float) -> void:
	light.position = one[1][0]
	light.light_color = one[1][1]
	light.omni_range = 5.0 + 2.5 * one[1][2]
	light.light_energy = 1.15 * one[1][2] * (1.0 if one[1][3] else night) * clampf(2.0 - 2.0 * one[0] / REACH, 0.0, 1.0)


static func _square(where: Vector3) -> Vector2i:
	return Vector2i(floori(where.x / SQUARE), floori(where.z / SQUARE))
