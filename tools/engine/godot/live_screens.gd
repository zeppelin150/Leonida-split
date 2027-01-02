extends Node
## The screens at the helms of one boat. Each is drawn on a sheet of its own, ten times a second while somebody is near enough to read it.

const Chart := preload("res://live_page_chart.gd")
const Radar := preload("res://live_page_radar.gd")
const Engine_ := preload("res://live_page_engine.gd")
const Systems := preload("res://live_page_systems.gd")
const PAGES := {"chart": Chart, "radar": Radar, "engine": Engine_, "systems": Systems}
const ORDER := ["chart", "radar", "engine", "systems"]
const FINE := 2900.0          # points to a metre
const NEAR := 4.0          # metres
const OFTEN := 0.1

var boat
var yard
var faces := {}          # screen -> {view, page, name, paint, due, waited}
var turn := 0


func fill(whose, owner_yard) -> void:
	boat = whose
	yard = owner_yard
	for part in boat.all("screen"):
		var view := SubViewport.new()
		view.size = Vector2i(roundi(part.notes.size[0] * FINE), roundi(part.notes.size[1] * FINE))
		view.render_target_update_mode = SubViewport.UPDATE_DISABLED
		view.disable_3d = true
		view.msaa_2d = Viewport.MSAA_4X
		add_child(view)
		var paint := ShaderMaterial.new()
		paint.shader = load("res://live_face.gdshader")
		paint.set_shader_parameter("page", view.get_texture())
		part.node.material_override = paint
		faces[part.name] = {"view": view, "page": null, "name": "", "paint": paint, "due": 0.0, "waited": 0.0, "part": part}
		show_page(part.name, part.notes.page)


func show_page(screen: String, page: String) -> void:
	var face: Dictionary = faces[screen]
	if face.page:
		face.page.queue_free()
	face.name = page
	face.page = PAGES[page].new()
	face.view.add_child(face.page)
	face.page.begin(boat, yard, Vector2(face.view.size))
	face.due = 0.0


func next_page(screen: String) -> void:
	show_page(screen, ORDER[(ORDER.find(faces[screen].name) + 1) % ORDER.size()])


func zoom(screen: String, by: int, round_: bool) -> void:
	faces[screen].page.zoom(by, round_)
	faces[screen].due = 0.0


## The screens somebody can read, redrawn one after another so that they don't all fall on one picture.
func move(delta: float, eye: Vector3) -> void:
	for name in faces:
		var face: Dictionary = faces[name]
		var near: bool = face.part.node.global_position.distance_to(eye) < NEAR
		face.paint.set_shader_parameter("awake", 1.0)
		face.due -= delta
		face.waited += delta
		if near and face.due <= 0.0:
			face.due = OFTEN
			draw(name)


func draw(name: String) -> void:
	var face: Dictionary = faces[name]
	face.page.move(face.waited)
	face.waited = 0.0
	face.page.queue_redraw()
	face.view.render_target_update_mode = SubViewport.UPDATE_ONCE
