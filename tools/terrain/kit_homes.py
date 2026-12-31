"""Keys-style homes: conch houses, cottages, stilt houses, trailers, flats, houseboats."""

FRONT, BACK = 1, -1


def base(b, w, d, low=.5):
    b.box("concrete", -w / 2 + .15, -d / 2 + .15, -1.2, w / 2 - .15, d / 2 - .15, low)


def sides(b, w, y0, y1, count, low, shutter):
    for sign in (1, -1):
        b.windows(("x", sign * w / 2, sign), y0, y1, count, low, shutter=shutter)


def storeys(tall):
    """How many floors a wall of this height has."""
    return max(1, round(tall / 3.05))


def across(span, each, least=2):
    """How many windows or posts a wall wants, one every so many metres."""
    return max(least, round(span / each))


def eaves(w, d, h):
    """The height of the walls under a pitched roof: the wider the house, the taller its roof, up to a third of it."""
    return h - min(h * .36, min(w, d) * .32)


def shifted(b, dx, dy, draw):
    """Draws something off to one side."""
    start = len(b.verts)
    draw(b)
    b.verts[start:] = [(x + dx, y + dy, z) for x, y, z in b.verts[start:]]


def house(b, w, d, h, n):
    """A conch house. A wide one gets a lower wing to one side, a long one a narrower part at the back."""
    side = 1 if n % 2 else -1
    if w > 16.5:
        main, wing, deep = w * .62, w * .38, d * .72
        shifted(b, side * (w - main) / 2, 0, lambda k: conch(k, main, d, h, n))
        shifted(b, -side * (w - wing) / 2, (deep - d) / 2, lambda k: wing_of(k, wing + .6, deep, h * .8, "x"))
    elif d > 15 and d > 1.45 * w:
        deep = d * .64
        shifted(b, 0, (d - deep) / 2, lambda k: conch(k, w, deep, h, n))
        shifted(b, side * w * .1, (d * .4 - d) / 2, lambda k: wing_of(k, w * .74, d * .4, h * .82, "y"))
    else:
        conch(b, w, d, h, n)


def wing_of(b, w, d, h, ridge):
    """A plain part of a house: walls, a pitched roof and shuttered windows, no porch."""
    floor, top = .7, max(eaves(w, d, h), 3.0)
    base(b, w, d, floor - .1)
    b.box("wall", -w / 2 + .3, -d / 2, floor, w / 2 - .3, d / 2, top)
    b.gable("roof", "wall", -w / 2 + .3, -d / 2, w / 2 - .3, d / 2, top, h, ridge)
    for f in range(storeys(top - floor)):
        house_windows(b, w, d, d / 2, floor + f * (top - floor) / storeys(top - floor), False)


def conch(b, w, d, h, n):
    """Front gable, side gable or hip roof, always a full-width porch, with a gallery on each floor of the taller ones."""
    floor, deep = .7, min(2.3, d * .19)
    front, top = d / 2 - deep, eaves(w, d, h)
    floors = max(storeys(top - floor), 1 + (n % 3 == 0 and h > 6.5))
    top = max(top, floor + floors * 2.2)
    base(b, w, d, floor - .1)
    b.box("wall", -w / 2 + .3, -d / 2, floor, w / 2 - .3, front, top)
    if n % 3 == 1:
        b.gable("roof", "wall", -w / 2 + .3, -d / 2, w / 2 - .3, front, top, h, "x")
    elif n % 3 == 2:
        b.hip("roof", -w / 2 + .3, -d / 2, w / 2 - .3, front, top, h)
    else:
        b.gable("roof", "wall", -w / 2 + .3, -d / 2, w / 2 - .3, front, top, h, "y")
    tall, posts = (top - floor) / floors, across(w, 2.6, 3)
    low = floor + (min(2.6, tall) if floors == 1 else tall)
    b.porch(-w / 2, w / 2, front, d / 2, floor, low, posts)
    for f in range(1, floors):
        gallery(b, w, front, d / 2, floor + f * tall, floor + (f + 1) * tall, posts)
    crown = low if floors == 1 else top
    b.lean("roof", -w / 2 - .2, w / 2 + .2, front, d / 2 + .3, crown + .55, crown)
    b.pane(("y", front, FRONT), 0, floor, 1.0, 2.1, glass="door")
    for f in range(floors):
        house_windows(b, w, d, front, floor + f * tall, f == 0)
    b.steps(0, d / 2, floor)


def gallery(b, w, front, edge, low, high, posts):
    """An upper porch: deck, rail and posts."""
    b.porch(-w / 2, w / 2, front, edge, low + .1, high, posts, rail=False)
    b.railing(-w / 2 + .1, edge - .12, w / 2 - .1, edge - .12, low + .1)


