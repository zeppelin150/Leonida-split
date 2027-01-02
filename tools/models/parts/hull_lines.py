"""The lines of a hull: the numbers of each kind of boat, and the shape that comes of them, which can be asked where the skin, the rail and the deck are. hulls.py draws it."""
from contextlib import contextmanager

import numpy as np

import shop.stuffs
from shop.mesh import Model, net_normals, unit

shop.stuffs.add("strakes", "strakes", 1.3)                                    # old painted planking, a strake every .16 m
shop.stuffs.add("plates", "plates", 6.)                                       # a ship's side: welds, dents, a little rust
shop.stuffs.add("shipplates", "plates", 14., rough=1.25, bump=.5)             # the same for a long ship, where six metres would come forty times and every dent mirror the sky like a coin
shop.stuffs.add("antifoul", "antifoul", 2.5, dirt=.6)                          # bottom paint, matt, with a film of slime
shop.stuffs.add("shipfoul", "antifoul", 9., dirt=.6)                           # the same on a ship

# long wide          metres over all; the heights below belong to this size and grow with the width
# free up aft low    how high the rail is, how much it climbs to the bow and to the stern, and where it is lowest (0 stern, 1 bow)
# draught rocker run lift    how deep the keel is, how much it rises to the stern and from where, how much it rises to the bow
# bottom dead climb soft     how wide the bottom is, how steep amidships and at the bow, how far its edge climbs, how round that edge is
# mid fine fine_low blunt    where she is widest, how long her sides stay full at the rail and below, how round the bow is from above
# stern stern_low tuck       how wide the transom is at the rail and below, and how far it bulges
# rake spoon tip             how far the stem leans out, its curve, how far the transom leans (less than 0: its foot comes out)
# flare belly nose           hollow in her side at the bow and amidships, half the width of the stem
# wall thick camber plank    how far the rail stands above the deck aft and forward, how thick the side is, the deck's crown, how narrow its planks are
# skin deck_stuff deck_tint trim     what she is made of
# cols boot band     stations drawn; the boot stripe's foot, top and climb to the bow; how deep the stripe under the rail is
# cap rub skeg       width and height of the rail's cap; the rubbing strake: how far out, how high, how far down; depth of the keel under her
# ribbed scuppers    metres between the frames inside the rail; how many scuppers a side
# tide               how far above the sea the scum along her side reaches, .1 where nothing is said: a ship that has lain long in harbour wears .5
# foul               what her bottom is painted with, if not antifoul
# gone lined         convex outlines (y, z) cut out of her sides, as of an open passage; (height, y): her sides are plated on the inside above and aft of that
# snug               True: what is laid on her side follows the flat plates she is drawn with; her true lines lie up to 4 cm before them or behind on a long ship
FORMS = {
    "lobster": dict(long=11.5, wide=3.8, free=.98, up=1.12, aft=.05, low=.2, draught=.6, rocker=.12, run=.5, lift=.1, bottom=.86, dead=(12, 34), climb=.3, soft=.7,
                    mid=.38, fine=2.3, fine_low=1.75, blunt=.8, stern=.87, stern_low=.8, tuck=.12, rake=1.15, spoon=.72, tip=.1, flare=.8, belly=-.3, nose=.05,
                    wall=(.62, .3), thick=.1, camber=.05, plank=1.3, skin="strakes", deck_stuff="strakes", deck_tint="grey", trim="paint",
                    cols=30, boot=(.08, .2, .16), band=.15, cap=(.17, .045), rub=(.06, .09, .2), skeg=.22, ribbed=.62, scuppers=5),
    "shrimp": dict(long=19, wide=6, free=1.75, up=1.6, aft=.3, low=.27, draught=1.6, rocker=.5, run=.45, lift=.25, bottom=.84, dead=(10, 36), climb=.3, soft=.75,
                   mid=.42, fine=2.5, fine_low=1.8, blunt=.74, stern=.84, stern_low=.66, tuck=.3, rake=1.9, spoon=.7, tip=.25, flare=.8, belly=-.35, nose=.07,
                   wall=(.85, .7), thick=.14, camber=.09, plank=1.05, skin="strakes", deck_stuff="strakes", deck_tint="#b9ae98", trim="paint",
                   cols=32, boot=(.12, .32, .2), band=.2, cap=(.24, .07), rub=(.09, .15, .34), skeg=.5, ribbed=.8, scuppers=6),
    "motor": dict(long=8.5, wide=2.75, free=.78, up=.44, aft=0., low=.1, draught=.42, rocker=0., run=.5, lift=.16, bottom=.84, dead=(20, 46), climb=.48, soft=0.,
                  mid=.34, fine=2.4, fine_low=2., blunt=.72, stern=.94, stern_low=.96, tuck=.03, rake=1.5, spoon=.62, tip=-.25, flare=.9, belly=-.2, nose=.035,
                  wall=(.55, .28), thick=.13, camber=.02, plank=1., skin="gelcoat", deck_stuff="gelcoat", deck_tint="white", trim="gelcoat",
                  cols=28, boot=(.06, .12, .1), band=.05, cap=(.19, .03), rub=(.03, .05, .05), skeg=0, ribbed=0, scuppers=0),
    "yacht": dict(long=27, wide=6.2, free=2.05, up=1.15, aft=0., low=.12, draught=1.3, rocker=.35, run=.4, lift=.25, bottom=.86, dead=(14, 44), climb=.42, soft=.25,
                  mid=.4, fine=2.3, fine_low=1.8, blunt=.74, stern=.91, stern_low=.88, tuck=.25, rake=3.4, spoon=.8, tip=-.6, flare=.85, belly=-.35, nose=.06,
                  wall=(.75, .22), thick=.16, camber=.07, plank=1., skin="gelcoat", deck_stuff="teak", deck_tint=None, trim="gelcoat",
                  cols=40, boot=(.12, .26, .2), band=.1, cap=(.24, .05), rub=(.05, .09, .1), skeg=0, ribbed=0, scuppers=0),
    "cutter": dict(long=52, wide=9.5, free=3.4, up=1.7, aft=0., low=.1, draught=2.6, rocker=1.9, run=.3, lift=.3, bottom=.9, dead=(8, 40), climb=.3, soft=.6,
                   mid=.42, fine=2.3, fine_low=1.6, blunt=.86, stern=.9, stern_low=.78, tuck=.2, rake=5.2, spoon=.85, tip=.3, flare=.95, belly=-.1, nose=.08,
                   wall=(.1, .5), thick=.12, camber=.12, plank=1., skin="plates", deck_stuff="plates", deck_tint="grey", trim="steel",
                   cols=36, boot=(.25, .7, 0), band=0, cap=(.16, .06), rub=(.1, .2, .5), skeg=0, ribbed=0, scuppers=8),
    "ship": dict(long=240, wide=32, free=9.6, up=2.6, aft=.6, low=.4, draught=5.2, rocker=6.2, run=.16, lift=0., bottom=1., dead=(0, 4), climb=.1, soft=.35,
                 mid=.5, fine=3.6, fine_low=2.5, blunt=.6, stern=.93, stern_low=.8, tuck=.3, rake=9., spoon=1.1, tip=1., flare=1., belly=0., nose=.45,
                 wall=(.15, 1.3), thick=.3, camber=.25, plank=1., skin="shipplates", deck_stuff="shipplates", deck_tint="oxblood", trim="steel",
                 cols=44, boot=(1.6, 2.1, 0), band=0, cap=(.35, .12), rub=0, skeg=0, ribbed=0, scuppers=14, snug=True),
    "sub": dict(long=17, wide=3.2, free=.34, up=.3, aft=.0, low=.3, draught=1.3, rocker=.5, run=.4, lift=.3, bottom=.8, dead=(16, 50), climb=.4, soft=.8,
                mid=.45, fine=2.2, fine_low=1.9, blunt=.9, stern=.6, stern_low=.5, tuck=.1, rake=1.9, spoon=.8, tip=.1, flare=.3, belly=-.4, nose=.05,
                wall=(0., 0.), thick=.0, camber=.34, plank=1., skin="gelcoat", deck_stuff="gelcoat", deck_tint="teal", trim="gelcoat",
                cols=26, boot=(0, 0, 0), band=0, cap=0, rub=0, skeg=0, ribbed=0, scuppers=0),
    "skiff": dict(long=6.4, wide=1.75, free=.57, up=.37, aft=.07, low=.34, draught=.07, rocker=.07, run=.45, lift=.15, bottom=.68, dead=(0, 0), climb=0., soft=0.,
                  mid=.42, fine=2.1, fine_low=2.1, blunt=.92, stern=.7, stern_low=.66, tuck=0., rake=.6, spoon=.9, tip=.14, flare=.15, belly=-.25, nose=.02,
                  wall=(.5, .5), thick=.03, camber=0., plank=1., skin="paint", deck_stuff="bare", deck_tint=None, trim="paint",
                  cols=15, boot=(0, 0, 0), band=0, cap=0, rub=0, skeg=0, ribbed=0, scuppers=0),
}
GROWS = {"free", "up", "aft", "draught", "rocker", "lift", "rake", "tip", "nose", "tuck", "thick", "camber", "wall"}
DENSE = 160                         # stations in the net that questions are answered from
DEEP = .004                         # so far may the middle of a side lie off the plates before a sheet on a snug hull is cut along their edges


