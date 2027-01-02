#!/usr/bin/env python3
"""Makes our models with Blender, without opening its window.

    python3 tools/models/forge.py build hacienda            # a model, a family, a design file, or a pattern like 'sol_villa_*'
    python3 tools/models/forge.py build sol_villa_03 --quick hero,near      # and a quick look at it, a second or two for each view
    python3 tools/models/forge.py quick sol_villa_03 --views back,top       # only the look
    python3 tools/models/forge.py shots sol_villa_03 --views hero --size 1400x900 --samples 24          # a good picture, by Blender
    python3 tools/models/forge.py standin sol_villa_03      # pictures of the blocks it replaces
    python3 tools/models/forge.py check                     # measure everything that has been made
    python3 tools/models/forge.py where sol_villa_03        # the lines of code behind its holes, flickering faces and floating dirt
    python3 tools/models/forge.py dice sol_villa_03         # draws it with other throws of the dice, to see that it doesn't work by luck alone
    python3 tools/models/forge.py people sol_villa_03       # who comes to it on the islands, and who would stand in a wall or sit on nothing
    python3 tools/models/forge.py sheet                     # all hero pictures on one page
    python3 tools/models/forge.py textures                  # make the picture sets (needs Pillow and scipy)
    python3 tools/models/forge.py list                      # what is made and what is still to do
    python3 tools/models/forge.py parts                     # what shared parts there are, file by file
    python3 tools/models/forge.py parts roofs porch         # every shared part in those files, with what it takes
    python3 tools/models/forge.py parts palm                # every part that speaks of palms
    python3 tools/models/forge.py pack 'sol_villa_*' --to FOLDER            # zips to unpack beside the walkthrough, with only what is new

A design with parts that move (m.part) gives two files: <model>.glb, the whole of it at rest, and <model>_live.glb, where each of them stands by itself.

Files go to build/models, or wherever --out says: point it at the models folder beside CayoHueso.exe and press F5 there.
Blender 4.4 or newer is found by itself. Set BLENDER to its path if it isn't.
"""
import argparse
import glob
import os
import pathlib
import shutil
import signal
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from shop import quickly  # noqa: E402
from shop.places import MODELS, SHOTS, turn_to_draw  # noqa: E402
from shop.views import read as view  # noqa: E402


def find_blender():
    """The newest Blender on this machine, looked for where people put it."""
    if os.environ.get("BLENDER"):
        return os.environ["BLENDER"]
    places = [shutil.which("blender")]
    home = pathlib.Path.home()
    for spot in (r"C:\Program Files\Blender Foundation\*", str(home / "Downloads" / "blender*"), str(home / "Desktop" / "blender*"), r"C:\blender*", r"D:\blender*",
                 str(home / "blender*"), "/opt/blender*"):
        for name in ("blender.exe", "blender"):
            places += sorted(glob.glob(os.path.join(spot, name)) + glob.glob(os.path.join(spot, "*", name)), reverse=True)
    return next((p for p in places if p and os.path.isfile(p)), None)


def inside_blender(argv):
    """Runs this same file in Blender and hands back its exit code."""
    blender = find_blender()
    if not blender:
        sys.exit("Blender not found. Install it, or set BLENDER to the path of blender.exe.")
    return subprocess.call([blender, "--background", "--factory-startup", "--python-exit-code", "1", "--python", str(HERE / "forge.py"), "--", *argv])


def has_bpy():
    try:
        import bpy  # noqa: F401
        return True
    except ImportError:
        return False


