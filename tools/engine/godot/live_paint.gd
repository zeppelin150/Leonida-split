extends Control
## What all pages on a boat's screens have in common: their colours, letters, dials and bars. A page is drawn on a sheet of 1024 points
## across, whatever the size of the screen, or on one of 512 if the screen is small.

const BACK := Color("071017")
const PANEL := Color("0f1e29")
const RIM := Color("24404f")
const DIM := Color("86a3b0")
const PALE := Color("eef6f8")
const ACCENT := Color("35d3e6")
const AMBER := Color("ffb02e")
const RED := Color("ff5146")
const FROM := 0.75 * PI          # where a dial begins
const ROUND := 1.5 * PI          # and how far round it goes

var boat          # live_boat.gd
var yard          # live_boats.gd
var small := false
var sheet := Vector2(1024, 578)
var bold := FontVariation.new()


func begin(whose, owner_yard, paper: Vector2) -> void:
	boat = whose
	yard = owner_yard
	size = paper
	small = paper.x < 600.0
	sheet = Vector2(512, 512 * paper.y / paper.x) if small else Vector2(1024, 1024 * paper.y / paper.x)
	bold.base_font = ThemeDB.fallback_font
	bold.variation_embolden = 0.5
	var back := ColorRect.new()
	back.color = BACK
	back.size = paper
	back.show_behind_parent = true
	add_child(back)
	_ready_page()


func _ready_page() -> void:
	pass


## Nearer or farther, for the pages that have a scale. round_: begins again at the other end.
func zoom(_by: int, _round: bool) -> void:
	pass


static func stepped(now: int, by: int, count: int, round_: bool) -> int:
	return posmod(now + by, count) if round_ else clampi(now + by, 0, count - 1)


## Time goes on between two drawings.
func move(_delta: float) -> void:
	pass


func _draw() -> void:
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE * size.x / sheet.x)
	paint()
	_warn()


func paint() -> void:
	pass


## The worst that is wrong, across the top of every page.
func _warn() -> void:
	var wrong: Array = boat.engines.warnings()
	if wrong.is_empty() or (not wrong[0][1] and not warns_softly()):
		return
	var tall := 58.0
	var hue := RED if wrong[0][1] else AMBER
	var pulse := 1.0 if not wrong[0][1] or fmod(Time.get_ticks_msec() * 0.001, 1.0) < 0.65 else 0.55
	draw_rect(Rect2(0, 0, sheet.x, tall), hue * Color(pulse, pulse, pulse))
	words(wrong[0][0] + ("   +%d" % (wrong.size() - 1) if wrong.size() > 1 else ""), Vector2(sheet.x * 0.5, 43), 38, Color(0.05, 0.03, 0.02), 0, true)


func warns_softly() -> bool:
	return false


## Words on a line: align -1 starts them at the place, 0 puts their middle there, 1 ends them there.
func words(text: String, at: Vector2, tall: int, hue := PALE, align := -1, heavy := false) -> void:
	var font: Font = bold if heavy else ThemeDB.fallback_font
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall).x
	draw_string(font, at - Vector2(wide * (align + 1) * 0.5, 0), text, HORIZONTAL_ALIGNMENT_LEFT, -1, tall, hue)


func panel(box: Rect2, hue := PANEL, edge := RIM) -> void:
	var skin := StyleBoxFlat.new()
	skin.bg_color = hue
	skin.border_color = edge
	skin.set_border_width_all(2)
	skin.set_corner_radius_all(12)
	draw_style_box(skin, box)


## A number with its name over it and its unit behind it.
func figure(box: Rect2, name: String, value: String, unit: String, tall: int, hue := PALE) -> void:
	panel(box)
	words(name, box.position + Vector2(18, 36), 28, DIM)
	words(unit, Vector2(box.end.x - 16, box.position.y + 36), 28, DIM, 1)
	words(value, Vector2(box.get_center().x, box.end.y - (box.size.y - 40 - tall * 0.72) * 0.5), tall, hue, 0, true)


## A round dial. red is where its last stretch begins, and steps how many numbers stand round it, in units of per.
func dial(middle: Vector2, radius: float, value: float, high: float, red: float, steps: int, per: float, name: String, text: String, hue := ACCENT) -> void:
	draw_circle(middle, radius, PANEL, true, -1, true)
	draw_arc(middle, radius, 0, TAU, 72, RIM, 3.0, true)
	var track := radius * 0.86
	draw_arc(middle, track, FROM, FROM + ROUND, 64, Color("1b323f"), radius * 0.10, true)
	draw_arc(middle, track, FROM + ROUND * red / high, FROM + ROUND, 24, Color(RED, 0.75), radius * 0.10, true)
	var share := clampf(value / high, 0.0, 1.0)
	if share > 0.004:
		draw_arc(middle, track, FROM, FROM + ROUND * share, 64, RED if value > red else hue, radius * 0.10, true)
	for n in steps + 1:
		var way := Vector2.from_angle(FROM + ROUND * n / steps)
		draw_line(middle + way * radius * 0.78, middle + way * radius * 0.70, PALE, 3.0, true)
		if radius > 100.0:
			words(str(roundi(high * n / steps / per)), middle + way * radius * 0.56 + Vector2(0, 11), 30, DIM, 0)
	var point := Vector2.from_angle(FROM + ROUND * share)
	draw_line(middle + point * radius * 0.30, middle + point * radius * 0.92, PALE, 6.0, true)
	words(text, middle + Vector2(0, radius * 0.16), roundi(radius * 0.38), PALE, 0, true)
	words(name, middle + Vector2(0, radius * 0.86), roundi(maxf(radius * 0.17, 24)), DIM, 0)


## A level with its name on the left and its number on the right.
func bar(box: Rect2, name: String, text: String, share: float, hue := ACCENT) -> void:
	words(name, box.position + Vector2(0, 30), 30, DIM)
	words(text, Vector2(box.end.x, box.position.y + 30), 32, PALE, 1, true)
	var rail := Rect2(box.position.x, box.end.y - 18, box.size.x, 14)
	draw_rect(rail, Color("1b323f"))
	draw_rect(Rect2(rail.position, Vector2(rail.size.x * clampf(share, 0.0, 1.0), rail.size.y)), hue)


## A boat seen from above, its bow to heading (radians, clockwise from north).
func craft(at: Vector2, heading: float, long: float, hue: Color, filled := true) -> void:
	var turned := Transform2D(heading, at)
	var shape := turned * PackedVector2Array([Vector2(0, -long * 0.6), Vector2(long * 0.26, -long * 0.1), Vector2(long * 0.24, long * 0.45), Vector2(-long * 0.24, long * 0.45), Vector2(-long * 0.26, -long * 0.1)])
	if filled:
		draw_colored_polygon(shape, hue)
	shape.append(shape[0])
	draw_polyline(shape, Color("04090d") if filled else hue, 3.0, true)
