extends Node3D
## Where the player's boats lie: a jetty along the north side of the promenade on Cayo Hueso, a sign for each boat, and what they cost.

const DECK := 1.05          # its planks above the sea
const SOUTH := 0.8          # it reaches from the lip of the quay to where the water is deep enough, metres north
const NORTH := 6.5
const WEST := -1527.0
const EAST := -1463.0
const BOATS := {
	"cayo_sport_62_01": {"name": "Sport 62", "price": 1900000, "long": 20.2, "east": -1513.6, "north": NORTH, "heading": 90.0},
	"cayo_hybrid_42_01": {"name": "Hybrid 42", "price": 640000, "long": 12.8, "east": -1494.2, "north": NORTH, "heading": 90.0},
	"cayo_hybrid_56_01": {"name": "Hybrid 56", "price": 1250000, "long": 17.1, "east": -1475.4, "north": NORTH, "heading": 90.0}}

var boards := {}          # boat -> the words on its sign


func fill() -> void:
	var wood := _paint(Color(0.52, 0.45, 0.36), 0.85)
	var dark := _paint(Color(0.17, 0.15, 0.13), 0.9)
	var wide := EAST - WEST
	var deep := NORTH - SOUTH
	var middle := Vector3((WEST + EAST) * 0.5, DECK, -(NORTH + SOUTH) * 0.5)
	_box(Vector3(wide, 0.18, deep - 0.3), middle + Vector3(0, -0.15, 0), dark)
	var planks := MultiMesh.new()
	planks.transform_format = MultiMesh.TRANSFORM_3D
	planks.use_colors = true
	var plank := BoxMesh.new()
	plank.size = Vector3(0.188, 0.06, deep)
	plank.material = wood
	planks.mesh = plank
	planks.instance_count = int(wide / 0.2)
	for n in planks.instance_count:
		planks.set_instance_transform(n, Transform3D(Basis(), Vector3(WEST + 0.1 + n * 0.2, DECK - 0.03, middle.z)))
		var shade := 0.82 + 0.28 * fposmod(n * 0.618, 1.0)
		planks.set_instance_color(n, Color(shade, shade, shade))
	var deck := MultiMeshInstance3D.new()
	deck.multimesh = planks
	add_child(deck)
	_box(Vector3(wide, 0.34, 0.12), Vector3(middle.x, DECK - 0.2, -NORTH + 0.06), dark)
	for n in int(wide / 4.0) + 1:
		_pile(Vector3(WEST + 0.4 + n * 4.0, 0, -NORTH + 0.35), dark)
		if n % 2:
			_cleat(Vector3(WEST + 0.4 + n * 4.0 + 1.0, DECK, -NORTH + 0.4))
	var body := StaticBody3D.new()
	var form := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(wide, 2.6, deep)
	form.shape = box
	body.add_child(form)
	body.position = middle - Vector3(0, 1.3, 0)
	add_child(body)


static func _paint(hue: Color, rough: float) -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.albedo_color = hue
	paint.roughness = rough
	paint.vertex_color_use_as_albedo = true
	return paint


func _box(size: Vector3, at: Vector3, paint: Material) -> void:
	var box := BoxMesh.new()
	box.size = size
	_piece(box, at, paint)


func _piece(mesh: Mesh, at: Vector3, paint: Material) -> void:
	var piece := MeshInstance3D.new()
	piece.mesh = mesh
	piece.material_override = paint
	piece.position = at
	add_child(piece)


func _pile(at: Vector3, paint: Material) -> void:
	var pile := CylinderMesh.new()
	pile.top_radius = 0.16
	pile.bottom_radius = 0.16
	pile.height = 6.0
	_piece(pile, at + Vector3(0, DECK - 3.08, 0), paint)


func _cleat(at: Vector3) -> void:
	var steel := _paint(Color(0.55, 0.57, 0.58), 0.35)
	steel.metallic = 0.8
	_box(Vector3(0.10, 0.07, 0.07), at + Vector3(0, 0.035, 0), steel)
	_box(Vector3(0.34, 0.035, 0.05), at + Vector3(0, 0.085, 0), steel)


## A fender hangs between her and the jetty.
func fenders(east: float, long: float) -> void:
	var black := _paint(Color(0.06, 0.07, 0.10), 0.6)
	for share in [-0.28, 0.0, 0.25]:
		var fender := CapsuleMesh.new()
		fender.radius = 0.15
		fender.height = 0.85
		_piece(fender, Vector3(east + share * long, 0.55, -NORTH - 0.15), black)


func foot(one: Dictionary) -> Vector3:
	return Vector3(one.east, DECK, -(one.north - 4.6))


func post(key: String, one: Dictionary) -> void:
	var board := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(1.5, 0.95, 0.06)
	board.mesh = box
	board.material_override = _paint(Color(0.93, 0.92, 0.88), 0.7)
	board.position = foot(one) + Vector3.UP * 1.45
	add_child(board)
	for side in [-0.6, 0.6]:
		_box(Vector3(0.07, 1.9, 0.05), foot(one) + Vector3(side, 0.95, -0.05), board.material_override)
	var words := Label3D.new()
	words.pixel_size = 0.0042
	words.font_size = 36
	words.outline_size = 0
	words.modulate = Color(0.10, 0.16, 0.20)
	words.position.z = 0.035
	board.add_child(words)
	boards[key] = words