def build(args):
    from shop import glb, live
    from shop.check import check
    from shop.finish import finish
    from shop.mesh import Model
    todo, bad = designs(args), 0
    if not todo:
        sys.exit("nothing by that name; try: forge.py list")
    args.out.mkdir(parents=True, exist_ok=True)
    for name, draw, number, how, order in todo:
        began = time.time()
        m = Model(name)
        m.order = order
        draw(m, number)
        finish(m, **how)
        glb.save(m, args.out / f"{name}.glb")
        line, wrong = check(args.out / f"{name}.glb")
        print(f"{line}  {time.time() - began:.1f} s", flush=True)
        if m.moving:
            line, faults = live.build(name, draw, number, how, order, args.out / f"{name}_live.glb")
            print(line, flush=True)
            wrong += faults
        for w in wrong:
            print("    !", w, flush=True)
        bad += bool(wrong)
    if args.shots:
        args.what, args.views = [t[0] for t in todo], args.shots
        shots(args)
    return bad


def shots(args):
    from shop import render
    names = made(args)
    SHOTS.mkdir(parents=True, exist_ok=True)
    for name in names:
        done = render.shoot(str(args.out / f"{name}.glb"), str(SHOTS / name), [view(v) for v in args.views.split(",")], args.size, args.samples, args.clay, args.water, args.dug,
                            [(str(args.out / f"{n}.glb"), at, turn) for n, at, turn in args.others])
        print("\n".join(done), flush=True)
    return 0


def hung(text):
    """name:x:y:z:turn, one after another with commas: other models to put into the picture, such as doors."""
    out = []
    for one in text.split(","):
        name, *n = one.split(":")
        n = [float(v) for v in n] + [0.] * (4 - len(n))
        out.append((name, tuple(n[:3]), n[3]))
    return out


def made(args):
    from shop.order import chosen
    return chosen(args.what, sorted(p.stem for p in args.out.glob("*.glb")))


def quick(args):
    """Pictures without Blender and without waiting for a turn, called <name>_<view>_q.jpg."""
    if not quickly.FILM.exists():
        main(["film"])
    SHOTS.mkdir(parents=True, exist_ok=True)
    return quickly.start([(args.out / f"{name}.glb", SHOTS / name) for name in made(args)], (args.quick or args.views).split(","), args.size,
                         [(args.out / f"{n}.glb", at, turn) for n, at, turn in args.others], args.water, args.dug, args.clay, not args.forgive, args.night)


def film(args):
    from shop import render
    render.film(quickly.FILM)
    return 0


def standin(args):
    from shop import standin as blocks
    from shop.order import chosen, orders
    SHOTS.mkdir(parents=True, exist_ok=True)
    for name in chosen(args.what, orders()):
        with turn_to_draw():
            print("\n".join(blocks.shoot(name, str(SHOTS / f"standin_{name}"), [view(v) for v in args.views.split(",")], args.size, args.samples, args.dug)), flush=True)
    return 0


def checks(args):
    from shop.check import check
    bad = 0
    for name in made(args):
        line, wrong = check(args.out / f"{name}.glb", args.fine)
        print(line)
        for w in wrong:
            print("    !", w)
        bad += bool(wrong)
    print(f"{bad} of {len(made(args))} have something to look at")
    return bad


def designs(args):
    """Every design asked for: its name, the function that draws it, its number, what it wants from finish and its row in the order book."""
    from shop.order import base, chosen, drawn, load_designs, orders
    homes, book = drawn(), orders()
    names = chosen(args.what, homes)
    makers = load_designs({homes[n] for name in names for n in (name, base(name)) if n in homes})
    usual = lambda name: makers.get(base(name), (0, 0, {}))[2]          # a variant is finished as its model is
    return [(name, *makers[name][:2], usual(name) | makers[name][2], book.get(name)) for name in names]


def where(args):
    """Builds models without keeping them, to name the lines of code behind their holes, flickering faces and floating dirt."""
    from shop.where import where as find
    for name, draw, number, how, order in designs(args):
        print(name, flush=True)
        find(name, draw, number, order, args.fine, **how)
    return 0


def dice(args):
    from shop.luck import luck
    bad = 0
    for name, draw, number, _, order in designs(args):
        counts, wrong = luck(name, draw, number, order)
        print(f"{name:34s} " + (f"{min(counts)} to {max(counts)} triangles" if counts else "never came through"), flush=True)
        for seed, what, line in wrong:
            print(f"    ! throw {seed}: {what} ({line})")
        bad += bool(wrong)
    return bad


