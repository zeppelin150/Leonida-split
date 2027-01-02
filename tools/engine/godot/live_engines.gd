extends RefCounted
## The engines of a boat, her tanks and batteries, and how worn everything in her engine room is.

const PACE := 12.0          # engine hours that pass in an hour at the helm, or nothing would ever wear
const IDLE := 620.0
const MOST := {"planing": 2450.0, "displacement": 2900.0}
const SILENT := 6.0          # knots a hybrid makes on her batteries
const HOT := 100.0          # degrees at which the warning comes
const BOILS := 109.0          # and at which an engine saves itself by going no faster than idle

## What there is to service: what one does about it, how it is called when it is good, worn and bad, and how many hours it lasts.
const JOBS := {
	"oil": ["change the oil", "clean", "dark", "black and low", 30.0],
	"dipstick": ["top up the oil", "at the full mark", "halfway down", "barely wet", 30.0],
	"oil_filter": ["fit a new oil filter", "clean", "half full of dirt", "clogged", 36.0],
	"fuel_filter": ["fit new fuel filters", "clear", "filling up", "clogged", 24.0],
	"impeller": ["fit a new impeller", "sound", "blades cracking", "blades torn off", 22.0],
	"belt": ["fit a new belt", "tight", "glazed and slipping", "about to go", 28.0],
	"coolant": ["top up the coolant", "full", "low", "nearly empty", 34.0],
	"air_filter": ["clean the air filter", "clean", "dusty", "choked", 40.0],
	"motor": ["check the motor's brushes and bearings", "runs true", "a little play in it", "worn", 80.0],
	"strainer": ["clear the sea strainer", "clear", "weed in the basket", "blocked", 16.0],
	"water_trap": ["drain the water trap", "dry", "some water in it", "full of water", 20.0],
	"battery": ["clean the terminals and top up the cells", "holds its charge", "tired", "won't hold a charge", 60.0],
	"inverter": ["clean the inverter's fan", "cool", "warm", "overheating", 70.0],
	"generator": ["service the generator", "runs smoothly", "runs rough", "hard to start", 40.0],
	"fire_bottle": ["charge the fire bottle", "in the green", "losing pressure", "empty", 120.0],
	"bilge": ["clear the bilge pump", "clear", "slow", "blocked", 30.0],
	"panel": ["tighten the plugs behind the panel", "all plugs tight", "one lamp flickers", "loose plugs", 90.0]}

var hybrid := false
var kind := "displacement"
var sides: Array = []          # port and starboard, or one without a name
var each := {}          # side -> {running, crank, rpm, temp, oil, lever, push, load}
var state := {}          # service point -> how good it still is, 1 to 0
var power := 100.0          # kilowatts of one engine
var tank := 1000.0          # litres
var fuel := 1000.0
var cells := 20.0          # kilowatt hours
var charge := 20.0
var flow := 0.0          # kilowatts into the batteries, or out of them
var sun := 0.0          # kilowatts from the roof
var burning := 0.0          # litres an hour
var hours := 0.0
var water := 0.02          # in the bilge, metres
var quiet_cap := 0.1          # the share of full thrust the electric motors can give


func _init(rig: Dictionary, quiet: float, kilowatts: float) -> void:
	hybrid = rig.engines.kind == "hybrid"
	kind = rig.drive.kind
	sides = ["port", "starboard"] if int(rig.engines.count) == 2 else [""]
	quiet_cap = quiet
	power = kilowatts / sides.size()
	tank = roundf(float(rig.drive.mass_t) * 9.0) * 10.0
	fuel = tank * 0.8
	cells = float(rig.drive.mass_t) * 4.0 if hybrid else 12.0
	charge = cells * 0.9
	for side in sides:
		each[side] = {"running": false, "crank": 0.0, "rpm": 0.0, "temp": 28.0, "oil": 0.0, "lever": 0.0, "push": 0.0, "load": 0.0}
	for n in rig.get("service", []).size():
		state[key(rig.service[n])] = 0.62 + 0.38 * absf(sin(n * 7.7 + 1.0))          # she isn't new


