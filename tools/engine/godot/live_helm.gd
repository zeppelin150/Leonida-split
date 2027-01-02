extends Node
## Whoever sits at the wheel: the camera in the skipper's seat, and the keys that work levers, wheel and joystick.

const TURN := 0.9          # how fast the wheel goes over, of its whole way in a second
const BACK := 0.30          # and how fast it comes back by itself
const LEVER := 42.0          # degrees a second
const SLOW := 4.5          # knots up to which the joystick works
const WIDE := 68.0
const CLOSE := 24.0          # the view while the right button is held, to read a screen

var world
var yard          # live_boats.gd
var boat          # the one she steers, or nothing
var station := {}
var number := 1
var look := Vector2.ZERO
var feigned := {}          # for the tests: what the keys would say


func seated() -> bool:
	return boat != null


func sit(whose, n: int) -> void:
	boat = whose
	number = n
	station = boat.rig.stations[n - 1]
	look = Vector2(0.0, -0.16)
	world.player.frozen = true
	world.player.flying = false
	world.player.velocity = Vector3.ZERO
	boat.crew = true
	point()
	world._write_help()


func rise() -> void:
	if boat == null:
		return
	var player = world.player
	player.camera.transform = Transform3D(Basis(Vector3.RIGHT, look.y), Vector3.UP * 1.68)
	player.let_go()
	player.position = yard.extras.free_spot(boat, boat.vector(station.stand)) + Vector3.UP * 0.05
	player.velocity = Vector3.ZERO
	boat.nudge = Vector2.ZERO
	boat = null
	world._write_help()
	yard.keep()


func _held(name: String, more: Key, less: Key) -> float:
	if feigned.has(name):
		return feigned[name]
	return float(Input.is_physical_key_pressed(more)) - float(Input.is_physical_key_pressed(less))


func move(delta: float) -> void:
	var push := _held("levers", KEY_W, KEY_S)
	if push != 0.0:
		boat.push_levers(push * LEVER * delta)
	var turn := _held("wheel", KEY_D, KEY_A)
	if turn != 0.0:
		if boat.on.get("autopilot", false):
			boat.turn_on("autopilot", false)
		boat.wheel = move_toward(boat.wheel, turn, TURN * delta)
	elif not boat.on.get("autopilot", false):
		boat.wheel = move_toward(boat.wheel, 0.0, BACK * delta)
	var powered: bool = boat.engines.running() or boat.engines.silent()
	var nudge := Vector2(_held("aside", KEY_RIGHT, KEY_LEFT), _held("ahead", KEY_UP, KEY_DOWN))
	boat.nudge = nudge if powered and boat.motion.knots() < SLOW and not boat.all("joystick").is_empty() else Vector2.ZERO


## Puts the camera in the seat. It goes with the boat, so the horizon tips and not the helm.
func point() -> void:
	var player = world.player
	if feigned.has("away"):          # a picture from elsewhere
		return
	var head: Transform3D = boat.transform * Transform3D(Basis(Vector3.UP, look.x) * Basis(Vector3.RIGHT, look.y), boat.vector(station.eye))
	player.rotation.y = boat.motion.yaw + look.x
	player.position = head.origin - Vector3.UP * 1.68
	player.camera.global_transform = head
	var lens := CLOSE if feigned.get("lens", 0.0) > 0.0 or (Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED) else WIDE
	player.camera.fov = lerpf(player.camera.fov, lens, 0.18)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		yard.zoom(-1 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1)
	elif boat and event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var speed: float = 0.0022 * world.player.camera.fov / WIDE
		look.x = clampf(look.x - event.relative.x * speed, -2.6, 2.6)
		look.y = clampf(look.y - event.relative.y * speed, -1.3, 1.1)


func key(event: InputEventKey) -> bool:
	if boat == null:
		return false
	match event.physical_keycode:
		KEY_E: yard.use()
		KEY_ESCAPE: rise()
		KEY_X: boat.set_levers(0.0)
		KEY_Q: yard.zoom(1, true)
		KEY_T, KEY_P, KEY_O, KEY_G: return false
		KEY_BRACKETLEFT, KEY_BRACKETRIGHT:
			rise()
			return false
	return true


func hint() -> String:
	return "W S throttles, X neutral     A D wheel     arrows joystick (slow)     right button: look closer     Q or wheel: chart range     E or Esc: get up"


func reading() -> String:
	var engines = boat.engines
	var drive := "on battery" if engines.silent() and not engines.running() else "engines running" if engines.running() else "engines stopped: look at a start button and press E"
	var under := maxf(boat.motion.under, 0.0)
	return "%s     %.1f knots, heading %s, %s under the keel, %s" % [yard.name_of(boat.key), boat.motion.knots(), boat.compass_point(), "%.1f m" % under if under < 38.0 else "deep water", drive]
