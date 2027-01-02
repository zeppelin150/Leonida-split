extends "res://live_paint.gd"
## The chart: the islands with the depth of the water, where she is and where she has been, and the other boats. North is up.

const SCALES := [60.0, 120.0, 250.0, 500.0, 1000.0, 2000.0, 4000.0, 9000.0]
const COLUMN := 262.0          # the numbers on the right

var maps: Array = []          # [rectangle, field]
var middle := Vector2.ZERO          # where she is on the sheet
var per := 1.0          # metres to a point of the sheet
var scale_n := 2


func _ready_page() -> void:
	for field: Dictionary in yard.depth.fields:
		var rect := ColorRect.new()
		rect.size = size
		rect.show_behind_parent = true
		rect.material = ShaderMaterial.new()
		rect.material.shader = load("res://live_chart.gdshader")
		rect.material.set_shader_parameter("heights", field.picture)
		rect.material.set_shader_parameter("size", field.size)
		rect.material.set_shader_parameter("screen", size)
		rect.material.set_shader_parameter("keel", boat.motion.draught + 0.4)
		add_child(rect)
		maps.append([rect, field])


func zoom(by: int, round_: bool) -> void:
	scale_n = stepped(scale_n, by, SCALES.size(), round_)


func move(_delta: float) -> void:
	var wide := sheet.x if small else sheet.x - COLUMN
	middle = Vector2(wide * 0.5, sheet.y * 0.5 - (30.0 if small else 0.0))
	per = SCALES[scale_n] / (sheet.y * 0.5)
	var off := (sheet * 0.5 - middle) * per
	for one in maps:
		var home: Vector3 = one[1].island.position
		one[0].material.set_shader_parameter("origin", Vector2(boat.motion.at.x - home.x, boat.motion.at.z - home.z) - one[1].at + off)
		one[0].material.set_shader_parameter("scale", per * sheet.x / size.x)


func _spot(at: Vector3) -> Vector2:
	return middle + Vector2(at.x - boat.motion.at.x, at.z - boat.motion.at.z) / per


func paint() -> void:
	draw_rect(Rect2(0, 0, sheet.x, sheet.y), Color("030f1a"), false, 2.0)
	_soundings()
	_rings()
	_track()
	_others()
	var ahead := Vector2.from_angle(deg_to_rad(boat.motion.heading()) - PI / 2.0)
	draw_line(middle, middle + ahead * 900.0, Color(ACCENT, 0.75), 3.0, true)
	craft(middle, deg_to_rad(boat.motion.heading()), maxf(boat.motion.long / per, 46.0), ACCENT)
	if small:
		_strip()
	else:
		_column()
	_scale()


func _others() -> void:
	var named: Array[Vector2] = []
	for other: Dictionary in yard.others(boat, SCALES[scale_n] * 2.0):
		var at := _spot(other.at)
		if not Rect2(Vector2.ZERO, sheet).has_point(at):
			continue
		craft(at, other.heading, maxf(other.long / per, 20.0), Color("c9d6dc"))
		if other.name and other.far > 40.0 and _room_for_name(at, named):
			named.append(at)
			words(other.name, at + Vector2(0, 46), 24, Color("c9d6dc"), 0)


## No names on a small sheet or a wide range, and none on top of another.
func _room_for_name(at: Vector2, named: Array[Vector2]) -> bool:
	return SCALES[scale_n] < 1500.0 and not small and not named.any(func(one): return absf(one.x - at.x) < 170.0 and absf(one.y - at.y) < 30.0)


func _rings() -> void:
	draw_arc(middle, sheet.y * 0.25, 0, TAU, 64, Color(PALE, 0.22), 2.0, true)
	words(_length(SCALES[scale_n] * 0.5), middle + Vector2(0, -sheet.y * 0.25 - 8), 24, Color(PALE, 0.75), 0)


## Depths written over the water, always at the same places of the sea.
func _soundings() -> void:
	var step := 1.0
	while step * 1.0 < per * 118.0:
		step *= 2.0
	var home: Vector3 = yard.world.here.position
	var count := Vector2i((sheet * per / step).ceil()) + Vector2i.ONE
	var first := Vector2((boat.motion.at.x - home.x) - middle.x * per, (boat.motion.at.z - home.z) - middle.y * per)
	first = (first / step).floor() * step
	for x in count.x:
		for y in count.y:
			var odd := 0.5 * step if y % 2 else 0.0
			var at := Vector3(first.x + x * step + odd + home.x, 0.0, first.y + y * step + home.z)
			var deep: float = -yard.depth.ground(at)
			if deep > 0.3 and deep < 39.0:
				words(("%.1f" if deep < 10.0 else "%.0f") % deep, _spot(at) + Vector2(0, 9), 25, Color("9fc4cf"), 0)


func _track() -> void:
	var line := PackedVector2Array()
	for at: Vector3 in yard.track(boat):
		line.append(_spot(at))
	line.append(middle)
	if line.size() > 2:
		draw_polyline(line, AMBER, 4.0, true)


func _column() -> void:
	var x := sheet.x - COLUMN
	draw_rect(Rect2(x, 0, COLUMN, sheet.y), BACK)
	draw_line(Vector2(x, 0), Vector2(x, sheet.y), ACCENT, 3.0)
	var tall := (sheet.y - 40.0) / 3.0
	var under := maxf(boat.motion.under, 0.0)
	figure(Rect2(x + 12, 10, COLUMN - 22, tall), "SPEED", "%.1f" % boat.motion.knots(), "kn", 104, ACCENT)
	figure(Rect2(x + 12, 20 + tall, COLUMN - 22, tall), "HEADING", boat.compass_point(), "°", 92)
	figure(Rect2(x + 12, 30 + tall * 2, COLUMN - 22, tall), "UNDER KEEL", "%.1f" % under if under < 38.0 else "deep", "m", 92, RED if under < 0.5 else AMBER if under < 1.5 else PALE)


func _strip() -> void:
	draw_rect(Rect2(0, sheet.y - 62, sheet.x, 62), BACK)
	words("%.1f kn" % boat.motion.knots(), Vector2(14, sheet.y - 16), 44, ACCENT, -1, true)
	words("%s°" % boat.compass_point(), Vector2(sheet.x * 0.53, sheet.y - 16), 44, PALE, 0, true)
	words("%.1f m" % clampf(boat.motion.under, 0.0, 99.0), Vector2(sheet.x - 14, sheet.y - 16), 44, PALE, 1, true)


func _scale() -> void:
	if small:
		return
	var box := Rect2(14, sheet.y - 62, 232, 50)
	draw_rect(box, Color(BACK, 0.85))
	words("RANGE  %s" % _length(SCALES[scale_n]), box.position + Vector2(12, 36), 29)
	var top := Vector2(44, 78)
	draw_colored_polygon(PackedVector2Array([top + Vector2(0, -34), top + Vector2(15, 12), top + Vector2(0, 2), top + Vector2(-15, 12)]), PALE)
	words("N", top + Vector2(0, 42), 30, PALE, 0, true)


static func _length(metres: float) -> String:
	return "%d m" % roundi(metres) if metres < 1000.0 else "%.1f km" % (metres / 1000.0) if fmod(metres, 1000.0) > 1.0 else "%d km" % roundi(metres / 1000.0)
