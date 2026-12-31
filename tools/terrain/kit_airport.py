"""Airport shapes: terminal, concourse, air bridge, sheds and simple aircraft, nose toward +Y."""
import math

from kit_town import flat_block


def terminal(b, w, d, h, n):
    """Tall glass hall between two solid wings, under one long curved roof."""
    b.box("concrete", -w / 2 - 1, -d / 2 - 1, -.6, w / 2 + 1, d / 2 + 1, .12)
    wing, low = w * .27, h * .62
    for x0, x1 in ((-w / 2, -w / 2 + wing), (w / 2 - wing, w / 2)):
        b.box("wall", x0, -d / 2, .1, x1, d / 2, low, "flatroof")
        for sign in (1, -1):
            for z in (1.0, low * .55):
                b.windows(("y", sign * d / 2, sign), x0 + .6, x1 - .6, 6, z, 2.6, 2.0)
    hall0, hall1 = -w / 2 + wing, w / 2 - wing
    b.box("glass", hall0, -d / 2 + .6, .1, hall1, d / 2 - .6, low + .6)
    for i in range(13):
        x = hall0 + (hall1 - hall0) * i / 12
        for y in (-d / 2 + .5, d / 2 - .5):
            b.box("trim", x - .12, y - .12, .1, x + .12, y + .12, low + 1.2)
    vault(b, hall0 - 3, hall1 + 3, -d / 2 - 3, d / 2 + 4, low + .9, h - low - 1.2)
    b.box("sign", -9, d / 2 + .1, low - 1.6, 9, d / 2 + .4, low + .1)
    for x in (-8, 0, 8):
        b.pane(("y", d / 2 - .6, 1), x, .1, 3.0, 2.6, glass="door")


def vault(b, x0, x1, y0, y1, z, rise, parts=12):
    """A shallow curved roof with a visible edge."""
    ring = [(x0 + (x1 - x0) * i / parts, z + rise * math.sin(math.pi * i / parts)) for i in range(parts + 1)]
    for (ax, az), (cx, cz) in zip(ring, ring[1:]):
        for lift in (0, .35):
            b.face("cladding", (ax, y0, az + lift), (cx, y0, cz + lift), (cx, y1, cz + lift), (ax, y1, az + lift))
        for y in (y0, y1):
            b.face("trim", (ax, y, az), (cx, y, cz), (cx, y, cz + .35), (ax, y, az + .35))


def concourse(b, w, d, h, n):
    low = max(h - 4.6, .6)
    b.box("concrete", -w / 2, -d / 2, -.5, w / 2, d / 2, low)
    b.box("wall", -w / 2, -d / 2, low, w / 2, d / 2, h, "flatroof")
    b.box("trim", -w / 2 - .4, -d / 2 - .8, h, w / 2 + .4, d / 2 + .8, h + .35, "flatroof")
    for sign in (1, -1):
        b.windows(("y", sign * d / 2, sign), -w / 2 + .5, w / 2 - .5, 14, low + .9, 3.3, 2.6)
    for x in range(4):
        b.box("metal", -w / 3 + x * w / 5, -1, h + .35, -w / 3 + x * w / 5 + 2, 1, h + 1.6)


def air_bridge(b, w, d, h, n):
    """A covered walkway on legs from the concourse to a plane's door."""
    b.box("cladding", -1.4, -d / 2, 3.0, 1.4, d / 2, h)
    b.box("glass", -1.45, -d / 2 + 1, 4.0, 1.45, d / 2 - 1, 4.9)
    b.box("rubber", -1.7, -d / 2 - .5, 2.9, 1.7, -d / 2, h + .1)
    for x in (-1.1, 1.1):
        b.box("metal", x - .15, -d / 4 - .15, 0, x + .15, -d / 4 + .15, 3.0)
    b.box("rubber", -1.5, -d / 4 - .5, 0, 1.5, -d / 4 + .5, .6)


def drop_off(b, w, d, h, n):
    """Canopy over the kerb in front of the terminal."""
    b.box("concrete", -w / 2 - 12, -4.5, -.5, w / 2 + 12, 6.8, .1)
    b.box("cladding", -w / 2, -d / 2, h - .4, w / 2, d / 2, h)
    for i in range(9):
        x = -w / 2 + 1 + (w - 2) * i / 8
        b.box("trim", x - .18, -.18, -.3, x + .18, .18, h - .4)


def airport_office(b, w, d, h, n):
    flat_block(b, w, d, h)
    b.windows(("y", d / 2, 1), -w / 2 + .5, w / 2 - .5, 5, 1.0, 2.2, 1.6)
    b.box("sign", -w / 3, d / 2, h - 1.3, w / 3, d / 2 + .15, h - .5)


def fuselage(b, r, back, front, z, paint="hull", sides=10):
    """A round body with a blunt nose and a tapered, raised tail."""
    rows = [(back, .12, .55), (back * .62, .62, .25), (back * .3, 1, 0), (front * .72, 1, 0), (front * .9, .74, -.06), (front, .18, -.18)]
    ring = [(math.cos(math.tau * i / sides), math.sin(math.tau * i / sides)) for i in range(sides)]
    for (y0, k0, up0), (y1, k1, up1) in zip(rows, rows[1:]):
        for (ax, az), (cx, cz) in zip(ring, ring[1:] + ring[:1]):
            b.face(paint, (ax * r * k0, y0, z + up0 * r + az * r * k0), (cx * r * k0, y0, z + up0 * r + cz * r * k0),
                   (cx * r * k1, y1, z + up1 * r + cz * r * k1), (ax * r * k1, y1, z + up1 * r + az * r * k1))


