"""The concrete midrises of Isla Rosa, built so that a hurricane goes round them and people live on.

Open galleries along the front, a real stair at one end from the street to the roof, a way through
to the yard behind, and a few homes with the door open. Everything here can be walked, because this
is where the fighting is. +Y is the front.
"""
import random

from kit_letters import write
from kit_owned import wall

STOREY, DEEP, SHAFT, BAY = 3.0, 1.9, 3.2, 5.6          # a floor, the gallery, the stair, one home
WASH = [(.45, .34, .20), (.23, .36, .35), (.46, .27, .20), (.33, .32, .29), (.26, .34, .43), (.48, .38, .17), (.43, .29, .28), (.31, .36, .25)]
DADO = [(.27, .38, .41), (.45, .26, .20), (.26, .33, .27), (.20, .29, .44), (.43, .33, .18)]
DOORS = [(.20, .30, .32), (.34, .16, .12), (.16, .20, .30), (.36, .30, .20), (.22, .30, .18)]
CLOTH = [(.74, .72, .68), (.60, .20, .18), (.20, .34, .56), (.80, .62, .22), (.30, .50, .40), (.70, .46, .54)]
CONC, DARK, STAIN, HOLE = (.33, .32, .29), (.23, .22, .205), (.19, .18, .165), (.05, .05, .052)
CHAR, SOOT, ASHEN, REBAR = (.03, .028, .027), (.075, .068, .064), (.135, .122, .112), (.24, .11, .06)
TANKS = [(.045, .05, .055), (.08, .20, .42), (.045, .05, .055)]
SHOPS = ["COLMADO", "FARMACIA", "BODEGA", "TALLER", "LAVANDERIA", "FERRETERIA"]


class Frame:
    """Where everything in a midrise goes: the stair at the left end, a way through beside it, then homes."""

    def __init__(self, b, w, d, h, n):
        self.b, self.w, self.n = b, w, n
        self.floors = round((h - .9) / STOREY)
        self.left, self.right, self.back, self.edge = -w / 2, w / 2, -d / 2, d / 2
        self.front, self.homes, self.top = d / 2 - DEEP, -w / 2 + SHAFT, self.floors * STOREY
        self.bays = round((w - SHAFT) / BAY)
        self.paint, self.dado, self.dice = WASH[n % len(WASH)], DADO[(n * 3 + 1) % len(DADO)], random.Random(n * 31 + round(w))

    def span(self, bay):
        step = (self.right - self.homes) / self.bays
        return self.homes + step * bay, self.homes + step * (bay + 1)


# ---- what every one of them has ----

def slabs(f, gone=()):
    """A concrete floor at every level, running out over the gallery, and the posts that carry it."""
    b = f.b
    for level in range(1, f.floors + 1):
        z, right = level * STOREY, standing_to(f, gone, level)
        b.box(CONC, f.homes, f.back - .06, z - .2, right + (.06 if right == f.right else 0), f.edge, z)
        b.box(CONC, f.left, f.front - .6, z - .2, f.homes, f.edge, z)
    for k in range(f.bays + 2):
        x = f.left + .14 if k == 0 else f.span(k - 1)[0] if k <= f.bays else f.right - .14
        tall = min((at for at, bay in gone if bay < k - 1), default=f.floors) * STOREY
        b.box(CONC, x - .14, f.edge - .3, -1.2, x + .14, f.edge - .03, max(tall - .2, 3))


def standing_to(f, gone, level, below=True):
    """How far along a floor still stands. A slab stops where anything under it is gone too."""
    lost = [bay for at, bay in gone if at == level or below and at < level]
    return f.span(min(lost) - 1)[1] if lost else f.right


def stair(f, wall_paint):
    """Two flights to a floor, all the way to a little house on the roof."""
    b, x0, tall = f.b, f.left, f.top + 2.4
    turn = f.front - 3.0
    b.box(wall_paint, x0, f.back, -1.2, f.homes, turn - 1.5, f.top)
    b.box(wall_paint, x0, turn - 1.5, -1.2, x0 + .14, f.front, tall)
    b.box(wall_paint, x0, turn - 1.64, f.top, f.homes, turn - 1.5, tall)
    b.box(wall_paint, x0, f.front - .12, f.top, f.homes - 1.2, f.front, tall)
    b.box(wall_paint, f.homes - .12, turn - 1.5, f.top, f.homes, f.front - 1.3, tall)
    b.box(CONC, x0 - .1, turn - 1.75, tall, f.homes + .1, f.front + .1, tall + .16)
    for level in range(f.floors):
        z = level * STOREY
        for k in range(8):
            up = (k + 1) * STOREY / 16
            b.box(DARK, x0 + .14, f.front - .9 - k * .3, z + up - .3, x0 + 1.5, f.front - .6 - k * .3, z + up)
            b.box(DARK, x0 + 1.68, turn + k * .3, z + STOREY / 2 + up - .3, x0 + 3.1, turn + .3 + k * .3, z + STOREY / 2 + up)
        b.box(CONC, x0 + .14, turn - 1.5, z + STOREY / 2 - .2, f.homes, turn, z + STOREY / 2)
        b.box(wall_paint, x0 + 1.5, turn, z + .5, x0 + 1.68, f.front - .6, z + 2.4)


