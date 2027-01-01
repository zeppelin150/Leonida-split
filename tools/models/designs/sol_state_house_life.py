"""What stands about Government House: guns, palms and lamps in front, chairs and a hammock on the verandas, a jungle and a bathtub in the glass house, and at the back
everything a visitor isn't shown.
"""
import math

from parts import animals, birds, furniture, furniture_light, gardens, household, household_more, jars, lamps, machines, plants, resort, signs_more, wear
from shop.solids import box, lathe

from . import sol_state_things as things
from .sol_state_house import SHADE, T
from .sol_state_shell import IRON, STONE, WHITE, side


def life(m):
    _before(m), _terrace(m), _sitting(m), _jungle(m), _behind(m), _roof(m)


def _before(m):
    """The foot of the hill: royal palms, guns, lamps on the newels, beds the prisoners weed on Saturdays."""
    things.avenue(m, ((-18.6, 10.4, 1.05), (18.6, 10.4, .96)))
    for s in (-1, 1):
        things.small_gun(m, s * 9.6, 10.0, -s * 7, cup=s > 0)
        lamps.lamp_post(m, s * 7.95, 10.68, 1.25, high=2.3, tint="#1f3a33")
        with side(m, "front", 8.6):
            x = 10.2 if s < 0 else -17.4
            with m.at(x, 0, 0):
                gardens.bed(m, 5.6, .75, "stones", ("croton", "hibiscus"), ("periwinkle", "aloe"), .95, plain=True)
    for x in (-6.9, 7.2):
        with m.at(x, 11.15, 0):
            gardens.tuft(m, "grass", ((0, 0, 0), (.3, .1, 0)), .25)


def _terrace(m):
    """Flags on two masts, lemon trees in tubs, lanterns by the door, a guard's chair without a guard."""
    for x, large, tall, wind in ((-15.96, 1.7, 8.6, .4), (15.96, 1.25, 7.2, .15)):
        with m.at(x, 7., T):
            box(m, "stone", (-.3, -.3, 0), (.3, .3, .35), .02, hide="b", tint=STONE)
            signs_more.flag(m, "flag_sol", large, 0, 0, .3, tall, mast=True, wind=wind)
    for x in (-3.65, 3.65):
        with m.at(x, 7.55, T):
            jars.citrus(m, kind="lemon" if x < 0 else "orange", high=1.7, wide=.85, pot="box", tint=WHITE, plain=True)
    lamps.spanish_lantern(m, 0, 7.0, 10.4, 2.2, 2.0, plain=True)
    with side(m, "front", 5.):
        for s in (-1, 1):
            lamps.coach_lantern(m, s * 1.5, 0, 4.4, .6, age=.3)
        things.plates(m, 2.25, 3.9, (("CASA DE GOBIERNO", "roman", .05, .06), ("TOQUE DOS VECES", "roman", .035, -.07)), .62, .34)
    with m.at(0, 0, T):
        things.sentry_box(m, -8.9, 7.3, 0)
    for x in (9.3, 7.6):
        with m.at(x, 7.7, T):
            gardens.potted(m, "croton" if x > 9 else "fern", "concrete", .75, .5, WHITE, plain=True)
    with m.at(-4.9, 6.2, T):
        animals.dog(m, 0, 0, 0, 120, "chin", "tan")


def _sitting(m):
    """Below, wicker and a card table where the governor loses; above, a hammock and the telescope with which he watches who comes ashore."""
    for x, turn, tint in ((-16.1, 20, "#efe9db"), (-14.9, -12, "#efe9db")):
        resort.wicker_chair(m, x, 3.35, T, turn, tint, SHADE, "#cf6a54")
    furniture_light.table(m, -12.1, 3.7, T, .8, .8, .74, tint="#6b3f22"), furniture_light.chair(m, -12.75, 3.7, T, -80, "#6b3f22", "slats"), furniture_light.chair(m, -11.45, 3.85, T, 95, "#6b3f22", "slats")
    household.bottles(m, -12.0, 3.6, T + .745, 2, .2)
    lamps.ceiling_fan(m, -13.8, 3.6, 5.22, .3, .62, tint=WHITE, plain=True, lights=False)
    household_more.telescope(m, -15.9, 4.1, 5.43, 15, aim=6., high=1.25)
    furniture_light.hammock(m, (-14.85, 4.65, 7.0), (-12.3, 2.65, 7.0), 6.02, 1.0, "#cf6a54", "cream")
    furniture_light.chair(m, -11.3, 3.7, 5.43, 30, "white", "garden", pad="#e9b347")
    for x in (-15.9, -13.8):
        gardens.hanging_basket(m, x, 4.62, 5.0, plain=True)


