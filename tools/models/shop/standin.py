"""Pictures of the coloured blocks the models replace, so a maker can see what the place expects."""
import bpy
import numpy as np

from . import render
from .places import STANDINS


def bring_in(name):
    d = np.load(STANDINS / f"{name}.npz", allow_pickle=True)
    p, t, c = d["p"], d["t"], d["c"]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(p.tolist(), [], t.reshape(-1, 3).tolist())
    mesh.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.column_stack([c[:, :3], np.ones(len(c))]).astype(np.float32).ravel())
    mat = bpy.data.materials.new("blocks")
    mat.use_nodes = True
    tree = mat.node_tree
    tint = tree.nodes.new("ShaderNodeVertexColor")
    tint.layer_name = "Col"
    tree.links.new(tint.outputs[0], next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
    mesh.materials.append(mat)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, mesh))
    return p.min(0), p.max(0)


def shoot(name, out, views=("hero", "back"), size=(700, 480), samples=6, dug=False):
    render.clear()
    low, high = bring_in(name)
    render.settings(*size, samples)
    render.daylight()
    render.ground(hole=(float(low[0]), float(low[1]), float(high[0]), float(high[1])) if dug else None)
    low = np.maximum(low, (-1e9, -1e9, -.3))
    done = []
    for k, view in enumerate(views):
        render.camera(low, high, view, *size)
        done.append(f"{out}_{view if isinstance(view, str) else 'view%d' % k}.jpg")
        bpy.context.scene.render.filepath = done[-1]
        bpy.ops.render.render(write_still=True)
    return done
