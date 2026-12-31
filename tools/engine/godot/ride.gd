extends Node3D
## The jet the viewer can ride in. Walk up to its steps on either apron, board, and fly to the other island: at a
## window, on the flight deck, or watching from outside.

const LinkPlane := preload("res://link_plane.gd")
const Flights := preload("res://flights.gd")
# name, where the eye is (right, up and back from the middle of the jet), which way it looks at first (degrees left and up), and whether it's inside
const VIEWS := [["Right window", Vector3(0.71, 2.40, -1.40), Vector2(-85, -11), true], ["Left window", Vector3(-0.71, 2.40, -1.40), Vector2(85, -11), true], ["Flight deck", Vector3(0.0, 2.58, -4.4), Vector2(0, -4), true],
		["From behind", Vector3(0, 2.4, 30.0), Vector2(0, -10), false], ["From the side", Vector3(0, 2.0, 24.0), Vector2(70, -5), false]]
const FOOT := Vector3(-3.1, 0.0, -3.37)          # the bottom step
const REACH := 8.0          # how near the steps the viewer has to be to board
const PATIENCE := 25.0          # seconds it waits for the runway before others are told to make way
const LAST_LEG := 32.0          # where skipping ahead goes to, in seconds before it lands

var main
var plane: LinkPlane
var act := "parked"             # parked, boarding, flying, arrived
var prompt := ""
var jet := Node3D.new()
var outside := MeshInstance3D.new()
var wing := MeshInstance3D.new()
var cabin := MeshInstance3D.new()
var camera := Camera3D.new()
var solid := CollisionShape3D.new()
var engines := AudioStreamPlayer.new()
var veil := ColorRect.new()
var models: Array = []          # parked with the door open, wheels down, wheels up
var view := 0
var look := Vector2.ZERO        # how far the viewer has turned their head, in radians
var after_dark := Callable()    # what to do once the screen is black
var waited := 0.0


func fill(world, meshes: Dictionary, data: Dictionary) -> void:
	main = world
	plane = LinkPlane.new(data)
	for n in 3:
		models.append(meshes["event-ride_jet-%d" % n])
	wing.mesh = meshes["event-ride_wing-0"]
	cabin.mesh = meshes["event-ride_cabin-0"]
	add_child(jet)
	for part in [outside, wing, cabin, camera]:
		jet.add_child(part)
	var body := StaticBody3D.new()
	solid.shape = models[0].create_trimesh_shape()
	body.add_child(solid)
	jet.add_child(body)
	camera.near = 0.04
	camera.far = 30000.0
	camera.fov = 70.0
	engines.stream = main.sounds._sound("jet")
	add_child(engines)
	var layer := CanvasLayer.new()
	layer.layer = 5
	add_child(layer)
	veil.color = Color(0, 0, 0, 0)
	veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(veil)
	for n in main.islands.size():
		main.islands[n].flights.guests.append(plane)
	_show()


## It's always waiting at the island the viewer is at.
func come_to(island: int) -> void:
	if act == "parked":
		_port().reserved = false
		plane.settle(island)


func on() -> bool:
	return act != "parked"


func indoors() -> bool:
	return on() and VIEWS[view][3]


func move(delta: float) -> void:
	position = main.islands[0].position
	_fade(delta)
	prompt = ""
	match act:
		"parked":
			_wait_for_company()
		"flying":
			_fly(delta)
		"arrived":
			prompt = "E: step off at %s" % main.islands[plane.from].info.name
	plane.follow(delta)
	jet.transform = plane.pose()
	if on():
		main.player.position = jet.global_position - Vector3.UP * 1.68
		main.player.velocity = Vector3.ZERO
		_point_camera()
		_hum()


## Offers a seat to whoever stands at the steps, and keeps the taxiway clear while they are near.
func _wait_for_company() -> void:
	var gap: float = jet.global_transform.origin.distance_to(main.player.position)
	_port().reserved = gap < 45.0 and not main.player.flying
	if (jet.global_transform * FOOT).distance_to(main.player.position) < REACH:
		prompt = "E: board the jet to %s" % main.islands[1 - plane.from].info.name


