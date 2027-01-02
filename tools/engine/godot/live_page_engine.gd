extends "res://live_paint.gd"
## The engines: how fast they turn, how warm they are, their oil, her speed, and what is left in tanks and batteries.

func warns_softly() -> bool:
	return true


func paint() -> void:
	if small:
		_small()
		return
	var sides: Array = boat.engines.sides
	var high := 4000.0 if boat.engines.kind == "displacement" else 3000.0
	for n in sides.size():
		var one: Dictionary = boat.engines.each[sides[n]]
		var x := 190.0 if n == 0 else 834.0
		dial(Vector2(x, 232), 168, one.rpm, high, boat.engines.most() * 1.03, int(high / 500.0), 100.0, ("%s  x100" % ("stbd" if sides[n] == "starboard" else sides[n]).to_upper()).strip_edges(), str(roundi(one.rpm / 10.0) * 10))
		_gauges(Rect2(x - 168, 418, 336, 140), one)
	_middle(sides)


func _gauges(box: Rect2, one: Dictionary) -> void:
	var hot: bool = one.temp > boat.engines.HOT
	var dry: bool = one.running and one.oil < 1.3
	bar(Rect2(box.position, Vector2(box.size.x, 62)), "COOLANT", "%d °C" % roundi(one.temp), (one.temp - 20.0) / 100.0, RED if hot else ACCENT)
	bar(Rect2(box.position + Vector2(0, 76), Vector2(box.size.x, 62)), "OIL", "%.1f bar" % one.oil, one.oil / 6.0, RED if dry else ACCENT)


func _middle(sides: Array) -> void:
	var single := sides.size() == 1
	var box := Rect2(420, 64, 580, 222) if single else Rect2(386, 64, 252, 222)
	panel(box)
	words("%.1f" % boat.motion.knots(), Vector2(box.get_center().x, 166), 112, PALE, 0, true)
	words("KNOTS", Vector2(box.get_center().x, 202), 30, DIM, 0)
	for n in sides.size():
		_gear(Vector2(box.get_center().x + (0.0 if single else -62.0 if n == 0 else 62.0), 268), boat.engines.each[sides[n]].lever)
	_drive(Rect2(box.position.x, 298, box.size.x, 56))
	_tanks(Rect2(box.position.x, 366, box.size.x, 56), "BATTERIES" if single else "BATTERY")


func _gear(at: Vector2, push: float) -> void:
	words("N" if push == 0.0 else "F" if push > 0.0 else "R", at, 54, DIM if push == 0.0 else ACCENT, 0, true)


func _tanks(low: Rect2, cells: String) -> void:
	var engines = boat.engines
	bar(low, "FUEL", "%d l" % roundi(engines.fuel), engines.fuel / engines.tank, AMBER if engines.fuel < engines.tank * 0.12 else ACCENT)
	low.position.y += 70.0
	bar(low, cells, "%d%%" % roundi(100.0 * engines.charge / engines.cells), engines.charge / engines.cells, AMBER if engines.charge < engines.cells * 0.15 else ACCENT)
	if engines.hybrid:
		low.position.y += 70.0
		bar(low, "SUN", "%.1f kW" % engines.sun, engines.sun / 3.2)


## What drives her: diesel, or a hybrid's batteries.
func _drive(box: Rect2) -> void:
	var engines = boat.engines
	var text := "DIESEL" if engines.running() else "ELECTRIC" if engines.silent() else "STOPPED"
	var hue := Color("3ddc84") if text == "ELECTRIC" else ACCENT if text == "DIESEL" else DIM
	panel(box, hue.darkened(0.78), hue)
	if text == "ELECTRIC" and engines.flow < -1.0:
		text = "SILENT %.0f kW" % -engines.flow
	words(text, box.get_center() + Vector2(0, 12), 34, hue, 0, true)


func _small() -> void:
	var engines = boat.engines
	var wide: float = sheet.x / engines.sides.size()
	for n in engines.sides.size():
		var one: Dictionary = engines.each[engines.sides[n]]
		var x: float = wide * (n + 0.5)
		if n:
			draw_line(Vector2(wide, 14), Vector2(wide, 200), RIM, 3.0)
		words(engines.sides[n].to_upper() if engines.sides[n] else "ENGINE", Vector2(x, 38), 30, DIM, 0)
		words(str(roundi(one.rpm / 10.0) * 10), Vector2(x, 104), 72, ACCENT, 0, true)
		words("rpm", Vector2(x, 132), 26, DIM, 0)
		words("%d°" % roundi(one.temp), Vector2(x - 62, 186), 42, RED if one.temp > engines.HOT else PALE, 0, true)
		words("%.1f b" % one.oil, Vector2(x + 62, 186), 42, RED if one.running and one.oil < 1.3 else PALE, 0, true)
	var y := sheet.y - 78.0
	bar(Rect2(20, y, sheet.x * 0.5 - 36, 62), "FUEL", "%d%%" % roundi(100.0 * engines.fuel / engines.tank), engines.fuel / engines.tank)
	bar(Rect2(sheet.x * 0.5 + 16, y, sheet.x * 0.5 - 36, 62), "BATT", "%d%%" % roundi(100.0 * engines.charge / engines.cells), engines.charge / engines.cells, Color("3ddc84") if engines.silent() else ACCENT)