def _jungle(m):
    """The glass house: palms against the panes, orchids in tins, wicker, and a bathtub where the roof lets the rain in."""
    with m.at(17.1, 2.2, T):
        plants.areca(m, 2.3, 5, plain=True)
    with m.at(16.9, -3.5, T):
        plants.banana(m, 3.3, 3, fruit=True, plain=True)
    with m.at(12.2, -3.7, T):
        plants.traveller(m, 3.6, 11, plain=True)
    with m.at(17.3, -.7, T):
        plants.fanpalm(m, 1.6, 16, plain=True)
    for x, y, kind in ((11.3, 2.6, "croton"), (12.2, 2.75, "fern"), (16.0, 2.7, "croton"), (11.1, -2.2, "fern"), (17.6, .9, "croton")):
        with m.at(x, y, T):
            gardens.potted(m, kind, "clay", .6, .45, plain=True)
    resort.bathtub(m, 15.1, -2.0, T, 82, tint="#e4e0d2", water=.6), things_rain(m)
    resort.wicker_chair(m, 13.6, .9, T, -25, "#e9e0c8", "#cf6a54", "white")
    furniture_light.table(m, 14.6, 1.3, T, .6, .6, .6, tint="white")
    lamps.onion_lantern(m, 14.2, -.4, 6.5, 1.1, 1.3, plain=True)


def things_rain(m):
    """What drips beside the tub."""
    wear.splat(m, 14.3, -1.5, T + .008, 1.2, .8, "#5d6a62", .5), wear.splat(m, 15.9, -1.2, T + .008, .9, .7, "#5d6a62", .5)


def _behind(m):
    """The generator that runs for the coolers and not for the town, gas, bins, a dish that receives nothing but rain, and birds who bathe in it."""
    machines.generator(m, -18.6, -6.2, T, 90, w=2.4, d=1.1, h=1.4, stack=0.)
    machines.transformer(m, -18.9, -9.9, T, 90, 1.5, .9, 1.35)
    with m.at(0, 0, T):
        things.bins(m, -19.0, 1.5, 2, 0)
        machines.big_dish(m, 15.9, -8.2, 0, 20, 1.35, "#dcdcd0", 82)
    for x, y, t in ((15.5, -8.6, 30),):
        birds.gull(m, x, y, T + 1.05, t)
    with side(m, "back", -11.):
        for x, z in ((-7., 3.1), (3.4, 6.9), (6.8, 6.7), (9.9, 3.0)):
            things.cooler(m, x, z, drop=.9)
        for x in (-10.0, 0., 10.0):
            lathe(m, "gloss", [(.06, T + .2), (.06, 10.7)], x, -.11, 0, 8, tint=WHITE)
    with side(m, "left", -17., -3.25):
        for x, z in ((-2., 2.8), (1.9, 6.1)):
            things.cooler(m, x, z, drop=.7)
        household.gas_bottles(m, 2.1, -.35, T, 2, plain=True)
    with side(m, "right", 10.5, -3.):
        things.cooler(m, -4.2, 7.3, drop=.8)
    furniture.umbrella(m, 18.2, 6.6, T, 1.2, 2.4, tints=("#2f6f62", "#f4ecd8"), lean=4)
    for a in (20, 200):
        furniture_light.chair(m, 18.2 + .85 * math.sin(math.radians(a)), 6.6 - .85 * math.cos(math.radians(a)), T, a + 180, WHITE, "garden")
    with m.at(17.6, -11.3, T):
        household_more.potting_bench(m, 0, 0, 0, 0, pots=("aloe", "croton"), spare=3)


def _roof(m):
    """Up there: a lead vent, a rod, the tank, and the iguana that owns the warm side."""
    with m.at(3.2, -3.2, 14.75):
        lathe(m, "iron", [(.05, -.5), (.02, .9), (0, 1.3)], seg=6, tint=IRON)
    with m.at(-13.75, -5.6, 9.9):
        lathe(m, "seam", [(.16, -.6), (.16, .5), (.3, .5), (.05, .72), (0, .72)], seg=10, limit=40, tint="#cfd2cb")
    animals.iguana(m, 19.83, -2.2, T + .42, 80)