def slab_wing(b, paint, root, tip, chord0, chord1, y0, y1, z0, z1, thick=.12):
    """One tapered, swept wing from root to tip (x positions)."""
    a, c = [(root, y0, z0), (tip, y1, z1), (tip, y1 - chord1, z1), (root, y0 - chord0, z0)], []
    c = [(x, y, z + thick) for x, y, z in a]
    b.face(paint, *a)
    b.face(paint, *c)
    for i in range(4):
        j = (i + 1) % 4
        b.face(paint, a[i], a[j], c[j], c[i])


def fin(b, paint, y0, y1, chord0, chord1, z0, z1):
    for x in (-.08, .08):
        b.face(paint, (x, y0, z0), (x, y0 - chord0, z0), (x, y1 - chord1, z1), (x, y1, z1))
    b.face(paint, (-.08, y0, z0), (.08, y0, z0), (.08, y1, z1), (-.08, y1, z1))


def gear(b, spots, z, r=.45):
    from kit_vehicles import wheel
    for x, y in spots:
        b.box("metal", x - .08, y - .08, r, x + .08, y + .08, z)
        wheel(b, x, y, r, .3)


def jet(b, w, d, h, n, r, z, engines="wing"):
    fuselage(b, r, -d / 2, d / 2, z)
    for s in (1, -1):
        slab_wing(b, "hull", s * r * .8, s * w / 2, d * .2, d * .06, d * .1, -d * .1, z - r * .5, z + .4)
        slab_wing(b, "hull", s * .1, s * w * .19, d * .1, d * .05, -d * .4, -d * .45, h - .6 if engines == "tail" else z + r * .5, h - .5 if engines == "tail" else z + r * .6)
        if engines == "wing":
            x, y = s * w * .17, d * .06
            b.tube("sign", x, y, z - r * 1.35, z - r * .5, .1, .1)
            tube_along(b, "sign", x, y - d * .06, y + d * .07, z - r * .95, r * .52)
        else:
            tube_along(b, "sign", s * r * 1.45, -d * .32, -d * .14, z + r * .5, r * .42)
    fin(b, "sign", -d * .3, -d * .42, d * .15, d * .06, z + r * .7, h)
    b.face("glass", (-r * .5, d * .43, z + r * .35), (r * .5, d * .43, z + r * .35), (r * .55, d * .39, z + r * .72), (-r * .55, d * .39, z + r * .72))
    for s in (1, -1):
        b.box("glass", *sorted((s * r * .93, s * r * 1.0))[:1], -d * .22, z + r * .15, max(s * r * .93, s * r * 1.0), d * .32, z + r * .32)
    gear(b, ((0, d * .36), (-w * .09, -d * .02), (w * .09, -d * .02)), z - r * .5)


def tube_along(b, paint, x, y0, y1, z, r, sides=9, cap="rubber"):
    ring = [(x + r * math.cos(math.tau * i / sides), z + r * math.sin(math.tau * i / sides)) for i in range(sides)]
    for (ax, az), (cx, cz) in zip(ring, ring[1:] + ring[:1]):
        b.face(paint, (ax, y0, az), (cx, y0, cz), (cx, y1, cz), (ax, y1, az))
    b.face(cap, *[(p, y1 - .05, q) for p, q in ring])
    b.face(cap, *[(p, y0 + .05, q) for p, q in ring])


def airliner(b, w, d, h, n):
    jet(b, w, d, h, n, 1.75, 3.1)


def business_jet(b, w, d, h, n):
    jet(b, w, d, h, n, .95, 1.8, "tail")


def propeller(b, x, y, z, reach):
    b.tube("metal", x, y, z - .12, z + .12, .12)
    b.box("rubber", x - .09, y, z - reach, x + .09, y + .05, z + reach)
    b.box("rubber", x - reach, y, z - .09, x + reach, y + .05, z + .09)


def commuter(b, w, d, h, n):
    """High wing, two propellers."""
    fuselage(b, 1.05, -d / 2, d / 2, 1.9)
    b.box("hull", -w / 2, -.2, 2.95, w / 2, 1.9, 3.13)
    b.box("hull", -w * .2, -d * .46, 4.4, w * .2, -d * .36, 4.5)
    fin(b, "sign", -d * .3, -d * .38, 2.4, 1.3, 2.4, h)
    for s in (1, -1):
        tube_along(b, "sign", s * w * .2, .2, 2.8, 2.7, .42)
        propeller(b, s * w * .2, 2.85, 2.7, 1.2)
    b.face("glass", (-.6, d * .43, 2.15), (.6, d * .43, 2.15), (.65, d * .38, 2.65), (-.65, d * .38, 2.65))
    gear(b, ((0, d * .36), (-1.5, -.2), (1.5, -.2)), 1.3, .35)


def light_plane(b, w, d, h, n):
    fuselage(b, .6, -d / 2, d / 2 - .4, 1.25, "hull", 8)
    b.box("carpaint", -w / 2, .1, 1.95, w / 2, 1.5, 2.07)
    b.box("hull", -1.6, -d / 2 + .1, 1.55, 1.6, -d / 2 + .9, 1.62)
    fin(b, "carpaint", -d / 2 + 1.3, -d / 2 + .6, 1.1, .6, 1.5, h - .3)
    b.box("glass", -.52, .1, 1.5, .52, 1.4, 1.95)
    propeller(b, 0, d / 2 - .35, 1.2, .85)
    gear(b, ((0, d * .3), (-1.0, .2), (1.0, .2)), 1.0, .22)