def parapet(f, level, x0, x1):
    """Breeze-block along a gallery: a solid band with rows of small dark holes in it."""
    b, z = f.b, level * STOREY
    b.box(f.dado, x0, f.edge - .13, z, x1, f.edge - .02, z + 1.0)
    for i in range(int((x1 - x0 - .6) / .62)):
        for low in (.26, .60):
            x = x0 + .42 + i * .62
            b.face(HOLE, (x, f.edge - .012, z + low), (x + .3, f.edge - .012, z + low), (x + .3, f.edge - .012, z + low + .2), (x, f.edge - .012, z + low + .2))


def washing(f, level, x0, x1):
    """Clothes over the rail."""
    for k in range(3):
        x, wide = f.dice.uniform(x0 + .4, x1 - 1.4), f.dice.uniform(.5, 1.1)
        z = level * STOREY + 1.02
        f.b.box(f.dice.choice(CLOTH), x, f.edge - .16, z - f.dice.uniform(.5, .85), x + wide, f.edge + .04, z)


# ---- homes, shops and the way through ----

def closed_home(f, level, bay):
    """A front door, a shuttered window, and louvres at the back. Homes side by side are one block of wall."""
    b, z, (x0, x1) = f.b, level * STOREY, f.span(bay)
    b.box(f.paint, x0, f.back, z - (1.2 if level == 0 else 0), x1, f.front, z + STOREY - .2)
    at, face = x0 + 1.2, ("y", f.front, 1)
    b.pane(face, at, z + .02, .92, 2.05, glass=DOORS[(f.n + level * 2 + bay) % len(DOORS)])
    b.pane(face, at + 2.3, z + .95, 1.7, 1.15, glass="shutterdoor" if (f.n + level + bay) % 3 == 0 else "glass")
    for u in (x0 + 1.4, x1 - 1.5):
        b.pane(("y", f.back, -1), u, z + .95, 1.3, 1.15, glass="shutterdoor" if (level * 3 + bay) % 4 == 0 else "glass")
    if (f.n + level * 5 + bay * 3) % 3 == 0:
        b.box("hull", x1 - 2.7, f.back - .5, z + .5, x1 - 1.9, f.back, z + 1.0)
        b.face(STAIN, (x1 - 2.5, f.back - .012, z - 1.6), (x1 - 2.0, f.back - .012, z - 1.6), (x1 - 2.0, f.back - .012, z + .5), (x1 - 2.5, f.back - .012, z + .5))


def open_home(f, level, bay):
    """A home with its door and windows open: two rooms' worth of cover, and a view of the street and the yard."""
    b, z, (x0, x1) = f.b, level * STOREY, f.span(bay)
    high = z + STOREY - .2
    wall(b, f.paint, x0, x1, f.front - .16, f.front, z, high, ((x0 + .7, x0 + 1.7, z, z + 2.1), (x0 + 2.7, x0 + 4.4, z + .95, z + 2.1)))
    wall(b, f.paint, x0, x1, f.back, f.back + .16, z, high, ((x0 + .8, x0 + 2.1, z + .95, z + 2.1), (x1 - 2.1, x1 - .8, z + .95, z + 2.1)))
    for x in (x0, x1 - .1):
        b.box(f.paint, x, f.back + .16, z, x + .1, f.front - .16, high)
    middle = (f.back + f.front) / 2
    wall(b, f.paint, x0 + .1, x1 - .1, middle - .06, middle + .06, z, high, ((x1 - 1.6, x1 - .6, z, z + 2.1),))
    b.box("wood", x0 + 2.6, middle + 1.2, z + .7, x0 + 4.0, middle + 2.1, z + .76)
    b.box("wood", x0 + 3.2, middle + 1.55, z, x0 + 3.4, middle + 1.75, z + .7)
    b.box("hull", x0 + .5, f.back + .6, z, x0 + 2.0, f.back + 2.6, z + .26)
    b.box("awning", x0 + .4, middle + .3, z, x0 + 2.0, middle + 1.0, z + .42)
    b.box("wood", x1 - 1.2, f.back + .3, z, x1 - .3, f.back + .9, z + 1.7)


