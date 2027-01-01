extends CharacterBody3D
## First-person walker that can also fly, and names whatever it is looking at.

const WALK := 5.0
const RUN := 14.0
const FLY := 45.0
const SWIM := 4.0
const REACH := 60.0
const STEP := 0.42          # the tallest kerb or sill you can walk up

var camera := Camera3D.new()
var flying := false
var frozen := false
var dry := false          # in a room below sea level
var torch := SpotLight3D.new()          # comes on by itself in deep water


func _ready() -> void:
	var body := CollisionShape3D.new()
	var form := CapsuleShape3D.new()
	form.radius = 0.35
	form.height = 1.8
	body.shape = form
	body.position.y = 0.9
	add_child(body)
	collision_layer = 2          # so that looking for the floor under somebody never finds you
	camera.position.y = 1.68
	camera.fov = 72.0
	camera.near = 0.08
	camera.far = 30000.0
	add_child(camera)
	torch.spot_range = 46.0
	torch.spot_angle = 38.0
	torch.light_energy = 5.0
	torch.light_color = Color(0.86, 0.95, 1.0)
	torch.visible = false
	camera.add_child(torch)
	floor_max_angle = deg_to_rad(52)
	floor_snap_length = 0.5
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func put(at: Vector3, look: Vector3) -> void:
	position = at
	velocity = Vector3.ZERO
	var way := look - at
	rotation.y = atan2(-way.x, -way.z)
	camera.rotation.x = atan2(way.y, Vector2(way.x, way.z).length())


## Holds the viewer where the event camera wants them.
func watch(eye: Vector3, aim: Vector3, lens: float) -> void:
	frozen = true
	flying = true
	put(eye - Vector3.UP * camera.position.y, aim - Vector3.UP * camera.position.y)
	camera.fov = lens


## Gives the viewer back their feet, or at least their wings.
func let_go() -> void:
	frozen = false
	camera.fov = 72.0


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		_turn(event.relative)
	elif event is InputEventMouseButton and event.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_ESCAPE:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		elif event.physical_keycode == KEY_F:
			flying = not flying


func _turn(by: Vector2) -> void:
	if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and not frozen:
		rotate_y(-by.x * 0.0022)
		camera.rotation.x = clampf(camera.rotation.x - by.y * 0.0022, -1.5, 1.5)


func _held(first: Key, second: Key) -> float:
	return 1.0 if Input.is_physical_key_pressed(first) or Input.is_physical_key_pressed(second) else 0.0


func _physics_process(delta: float) -> void:
	if frozen:
		return
	var ahead := _held(KEY_S, KEY_DOWN) - _held(KEY_W, KEY_UP)
	var across := _held(KEY_D, KEY_RIGHT) - _held(KEY_A, KEY_LEFT)
	var fast := Input.is_physical_key_pressed(KEY_SHIFT)
	if flying:
		_fly(ahead, across, fast)
	elif position.y < -1.25 and not dry:
		_swim(ahead, across, fast, delta)
	else:
		_walk(ahead, across, fast, delta)
	move_and_slide()


func _fly(ahead: float, across: float, fast: bool) -> void:
	var rise := _held(KEY_SPACE, KEY_E) - _held(KEY_C, KEY_Q)
	var way := camera.global_basis * Vector3(across, 0, ahead) + Vector3.UP * rise
	velocity = way.limit_length(1.0) * FLY * (4.0 if fast else 1.0)


## Swims where the camera looks. Left alone, you drift up until your head is out.
func _swim(ahead: float, across: float, fast: bool, delta: float) -> void:
	var rise := _held(KEY_SPACE, KEY_E) - _held(KEY_C, KEY_Q)
	var way := (camera.global_basis * Vector3(across, 0, ahead) + Vector3.UP * rise).limit_length(1.0) * SWIM * (2.5 if fast else 1.0)
	if way.length_squared() < 0.01:
		way.y = clampf(-1.35 - position.y, -0.3, 0.3)
	velocity = velocity.lerp(way, minf(delta * 4.0, 1.0))
	if position.y > -1.35 and velocity.y > 0.0:
		velocity.y = 2.0 if is_on_wall() else 0.0


func _walk(ahead: float, across: float, fast: bool, delta: float) -> void:
	var way := (global_basis * Vector3(across, 0, ahead)).limit_length(1.0) * (RUN if fast else WALK)
	velocity.x = way.x
	velocity.z = way.z
	if is_on_floor() and is_on_wall() and way.length_squared() > 0.01:
		_step_up(way.normalized() * 0.16)
	if is_on_floor():
		velocity.y = 5.2 if Input.is_physical_key_pressed(KEY_SPACE) else 0.0
	else:
		velocity.y -= 14.0 * delta


## Lifts the player over a kerb, a door sill or a single stair if there is room above it.
func _step_up(ahead: Vector3) -> void:
	var up := Vector3.UP * STEP
	if not test_move(global_transform, ahead) or test_move(global_transform, up):
		return
	if not test_move(global_transform.translated(up), ahead):
		global_position += up + ahead
		move_and_collide(-up)


## What the middle of the view is on: what its model says about itself, the thing itself and how far off it is.
func aim() -> Dictionary:
	var from := camera.global_position
	var ray := PhysicsRayQueryParameters3D.create(from, from - camera.global_basis.z * REACH, 1, [get_rid()])
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	if hit.is_empty() or not hit.collider:          # the small things on the real map have no node of their own
		return {}
	var out: Dictionary = hit.collider.get_parent().get_meta("extras", {}).duplicate()
	out.thing = hit.collider.get_parent()
	out.gap = from.distance_to(hit.position)
	return out


## The landmark or game model name of the building in the middle of the view. A model's name is also what to call its file.
func looking_at() -> String:
	var extras := aim()
	if not extras.has("model"):
		return ""
	if extras.has("label") and str(extras.model).contains("wreck"):
		return "wreck: %s" % extras.label
	if extras.has("landmark"):
		return "%s (your Rodin model goes here, as %s.glb)" % [extras.label, extras.model]
	var what := "our own model, still to make: %s" % extras.model if _ours(extras.model) else "stands in for %s" % extras.model
	return "%s, %s" % [extras.label, what] if extras.has("label") else what


## Whether a model name is one of ours rather than one of the game's.
func _ours(model: Variant) -> bool:
	return str(model).begins_with("cayo_") or str(model).begins_with("sol_")
