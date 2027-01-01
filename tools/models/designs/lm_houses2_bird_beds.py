"""What grows round the Birdman's House: a narrow bed in front and on the sunny side that he keeps cut and watered, and the other side, which he lets grow
because that is where the warblers are."""
from parts import gardens, planting, plants, plants_more

from .lm_houses2_things import tall_palm

EARTH = .03
KEPT = ("croton 3 glossy 3 oleander 1", "ti", "periwinkle geranium")
WILD = ("schefflera 3 hibiscus 2 seagrape 1 vine 1", "leafy ti", "fern arrow fern")
HEDGE = [(5.88, 4.96), (1.06, 4.96), (1.06, 5.92), (5.88, 5.92)]                          # under the porch, to the left of the steps as one comes in
SUNNY = [(5.95, -5.2), (5.95, -1.3), (6.9, -1.3), (6.9, -5.2)]
BATH = [(5.95, 2.6), (5.95, 4.9), (6.9, 4.9), (6.9, 2.6)]
JUNGLE = ([(-1.2, 4.96), (-5.96, 4.96), (-5.96, 6.72), (-1.2, 6.72)], [(-5.96, .7), (-7.78, .7), (-7.78, 6.72), (-5.96, 6.72)])          # before the porch, and round its corner
STRIP = [(-7.06, .7), (-7.8, .7), (-7.8, -5.9), (-7.06, -5.9)]                            # along the fence, outside the stepping stones
LOOSE = ((-2.9, 6.25, "monstera", 1., 0), (-1.75, 6.2, "bromeliad", 1.15, 0), (-6.1, 6.3, "fern", 1.1, 0), (-5.35, 5.5, "fan", 1., 0), (-6.75, 4.6, "areca", .95, 1), (-6.75, 2.6, "traveller", 1., 1),
         (-6.95, -.95, "banana", .95, 0), (-7.0, -5.45, "banana", .85, 1), (-6.25, -3.05, "fern", 1.1, 1), (-6.2, -4.75, "fern", .9, 1), (6.5, 4.35, "bromeliad", 1.1, 0), (6.35, 2.95, "fern", .9, 1))
DRAW = {
    "fern": lambda m, s, p: gardens.fern(m, .95 * s, 40, plain=p), "bromeliad": lambda m, s, p: gardens.spiky(m, "bromeliad", .62 * s, plain=p),
    "monstera": lambda m, s, p: gardens.leafy(m, "monstera", .95 * s, 11, .5 * s, plain=p), "fan": lambda m, s, p: plants.fanpalm(m, 1.5 * s, 20, plain=p),
    "areca": lambda m, s, p: plants.areca(m, 2.7 * s, 6, plain=p), "banana": lambda m, s, p: plants.banana(m, 3.1 * s, plain=p),
    "traveller": lambda m, s, p: plants.traveller(m, 4.3 * s, 13, plain=p),
}


def beds(m):
    with m.at(0, 0, EARTH):
        planting.thicket(m, HEDGE, KEPT, .92, back=(0,), standing=.5, edge=1.2, ground=None, plain=True)
        planting.thicket(m, SUNNY, KEPT, .95, back=(0,), standing=.25, ground=None, plain=True)
        planting.carpet(m, BATH, "periwinkle", back=(0,), ground=None, plain=True)
        for outline, back in zip(JUNGLE, ((0, 2), (1, 2, 3))):
            planting.thicket(m, outline, WILD, 1.3, back=back, standing=.16, ground=None, plain=True)
        planting.thicket(m, STRIP, WILD, .95, back=(1,), standing=0, ground=None, plain=True)
        for x, y, what, size, plain in LOOSE:
            with m.at(x, y, turn=m.rnd(0, 360) if what != "traveller" else -76):
                DRAW[what](m, size, bool(plain))
        plants_more.tree(m, "frangipani", 3.3, 2.5, 2.1, clear=1.5, x=6.5, y=-2.3)
        with m.at(-4.45, 5.72, turn=200):
            tall_palm(m, 6.6, .7, 15, 1.75, .085, nuts=0)
        with m.at(6.45, -4.3, turn=130):
            tall_palm(m, 8.2, .75, 16, 2.0, .12, shaft=False, nuts=5)
    with m.at(0, 0, EARTH + .004):
        gardens.litter(m, 6.0, -5.2, 7.7, 4.6, .3, plain=True), gardens.litter(m, -7.0, -5.6, -5.95, 0., .5, plain=True)
