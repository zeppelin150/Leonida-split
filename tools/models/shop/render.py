"""Pictures of finished models, taken from the .glb itself. Run inside Blender: forge.py does it for you."""
import math
import os
import sys
import tempfile

import bpy
import numpy as np

from . import glb
from .places import SMALL, TEXTURES, turn_to_draw
from .views import BRIGHT, DAYLIT, EVEN, SKY, called, place

QUICK = True          # half-size textures: shoot() decides, from how good the picture has to be


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def halved(path):
    """The same picture at half size, which loads four times as fast. Made once, and again when the big one has changed."""
    out = SMALL / os.path.basename(path)
    if not out.exists() or out.stat().st_mtime < os.path.getmtime(path):
        SMALL.mkdir(parents=True, exist_ok=True)
        try:
            from PIL import Image
        except ImportError:                                # Blender's own Python may not have it
            return path
        with Image.open(path) as big:
            part = SMALL / f"{os.getpid()}{out.name}"
            big.resize((big.size[0] // 2, big.size[1] // 2), Image.BOX).save(part, quality=92)
        os.replace(part, out)
    return str(out)


def picture(folder, uri, colour):
    path = os.path.join(folder, uri)
    if not os.path.exists(path):
        path = str(TEXTURES / os.path.basename(uri))
    path = halved(path) if QUICK else path
    img = bpy.data.images.get(os.path.basename(uri)) or bpy.data.images.load(path)
    img.name = os.path.basename(uri)
    if not colour:
        img.colorspace_settings.name = "Non-Color"
    return img


class Paint:
    """A Blender material from one in the file."""

    def __init__(self, doc, spec, folder):
        self.doc, self.folder = doc, folder
        self.mat = bpy.data.materials.new(spec["name"])
        self.mat.use_nodes = True
        self.tree = self.mat.node_tree
        self.bsdf = next(n for n in self.tree.nodes if n.type == "BSDF_PRINCIPLED")
        pbr = spec["pbrMetallicRoughness"]
        self.set("Metallic", pbr.get("metallicFactor", 1)), self.set("Roughness", pbr.get("roughnessFactor", 1))
        tint = self.node("ShaderNodeVertexColor", layer_name="Col")
        colour, clear = tint.outputs["Color"], None
        if "baseColorTexture" in pbr:
            img = self.image(pbr["baseColorTexture"], True)
            colour = self.maths("MULTIPLY", img.outputs["Color"], colour)
            clear = img.outputs["Alpha"]
        self.join(colour, "Base Color")
        self.packed(spec, pbr), self.bumps(spec)
        if spec.get("alphaMode"):
            self.see_through(spec, clear, tint.outputs["Alpha"])
        if "emissiveFactor" in spec:
            self.set("Emission Color", (*spec["emissiveFactor"], 1)), self.set("Emission Strength", DAYLIT.get(spec["name"], 1.))
        if spec["name"] in ("neon", "led"):          # every tube in its own colour
            self.join(tint.outputs["Color"], "Emission Color")

    def node(self, kind, **keys):
        n = self.tree.nodes.new(kind)
        for k, v in keys.items():
            setattr(n, k, v)
        return n

    def set(self, name, value):
        self.bsdf.inputs[name].default_value = value

    def join(self, a, name):
        self.tree.links.new(a, self.bsdf.inputs[name])

    def image(self, ref, colour):
        uri = self.doc["images"][self.doc["textures"][ref["index"]]["source"]]["uri"]
        return self.node("ShaderNodeTexImage", image=picture(self.folder, uri, colour))

    def maths(self, how, a, b):
        n = self.node("ShaderNodeMix", data_type="RGBA", blend_type=how)
        n.inputs[0].default_value = 1
        self.tree.links.new(a, n.inputs[6]), self.tree.links.new(b, n.inputs[7])
        return n.outputs[2]

    def times(self, a, b, how="MULTIPLY"):
        n = self.node("ShaderNodeMath", operation=how)
        self.tree.links.new(a, n.inputs[0])
        if isinstance(b, (int, float)):
            n.inputs[1].default_value = b
        else:
            self.tree.links.new(b, n.inputs[1])
        return n.outputs[0]

    def packed(self, spec, pbr):
        if "metallicRoughnessTexture" not in pbr:
            return
        split = self.node("ShaderNodeSeparateColor")
        self.tree.links.new(self.image(pbr["metallicRoughnessTexture"], False).outputs["Color"], split.inputs[0])
        self.join(self.times(split.outputs[1], pbr.get("roughnessFactor", 1)), "Roughness")
        self.join(self.times(split.outputs[2], pbr.get("metallicFactor", 1)), "Metallic")

    def bumps(self, spec):
        if "normalTexture" in spec:
            n = self.node("ShaderNodeNormalMap")
            n.inputs["Strength"].default_value = spec["normalTexture"].get("scale", 1)
            self.tree.links.new(self.image(spec["normalTexture"], False).outputs["Color"], n.inputs["Color"])
            self.join(n.outputs[0], "Normal")

    def see_through(self, spec, clear, fade):
        a = self.times(clear, fade) if clear else fade
        self.join(self.times(a, spec.get("alphaCutoff", .5), "GREATER_THAN") if spec["alphaMode"] == "MASK" else a, "Alpha")


def bring_in(path, at=(0, 0, 0), turn=0.):
    """The file as a Blender object."""
    doc, parts = glb.load(path)
    folder = os.path.dirname(os.path.abspath(path))
    first, out = 0, [[] for _ in range(6)]
    mesh = bpy.data.meshes.new(doc["nodes"][0]["name"])
    for k, (spec, p, n, uv, c, t) in enumerate(parts):
        mesh.materials.append(bpy.data.materials.get(spec["name"]) or Paint(doc, spec, folder).mat)
        for box, v in zip(out, (p, n, uv * (1, -1) + (0, 1), c, t + first, np.full(len(t), k))):
            box.append(v)
        first += len(p)
    p, n, uv, c, t, which = (np.concatenate(v) for v in out)
    mesh.from_pydata(p.tolist(), [], t.tolist())
    mesh.polygons.foreach_set("material_index", which.astype(np.int32))
    corner = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", corner)
    mesh.uv_layers.new(name="UV").data.foreach_set("uv", uv[corner].astype(np.float32).ravel())
    mesh.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", c.astype(np.float32).ravel())
    mesh.normals_split_custom_set_from_vertices(n.tolist())
    ob = bpy.data.objects.new(mesh.name, mesh)
    ob.location, ob.rotation_euler = at, (0, 0, math.radians(turn))
    bpy.context.scene.collection.objects.link(ob)
    return ob, p.min(0), p.max(0)


def _greyed(tree, colour):
    """The sky as it is where one looks at it, straight or in glass, and greyer where it gives light. Cycles puts its luminance into the grey."""
    path, grey, mix = tree.nodes.new("ShaderNodeLightPath"), tree.nodes.new("ShaderNodeRGBToBW"), tree.nodes.new("ShaderNodeMix")
    seen = None
    for name in ("Is Camera Ray", "Is Glossy Ray", "Is Transmission Ray"):
        last, seen = seen, tree.nodes.new("ShaderNodeMath")
        seen.operation = "MAXIMUM"
        tree.links.new(path.outputs[name], seen.inputs[0])
        if last:
            tree.links.new(last.outputs[0], seen.inputs[1])
    dull = tree.nodes.new("ShaderNodeMath")
    dull.operation = "MULTIPLY_ADD"
    dull.inputs[1].default_value, dull.inputs[2].default_value = -EVEN, EVEN
    mix.data_type = "RGBA"
    tree.links.new(seen.outputs[0], dull.inputs[0]), tree.links.new(dull.outputs[0], mix.inputs[0]), tree.links.new(colour, grey.inputs[0])
    tree.links.new(colour, mix.inputs[6]), tree.links.new(grey.outputs[0], mix.inputs[7])
    return mix.outputs[2]


def daylight(sun=(46, 52), strength=5.2, sky=BRIGHT):
    """Afternoon sun, 46 degrees up, coming from the front and 52 degrees round towards +x. And a sky."""
    scene = bpy.context.scene
    world = scene.world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    tree = world.node_tree
    back = next(n for n in tree.nodes if n.type == "BACKGROUND")
    ramp, split, coord = tree.nodes.new("ShaderNodeValToRGB"), tree.nodes.new("ShaderNodeSeparateXYZ"), tree.nodes.new("ShaderNodeTexCoord")
    tree.links.new(coord.outputs["Generated"], split.inputs[0]), tree.links.new(split.outputs[2], ramp.inputs[0]), tree.links.new(_greyed(tree, ramp.outputs[0]), back.inputs[0])
    e = ramp.color_ramp.elements
    (e[0].position, e[0].color), (e[1].position, e[1].color) = [(z, (*c, 1)) for z, c in (SKY[0], SKY[2])]
    e.new(SKY[1][0]).color = (*SKY[1][1], 1)
    back.inputs[1].default_value = sky
    lamp = bpy.data.lights.new("sun", "SUN")
    lamp.energy, lamp.angle, lamp.color = strength, .012, (1, .93, .82)
    ob = bpy.data.objects.new("sun", lamp)
    ob.rotation_euler = (math.radians(90 - sun[0]), 0, math.radians(180 - sun[1]))
    scene.collection.objects.link(ob)


def ground(z=0., colour=(.3, .27, .2), size=400, hole=None):
    """Bare ground all round. hole: the model's own (x0, y0, x1, y1), left open for pools and pits."""
    s, (x0, y0, x1, y1) = size, hole or (0, 0, 0, 0)
    mesh = bpy.data.meshes.new("ground")
    mesh.from_pydata([(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z), (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [],
                     [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)] if hole else [(0, 1, 2, 3)])
    mat = bpy.data.materials.new("ground")
    mat.use_nodes = True
    b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*colour, 1), .95 if colour[2] < colour[0] else .12
    mesh.materials.append(mat)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("ground", mesh))


def adapt(name, want=.4):
    """Saves the picture again at the brightness an eye would get used to, for dark rooms and deep porches."""
    look = bpy.context.scene.view_settings
    before = look.exposure
    for _ in range(3):
        img = bpy.data.images.load(name)
        px = np.empty(len(img.pixels), np.float32)
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        bright = float(px.reshape(-1, 4)[:, :3].mean())
        if abs(bright - want) < .06:
            break
        look.exposure = min(4.5, max(-.5, look.exposure + 2. * math.log2(want / max(bright, .03))))
        bpy.data.images["Render Result"].save_render(name, scene=bpy.context.scene)
    look.exposure = before


def camera(low, high, view, wide, tall, lens=38):
    """Puts the camera where views.py says it stands for this view."""
    from mathutils import Matrix
    spot, rows, lens = place(low, high, view, wide, tall, lens)
    cam = bpy.data.cameras.new("cam")
    cam.lens, cam.clip_end, cam.clip_start = lens, 3000, .02
    ob = bpy.data.objects.new("cam", cam)
    ob.matrix_world = Matrix([(*rows[:, k], spot[k]) for k in range(3)] + [(0, 0, 0, 1)])
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.scene.camera = ob


def settings(wide, high, samples):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    c = scene.cycles
    c.device, c.samples, c.use_adaptive_sampling, c.adaptive_threshold, c.adaptive_min_samples = "CPU", samples, True, .1, 4
    c.use_denoising, c.denoiser, c.denoising_prefilter = True, "OPENIMAGEDENOISE", "FAST" if samples < 12 else "ACCURATE"    # the careful one takes as long as the picture
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces, c.transmission_bounces = 3, 2, 1, 40, 1
    c.caustics_reflective = c.caustics_refractive = False
    scene.render.use_persistent_data = True
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = wide, high, 100
    scene.render.image_settings.file_format, scene.render.image_settings.quality = "JPEG", 92
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - High Contrast"
    scene.view_settings.exposure = .4


def film(path, side=33):
    """Writes down what Blender's film makes of every mixture of red, green and blue, so that quick.py can show the same colours."""
    steps = 2. ** np.linspace(-12, 7, side)
    b, g, r = np.meshgrid(steps, steps, steps, indexing="ij")
    img = bpy.data.images.new("film", side, side * side, float_buffer=True)
    img.colorspace_settings.name = "Linear Rec.709"
    img.pixels.foreach_set(np.stack([r, g, b, np.ones_like(r)], -1).astype(np.float32).ravel())
    settings(64, 64, 1)
    scene = bpy.context.scene
    scene.view_settings.exposure = 0
    how = scene.render.image_settings
    how.file_format, how.color_mode, how.color_depth = "PNG", "RGB", "16"
    with tempfile.TemporaryDirectory() as d:
        img.save_render(os.path.join(d, "film.png"), scene=scene)
        back = bpy.data.images.load(os.path.join(d, "film.png"))
        back.colorspace_settings.name = "Non-Color"
        px = np.empty(side ** 3 * 4, np.float32)
        back.pixels.foreach_get(px)
    np.save(path, px.reshape(side, side, side, 4)[..., :3])


def shoot(path, out, views=("hero",), size=(1100, 700), samples=24, clay=False, water=None, dug=False, others=()):
    """One picture for each view: out_hero.jpg and so on. A view is a name from views.py, (turn, up, close) with what to look at after it, or
    dict(eye=, aim=, lens=). dug leaves the ground open under the model, for pools and pits. others are more files to hang in it: path, place, turn.
    """
    global QUICK
    QUICK = samples < 12 and size[0] <= 1200
    clear()
    ob, low, high = bring_in(path)
    for other in others:
        bring_in(*other)
    settings(*size, samples)
    daylight()
    hole = tuple(float(v) for v in (*low[:2], *high[:2])) if dug else None
    level, colour, lowest = (0., (.3, .27, .2), -.3) if water is None else (water, (.03, .12, .13), water - .5)
    ground(level, colour, hole=hole)
    low = np.maximum(low, (-1e9, -1e9, lowest))
    if clay:
        mat = bpy.data.materials.new("clay")
        mat.use_nodes = True
        bpy.context.scene.view_layers[0].material_override = mat
    with turn_to_draw():                                   # only now: everything up to here needs one core, not all of them
        return [_take(low, high, view, size, f"{out}_{called(view, k)}{'_clay' if clay else ''}.jpg") for k, view in enumerate(views)]


def _take(low, high, view, size, name):
    """One picture. Standing somewhere, light is followed further and the picture made as bright as an eye would see it."""
    inside = isinstance(view, dict)
    bpy.context.scene.cycles.max_bounces, bpy.context.scene.cycles.diffuse_bounces = (5, 4) if inside else (3, 2)
    camera(low, high, view, *size)
    bpy.context.scene.render.filepath = name
    bpy.ops.render.render(write_still=True)
    if inside:
        adapt(name)
    return name


if __name__ == "__main__":
    print(shoot(sys.argv[-2], sys.argv[-1]))