def _mix(a, b, t):
    return a + (b - a) * t


def _ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def _numbers(form, long, wide):
    """All that a form gives, grown to the size that is asked for."""
    given = FORMS[form]
    by = (wide or given["wide"]) / given["wide"]
    size = {k: tuple(x * by for x in v) if isinstance(v, tuple) else v * by for k, v in given.items() if k in GROWS}
    return {"well": None, "gone": (), "lined": None, "corner": .03 * by, "bulge": 0, "ahead": 0., "tide": .1, **given, **size, "form": form, "long": long or given["long"], "wide": wide or given["wide"], "by": by, "foul": "shipfoul" if given.get("snug") else "antifoul"}


class Hull:
    """The shape of a boat. s runs from 0 at the stern to 1 at the stem, t up one side: 0 keel, 1 to 2 the turn of the bilge, 3 rail."""
    snug, tide = False, .1                                         # for shapes that bring their own numbers

    def __init__(self, form="lobster", long=None, wide=None, **change):
        self.__dict__.update(_numbers(form, long, wide), **change)
        u = np.linspace(0, 1, self.cols)
        self.s = .2 * u + .8 * (1 - (1 - u) ** 1.6)                    # closer together towards the bow, where she bends most
        self.ends = self.ahead - self.long / 2, self.ahead + self.long / 2
        self.slack = .008 if self.snug else .001 + .00015 * self.long                # her drawn plates are flat and stand so far before her true lines
        self.net, self.ribs = (self.skin_at(s, np.linspace(0, 3, 49)) for s in (np.linspace(0, 1, DENSE + 1) ** .8, self.s))
        if self.snug:
            nets = [self.skin_at(self.s, t) for t in self.rows()]
            plates = np.concatenate([_cells(np.concatenate([p, net_normals(p)], -1)) for p in nets])
            self.plates = plates[_area(plates[:, :, 1:3]) > 1e-3]                    # those of her flat bottom have no side to lay things on

    def rows(self):
        """At which t her side is drawn: one net from the keel to the rail, or two that meet in a hard edge."""
        return [np.linspace(0, 1, 4), np.linspace(2, 3, 8)] if self.soft < .01 else [np.r_[np.linspace(0, 1, 4)[:-1], np.linspace(1, 2, 7)[:-1], np.linspace(2, 3, 7)]]

    def _plan(self, s, fine, blunt, stern):
        fore, aft = np.clip((s - self.mid) / (1 - self.mid), 0, 1), np.clip(1 - s / self.mid, 0, 1)
        return (1 - fore ** fine) ** blunt * (1 - (1 - stern) * aft ** 2)

    def _lines(self, s):
        """Keel, bilge and rail at stations s, each as (out, up)."""
        fore, aft = np.clip((s - self.low) / (1 - self.low), 0, 1), np.clip(1 - s / self.low, 0, 1)
        rail = self.free + self.up * fore ** 2.1 + self.aft * aft ** 2
        keel = -self.draught + self.rocker * np.clip(1 - s / self.run, 0, 1) ** 2 + self.lift * np.clip((s - .55) / .45, 0, 1) ** 2.4
        half, nose = self.wide / 2 - self.nose, np.full(len(s), self.nose)
        out = self.nose + half * self._plan(s, self.fine, self.blunt, self.stern)
        low = self.nose + half * self.bottom * self._plan(s, self.fine_low, 1., self.stern_low)
        slope = np.tan(np.radians(_mix(*self.dead, np.clip((s - .3) / .7, 0, 1) ** 1.6)))
        bilge = keel + (low - nose) * slope + self.climb * (rail - keel) * np.clip((s - .45) / .55, 0, 1) ** 2.2
        return tuple(np.stack(v, -1) for v in ((nose, keel), (low, bilge), (out, rail)))

    def skin_at(self, s, t):
        """Points on the starboard side: rows t by stations s."""
        s = np.asarray(s, float)
        keel, bilge, rail = self._lines(s)
        hollow = _mix(self.belly, self.flare, _ease((s - .35) / .6))[:, None]
        mid = _mix(bilge, rail, .5) - np.array([.5, 0]) * (rail - bilge) * hollow
        start, turn = _mix(bilge, keel, max(self.soft, 1e-6)), max(self.soft, 1e-6) * .5
        a, b = _mix(bilge, mid, turn), _mix(mid, rail, turn)
        end = _mix(a, b, turn)
        back = end - unit(b - a) * np.linalg.norm(end - bilge, axis=1, keepdims=True) * .62
        front, rows = _mix(start, bilge, .62), []
        for v in np.atleast_1d(np.asarray(t, float)):
            u = v - 1 if v < 2 else v - 2
            if v <= 1:
                rows.append(_mix(keel, start, v))
            elif v < 2:
                rows.append(start * (1 - u) ** 3 + 3 * front * u * (1 - u) ** 2 + 3 * back * u * u * (1 - u) + end * u ** 3)
            else:
                rows.append(_mix(_mix(end, b, u), _mix(b, rail, u), u))
        flat = np.stack(rows)
        high = np.clip((flat[..., 1] - keel[:, 1]) / (rail[:, 1] - keel[:, 1]), 0, 1)
        y = self.ends[0] + (self.long - self.rake) * s + self.rake * high ** self.spoon * s ** 4
        y = y + abs(self.tip) * (1 - high if self.tip > 0 else high) * (1 - s) ** 6
        return np.stack([flat[..., 0], y, flat[..., 1]], -1)

    # asking ---------------------------------------------------------------------------------------------------

    def line(self, z, net=None):
        """Where the starboard side is z high, from stern to stem. z is one height or one for each station."""
        p = self.net if net is None else net
        across = np.arange(p.shape[1])
        z = np.clip(z, p[0, :, 2], p[-1, :, 2])
        k = np.clip((p[..., 2] < z).sum(0), 1, len(p) - 1)
        a, b = p[k - 1, across], p[k, across]
        return a + (b - a) * ((z - a[:, 2]) / np.maximum(b[:, 2] - a[:, 2], 1e-9))[:, None]

    def out(self, y, z):
        """How far her skin is from the middle line at y and height z; 0 beyond the stem."""
        y, z = np.broadcast_arrays(np.asarray(y, float), z)
        every = {h: self.line(h) for h in np.unique(z)}
        got = np.array([np.interp(a, every[b][:, 1], every[b][:, 0], right=0) for a, b in zip(y.ravel(), z.ravel())])
        return got.reshape(y.shape) if y.ndim else float(got[0])

    def rail(self, y):
        """Half her width and her height at the rail."""
        top = self.net[-1]
        return tuple(float(np.interp(y, top[:, 1], top[:, k])) for k in (0, 2))

    def deck(self, y, x=0.):
        """The height of the deck, or of the well where there is one. wall may change from stern to bow; well is (height, where it ends)."""
        if getattr(self, "well", None) and y < self.well[1]:
            return self.well[0]
        out, z = self.rail(y)
        return z - np.interp(y, self.ends, self.wall) + self.camber * (1 - min(1, abs(x) / max(out, .01)) ** 2) * out / (self.wide / 2)

    def press(self, along, up, depth, left=False, hang=False, stern=False):
        """Points of a flat sheet laid on her side: along her from left to right as you look at her, up, and how far off the plates."""
        if stern:
            edge = self.net[:, 0]
            half, y = (np.interp(up, edge[:, 2], edge[:, k]) - self.corner for k in (0, 1))
            k, lean = np.clip(along / half, -1, 1), np.gradient(edge[:, 1], np.maximum(edge[:, 2], edge[:, 2].min() + np.arange(len(edge)) * 1e-6))
            n = unit(np.stack([2 * self.tuck * k / half, -np.ones_like(k), np.interp(up, edge[:, 2], lean)], -1))
            return np.stack([along, y - self.tuck * (1 - k ** 2), up], -1) + n * depth[:, None], n
        y, z = self._spot(along, up, left, hang)
        e, x = .02, self.out(y, z)
        slope = [(self.out(y + a * e, z + b * e) - self.out(y - a * e, z - b * e)) / (2 * e) for a, b in ((1, 0), (0, 1))]
        n = unit(np.stack([np.ones_like(x), -slope[0], -slope[1]], -1))
        side = np.array([-1 if left else 1, 1, 1])
        if self.snug:
            plate = self.drawn(y, z)[:, 0]
            x = np.where(np.isnan(plate), x, plate)
        return (np.stack([x, y, z], -1) + n * (depth[:, None] + self.slack)) * side, n * side

    def drawn(self, y, z):
        """Where her flat plates are at the places y, z, and the way out of them there: rows of six, nan where there is no plate. For a snug hull."""
        at, got = np.stack([y, z], -1), np.full((len(y), 6), np.nan)
        near = self.plates[(self.plates[:, :, 1:3].max(1) >= at.min(0)).all(1) & (self.plates[:, :, 1:3].min(1) <= at.max(0)).all(1)]
        for k in range(0, len(at), 400) if len(near) else ():
            share = _shares(near[:, :, 1:3], at[k:k + 400, None])
            x = np.where((share > -1e-4).all(-1), np.einsum("mpi,pi->mp", share, near[:, :, 0]), -np.inf)
            best, rows = x.argmax(1), np.arange(len(x))
            held = np.isfinite(x[rows, best])
            got[k:k + 400][held] = np.einsum("mi,mij->mj", share[rows, best], near[best])[held]
        return got

    def _spot(self, along, up, left, hang):
        """y and z of a place on a flat sheet. Nothing hangs down under her keel, nor in the air before her stem or behind her."""
        y = -along if left else along
        z = up + np.interp(y, self.net[-1, :, 1], self.net[-1, :, 2]) if hang else up
        z = np.maximum(z, np.interp(y, self.net[0, :, 1], self.net[0, :, 2]) + .004)
        aft, fore = (np.interp(z, edge[:, 2], edge[:, 1]) for edge in (self.net[:, 0], self.net[:, -1]))
        return np.clip(y, aft, fore), z

    def _plated(self, a, t, left, hang):
        """Flat triangles laid on her plates, and cut along their edges where they bend too much for one piece. a: point, normal, uv and colour of each corner; gives back
        places, ways out, a and t."""
        at = np.stack(self._spot(a[:, 0], a[:, 2], left, hang), -1)
        here, side = self.drawn(*at.T), at[t]
        x, middle = here[t][:, :, 0], self.drawn(*((side + np.roll(side, -1, 1)) / 2).reshape(-1, 2).T)[:, 0].reshape(-1, 3)
        whole = (np.abs(middle - (x + np.roll(x, -1, 1)) / 2) < DEEP).all(1)
        count, got = 0, []
        for h, b, u in ((here, a, t[whole]), *self._cut(at, a, t[~whole])):
            used, u = np.unique(u, return_inverse=True)
            got.append((h[used], b[used], u.reshape(-1, 3) + count))
            count += len(used)
        here, a, t = (np.concatenate(v) for v in zip(*got))
        way, out = np.array([-1 if left else 1, 1, 1]), unit(here[:, 3:])
        return (here[:, :3] + out * (self.slack - a[:, 1:2])) * way, out * way, a, t

    def _cut(self, at, a, t):
        """The pieces of flat triangles that lie on each of her plates: where, the corners' own values, and the triangles."""
        a, e = np.column_stack([at, a]), at[t]
        low, high = e.min(1), e.max(1)
        for plate in self.plates if len(t) else ():
            q = plate[:, 1:3]
            b, u = a, t[(low < q.max(0)).all(1) & (high > q.min(0)).all(1)]
            for i in range(3) if len(u) else ():
                (y0, z0), (y1, z1) = q[i], q[(i + 1) % 3]
                b, u = _keep(b, u, (y1 - y0) * (b[:, 1] - z0) - (z1 - z0) * (b[:, 0] - y0))
            if len(u):
                yield _shares(q[None], b[:, :2]) @ plate, b[:, 2:], u

    @contextmanager
    def sheet(self, m, left=False, hang=False, stern=False, cut=None):
        """Draw flat, and it is bent onto her: letters, stains, chips, ports. x = y of the boat (port: -y; stern: x), z from the sea or, hanging, from the rail."""
        flat = Model(m.name, int(m.dice.integers(1 << 30)))
        yield flat
        for stuff, pile in flat.piles.items():
            *a, t = _finer(*pile.whole(), cut or self.wide * (.4 if self.snug else .14))
            a = np.concatenate(a, 1)
            if self.snug and not stern:
                q, out, a, t = self._plated(a, t, left, hang)
            else:
                q, out = self.press(a[:, 0], a[:, 2], -a[:, 1], left, hang, stern)
            t = t[np.linalg.norm(np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]), axis=1) > 1e-9]          # what was cut off at her stem is flat now
            along, n = unit(np.cross((0., 0, 1), out)), a[:, 3:6]
            way = n[:, :1] * along - n[:, 1:2] * out + n[:, 2:] * np.cross(out, along)
            m.put(stuff, q, t, way, a[:, 6:8], tint=a[:, 8:11], fade=a[:, 11])

    @contextmanager
    def on(self, m, y, z, left=False):
        """A wall's frame on her side at y and height z: x along her from left to right as you look at her, z up, out is -y."""
        p, n = self.press(np.array([-y if left else y]), np.array([z]), np.zeros(1), left)
        with m.facing(p[0], np.cross((0, 0, 1), n[0]), -n[0]):
            yield m