static func key(point: Dictionary) -> String:
	return "%s_%s" % [point.what, point.side] if point.has("side") else str(point.what)


func most() -> float:
	return MOST[kind]


## The state of something, for one engine or the whole boat. What she hasn't got can't fail.
func good(what: String, side := "") -> float:
	return minf(state.get("%s_%s" % [what, side], 1.0), state.get(what, 1.0))


## Turns an engine over. Says why if it won't.
func start(side: String) -> String:
	if each[side].running or each[side].crank > 0.0:
		return ""
	if good("battery") < 0.12:
		return "The starter only clicks. The battery needs looking after"
	if fuel <= 0.0:
		return "It turns but doesn't catch. The tank is empty"
	each[side].crank = 1.2
	return ""


func stop(side: String) -> void:
	each[side].running = false
	each[side].crank = 0.0


func running() -> bool:
	return sides.any(func(side): return each[side].running)


## Whether she is being pushed by her electric motors.
func silent() -> bool:
	return hybrid and not running() and charge > cells * 0.04


func move(delta: float, daylight: float, blower: bool, moored: bool) -> void:
	burning = 0.0
	flow = -0.3
	sun = 3.2 * daylight if hybrid else 0.0
	for side in sides:
		_turn(each[side], side, delta, blower)
	flow += sun + (11.0 if moored else 0.0)
	var age := delta / 3600.0 * PACE
	charge = clampf(charge + flow * age, 0.0, cells * lerpf(0.4, 1.0, good("battery")))
	fuel = clampf(fuel - burning * age + (tank * delta / 60.0 if moored and not running() else 0.0), 0.0, tank)
	water = clampf(water + age * 0.004, 0.0, 0.6)
	if running():
		hours += age
		wear(age)


func _turn(one: Dictionary, side: String, delta: float, blower: bool) -> void:
	if one.crank > 0.0:
		one.crank -= delta
		one.rpm = 190.0 + 40.0 * sin(one.crank * 40.0)
		if one.crank <= 0.0:
			one.running = true
	if one.running:
		_burn(one, side, delta, blower)
	else:
		_rest(one, delta)


func _burn(one: Dictionary, side: String, delta: float, blower: bool) -> void:
	var breath := minf(minf(good("fuel_filter", side), good("water_trap", side)), 0.3 + good("air_filter", side))
	var limit := most() * lerpf(0.42, 1.0, smoothstep(0.05, 0.5, breath))
	if one.temp > BOILS:
		limit = IDLE * 1.4
	var want := clampf(lerpf(IDLE, most(), absf(one.lever)), IDLE, limit)
	one.rpm = move_toward(one.rpm, want + sin(Time.get_ticks_msec() * 0.011) * 4.0, delta * most() * 0.32)
	one.load = pow(one.rpm / most(), 3.0) * (1.0 if one.lever != 0.0 else 0.4)
	one.push = signf(one.lever) * pow(one.rpm / most(), 2.0) * (1.0 if one.lever > 0.0 else 0.55)
	var cooling := smoothstep(0.02, 0.5, minf(minf(good("impeller", side), good("strainer", side)), good("coolant", side) + 0.1))
	var heat: float = 79.0 + 7.0 * one.load + (1.0 - cooling) * (14.0 + 36.0 * sqrt(one.load)) - (1.5 if blower else 0.0)
	one.temp = lerpf(one.temp, heat, 1.0 - exp(-delta / 14.0))
	var oil := minf(minf(good("oil", side), good("dipstick", side)), good("oil_filter", side) + 0.15)
	one.oil = lerpf(one.oil, lerpf(1.6, 4.6, one.rpm / most()) * lerpf(0.3, 1.0, smoothstep(0.0, 0.5, oil)), 1.0 - exp(-delta * 2.0))
	burning += power * 0.24 * maxf(one.load, 0.02)
	flow += (power * 0.16 if hybrid else 2.2) * lerpf(0.1, 1.0, smoothstep(0.05, 0.4, good("belt", side)))
	if fuel <= 0.0:
		one.running = false


