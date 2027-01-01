"""Packs finished models for the walkthrough: zip files that unpack beside CayoHueso.exe and hold only what is new since the last time."""
import hashlib
import json
import struct
import zipfile

from .places import BUILD

SENT, MOST = BUILD / "sent.json", 90_000_000          # what went out already; how big one zip may get
HOW = """Unpack this beside CayoHueso.exe, so that "models" and "update.pck" lie next to the program, and let it replace what is there.
Start the walkthrough, or press F5 if it is running. M takes you to the next copy of a model, N shows the blocks it replaces.
If there is more than one zip, unpack them all in the same place.
"""


def pictures(path):
    """The pictures a model's file asks for, as places beside it."""
    with open(path, "rb") as f:
        f.seek(12)
        long, _ = struct.unpack("<II", f.read(8))
        return [image["uri"] for image in json.loads(f.read(long)).get("images", [])]


def _mark(path):
    return hashlib.sha1(path.read_bytes()).hexdigest()


def _queue(names, folder, update):
    """Every file that belongs to the models, each model followed by its pictures: its place in the zip, and where it lies now."""
    wanted = {"update.pck": update} if update and update.exists() else {}
    for name in names:
        for place in (f"{name}.glb", *pictures(folder / f"{name}.glb")):
            wanted.setdefault(f"models/{place}", folder / place)
    return wanted


def _bundles(files):
    """The files shared out so that no zip gets too big. Pictures are packed already; models shrink to about two fifths."""
    bundle, size = [], 0
    for place, path in files:
        weight = path.stat().st_size * (.4 if path.suffix == ".glb" else 1)
        if bundle and size + weight > MOST:
            yield bundle
            bundle, size = [], 0
        bundle.append((place, path))
        size += weight
    if bundle:
        yield bundle


def _zipped(file, bundle):
    with zipfile.ZipFile(file, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("how to install.txt", HOW)
        for place, path in bundle:
            z.write(path, place, zipfile.ZIP_STORED if path.suffix in (".jpg", ".png") else zipfile.ZIP_DEFLATED)
    return file


def pack(names, folder, out, title="models", update=None, everything=False):
    """Writes title_1.zip, title_2.zip and so on into out, and remembers what went into them."""
    sent = json.loads(SENT.read_text()) if SENT.exists() and not everything else {}
    wanted = {place: (path, _mark(path)) for place, path in _queue(names, folder, update).items()}
    fresh = [(place, path) for place, (path, mark) in wanted.items() if sent.get(place) != mark]
    out.mkdir(parents=True, exist_ok=True)
    made = [_zipped(out / f"{title}_{k}.zip", bundle) for k, bundle in enumerate(_bundles(fresh), 1)]
    SENT.write_text(json.dumps({**sent, **{place: mark for place, (_, mark) in wanted.items()}}, indent=0))
    return made, len(fresh), len(wanted) - len(fresh)