def people(args):
    """Works before there is a file, too: then it only says who comes there, so that a design can leave them room."""
    from shop.order import chosen, orders
    from shop.people import told
    bad = 0
    for name in chosen(args.what, orders()):
        lines, wrong = told(name, args.out / f"{name}.glb")
        print("\n".join(lines), flush=True)
        bad += bool(wrong)
    return bad


def sheet(args):
    from shop.sheet import sheet as lay_out
    print(lay_out(SHOTS, made(args), SHOTS / "sheet.jpg"))
    return 0


def textures(args):
    import pictures
    pictures.make(args.what)
    return 0


def listing(args):
    from shop.order import drawn, orders
    makers, book = drawn(), orders()
    for name, o in book.items():
        mark = "made" if (args.out / f"{name}.glb").exists() else "drawn" if name in makers else "to do"
        print(f"{mark:6s} {name:34s} {o.family:16s} {o.wide:g} x {o.deep:g} x {o.high:g}  {o.copies} copies  {o.name}")
    print(len(makers), "of", len(book), "have a design")
    return 0


def packing(args):
    from shop.places import BUILD
    from shop.pack import pack
    zips, fresh, known = pack(made(args), args.out, args.to or BUILD / "packs", args.title, BUILD / "update.pck", args.everything)
    print("\n".join(f"{z}  {z.stat().st_size / 1e6:.1f} MB" for z in zips))
    print(fresh, "files packed,", known, "went out before and haven't changed")
    return 0


def parts(args):
    from shop.index import lines
    print("\n".join(lines(args.what)))
    return 0


DO = dict(parts=parts, build=build, quick=quick, shots=shots, standin=standin, check=checks, where=where, dice=dice, people=people, sheet=sheet, textures=textures, list=listing, film=film, pack=packing)
PLAIN = ("textures", "list", "parts", "people", "quick", "sheet", "pack")          # these need no Blender


def main(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("do", choices=DO)
    p.add_argument("what", nargs="*")
    p.add_argument("--out", type=pathlib.Path, default=MODELS)
    p.add_argument("--shots", help="build: also take these views, such as hero,near")
    p.add_argument("--quick", help="build: also take a quick look from these views")
    p.add_argument("--forgive", action="store_true", help="quick: don't paint the backs of one-sided faces magenta")
    p.add_argument("--night", action="store_true", help="quick: after dark, with the lamps and windows the walkthrough lights; called <name>_<view>_night_q.jpg")
    p.add_argument("--views", default="hero,back")
    p.add_argument("--size", type=lambda s: tuple(int(v) for v in s.split("x")), default=(900, 600))
    p.add_argument("--samples", type=int, default=5)
    p.add_argument("--clay", action="store_true", help="plain grey, to judge the shape")
    p.add_argument("--water", type=float, help="put the sea at this height instead of ground")
    p.add_argument("--dug", action="store_true", help="leave the ground open under the model, for pools and pits")
    p.add_argument("--with", dest="others", type=hung, action="extend", default=[], help="more models in the picture, as name:x:y:z:turn, separated by commas")
    p.add_argument("--to", type=pathlib.Path, help="pack: the folder for the zips")
    p.add_argument("--title", default="models", help="pack: what to call the zips")
    p.add_argument("--fine", action="store_true", help="check, where: look for hairlines too, cracks a few millimetres wide")
    p.add_argument("--everything", action="store_true", help="pack: also what went out before")
    args = p.parse_args(argv)
    bad = DO[args.do](args) if args.do in PLAIN or has_bpy() else inside_blender(argv)
    if args.quick and args.do == "build" and "--" not in sys.argv:          # inside Blender the one who called it does this
        quick(args)
    return bad


if __name__ == "__main__":
    if hasattr(signal, "SIGPIPE"):          # so that "forge.py where NAME | head" ends quietly
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]))
