extends Node3D
## Fair, cloudy, rain and storm. It changes every six hours on its own, or stays on whatever the viewer picks.

const KINDS := ["Fair", "Cloudy", "Rain", "Storm"]
const LOOK := [[0.0, 0.0, 0.0], [0.65, 0.0, 0.15], [0.88, 0.75, 0.4], [1.0, 1.0, 1.0]]          # cloud, rain, wind
const DROPS := 2600

var picked := -1          # -1 lets it change by itself
var held := false          # an event that needs a fair day is on
var cloud := 0.0
var wet := 0.0
var storm := 0.0
var flash := 0.0
var next_bolt := 6.0
var drops := MultiMeshInstance3D.new()
var paint := ShaderMaterial.new()
var patter := AudioStreamPlayer.new()
var sounds
var dice := RandomNumberGenerator.new()


func fill(noises) -> void:
	sounds = noises
	dice.seed = 8
	var streak := QuadMesh.new()
	streak.size = Vector2(0.014, 0.75)
	paint.shader = load("res://rain.gdshader")
	streak.material = paint
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = streak
	many.instance_count = DROPS
	drops.multimesh = many
	drops.custom_aabb = AABB(Vector3(-20000, -100, -20000), Vector3(40000, 2000, 40000))
	drops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(drops)
	patter.stream = sounds._sound("rain")
	add_child(patter)


## What the weather does by itself: fair for the first day, then drawn from a hat every six hours.
static func forecast(hours: float) -> int:
	var block := floori(hours / 6.0)
	if block < 4:
		return 0
	var luck := fposmod(sin(block * 12.9898 + 4.1) * 43758.5453, 1.0)
	return 0 if luck < 0.60 else 1 if luck < 0.79 else 2 if luck < 0.93 else 3


func kind(hours: float) -> int:
	return picked if picked >= 0 else 0 if held else forecast(hours)


## A fair sky straight away, for when hours are skipped.
func clear_up() -> void:
	if picked < 0:
		cloud = 0.0
		wet = 0.0
		storm = 0.0


func reading(hours: float) -> String:
	return KINDS[kind(hours)]


## Steps through: by itself, cloudy, rain, storm, fair. So the first press always changes something.
func change() -> void:
	picked = {-1: 1, 1: 2, 2: 3, 3: 0, 0: -1}[picked]


func move(delta: float, hours: float, eye: Vector3, sheltered: bool) -> void:
	var goal: Array = LOOK[kind(hours)]
	var rate := delta * 0.16
	cloud = move_toward(cloud, goal[0], rate)
	wet = move_toward(wet, goal[1], rate)
	storm = move_toward(storm, maxf(goal[2] - 0.4, 0.0) / 0.6, rate)
	drops.visible = wet > 0.02 and not sheltered
	paint.set_shader_parameter("heavy", wet)
	paint.set_shader_parameter("lean", 0.1 + storm * 0.5)
	if (wet > 0.05 and not sheltered) != patter.playing:
		patter.playing = not patter.playing
	patter.volume_db = linear_to_db(maxf(wet * 0.7, 0.001))
	flash = maxf(flash - delta * 4.5, 0.0)
	if storm > 0.6:
		next_bolt -= delta
		if next_bolt < 0.0:
			next_bolt = dice.randf_range(4.0, 14.0)
			flash = 1.0
			sounds.play("thunder", eye + Vector3(dice.randf_range(-400, 400), 200, dice.randf_range(-400, 400)), 40.0)