def way_through(f):
    """Open at the ground from the street to the yard, with two posts down the middle."""
    x0, x1 = f.span(0)
    for y in (f.back + .3, (f.back + f.front) / 2, f.front - .3):
        f.b.box(CONC, x1 - .5, y - .16, -1.2, x1 - .18, y + .16, STOREY - .2)
    f.b.box(f.dado, x0, f.back + .5, 0, x0 + .06, f.front - .3, 1.3)
    f.b.box("lamp", (x0 + x1) / 2 - .4, -.1, STOREY - .3, (x0 + x1) / 2 + .4, .1, STOREY - .22)


def shop(f, bay, name):
    """A shop at street level, behind a roller door."""
    b, (x0, x1) = f.b, f.span(bay)
    b.box(f.paint, x0, f.back, -1.2, x1, f.front, STOREY - .2)
    b.pane(("y", f.front, 1), (x0 + x1) / 2, .02, 3.6, 2.2, glass="shutterdoor" if (f.n + bay) % 2 else HOLE)
    b.box(f.dado, x0 + .3, f.front, 2.28, x1 - .3, f.front + .12, 2.78)
    write(b, (.84, .82, .74), name, .3, lambda u, v: ((x0 + x1) / 2 - u, f.front + .135, 2.53 + v))
    b.pane(("y", f.back, -1), (x0 + x1) / 2, .02, 1.0, 2.05, glass="shutterdoor")


# ---- the roof ----

def roof(f, right=None):
    """Tanks, aerials, a line of washing and the steel left standing for the floor nobody could afford."""
    b, z, right = f.b, f.top, f.right if right is None else right
    for x0, y0, x1, y1 in ((f.homes, f.back, right, f.back + .16), (right - .16, f.back, right, f.edge), (f.left, f.edge - .16, right, f.edge), (f.left, f.front, f.left + .16, f.edge)):
        b.box(CONC, x0, y0, z, x1, y1, z + .9)
    tanks(f, right)
    for k in range(f.bays):
        x = f.span(k)[1] - .2
        if x < right:
            for dx in (0, .1):
                b.box(REBAR, x - dx, f.edge - .1, z + .9, x - dx + .03, f.edge - .07, z + 1.5 + (k + f.n) % 3 * .2)
    if f.n % 2:
        tin_room(f, f.homes + 2.4)
    roof_washing(f, right)


def tanks(f, right):
    """Two to four of them, black or blue, for what the city doesn't send."""
    b, z = f.b, f.top
    for k in range(2 + f.n % 3):
        x, r = right - 1.8 - k * 2.5, .78 + (f.n + k) % 2 * .16
        b.box(DARK, x - .8, f.back + .9, z, x + .8, f.back + 2.5, z + .6)
        b.tube(TANKS[(f.n + k) % 3], x, f.back + 1.7, z + .6, z + 2.1, r, r * .94, 10)
        b.tube(TANKS[(f.n + k) % 3], x, f.back + 1.7, z + 2.1, z + 2.3, r * .94, .2, 10)


def roof_washing(f, right):
    b, z, y = f.b, f.top, f.front - 1.4
    for x in (f.homes + 6.4, right - .8):
        b.box("wood", x - .04, y - .04, z, x + .04, y + .04, z + 2.0)
    b.box("metal", f.homes + 6.4, y - .01, z + 1.9, right - .8, y + .01, z + 1.92)
    for k in range(6):
        x = f.homes + 7.0 + k * (right - f.homes - 8.6) / 6
        b.box(CLOTH[(k + f.n) % len(CLOTH)], x, y - .015, z + .9 + k % 3 * .16, x + .8 + k % 2 * .4, y + .015, z + 1.9)


