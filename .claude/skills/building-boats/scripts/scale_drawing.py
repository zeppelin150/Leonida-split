#!/usr/bin/env python3
"""Draws a boat to scale, from the side and from ahead, without perspective: the quickest way to see that a pilothouse is too small.

    python3 scale_drawing.py cayo_shrimp_boat_01 --out drawing.png
    python3 scale_drawing.py cayo_shrimp_boat_01 --class shrimp_boat --out drawing.png                 # with the lines of her class in red
    python3 scale_drawing.py cayo_shrimp_boat_01 --photo ref.jpg --ends 1180,95 --sea 640 --out both.png
    python3 scale_drawing.py --file anything.glb --out drawing.png                                     # a model from elsewhere: metres, y up, bow to -z

--photo puts a real boat of that class over ours at the same length. It has to be a picture taken from abeam and from afar. --ends are the pixels
across where her bow and her stern end, --sea is how far down her waterline is. She is turned round if she looks the other way.

Needs numpy, opencv and pillow, no Blender.
"""
import argparse
import json
import pathlib
import sys

import cv2
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FORGE = HERE.parents[3] / "tools" / "models"
sys.path.insert(0, str(FORGE))
SEA, SKY, INK, RED = (150, 120, 62), (236, 226, 214), (70, 60, 50), (50, 50, 215)          # blue, green, red, as opencv has them
LIGHT = np.array([.45, .35, .82])
WEAR = {"atlas_grime", "atlas_tide", "chips", "rustspots", "spall", "moss"}          # layers of dirt, whose shapes are in their pictures
LAID = {"paint", "ghost", "streaks"}          # letters, stripes and runs of rust, which lie a finger's breadth over what they are painted on
PERSON = np.array([(-.22, 0), (-.05, 0), (0, .8), (.05, 0), (.22, 0), (.2, .95), (.27, .98), (.24, 1.42), (.09, 1.5), (.12, 1.66), (0, 1.76), (-.12, 1.66), (-.09, 1.5), (-.24, 1.42), (-.27, .98), (-.2, .95)])


def triangles(path):
    """Every triangle of a file: its corners (x to starboard, y to the bow, z up), its colour in plain light, and whether it is laid on another."""
    from shop import glb
    _, parts = glb.load(path)
    corners, colours, laid = [], [], []
    for stuff, p, n, _, c, t in parts:
        if stuff["name"] in WEAR:
            continue
        face = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]).astype(float)
        face /= np.maximum(np.linalg.norm(face, axis=1, keepdims=True), 1e-12)
        seen = .55 + .45 * np.abs(face @ (LIGHT / np.linalg.norm(LIGHT)))
        corners.append(p[t])
        colours.append(np.clip(c[t][..., :3].mean(1), 0, 1) ** (1 / 2.2) * seen[:, None] * 255)
        laid.append(np.full(len(t), stuff["name"] in LAID))
    return np.concatenate(corners), np.concatenate(colours), np.concatenate(laid)


def drawn(shape, across, towards, scale, frame):
    """The triangles seen along one axis, the far ones first, and what is laid on them a little later than they. frame: the metres shown, as left, right, low, high."""
    (tri, colour, laid), (left, right, low, high) = shape, frame
    img = np.full((int((high - low) * scale) + 1, int((right - left) * scale) + 1, 3), SKY, np.uint8)
    cv2.rectangle(img, (0, int(high * scale)), (img.shape[1], img.shape[0]), SEA, -1)
    at = np.stack([(tri[..., abs(across) - 1] * np.sign(across) - left) * scale, (high - tri[..., 2]) * scale], -1)
    depth = tri[..., abs(towards) - 1].mean(1) * np.sign(towards) + laid * .05 * np.ptp(tri[..., 0])
    for k in np.argsort(depth):
        cv2.fillConvexPoly(img, np.round(at[k] * 16).astype(np.int32), tuple(map(float, colour[k][::-1])), cv2.LINE_AA, 4)
    under = img[int(high * scale):].astype(float)
    img[int(high * scale):] = (under * .45 + np.array(SEA) * .55).astype(np.uint8)          # what is under water
    return img


def grid(img, frame, scale, step):
    left, right, low, high = frame
    for v in np.arange(np.ceil(left / step) * step, right, step):
        cv2.line(img, (int((v - left) * scale), 0), (int((v - left) * scale), img.shape[0]), (205, 196, 186) if v else (150, 140, 130), 1)
    for v in np.arange(np.ceil(low / step) * step, high, step):
        cv2.line(img, (0, int((high - v) * scale)), (img.shape[1], int((high - v) * scale)), (205, 196, 186), 1)


def text(img, words, at, size=.5, colour=INK):
    cv2.putText(img, words, tuple(map(int, at)), cv2.FONT_HERSHEY_SIMPLEX, size, colour, 1, cv2.LINE_AA)


def person(img, x, z, frame, scale):
    """Somebody of 1.76 m, to compare doors, rails and windows with."""
    q = np.stack([(PERSON[:, 0] + x - frame[0]) * scale, (frame[3] - z - PERSON[:, 1]) * scale], -1)
    cv2.fillPoly(img, [np.round(q).astype(np.int32)], (60, 60, 200), cv2.LINE_AA)


