extends RefCounted
## What the files from our own model shop (tools/models) are painted with. They share one folder of pictures, textures, so each
## picture and each material is made once, however many files use it.

const SPECIAL := {"atlas_rooms": "rooms", "atlas_halls": "rooms", "water": "pool", "leaded": "leaded"}          # material -> the shader it goes through here
const THROUGH := {"atlas_leaves": Vector3(0.30, 0.34, 0.16), "milky": Vector3(0.62, 0.64, 0.58)}          # how much sun gets through to the other side
const CUTS := {"atlas_leaves": "LEAFY", "net": "VEIL", "mesh": "VEIL", "grating": "VEIL", "atlas_wire": "VEIL"}          # the other cut-outs have hard edges

var folder := ""
var paints := {}          # material -> Material
var sorts := {}          # kind -> Shader
var pictures := {}          # file -> Texture2D
var missing: Array[String] = []


func _init(from: String) -> void:
	folder = from


## What the plain versions of all models are painted with: their colours are in their corners.
func far() -> Material:
	if not paints.has("far"):
		paints.far = ShaderMaterial.new()
		paints.far.shader = load("res://far.gdshader")
	return paints.far


func paint(spec: Dictionary, files: Array) -> Material:
	if not paints.has(spec.name):
		var kind: String = SPECIAL.get(spec.name, "neon" if spec.has("emissiveFactor") else "")
		var made: Material = _shaded(spec, files, kind) if kind else _plain(spec, files)
		made.resource_name = spec.name
		paints[spec.name] = made
	return paints[spec.name]


## The colour, bumps and hollows a material names, or null where it has none.
func _set_of(spec: Dictionary, files: Array) -> Array:
	var pbr: Dictionary = spec.pbrMetallicRoughness
	var metal: bool = float(pbr.get("metallicFactor", 1.0)) > 0.0
	return [_picture(files, pbr.get("baseColorTexture"), Image.FORMAT_MAX), _picture(files, spec.get("normalTexture"), Image.FORMAT_RG8),
			_picture(files, pbr.get("metallicRoughnessTexture"), Image.FORMAT_MAX if metal else Image.FORMAT_RG8)]


func _picture(files: Array, which, kind: Image.Format) -> Texture2D:
	if which == null:
		return null
	var file: String = files[int(which.index)]
	if not pictures.has(file):
		var image := Image.load_from_file(folder.path_join(file)) if FileAccess.file_exists(folder.path_join(file)) else null
		if image == null:
			missing.append(file)
			return null
		if kind != Image.FORMAT_MAX:
			image.convert(kind)          # bumps and hollows need two colours, which halves what they weigh
		image.generate_mipmaps()
		pictures[file] = ImageTexture.create_from_image(image)
	return pictures[file]


func _plain(spec: Dictionary, files: Array) -> ShaderMaterial:
	var made := ShaderMaterial.new()
	made.shader = _sort(spec)
	_lay(made, _set_of(spec, files))
	var pbr: Dictionary = spec.pbrMetallicRoughness
	made.set_shader_parameter("rough", pbr.get("roughnessFactor", 1.0))
	made.set_shader_parameter("metal", pbr.get("metallicFactor", 1.0))
	made.set_shader_parameter("bump", spec.get("normalTexture", {}).get("scale", 1.0))
	made.set_shader_parameter("cut", spec.get("alphaCutoff", 0.5))
	if THROUGH.has(spec.name):
		made.set_shader_parameter("through", THROUGH[spec.name])
	return made


## The kind of paint.gdshader a material needs: see there.
func _sort(spec: Dictionary) -> Shader:
	var glass := "GLASS" if spec.get("doubleSided", false) else "PANE"
	var kind: String = {"BLEND": glass, "MASK": CUTS.get(spec.name, "CUT")}.get(spec.get("alphaMode", ""), "SOLID")
	if not sorts.has(kind):
		sorts[kind] = Shader.new()
		sorts[kind].code = "#define %s\n%s" % [kind, load("res://paint.gdshader").code]
	return sorts[kind]


func _lay(made: ShaderMaterial, three: Array) -> void:
	for n in 3:
		if three[n]:
			made.set_shader_parameter(["colours", "bumps", "packed"][n], three[n])


func _shaded(spec: Dictionary, files: Array, kind: String) -> ShaderMaterial:
	var made := ShaderMaterial.new()
	made.shader = load("res://%s.gdshader" % kind)
	_lay(made, _set_of(spec, files))
	if kind == "neon" and not spec.name in ["neon", "led"]:          # these two have their colour in their corners instead
		made.set_shader_parameter("hue", Vector3(spec.emissiveFactor[0], spec.emissiveFactor[1], spec.emissiveFactor[2]))
	if spec.name == "led":          # a screen or a digit is never as bright as a neon tube, and keeps its colour
		made.set_shader_parameter("shine", Vector2(0.7, 1.3))
	if spec.name == "atlas_halls":          # shops and offices: whiter light than in homes, and no television
		made.set_shader_parameter("lamplight", Vector3(0.84, 0.75, 0.62))
		made.set_shader_parameter("daily", Vector3(0.55, 0.51, 0.43))
		made.set_shader_parameter("haze", 0.0)
		made.set_shader_parameter("telly", 2.0)
	return made