func _port():
	return main.islands[plane.from].flights


## Takes the viewer to the jet, wherever they are, and leaves them on the apron in front of its steps.
func call_for_it() -> void:
	if act == "parked":
		main.here.stage.look_away()
		main.player.flying = false
		main.player.put(jet.global_transform * (FOOT + Vector3(-6.0, 0.2, -3.2)), jet.global_transform * Vector3(0, 1.4, 0.4))


func board() -> void:
	act = "boarding"
	waited = 0.0
	view = 0
	look = Vector2.ZERO
	main.player.frozen = true
	main.player.flying = true
	_blackout(func():
		camera.make_current()
		act = "flying"
		_show())


func step_off() -> void:
	_blackout(func():
		act = "parked"
		engines.stop()
		main.player.camera.make_current()
		main.player.let_go()
		main.player.flying = false
		var foot := jet.global_transform * (FOOT + Vector3(-1.4, 0.15, 0))
		main.player.put(foot, foot + jet.global_basis * Vector3(-10, 0, -4))
		_show())


func _fly(delta: float) -> void:
	plane.time += delta
	var trip := plane.trip()
	match plane.state:
		"rest":
			waited += delta
			var strip: String = plane.homes[plane.from].strip
			if waited > 2.5 and (_port().free_to_leave(strip, trip.clear, plane) or waited > PATIENCE):
				_port().make_way(strip)
				_port().reserved = false
				plane.go("back")
		"back":
			if plane.time >= LinkPlane.length(trip.back):
				plane.go("fly")
				plane.sure = false
				_show()
		"fly":
			_on_the_way(trip)


func _on_the_way(trip: Dictionary) -> void:
	var port = main.islands[1 - plane.from].flights
	var strip: String = plane.homes[1 - plane.from].strip
	if not plane.sure and plane.time >= trip.wait:
		plane.sure = true
		if not port.free_to_land(strip, trip.land - trip.wait, trip.off - trip.wait, plane):
			port.make_way(strip)
	var wheels := 1 if plane.time < float(trip.lift) + 5.0 or plane.time > float(trip.land) - 16.0 else 2
	if outside.mesh != models[wheels]:
		outside.mesh = models[wheels]
	if plane.time >= LinkPlane.length(trip.track):
		plane.settle(1 - plane.from)
		act = "arrived"
		_show()


## Where skipping ahead leads, in seconds along the way: from the air to the last stretch, and from the runway to the stand. A minus when there is too little left to be worth it.
func _further_on() -> float:
	if act != "flying" or plane.state != "fly":
		return -1.0
	var trip := plane.trip()
	var stand := LinkPlane.length(trip.track) - 1.0
	var to: float = trip.land - LAST_LEG if plane.time < trip.land else stand
	return to if plane.time < to - 8.0 and (plane.time > float(trip.off) or plane.time > float(trip.lift) + 4.0 and to < stand) else -1.0


## The clock goes on by as much as was left out.
func skip() -> void:
	var to := _further_on()
	_blackout(func():
		main.day.skip(maxf(to - plane.time, 0.0) / 60.0)
		plane.time = maxf(to, plane.time)
		plane.way = (Flights.spot(plane.trip().track, plane.time + 0.6) - Flights.spot(plane.trip().track, plane.time)).normalized())


func _blackout(then: Callable) -> void:
	if not after_dark.is_valid():
		after_dark = then


func _fade(delta: float) -> void:
	var dark := after_dark.is_valid()
	veil.color.a = move_toward(veil.color.a, 1.0 if dark else 0.0, delta * 2.6)
	if dark and veil.color.a >= 1.0:
		var then := after_dark
		after_dark = Callable()
		then.call()


## Which parts are drawn: the whole jet, or only what can be seen from in it.
func _show() -> void:
	var inside := indoors()
	outside.visible = not inside
	wing.visible = inside
	cabin.visible = inside
	var open := act != "flying"
	solid.disabled = not open
	outside.mesh = models[0 if open else 1]