def _cells(p):
    """A net of corners as triangles, cut along the same diagonals as when it is drawn."""
    a, b, c, d = p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]
    return np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, p.shape[2]), np.stack([a, c, d], 2).reshape(-1, 3, p.shape[2])])


def _area(corner):
    """Twice the area of flat triangles (k, 3, 2), above 0 if they run counter-clockwise."""
    u, v = corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0]
    return u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]


def _shares(corner, at):
    """How much each corner of flat triangles (k, 3, 2) has in some places."""
    u, v, d, area = corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0], at - corner[:, 0], _area(corner)
    s, t = (d[..., 0] * v[:, 1] - d[..., 1] * v[:, 0]) / area, (d[..., 1] * u[:, 0] - d[..., 0] * u[:, 1]) / area
    return np.stack([1 - s - t, s, t], -1)


def _finer(p, n, uv, c, t, cut):
    """Triangles halved across their longest side until none is longer than cut, so that they can bend."""
    a = np.concatenate([p, n, uv, c], 1)
    for _ in range(18):
        e = a[t][:, :, :3]
        side = np.linalg.norm(e - np.roll(e, -1, 1), axis=2)
        big = side.max(1) > cut
        if not big.any():
            break
        q = t[big][np.arange(big.sum())[:, None], (side[big].argmax(1)[:, None] + np.arange(3)) % 3]
        k = len(a) + np.arange(len(q))
        a = np.concatenate([a, (a[q[:, 0]] + a[q[:, 1]]) / 2])
        t = np.concatenate([t[~big], np.stack([q[:, 0], k, q[:, 2]], -1), np.stack([k, q[:, 1], q[:, 2]], -1)])
    return a[:, :3], a[:, 3:6], a[:, 6:8], a[:, 8:], t


def _keep(a, t, f):
    """The part of some triangles where f is not negative. Sides that cross zero get a new corner there, so paint lines are crisp."""
    k = f[t] >= 0
    n = k.sum(1)
    new, out, count = [a], [t[n == 3]], len(a)
    for many in (1, 2):
        q, lone = t[n == many], np.argmax(k[n == many] == (many == 1), 1)
        q = q[np.arange(len(q))[:, None], (lone[:, None] + np.arange(3)) % 3]
        for other in (1, 2):
            share = f[q[:, 0]] / (f[q[:, 0]] - f[q[:, other]])
            new.append(a[q[:, 0]] + (a[q[:, other]] - a[q[:, 0]]) * share[:, None])
        b, c = count + np.arange(len(q)), count + len(q) + np.arange(len(q))
        count += 2 * len(q)
        out += [np.stack([q[:, 0], b, c], -1)] if many == 1 else [np.stack([b, q[:, 1], q[:, 2]], -1), np.stack([b, q[:, 2], c], -1)]
    return np.concatenate(new), np.concatenate(out)
