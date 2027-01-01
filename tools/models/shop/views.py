"""Where the camera stands, and what shines how much. Shared by everything that takes pictures; needs only numpy."""
import math

import numpy as np

DAYLIT = dict(neon=1.2, led=1.2, lamp=.25)          # how bright these are on an afternoon
NIGHTLY = dict(neon=5.5, led=1.6, lamp=5.5, leaded=6.1)          # and after dark, as in the walkthrough
SKY = ((0., (.46, .64, .8)), (.12, (.28, .49, .76)), (.55, (.1, .24, .5)))          # its colour by how high one looks
BRIGHT, EVEN = .95, .7          # how strong it is, and how much greyer its light is than its look: in Rockstar's pictures shade is hardly blue at all
VIEWS = {  # degrees round from the front (towards +x), degrees up, how close (1 fits the whole model)
    "hero": (34, 5, .93), "front": (0, 3, .95), "left": (90, 4, .95), "back": (212, 9, 1.), "right": (-90, 4, .95), "top": (30, 48, 1.),
    "low": (-30, 1, .6), "near": (24, 3, .4), "eye": (-38, 5, .93), "plan": (0, 89, 1.),
}


def gives(sky):
    """The light that comes from a piece of sky of this colour."""
    return sky + (np.dot(sky, (.2126, .7152, .0722))[..., None] - sky) * EVEN


def read(text):
    """A view's name, or your own: turn:up:close, or turn:up:close:x:y:z (the last three are what to look at), or eye:x:y:z:tx:ty:tz to stand at one point
    and look at another, with the lens in millimetres after it if 24 is too wide."""
    kind, *rest = text.split(":")
    if not rest:
        return text
    if kind == "eye":
        n = [float(v) for v in rest]
        return dict(eye=tuple(n[:3]), aim=tuple(n[3:6]), lens=(n[6:] or [24.])[0])
    n = [float(v) for v in text.split(":")]
    return (*n[:3], tuple(n[3:])) if len(n) == 6 else tuple(n[:3])


def called(view, k):
    """What a view's picture is called."""
    return view if isinstance(view, str) else f"view{k}"


def place(low, high, view, wide, tall, lens=38.):
    """The camera for a view of a box: where it is, its right, top and back as rows, and its lens."""
    if isinstance(view, dict):
        return stand(**view)
    turn, up, close = VIEWS[view] if isinstance(view, str) else view[:3]
    a, b = math.radians(turn), math.radians(up)
    back = np.array([math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)])
    aim = np.array(view[3], float) if not isinstance(view, str) and len(view) > 3 else (low + high) / 2
    right = np.array([-math.cos(a), math.sin(a), 0])
    top = np.cross(right, -back)
    corners = np.array([(x, y, z) for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]) - aim
    half = 18 / lens
    far = max(np.max(np.abs(corners @ right) / half + corners @ back), np.max(np.abs(corners @ top) / (half * tall / wide) + corners @ back)) * 1.04
    return aim + back * far * close, np.array([right, top, back]), lens


def stand(eye, aim, lens=24.):
    """A camera where a person's eyes are, looking at a point."""
    eye = np.array(eye, float)
    back = eye - np.array(aim, float)
    back /= np.linalg.norm(back)
    right = np.cross((0., 1., 0.) if abs(back[2]) > .999 else (0., 0., 1.), back)
    right /= np.linalg.norm(right)
    return eye, np.array([right, np.cross(back, right), back]), lens