func _point_camera() -> void:
	var spot: Vector3 = VIEWS[view][1]
	var turn: Vector2 = VIEWS[view][2]
	var head := Basis(Vector3.UP, deg_to_rad(turn.x) + look.x) * Basis(Vector3.RIGHT, clampf(deg_to_rad(turn.y) + look.y, -1.45, 1.45))
	if VIEWS[view][3]:
		var rough := _roughness()
		camera.transform = Transform3D(head, spot + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * rough)
		return
	var level := Basis(Vector3.UP, atan2(-plane.way.x, -plane.way.z)) * head
	camera.global_transform = Transform3D(level, jet.global_position + Vector3.UP * spot.y + level * Vector3(0, 0, spot.z))
	camera.global_position.y = maxf(camera.global_position.y, 1.2)


## Metres of rattle: on the runway, and a little in the air.
func _roughness() -> float:
	if plane.state != "fly":
		return 0.0
	var trip := plane.trip()
	var rolling: bool = plane.time > trip.enter and plane.time < trip.lift or plane.time > trip.land and plane.time < trip.off
	return 0.0035 if rolling else 0.0005


func _hum() -> void:
	if not engines.playing and act == "flying":
		engines.play()
	var push := clampf(_speed() / 90.0, 0.0, 1.0)
	engines.pitch_scale = lerpf(0.72, 1.12, push)
	engines.volume_db = lerpf(-24.0, -13.0, push) + (0.0 if indoors() else 6.0) - (14.0 if act == "arrived" else 0.0)


func _speed() -> float:
	if plane.state != "fly":
		return 0.0
	return (Flights.spot(plane.trip().track, plane.time + 0.4) - Flights.spot(plane.trip().track, plane.time - 0.4)).length() / 0.8


func _unhandled_input(event: InputEvent) -> void:
	if on() and event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		look -= event.relative * 0.0022
		look.y = clampf(look.y, -1.3, 1.3)


## Takes the keys while someone is aboard. The clock, the weather and the light still work.
func key(event: InputEventKey) -> bool:
	if not on():
		return false
	var code := event.physical_keycode
	if code == KEY_V:
		view = (view + 1) % VIEWS.size()
		look = Vector2.ZERO
		_show()
	elif code == KEY_E and act == "arrived":
		step_off()
	elif code == KEY_E and _further_on() > 0.0:
		skip()
	return code not in [KEY_T, KEY_P, KEY_O, KEY_G]


## What the ride is up to, for the line at the top.
func reading() -> String:
	if act != "flying":
		return "Welcome to %s" % main.islands[plane.from].info.name if act == "arrived" else "Welcome aboard"
	var there: String = main.islands[1 - plane.from].info.name
	if plane.state != "fly" or plane.time < plane.trip().lift:
		return "%s. Next stop %s" % [_phase(), there]
	var left := maxi(int(float(plane.trip().land) - plane.time), 0)
	if left == 0:
		return "Landed at %s. Taxiing in" % there
	return "%s. %d m up, %d km/h, landing at %s in %d:%02d" % [_phase(), roundi(plane.at.y / 10.0) * 10, roundi(_speed() * 3.6 / 10.0) * 10, there, left / 60, left % 60]


func _phase() -> String:
	var trip := plane.trip()
	if plane.state != "fly":
		return "Pushing back" if plane.state == "back" else "Waiting for the runway"
	if plane.time < trip.lift:
		return "Taxiing to the runway" if plane.time < trip.enter else "Taking off"
	var rise := (Flights.spot(trip.track, plane.time + 1.0) - Flights.spot(trip.track, plane.time - 1.0)).y
	return "Climbing" if rise > 1.0 else "Coming down" if rise < -1.0 else "Cruising"


func hint() -> String:
	if act == "arrived":
		return prompt
	if act != "flying":
		return ""
	var ahead := "" if _further_on() < 0.0 else "     E: skip ahead to the landing" if plane.time < plane.trip().land else "     E: skip to the stand"
	return "V: %s%s" % [VIEWS[(view + 1) % VIEWS.size()][0].to_lower(), ahead]
