"""Try a part out on its own, without making it a model that somebody ordered."""
from . import flicker, glb, quickly, render
from .eyes import backs
from .finish import finish
from .mesh import Model
from .places import BUILD


def show(name, draw, views=("hero",), size=(900, 600), samples=5, water=None, clay=False, dug=False, quick=False, **how):
    """draw(m) puts something in a model; this ages it, saves build/demo/<name>.glb and takes its picture. quick takes it in a second, without Blender.

        from shop.demo import show
        show("lamps", lambda m: fittings.lantern(m, 0, 0, 2), views=("hero", (20, 5, .5)))
    """
    m = Model(name)
    draw(m)
    finish(m, **how)
    out = BUILD / "demo"
    out.mkdir(parents=True, exist_ok=True)
    glb.save(m, out / f"{name}.glb")
    low, high = m.bounds()
    print(f"{name}: {m.triangles()} triangles, {len(m.piles)} stuffs, {(high - low).round(2).tolist()} m")
    for w in backs(m) + flicker.says(flicker.doubles(glb.load(out / f"{name}.glb")[1])):
        print("    !", w)
    if quick:
        return quickly.start([(out / f"{name}.glb", out / name)], views, size, water=water, dug=dug, clay=clay)
    return render.shoot(str(out / f"{name}.glb"), str(out / name), views, size, samples, clay, water, dug)
