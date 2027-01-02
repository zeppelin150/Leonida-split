extends "res://live_paint.gd"
## What is switched on, and how her tanks, batteries and bilge are.

const NAMES := {"nav_lights": "Nav lights", "deck_lights": "Deck lights", "cabin_lights": "Cabin lights", "blower": "Blower", "bilge": "Bilge pump", "horn": "Horn", "windlass": "Anchor", "wipers": "Wipers", "autopilot": "Autopilot"}


func warns_softly() -> bool:
	return true


func paint() -> void:
	var what: Array = NAMES.keys().filter(func(one): return boat.on.has(one))
	if small:
		what = what.slice(0, 8)
	var wide := 300.0 if small else 660.0
	var across := 2
	var rows := ceili(what.size() / float(across))
	var top := 12.0 if boat.engines.warnings().is_empty() else 68.0
	var cell := Vector2(wide / across, (sheet.y - top - 8.0) / maxi(rows, 1))
	for n in what.size():
		_tile(Rect2(Vector2(12 + (n % across) * cell.x, top + (n / across) * cell.y), cell - Vector2(12, 10)), what[n])
	_levels(Rect2(wide + 26.0, top + 4.0, sheet.x - wide - 46.0, sheet.y - top))


func _tile(box: Rect2, what: String) -> void:
	var yes: bool = boat.on[what]
	panel(box, Color("0d3a45") if yes else PANEL, ACCENT if yes else RIM)
	var y := box.get_center().y
	if small:
		words(NAMES[what].get_slice(" ", 0), Vector2(box.position.x + 12, y + 10), 28, PALE if yes else DIM)
		return
	draw_circle(Vector2(box.position.x + 34, y), 14.0, ACCENT if yes else Color("1b323f"), true, -1, true)
	words(NAMES[what], Vector2(box.position.x + 60, y + 11), 30, PALE if yes else DIM)
	words(_state(what, yes), Vector2(box.end.x - 14, y + 11), 29, ACCENT if yes else DIM, 1, true)


func _state(what: String, yes: bool) -> String:
	if what == "windlass":
		return "HOLDS" if boat.anchored() else "DOWN" if yes else "UP"
	return ("%03d" % (roundi(fposmod(-rad_to_deg(boat.course), 360.0)) % 360)) if what == "autopilot" and yes else "ON" if yes else "OFF"


func _levels(box: Rect2) -> void:
	var engines = boat.engines
	var rows := [["FUEL", "%d%%" % roundi(100.0 * engines.fuel / engines.tank), engines.fuel / engines.tank, engines.fuel < engines.tank * 0.12],
			["BATT" if small else "BATTERY", "%d%%" % roundi(100.0 * engines.charge / engines.cells), engines.charge / engines.cells, engines.charge < engines.cells * 0.15],
			["BILGE", "%d cm" % roundi(engines.water * 100.0), engines.water / 0.5, engines.water > 0.25]]
	if engines.hybrid and not small:
		rows.append(["SUN", "%.1f kW" % engines.sun, engines.sun / 3.2, false])
	var tall := 76.0 if small else 92.0
	for n in rows.size():
		bar(Rect2(box.position + Vector2(0, n * tall), Vector2(box.size.x, 58)), rows[n][0], rows[n][1], rows[n][2], AMBER if rows[n][3] else ACCENT)
	if not small:
		_flow(box.position.x, box.end.x)


## What goes into the batteries or comes out of them, and how long her engines have run.
func _flow(left: float, right: float) -> void:
	var flow: float = boat.engines.flow
	words("%s%.1f kW" % ["+" if flow > 0.0 else "", flow], Vector2(left, sheet.y - 76), 40, Color("3ddc84") if flow > 0.0 else PALE, -1, true)
	words("batteries", Vector2(right, sheet.y - 76), 28, DIM, 1)
	words("%.1f h" % boat.engines.hours, Vector2(left, sheet.y - 24), 40, PALE, -1, true)
	words("engine hours", Vector2(right, sheet.y - 24), 28, DIM, 1)
