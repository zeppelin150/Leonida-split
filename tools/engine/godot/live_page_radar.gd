extends "res://live_paint.gd"
## The radar: a sweep that finds the shore and the other boats. North is up.

const SCALES := [250.0, 500.0, 1000.0, 2000.0, 4000.0]
const BEARINGS := 360
const RINGS := 72
const TURN := 2.6          # seconds for one round

var echoes := Image.create_empty(BEARINGS, RINGS, false, Image.FORMAT_R8)
var picture: ImageTexture
var disc := ColorRect.new()
var sweep := 0.0          # bearings it has gone round
var scale_n := 1
var radius := 270.0
var middle := Vector2(289, 289)


func _ready_page() -> void:
	picture = ImageTexture.create_from_image(echoes)
	var k := size.x / sheet.x
	radius = sheet.y * 0.465
	middle = Vector2(sheet.y * 0.5, sheet.y * 0.5) if not small else Vector2(sheet.y * 0.48, sheet.y * 0.5)
	disc.size = Vector2.ONE * radius * 2.0 * k
	disc.position = (middle - Vector2.ONE * radius) * k
	disc.show_behind_parent = true
	disc.material = ShaderMaterial.new()
	disc.material.shader = load("res://live_radar.gdshader")
	disc.material.set_shader_parameter("echoes", picture)
	add_child(disc)


func zoom(by: int, round_: bool) -> void:
	scale_n = stepped(scale_n, by, SCALES.size(), round_)
	echoes.fill(Color.BLACK)


func move(delta: float) -> void:
	var until := sweep + minf(delta, 0.3) / TURN * BEARINGS
	var others: Array = yard.others(boat, SCALES[scale_n])
	for n in range(int(sweep), int(until)):
		_listen(n % BEARINGS, others)
	sweep = until
	picture.update(echoes)
	disc.material.set_shader_parameter("sweep", fmod(sweep / BEARINGS, 1.0))


## What comes back from one bearing. Behind the first hills there is hardly anything left to hear.
func _listen(bearing: int, others: Array) -> void:
	var way := Vector3(sin(deg_to_rad(bearing + 0.5)), 0, -cos(deg_to_rad(bearing + 0.5)))
	var left := 1.0
	for ring in RINGS:
		var far: float = (ring + 0.5) / RINGS * SCALES[scale_n]
		var heard := 0.16 * randf() * exp(-ring * 0.35)
		var high: float = yard.depth.ground(boat.motion.at + way * far)
		if high > 0.35:
			heard = left * randf_range(0.72, 1.0)
			left *= 0.90
		echoes.set_pixel(bearing, ring, Color(heard, 0, 0))
	for other: Dictionary in others:
		var off: Vector3 = other.at - boat.motion.at
		var far := Vector2(off.x, off.z).length()
		var wide := maxf(rad_to_deg(atan2(other.long * 0.5, maxf(far, 1.0))), 2.2)
		if far < SCALES[scale_n] and absf(wrapf(rad_to_deg(atan2(off.x, -off.z)) - bearing, -180.0, 180.0)) < wide:
			var ring := int(far / SCALES[scale_n] * RINGS)
			for n in range(maxi(ring - 1, 0), mini(ring + 2, RINGS)):
				echoes.set_pixel(bearing, n, Color(1.0 if n == ring else 0.7, 0, 0))


func paint() -> void:
	for n in 3:
		draw_arc(middle, radius * (n + 1) / 3.0, 0, TAU, 90, Color(ACCENT, 0.9 if n == 2 else 0.35), 3.0 if n == 2 else 2.0, true)
	for n in 12:
		var way := Vector2.from_angle(n * TAU / 12.0)
		draw_line(middle + way * radius * 0.95, middle + way * radius, ACCENT, 3.0, true)
	var bow := Vector2.from_angle(deg_to_rad(boat.motion.heading()) - PI / 2.0)
	draw_line(middle, middle + bow * radius, Color(PALE, 0.8), 3.0, true)
	var line := Vector2.from_angle(fmod(sweep / BEARINGS, 1.0) * TAU - PI / 2.0)
	draw_line(middle, middle + line * radius, ACCENT, 5.0, true)
	craft(middle, deg_to_rad(boat.motion.heading()), 30.0, PALE)
	words("N", middle + Vector2(0, -radius + 40), 30, PALE, 0, true)
	_column()


func _column() -> void:
	var x := middle.x + radius + (40.0 if not small else 16.0)
	var wide := sheet.x - x - 12.0
	var others: Array = yard.others(boat, SCALES[scale_n])
	var nearest: float = others[0].far if others else 0.0
	if small:
		words("RADAR", Vector2(x, 44), 34, DIM)
		words(_length(SCALES[scale_n]), Vector2(x, 100), 44, ACCENT, -1, true)
		words("%d boats" % others.size(), Vector2(x, 160), 38)
		words("%.1f kn" % boat.motion.knots(), Vector2(x, sheet.y - 24), 46, PALE, -1, true)
		return
	var tall := (sheet.y - 40.0) / 3.0
	var half := wide * 0.5 - 5.0
	figure(Rect2(x, 10, wide, tall), "RANGE", _length(SCALES[scale_n]), "", 88, ACCENT)
	figure(Rect2(x, 20 + tall, half, tall), "BOATS", str(others.size()), "", 84)
	figure(Rect2(x + half + 10, 20 + tall, half, tall), "NEAREST", str(roundi(nearest)) if others else "-", "m", 64 if nearest >= 1000.0 else 76, AMBER if others and nearest < 60.0 else PALE)
	figure(Rect2(x, 30 + tall * 2, half, tall), "SPEED", "%.1f" % boat.motion.knots(), "kn", 76)
	figure(Rect2(x + half + 10, 30 + tall * 2, half, tall), "HEADING", boat.compass_point(), "°", 76)


static func _length(metres: float) -> String:
	return "%d m" % roundi(metres) if metres < 1000.0 else "%d km" % roundi(metres / 1000.0)