def house_windows(b, w, d, front, low, ground):
    """Shuttered windows round one floor, leaving out the one where the front door is."""
    count = across(w, 2.9)
    skip = (count // 2,) if ground and count % 2 else ()
    b.windows(("y", front, FRONT), -w / 2 + .6, w / 2 - .6, count, low + .55, 1.0, 1.55, "shutter", skip=skip)
    sides(b, w - .6, -d / 2 + .6, front - .4, across(d, 3.8), low + .7, "shutter")
    b.windows(("y", -d / 2, BACK), -w / 2 + .8, w / 2 - .8, count, low + .7, shutter="shutter")


def cottage(b, w, d, h, n):
    """Shotgun cottage: narrow gable to the street and a small porch."""
    floor, front = .55, d / 2 - min(1.8, d * .2)
    wall = max(min(h * .7, eaves(w, d, h)), 2.6)
    floors = storeys(wall - floor)
    base(b, w, d, floor - .1)
    b.box("wall", -w / 2 + .3, -d / 2, floor, w / 2 - .3, front, wall)
    b.gable("roof", "wall", -w / 2 + .3, -d / 2, w / 2 - .3, front, wall, h, "y" if w <= d else "x")
    low = min(wall - .35, floor + 2.7)
    b.porch(-w / 2 + .2, w / 2 - .2, front, d / 2, floor, low, 3 if n % 2 else 4, rail=n % 2 == 0, door=-w / 5)
    b.lean("roof", -w / 2, w / 2, front, d / 2 + .25, low + .35, low - .05)
    b.pane(("y", front, FRONT), -w / 5, floor, .95, 2.0, glass="door")
    b.pane(("y", front, FRONT), w / 5, floor + .6, 1.0, 1.3, "shutter")
    for f in range(floors):
        z = floor + f * (wall - floor) / floors
        sides(b, w - .6, -d / 2 + .5, front - .3, across(d, 3.4), z + .7, "shutter")
        if f:
            b.windows(("y", front, FRONT), -w / 2 + .6, w / 2 - .6, across(w, 3.2), z + .7, shutter="shutter")
    b.steps(-w / 5, d / 2, floor)


def stilt(b, w, d, h, n):
    """Raised house on concrete posts with parking below and a hip roof."""
    floor = min(3.0, h * .38)
    wall = max(eaves(w, d, h), floor + 2.5)
    front, floors = d / 2 - min(2.2, d * .2), storeys(wall - floor)
    columns, rows = across(w, 5, 3), across(d, 5, 3)
    for i in range(columns):
        for j in range(rows):
            x, y = (i / (columns - 1) - .5) * (w - 1.2), (j / (rows - 1) - .5) * (d - 1.2)
            b.box("concrete", x - .2, y - .2, -1.2, x + .2, y + .2, floor)
    b.box("wall", -w / 2 + .2, -d / 2 + .2, floor + .1, w / 2 - .2, front, wall)
    b.box("deck", -w / 2, -d / 2, floor - .15, w / 2, d / 2, floor + .1)
    b.railing(-w / 2 + .1, d / 2 - .1, w / 2 - 1.7, d / 2 - .1, floor + .1)
    b.hip("roof", -w / 2, -d / 2, w / 2, d / 2 - .4, wall, h, .7)
    for i in range(columns):
        x = (i / (columns - 1) - .5) * (w - .3)
        b.box("trim", x - .08, d / 2 - .5, floor, x + .08, d / 2 - .34, wall)
    for f in range(floors):
        z = floor + f * (wall - floor) / floors
        b.windows(("y", front, FRONT), -w / 2 + .5, w / 2 - .5, across(w, 2.8), z + .35, 1.3, 1.9)
        sides(b, w - .4, -d / 2 + .8, front - .4, across(d, 3.7), z + 1, "shutter")
        b.windows(("y", -d / 2 + .2, BACK), -w / 2 + .5, w / 2 - .5, across(w, 3.6), z + 1, shutter="shutter")
    flight(b, w / 2 - .9, d / 2, floor)
    if n % 2:
        b.box("wall2", -w / 2 + .8, -d / 2 + .8, 0, -.3, -.4, floor - .15)


def flight(b, x, y, top):
    """Outside stairs down from a raised deck, running straight out."""
    count = max(3, round(top / .21))
    for i in range(count):
        z = top - i * top / count
        b.box("deck", x - .6, y + i * .27, z - .1, x + .6, y + (i + 1) * .27, z)


def trailer(b, w, d, h, n):
    """Single-wide with its short end to the lane."""
    half, floor, top = w / 2 - .7, .75, h - .75
    b.box("skirt", -half + .05, -d / 2 + .1, -.6, half - .05, d / 2 - .1, floor)
    b.box("wall", -half, -d / 2, floor, half, d / 2, top)
    b.box("wall2", -half - .02, -d / 2 - .02, floor + .75, half + .02, d / 2 + .02, floor + 1.0)
    b.gable("roof", "wall", -half, -d / 2, half, d / 2, top, top + .45, "y", .18)
    b.windows(("x", half, 1), -d / 2 + .8, d / 2 - .8, 5, floor + .9, .9, .85, skip=(2,))
    b.windows(("x", -half, -1), -d / 2 + .8, d / 2 - .8, 4, floor + .9, .9, .85)
    b.pane(("y", d / 2, 1), 0, floor + .8, 1.6, 1.0)
    b.pane(("x", half, 1), 0, floor, .85, 1.95, glass="door")
    b.box("deck", half, -1, -.3, half + .9, 1, floor)
    if n % 3 != 1:
        b.face("awning", (half, -2.4, top - .1), (half, 2.4, top - .1), (half + 1.1, 2.4, top - .45), (half + 1.1, -2.4, top - .45))
    b.box("metal", -half - .55, -d / 4, .9, -half, -d / 4 + .8, 1.5)


def wrecked_trailer(b, w, d, h, n):
    half, top = w / 2 - .7, h - .5
    b.box("dirty", -half, -d / 2, .3, half, d / 6, top)
    b.box("dirty", -half, d / 6, .1, half, d / 2, top * .55)
    b.face("rust", (-half - .1, -d / 2, top + .1), (half + .1, -d / 2, top + .1), (half + .3, d / 6, top - .3), (-half, d / 6, top))
    b.face("tarp", (-half - .2, d / 6 - 1, top + .05), (half + .3, d / 6 - .6, top - .1), (half + .5, d / 2, .4), (-half, d / 2 + .3, top * .6))
    b.windows(("x", half, 1), -d / 2 + 1, d / 6, 3, 1.3, .9, .8)
    b.box("rust", half + .3, d / 4, -.2, half + 1.4, d / 4 + 1.6, .35)


def flats(b, w, d, h, n):
    """Floors of apartments off open walkways."""
    floors, homes = storeys(h - .8), across(w, 5.2, 3)
    tall, front = (h - .6) / floors, d / 2 - 1.7
    base(b, w, d, .15)
    b.box("wall", -w / 2, -d / 2, 0, w / 2, front, h - .4, "flatroof")
    b.box("wall2", -w / 2 - .1, -d / 2 - .1, h - .6, w / 2 + .1, d / 2, h)
    for f in range(floors):
        z = f * tall + .15
        if f:
            b.box("concrete", -w / 2, front, z - .2, w / 2, d / 2, z)
            b.railing(-w / 2, d / 2 - .08, w / 2, d / 2 - .08, z)
        for i in range(homes):
            x = -w / 2 + w / homes * (i + .5)
            b.pane(("y", front, 1), x - 1, z, .9, 2.0, glass="door")
            b.pane(("y", front, 1), x + .8, z + .8, 1.5, 1.2)
        b.windows(("y", -d / 2, -1), -w / 2, w / 2, across(w, 3.3), z + .9, 1.2, 1.2)
        sides(b, w, -d / 2, front, across(d, 5), z + .9, None)
    for i in range(homes + 1):
        x = -w / 2 + .1 + (w - .2) * i / homes
        b.box("trim", x - .12, d / 2 - .25, 0, x + .12, d / 2 - .01, h - .6)


def floating(b, w, d, h, n):
    b.box("concrete", -w / 2, -d / 2, -.5, w / 2, d / 2, .55, "deck")
    b.box("wall", -w / 2 + .7, -d / 2 + .8, .55, w / 2 - .7, d / 2 - 1.8, 3.2)
    if n % 2:
        b.box("wall2", -w / 2 + 1.2, -d / 2 + 1.5, 3.2, w / 2 - 1.2, 1, 5.4, "flatroof")
        b.railing(-w / 2 + .8, d / 2 - 1.9, w / 2 - .8, d / 2 - 1.9, 3.25)
    else:
        b.gable("roof", "wall", -w / 2 + .7, -d / 2 + .8, w / 2 - .7, d / 2 - 1.8, 3.2, 4.7, "y")
    b.windows(("y", d / 2 - 1.8, 1), -w / 2 + .8, w / 2 - .8, 2, .6, 1.2, 2.0)
    sides(b, w - 1.4, -d / 2 + 1.2, d / 2 - 2.2, 3, 1.5, "shutter")
    b.railing(-w / 2 + .1, d / 2 - .1, w / 2 - .1, d / 2 - .1, .55)


def shed(b, w, d, h, n):
    b.box("wall2", -w / 2, -d / 2, -.4, w / 2, d / 2, h * .7)
    b.gable("roof", "wall2", -w / 2, -d / 2, w / 2, d / 2, h * .7, h, "x", .25)
    b.pane(("y", d / 2, 1), 0, 0, 1.6, 1.9, glass="door")
