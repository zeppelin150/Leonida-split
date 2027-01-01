"""Measures a finished file against the order book and the stand-in it replaces."""
import json
import os
import pathlib

import numpy as np

from . import afloat, eyes, flicker, glb, slits
from .order import base, orders
from .places import STANDINS

HEAVY, BRIGHT = 150_000, 14          # triangles; lights, of which the walkthrough has forty for everything near


def standins():
    """What the blocks they replace measure: written by standins.py."""
    path = STANDINS / "standins.json"
    return json.loads(path.read_text()) if path.exists() else {}


def check(path, fine=False):
    """A line of figures and a list of what looks wrong. fine also looks for hairlines, which takes a few seconds a model."""
    doc, parts = glb.load(path)
    name = doc["nodes"][0]["name"]
    p = np.concatenate([q[1] for q in parts])
    low, high = p.min(0), p.max(0)
    count = sum(len(q[5]) for q in parts)
    wrong = []
    if name != pathlib.Path(path).stem:
        wrong.append(f"named {name} inside")
    if not all(np.isfinite(v).all() for q in parts for v in q[1:5]):
        wrong.append("has broken numbers")
    wrong += _size(name, low, high) + _faces(parts) + _seen(parts, fine)
    if count > HEAVY:
        wrong.append(f"{count} triangles is a lot")
    lights = len(doc["nodes"][0].get("extras", {}).get("lamps", []))
    if lights > BRIGHT:
        wrong.append(f"{lights} lights after dark is a lot: fewer lamps and neon tubes, or led for what only has to glow")
    size = high - low
    line = f"{name:34s} {size[0]:6.1f} x{size[1]:6.1f} x{high[2]:6.1f} up, {low[2]:5.1f} down {count:7d} triangles {len(parts):2d} stuffs {lights:2d} lights {os.path.getsize(path) / 1e6:5.1f} MB"
    return line, wrong


def _seen(parts, fine):
    """What somebody who walks round it, and about in it, would see."""
    wrong = eyes.says(eyes.holes(parts)) + flicker.says(flicker.doubles(parts)) + afloat.says(afloat.afloat(parts))
    return wrong + (slits.says(slits.slits(parts)) if fine else [])


def _size(name, low, high):
    order, old = orders().get(name), standins().get(base(name))
    if order is None:
        return ["not in orders.csv"]
    wrong = _across(0, order.wide, low, high, old) + _across(1, order.deep, low, high, old)
    top = max(order.high, old["high"][2]) if old else order.high
    tall = high[2] - min(low[2], 0) if old and old["high"][2] < order.high * .6 else high[2]          # what stands or hangs in the sea is listed from top to bottom
    if not order.high * .88 - .3 < tall < top * 1.1 + .6:
        wrong.append(f"{tall:.1f} m high, listed {order.high}")
    return wrong + _foot(low[2], old)


def _across(axis, want, low, high, old):
    """Whether it keeps to its lot along x or y. A stand-in that reached further may be followed."""
    spare, lo, hi = max(.6, want * .06), -want / 2, want / 2
    if old:
        lo, hi = min(lo, old["low"][axis]), max(hi, old["high"][axis])
    side, wrong = "xy"[axis], []
    if low[axis] < lo - spare or high[axis] > hi + spare:
        wrong.append(f"reaches {low[axis]:.1f} to {high[axis]:.1f} in {side}; the lot has {lo:.1f} to {hi:.1f}")
    if high[axis] - low[axis] < want * .85:
        wrong.append(f"only {high[axis] - low[axis]:.1f} m in {side}, listed {want}")
    return wrong


def _foot(z, old):
    """Whether it stands on the ground, or goes as deep as the stand-in's foundations."""
    if old and z > old["low"][2] + .35 and z > .03:
        return [f"lowest point {z:.2f}, the stand-in goes to {old['low'][2]:.2f}"]
    return [f"hangs {z:.2f} m off the ground"] if z > .05 and not old else []


def _faces(parts):
    """Faces as big as a hand or bigger that disagree with their own normals: inside out. Fine carving may fold over itself."""
    bad = total = 0
    for spec, p, n, _, _, t in parts:
        if spec.get("doubleSided"):
            continue
        f, way = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), n[t].sum(1)
        size = np.linalg.norm(f, axis=1)
        bad += int(((f * way).sum(1) < -.2 * size * np.linalg.norm(way, axis=1))[size > .002].sum())
        total += len(t)
    return [f"{bad} of {total} faces are inside out"] if bad > 3 else []