def class_lines(img, want, frame, scale, ends):
    """Where a real boat of the class has her rail, her house and her mast top, for a boat of this length."""
    stern, bow = ends
    long = bow - stern
    at = lambda share: bow - share * long
    px = lambda y, z: (int((y - frame[0]) * scale), int((frame[3] - z) * scale))
    rail = [(at(share), want[key]) for share, key in ((0, "freeboard_bow"), (.5, "freeboard_mid"), (1, "freeboard_stern")) if key in want]
    if rail:
        cv2.polylines(img, [np.array([px(*q) for q in rail], np.int32)], False, RED, 2, cv2.LINE_AA)
    if want.get("house"):
        a, b = (at(v) for v in want["house"])
        cv2.rectangle(img, px(b, want["house_top"]), px(a, want.get("freeboard_mid", 0)), RED, 2, cv2.LINE_AA)
    cv2.line(img, px(stern, want["mast_top"]), px(bow, want["mast_top"]), RED, 1, cv2.LINE_AA)
    text(img, f"class: mast {want['mast_top']:g} m", (px(stern, 0)[0], px(0, want["mast_top"])[1] - 6), .5, RED)


def photo(path, ends, sea, frame, scale, of):
    """A photo brought to the length of ours, bow to the right, her waterline on ours."""
    img = cv2.imread(str(path))
    bow, stern = ends
    if bow < stern:
        img, bow, stern = img[:, ::-1], img.shape[1] - bow, img.shape[1] - stern
    by = (of[1] - of[0]) * scale / (bow - stern)
    wide, high = int((frame[1] - frame[0]) * scale) + 1, int((frame[3] - frame[2]) * scale) + 1
    move = np.float32([[by, 0, (of[1] - frame[0]) * scale - bow * by], [0, by, frame[3] * scale - sea * by]])
    return cv2.warpAffine(img, move, (wide, high), flags=cv2.INTER_AREA if by < 1 else cv2.INTER_CUBIC, borderValue=(235, 235, 235))


def hull_ends(name, low, high):
    """Where her hull begins and ends, without bowsprit, motor or boarding platform. The design that draws her knows; of a model from elsewhere the outermost points have to do."""
    import check_boat
    try:
        hulls = check_boat.watched(name)[0].hulls
    except KeyError:
        hulls = []
    return hulls[0].ends if hulls else (low, high)


def sheet(path, name, out, want=None, real=None, wide=1900):
    shape = triangles(path)
    low, high = shape[0].reshape(-1, 3).min(0), shape[0].reshape(-1, 3).max(0)
    long, beam = high[1] - low[1], high[0] - low[0]
    top = max(high[2], want["mast_top"] if want else 0)
    frame = (low[1] - .04 * long, high[1] + .04 * long, min(low[2], -.06 * long) - .01 * long, top + .05 * long)
    scale = wide / (frame[1] - frame[0])
    step = next(s for s in (1, 2, 5, 10, 20, 50) if long / s <= 26)
    ends = hull_ends(name, low[1], high[1]) if want or real else None
    side = drawn(shape, 2, 1, scale, frame)
    grid(side, frame, scale, step)
    if want:
        class_lines(side, want, frame, scale, ends)
    person(side, low[1] + .5, 0, frame, scale)
    text(side, f"{name}: {long:.1f} m long, {beam:.1f} m wide, {high[2]:.1f} m high above the sea, {-low[2]:.1f} m deep; a square is {step} m", (12, side.shape[0] - 14), .62, (255, 255, 255))
    rows = [side]
    if real:
        rows.insert(0, photo(real["path"], real["ends"], real["sea"], frame, scale, ends))
        grid(rows[0], frame, scale, step)
    ahead = (low[0] - .25 * beam, high[0] + .25 * beam, frame[2], frame[3])
    close = min(scale * (2.2 if long / beam > 4 else 1.3), 620 / (ahead[3] - ahead[2]))
    front = drawn(shape, -1, 2, close, (-ahead[1], -ahead[0], ahead[2], ahead[3]))
    person(front, -ahead[1] + .12 * beam, 0, (-ahead[1], 0, 0, ahead[3]), close)
    below = np.full((front.shape[0], side.shape[1], 3), SKY, np.uint8)
    below[:, :min(front.shape[1], side.shape[1])] = front[:, :side.shape[1]]
    rows.append(below)
    cv2.imwrite(str(out), np.concatenate(rows))
    return out


def asked():
    """What to draw, and what to draw it beside."""
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("name", nargs="?")
    p.add_argument("--file", type=pathlib.Path)
    p.add_argument("--class", dest="kind")
    p.add_argument("--photo", type=pathlib.Path)
    p.add_argument("--ends", type=lambda s: tuple(float(v) for v in s.split(",")))
    p.add_argument("--sea", type=float)
    p.add_argument("--out", type=pathlib.Path, default=pathlib.Path("drawing.png"))
    args = p.parse_args()
    if args.photo and (args.ends is None or args.sea is None):
        p.error("--photo also needs --ends BOW,STERN (the pixels across where she ends) and --sea DOWN (the pixel of her waterline): open the picture and read them off")
    return p, args


def main():
    p, args = asked()
    path = args.file or FORGE.parents[1] / "build" / "models" / f"{args.name}.glb"
    want = None
    if args.kind:
        classes = json.loads((HERE.parent / "references" / "classes.json").read_text(encoding="utf-8"))["classes"]
        if args.kind not in classes:
            p.error(f"no class {args.kind}; there are " + ", ".join(classes))
        want = {**classes[args.kind].get("by_eye", {}), **classes[args.kind]["recommended"]}
    real = dict(path=args.photo, ends=args.ends, sea=args.sea) if args.photo else None
    print(sheet(path, args.name or path.stem, args.out, want, real))


if __name__ == "__main__":
    main()