def tin_room(f, x):
    """One more family, under tin, behind the tanks."""
    b, z, y = f.b, f.top, f.back + .3
    wall(b, "cladding", x, x + 3.4, y + 2.9, y + 3.0, z, z + 2.2, ((x + .4, x + 1.3, z, z + 1.95),))
    for u in (x, x + 3.3):
        b.box(("rust", "cladding")[f.n % 4 // 2], u, y, z, u + .1, y + 3.0, z + 2.2)
    b.face("rust", (x - .3, y - .1, z + 2.4), (x + 3.7, y - .1, z + 2.4), (x + 3.7, y + 3.4, z + 2.15), (x - .3, y + 3.4, z + 2.15))
    for k in range(3):
        b.box("rubber", x + .5 + k * 1.1, y + 1.0, z + 2.32, x + 1.0 + k * 1.1, y + 1.5, z + 2.5)


# ---- whole buildings ----

def midrise(b, w, d, h, n):
    """Concrete flats with galleries. Two or three homes in each stand open."""
    f = Frame(b, w, d, h, n)
    slabs(f)
    stair(f, f.paint)
    doors_open = {(1 + n % 2, n % f.bays), (f.floors - 1, (n * 3 + 2) % f.bays), (1, (n + 2) % f.bays)}
    way_through(f)
    for bay in range(1, f.bays):
        if n % 3 == 1:
            shop(f, bay, SHOPS[(n + bay) % len(SHOPS)])
        else:
            closed_home(f, 0, bay)
    for level in range(1, f.floors):
        for bay in range(f.bays):
            (open_home if (level, bay) in doors_open else closed_home)(f, level, bay)
            if (level * 7 + bay * 3 + n) % 4 == 0:
                washing(f, level, *f.span(bay))
        parapet(f, level, f.left, f.right)
        b.box(f.dado, f.right - .12, f.front, level * STOREY, f.right, f.edge, level * STOREY + 1.0)
    for level in range(1, f.floors, 2):
        x = f.span(level % f.bays)[0]
        b.face(STAIN, (x - .5, f.edge + .004, level * STOREY - 1.3), (x + .3, f.edge + .004, level * STOREY - 1.5), (x + .5, f.edge + .004, level * STOREY - .02), (x - .6, f.edge + .004, level * STOREY - .02))
    for k in range(3):          # where the gutters have been running down the blank end
        y, low = f.back + 1.6 + k * 3.1 + n % 3 * .4, f.top * (.25 + (k * 3 + n) % 4 * .12)
        b.face(STAIN, (f.right + .012, y, low), (f.right + .012, y + .5, low + .4), (f.right + .012, y + .8, f.top - .2), (f.right + .012, y - .2, f.top - .2))
    roof(f)


midrise_tall = midrise_low = midrise_long = midrise


# ---- the burnt blocks ----

def shell_home(f, level, bay):
    """What a home is after the fire: floor, walls, holes."""
    b, z, (x0, x1) = f.b, level * STOREY, f.span(bay)
    high = z + STOREY - .2
    paint = SOOT if (level + bay + f.n) % 3 else ASHEN
    wall(b, paint, x0, x1, f.front - .18, f.front, z, high, ((x0 + .7, x0 + 1.75, z, z + 2.15), (x0 + 2.6, x0 + 4.5, z + (.3 if (bay + level) % 3 == 0 else .95), z + 2.15)))
    wall(b, paint, x0, x1, f.back, f.back + .18, z, high, ((x0 + .7, x0 + 2.2, z + .95, z + 2.15), (x1 - 2.2, x1 - .7, z + .95, z + 2.15)))
    if (level + bay * 2 + f.n) % 3:
        b.box(CHAR, x1 - .12, f.back + .18, z, x1, f.front - .18, high)
    else:          # knocked through to next door
        wall(b, CHAR, x1 - .12, x1, f.back + .18, f.front - .18, z, high, ((-1.6, .6, z, z + 1.9),))
    for u, wide in ((x0 + 1.2, 1.2), (x0 + 3.5, 2.0)):
        b.face(CHAR, (u - wide / 2, f.front + .012, z + 2.15), (u + wide / 2, f.front + .012, z + 2.15), (u + wide * .8, f.front + .012, high), (u - wide * .8, f.front + .012, high))
    for u in (x0 + 1.45, x1 - 1.45):
        b.face(CHAR, (u + .75, f.back - .012, z + 2.15), (u - .75, f.back - .012, z + 2.15), (u - 1.2, f.back - .012, high), (u + 1.2, f.back - .012, high))
    for k in range(2):
        x, y = f.dice.uniform(x0 + .6, x1 - 1.6), f.dice.uniform(f.back + .8, f.front - 1.8)
        b.box(CHAR if k else DARK, x, y, z, x + f.dice.uniform(.6, 1.4), y + f.dice.uniform(.5, 1.0), z + f.dice.uniform(.2, .8))


def fallen_corner(f, gone):
    """Where the top floors at one end came down: a slab hanging, bent steel and a heap to climb."""
    b = f.b
    low = min(level for level, _ in gone)
    x0 = f.span(min(bay for _, bay in gone))[0]
    z = low * STOREY
    b.face(CONC, (x0, f.back, z - .02), (x0, f.front, z - .02), (f.right - .5, f.front, z - 1.7), (f.right - .5, f.back, z - 1.7))
    b.face(DARK, (x0, f.front, z - .2), (x0, f.back, z - .2), (f.right - .5, f.back, z - 1.9), (f.right - .5, f.front, z - 1.9))
    for k in range(9):
        y = f.back + .6 + k * (f.front - f.back - 1) / 8
        for level in range(low + 1, f.floors + 1):
            b.box(REBAR, x0, y, level * STOREY - .12, x0 + .5 + (k * 7 % 5) * .3, y + .03, level * STOREY - .09)
    for k in range(16):
        x, y = f.dice.uniform(x0, f.right - .8), f.dice.uniform(f.back + .4, f.front - .8)
        size = f.dice.uniform(.5, 1.5)
        b.box((CONC, DARK, SOOT)[k % 3], x, y, 0, x + size, y + size * .7, size * f.dice.uniform(.3, .75))


def midrise_burnt(b, w, d, h, n):
    """Burnt out and still standing, because concrete does. The stair still works."""
    f = Frame(b, w, d, h, n)
    far = f.bays - 1 - n % 2
    gone = {(level, bay) for level in range(f.floors - 2, f.floors) for bay in range(far, f.bays)}
    slabs(f, gone)
    stair(f, SOOT)
    way_through(f)
    for level, bay in ((level, bay) for level in range(f.floors) for bay in range(f.bays)):
        if (level, bay) != (0, 0) and (level, bay) not in gone:
            shell_home(f, level, bay)
    for level in range(1, f.floors):
        broken_parapet(f, level, standing_to(f, gone, level, below=False))
    fallen_corner(f, gone)
    b.box(CHAR, f.homes + 1, f.back + 1, f.top, f.homes + 2.6, f.back + 1.8, f.top + .5)


def broken_parapet(f, level, end):
    """What is left of the band along a gallery."""
    for bay in range(f.bays):
        x0, x1 = f.span(bay)
        if x1 <= end + .01 and (bay * 5 + level + f.n) % 4:
            f.b.box(DARK, x0, f.edge - .13, level * STOREY, x1, f.edge - .02, level * STOREY + (1.0 if (bay + level) % 2 else .5))


def burnt_house(b, w, d, h, n):
    """Block walls, no roof, and what fell in."""
    dice, thick = random.Random(n * 41 + 9), .18
    paint, tops = (SOOT, ASHEN, (.17, .145, .125))[n % 3], [h * dice.uniform(.55, 1.0) for _ in range(4)]
    wall(b, paint, -w / 2, w / 2, d / 2 - thick, d / 2, -.8, tops[0], ((-w * .30, -w * .30 + 1.0, 0, 2.1), (w * .10, w * .10 + 1.6, .9, 2.0)))
    wall(b, paint, -w / 2, w / 2, -d / 2, -d / 2 + thick, -.8, tops[1], ((-w * .26, -w * .26 + 1.3, .9, 2.0), (w * .20, w * .20 + 1.0, 0, 2.1)))
    for x, top in ((-w / 2, tops[2]), (w / 2 - thick, tops[3])):
        wall(b, paint, x, x + thick, -d / 2 + thick, d / 2 - thick, -.8, top, ((-1.8, -.6, .9, 2.0), (1.0, 2.2, .9, 2.0)))
    wall(b, CHAR, -w / 2 + thick, w / 2 - thick, -.4, -.26, -.2, h * .6, ((w * .12, w * .12 + 1.0, 0, 2.1),))
    b.box(CHAR, -w / 2 + thick, -d / 2 + thick, -.3, w / 2 - thick, d / 2 - thick, .06)
    for k in range(5):          # rafters
        x, y = dice.uniform(-w / 2 + .5, w / 2 - .6), dice.uniform(-d / 2 + .4, 0)
        b.face(CHAR, (x, y, h * .72), (x + .14, y, h * .72), (x + 1.2, y + d * .5, .1), (x + 1.06, y + d * .5, .1))
    for k in range(9):
        x, y, size = dice.uniform(-w / 2 + .4, w / 2 - 1.2), dice.uniform(-d / 2 + .4, d / 2 - 1.1), dice.uniform(.3, .9)
        b.box((CHAR, ASHEN, (.20, .10, .07))[k % 3], x, y, 0, x + size, y + size * .8, size * .5)