## A stopped engine cools down. In a hybrid the motor behind it turns the shaft.
func _rest(one: Dictionary, delta: float) -> void:
	one.temp = lerpf(one.temp, 28.0, 1.0 - exp(-delta / 90.0))
	one.oil = lerpf(one.oil, 0.0, 1.0 - exp(-delta * 3.0))
	one.load = 0.0
	if one.crank <= 0.0:
		one.rpm = move_toward(one.rpm, 0.0, delta * 900.0)
	var pull: float = absf(one.lever) * quiet_cap if silent() else 0.0
	one.push = move_toward(one.push, signf(one.lever) * pull, delta * quiet_cap * 0.5)
	flow -= absf(one.push) * power * 0.5


func wear(age: float) -> void:
	for point: String in state:
		var what := _what(point)
		var side := point.trim_prefix(what).trim_prefix("_")
		if side == "" or (each.has(side) and each[side].running):
			state[point] = maxf(state[point] - age / JOBS.get(what, ["", "", "", "", 60.0])[4], 0.0)


static func _what(point: String) -> String:
	return point.trim_suffix("_port").trim_suffix("_starboard")


## What touching the ground does: sand in the cooling water, a knock for the impellers, and some water in the bilge.
func knock(force: float) -> void:
	for point: String in state:
		if _what(point) in ["strainer", "impeller"]:
			state[point] = maxf(state[point] - force * (0.5 if point.begins_with("strainer") else 0.3), 0.0)
	water = minf(water + force * 0.12, 0.6)


func words(point: Dictionary) -> String:
	var left: float = state[key(point)]
	var job: Array = JOBS.get(point.what, ["see to it", "good", "worn", "bad", 60.0])
	return job[1] if left > 0.62 else job[2] if left > 0.25 else job[3]


func job(point: Dictionary) -> String:
	return JOBS.get(point.what, ["see to it"])[0]


## Puts something right. Oil and its dipstick are the same oil.
func mend(point: Dictionary) -> void:
	state[key(point)] = 1.0
	for twin in {"oil": ["dipstick"], "dipstick": ["oil"]}.get(point.what, []):
		var other := "%s_%s" % [twin, point.side] if point.has("side") else str(twin)
		if state.has(other):
			state[other] = maxf(state[other], 0.9)


## What is wrong, the worst first: [words, whether it is urgent].
func warnings() -> Array:
	var out := []
	for side: String in sides:
		out.append_array(_warnings_of(side))
	if water > 0.25:
		out.append(["WATER IN BILGE", true])
	if fuel < tank * 0.12:
		out.append(["FUEL LOW", false])
	if charge < cells * 0.15:
		out.append(["BATTERY LOW", false])
	out.sort_custom(func(a, b): return a[1] and not b[1])
	return out


func _warnings_of(side: String) -> Array:
	var out := []
	var one: Dictionary = each[side]
	var name := "%s ENGINE" % side.to_upper() if side else "ENGINE"
	if one.temp > HOT:
		out.append(["%s HOT, %d°" % [name, roundi(one.temp)], true])
	if one.running and one.oil < 1.3:
		out.append(["%s OIL LOW" % name, true])
	if one.running and minf(good("fuel_filter", side), good("water_trap", side)) < 0.3:
		out.append(["%s FUEL FILTER" % name, false])
	return out


func keep() -> Dictionary:
	return {"state": state, "fuel": fuel, "charge": charge, "hours": hours, "water": water}


func recall(old: Dictionary) -> void:
	for point in old.get("state", {}):
		if state.has(point):
			state[point] = float(old.state[point])
	for what in ["fuel", "charge", "hours", "water"]:
		set(what, float(old.get(what, get(what))))
