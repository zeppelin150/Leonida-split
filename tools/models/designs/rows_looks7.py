"""The houses of the seventh row: a cafeteria from the year of the first satellites, a dance hall with a wooden top on its roof, and a man who mends shoes."""
from parts import signs_more
from parts.arcades import Segment
from parts.fittings import string_lights
from parts.props import prop
from parts.windows import Window
from shop.solids import beam, box, rod

from . import rows_backs as backs
from . import rows_emblems4 as emblems
from . import rows_ends as ends
from . import rows_goods as goods
from . import rows_goods2 as more
from . import rows_halls as halls
from . import rows_lamps as lamps
from . import rows_yards as yards
from .rows_deco import case, swingdoors
from .rows_emblems3 import armchair
from .rows_fronts import jalousies
from .rows_goods import crate, notices, put, thing
from .rows_house import WALK, Bared
from .rows_looks1 import painted
from .rows_signs import letters, nameboard, onwall, words
from .rows_trades import alcove, backdoor, boarded, rearwindow, servery, slatted, stocked, ticket, vent, wideopen

# the cafeteria --------------------------------------------------------------------------------------------------------------------------------

JADE, MELON = "#2a9c94", "#e2733b"


def counters(m):
    """What stands in the open bar, before its back wall: the counter, the machine, and a shelf of bottles nobody has asked for since."""
    emblems.bar(m, -2.05, 2.05, -1.75, .48, 1.02, JADE), emblems.espresso(m, 1.2, -1.48, 1.07)
    goods.shelf(m, -1.8, 1.8, 1.72, .24, tint="white")
    more.cakes(m, -.9, -1.5, 1.125, 1.1, .34)
    for k in range(9):
        box(m, "gloss", (-1.5 + .33 * k, -.17, 1.72), (-1.42 + .33 * k, -.09, 1.98), bevel=0, hide="bf", tint=("#3f7f5c", "#8a4b2a", "#c9a23c")[k % 3])


ORBITA = dict(
    body="#f3dcc4", trim="white", accent=JADE, dado=0, age=.4, inside="#f4e6d2", over="none", sky="white", paving="checker", posts="white", face=6.95, iron="silver",
    arcade="canopied", arcadehow=dict(xs=(-.9, -.3, .3, .9), z=3.05, legs="trumpet", lamps=8, thick=.2, out=.3), shoptop=3.07,
    upper="plain", upperhow=dict(z1=6.85, foot=3.2, panels=((-4.3, -2.55, 3.4, 6.85, JADE),), more=[
        put(halls.canted, -2.1, 4.1, 4.78, 6.4, 13, 6, "cafe", "white", MELON), put(emblems.starburst, -3.42, 5.55, .72)]),
    eave=6.85, crown="eaves", roof="folded", roofhow=dict(n=4, high=.72, side=.45, out=.9, under=JADE), parapet=False,
    shop=[(-1.15, WALK, alcove(4.5, 2.55, 2.0, "#f6ead6", "white", back=MELON, floor_="checker", things=[counters])),
          (3.0, .75, stocked(1.9, 1.7, ("cafe", .8), ((("buns", "cake"), .2, .2), (("cake",), .26, .2)), "silver", JADE, "white", riser=.5, base="tiles"))],
    goods=[*[put(emblems.stool, -2.75 + .8 * k, .1, tint=MELON if k % 2 else JADE) for k in range(5)], put(emblems.rocket, 2.75, -.36), notices(1.52, 1.75, "cafe_board", size=.5),
           painted((JADE, "CAFÉ · BATIDOS · FUTURO", "retro", .17, -1.15, 2.905), left=1.13)],
    hung=[put(letters, "ÓRBITA", .98, .95, 3.86, "retro", MELON, side="#8c3f1d", deep=.1, off=.22, run=0, fine=.04), put(emblems.planet, -3.42, -.3, 9.45, .66, foot=6.7)],
    rearlow=[(-3.2, .05, backdoor(.95, 2.1, JADE, "flush")), (-.9, 1.3, Window(1.5, .8, "slider", case="none", trim="silver", sash="silver", room="kitchen")),
             (2.9, .05, boarded(1.4, 2.2, JADE, "white"))],
    rearhigh=[(-2.6, 5.0, Window(1.7, 1.0, "slider", case="none", trim="silver", sash="silver", room="blind")),
              (2.6, 5.0, Window(1.7, 1.0, "slider", case="none", trim="silver", sash="silver", room="blind"))],
    rearthings=[backs.grime(.55), backs.duct(.6, 2.3, 7.95), backs.cooler(2.6, 3.1), backs.meter(-4.2), backs.steps(-3.2, 1.4), put(more.crates, 1.15, y=-.3),
                put(more.crates, 1.75, names=(None, "#5f7f54"), y=-.3),
                backs.lot("bin", "binbag", x=-1.9), backs.gas(4.1, 1), lamps.bulkhead(-2.5, z=2.3)],
    endlow=[(1.4, 1.05, servery(1.5, 1.1, tint=JADE, trim="white", room=("cafe", .3), goods=("jar", "bottle")))],
    endhigh=[(-3.6, 5.0, Window(1.7, 1.0, "slider", case="none", trim="silver", sash="silver", room="blind"))],
    endmarks=[ends.at(2.4, emblems.starburst, 0, 5.5, .95), ends.at(.6, emblems.starburst, 0, 6.1, .5), ends.at(1.0, emblems.starburst, 0, 4.85, .36, n=10, face=False),
              ends.at(.9, emblems.stool, 0, -.62, 0, tint=MELON),
              ends.at(1.9, emblems.stool, 0, -.62, 0, tint=MELON), painted((JADE, "PARA LLEVAR", "retro", .28, 1.4, 3.05), left=1.), ends.turned(-1.6, backs.cooler, 0, 2.75),
              emblems.cosmos(-4.55, 1.95), ends.weeds(-6.6, -1.)],
    belt=((-7., 9.),),
)


# the dance hall -------------------------------------------------------------------------------------------------------------------------------

INK, SUN, ROSE = "#2f3a6b", "#f0c341", "#c94f6d"
LATE = dict(style="casement", panes=(2, 3), case="band", trim="white", sash="white")

def lounge(m):
    """Where the band sits before it goes on."""
    for x, turn in ((-.7, 150.), (.55, 205.)):
        prop(m, "chair_plastic", x, 0, 0, turn, light=True, tint="white")
    crate(m, -.05, .35, 0), prop(m, "radio", -.05, .35, .27, 170, light=True)


TROMPO = dict(
    body="#c3b0d6", trim="#2f3a6b", accent=SUN, dado=0, age=.5, inside="#efe7f4", over="plaster", sky="#f4eef8", paving="checker", pavetint="#d9d2e2", face=6.98, iron=INK,
    arcade="streamlined", arcadehow=dict(shares=(.72, 1.5, .72), wide=.66, end=.62, z=2.95, flutes=2),
    upper="sunrise", upperhow=dict(z=4.62, r=2.1, top=7.35, more=[put(letters, "BAILE", .42, 0, 3.62, "retro", SUN, side=INK, run=0, fine=.05, deep=.07, off=.03),
                                                      put(emblems.maracas, -3.85, 5.72, 1.06), put(emblems.maracas, 3.85, 5.72, 1.06)]),
    front=(), eave=7.35, crown="ziggurat", crownhow=dict(more=[put(letters, "TROMPO", .7, 0, 7.66, "heavy", SUN, side=INK, run=0, fine=.05, deep=.1, off=.12),
                                                                 lambda m, h: emblems.spinner(m, 0, .1, 9.6, 1.38)]),
    roof="flat", roofhow=dict(onroof=("condenser", "vent", "aerial", "hatch"), puddles=2, edge=.3, things=[(1.2, -1.6, lounge)]), tin="grey",
    hung=[put(signs_more.bunting, (-3.1, -.1, 8.75), (-13.22, -.33, 8.5), .6, ("red", "yellow", "white", JADE), .26)],
    shop=[(0, WALK, swingdoors(2.1, 2.5, INK, "white", "gold")), (3.72, 1.15, ticket(.95, 1., "#2f3a6b", ("counter", .3), "gold"))],
    goods=[*[put(case, x, 1.72, 1.06, 1.5, "chrome", 0, ground=ground, picture=art_, title=name, second=when) for x, ground, art_, name, when in (
               (-4.3, ROSE, "parrot", "LOS PERIQUITOS", "VIERNES"), (-2.9, "#2f7f8c", "crab", "TRÍO CANGREJO", "SÁBADO"),
               (2.2, "#3b3f78", "lobster", "ORQUESTA MAR", "DOMINGO"))],
           put(emblems.conga, 4.62), put(emblems.conga, 4.25, -.3, high=.66, r=.15, tint="#3f6f5a"), put(emblems.guitarcase, 4.86, -.1), put(goods.seat, -3.6, long=1.9, tint=INK),
           painted((INK, "SE ENTRA BAILANDO", "block", .2, 0, 2.98), left=1.), put(string_lights, ((-4.9, -1.75, 3.3), (0, -1.75, 3.3), (4.9, -1.75, 3.3)), plain=True)],
    rearface=-7., rearlow=[(-3.4, .05, backdoor(1.0, 2.1, INK, "panel")), (.2, 1.5, rearwindow(1.1, .9, "white", room="dark")), (3.2, .05, slatted(1.3, 2.2, ROSE, "white"))],
    rearhigh=[(x, 4.9, Window(1.0, 1.35, **LATE, room=room)) for x, room in ((-3., "drapes"), (0., "dark"), (3., "drapes"))],
    rearthings=[backs.grime(.6), put(emblems.piano, -1.45), backs.steps(-3.4, 1.5), backs.cooler(.2, 2.85, run=.25), backs.meter(-4.9),
                backs.pipes(5.0, 0, 7.1, ((4.3, -.6), (2.6, -.5))), put(more.crates, 1.35, y=-.3),
                backs.lot("bin_rusty", x=2.15), lambda m, h: goods.pots(m, -1.45, -.16, 1, .4, ("fern",), .7, 1.2), lamps.bulkhead(-2.72, z=2.25)],
)


# the shoe mender ---------------------------------------------------------------------------------------------------------------------------------

SAGE, HIDE = "#7e9a78", "#6e4327"
SHUT = dict(style="sash", panes=(2, 2), case="band", trim="white", sash="white")


def pairs(m, x, y, z):
    """Two shoes knotted together by their laces, hung over a pole."""
    tint = m.pick((HIDE, "#2b2b30", "#9a3b2e", "#c9a06a", "white"))
    for s, drop in ((-1, .3), (1, .36)):
        beam(m, "rope", (x, y, z), (x + s * .05, y + s * .05, z - drop), .008, .008, bevel=0, end="none", tint="cream")
        more.shoe(m, x + s * .06, y + s * .06, z - drop - .15, .28, tint, turn=90 + 20 * s)


def racked(m, x, w=1.5):
    """Three boards of other people's shoes, each pair with a ticket that says when it was to be fetched."""
    for k, z in enumerate((.52, .92, 1.32)):
        goods.shelf(m, x - w / 2, x + w / 2, z, .3, "paint", "#9c7a55")
        for i in range(4):
            if (i, k) != (2, 1):
                more.shoe(m, x - w / 2 + .2 + i * (w - .36) / 3, -.15, z, .27, m.pick((HIDE, "#2b2b30", "#9a3b2e", "#c9a06a", "#e9e2d0", "#3d5a6e")), turn=-90 + m.rnd(-9, 9),
                          heel=.05 * (i == 1))


def shoeshine(m, x):
    """A chair on a box where one reads the paper while somebody does his shoes, two feet of brass to put one's own on. 700 triangles."""
    box(m, "dark", (x - .44, -.98, WALK), (x + .44, -.03, WALK + .34), bevel=.015, hide="bf", tint="#6b3f28")
    box(m, "dark", (x - .47, -1.01, WALK + .34), (x + .47, -.03, WALK + .375), bevel=.01, hide="f", tint="#8a5638")
    armchair(m, x, -.07, WALK + .375, .84, .6, 1.02, "#8e2f2a", wood="#c9a24e")
    for s in (-1, 1):
        rod(m, "brass", (x + s * .15, -.84, WALK + .37), (x + s * .15, -.84, WALK + .53), .02, 7)
        box(m, "brass", (x + s * .15 - .045, -.97, WALK + .53), (x + s * .15 + .045, -.72, WALK + .552), bevel=.006)
    onwall(m, [("#e9c86a", words("LUSTRE", "western", .17, x, WALK + .165))], 1., y=-.976)


TACON = dict(
    body="#dcc69c", trim="white", accent=SAGE, low="#a98f66", dado=1.0, age=.65, under="spallbrick", ink=HIDE, inside="#e3d3b0", sky="#cfd8c6", over="beams",
    beam="#8a6a48", paving="brickfloor",
    face=6.93,
    arcade="arched", arcadehow=dict(shares=(2.05, 1), wide=.62, end=.56, spring=2.12, rise=1.02, kind=Segment, band_=(.2, .035, "oldbrick"), key=False,
                                    cross=dict(spring=2.2, rise=.7)),
    front=[(x, 4.5, Window(1.05, 1.65, **SHUT, room=room, extra=jalousies(SAGE, skew=k))) for x, room, k in ((-2.85, "sheer", 0), (0, "lamp", 0), (2.85, "halfblind", 4))],
    eave=7.0, crown="gable", crownhow=dict(shape="spout", top=9.35, year="1834", drop=.95, things=[(0, 7.35, vent(.95, .8, SAGE, "white"))], more=[lambda m, h: stack(m, h)]),
    roof="saddle", roofhow=dict(rise=2.1, finish="crimp", onroof=("patch", "vent")), tin="#a4683f",
    shop=[(-.2, WALK, wideopen(1.35, 2.4, SAGE, "white", ("cigars", .3), "#c9ae7c", kind="boards", deep=1.5)),
          (-2.55, 1.05, servery(1.7, 1.2, tint=SAGE, trim="white", room=("cigars", .5), goods=None)),
          (2.95, .9, stocked(1.6, 1.6, ("cigars", .62), ((("shoes",), .28, .2), (("shoes",), .28, .1)), "white", SAGE, "#8a6a3a"))],
    goods=[put(racked, 1.3, 1.24), put(goods.strung, -3.4, -1.7, 2.98, -.5, pairs, n=5), thing("stool_white", -1.25, -.4, tint="#a5713f"),
           put(goods.seat, -2.7, long=1.7, tint=SAGE), notices(-3.73, 1.75, "notice", size=.34),
           put(emblems.boot, 2.28, -.3, WALK, .5, "#3b3a3f", "#9a3b2e", laces=False), put(shoeshine, 3.28),
           lamps.hung(-.2, 2.95, drop=.62, tint=SAGE), lamps.lantern(-1.12, z=2.35, tint="brown")],
    hung=[put(nameboard, "TACÓN Y SUELA", 4.4, .46, -1.4, 3.36, "western", "#f6e3b4", HIDE, "gold", high=.78),
          put(lambda m: hanging(m, 1.2)),
          *[put(emblems.planted, x, 4.5, paint, flowers, turn) for x, paint, flowers, turn in ((-3.1, "#9a3b2e", "geranium", 8), (-2.65, "#6b4a2e", "periwinkle", -14),
                                                                                              (-.2, "#3b3a3f", "geranium", -6), (.24, "#c08a4a", "geranium", 12))]],
    rearface=-5., behind=(1.95, 1.95), behindkind="yard", behindhow=dict(
        doors=[(-2.9, .05, backdoor(.95, 2.1, SAGE, hood=False)), (3.1, 1.0, rearwindow(1.2, 1.2, "white", room="kitchen", iron=None))],
        things=[yards.vats(-1.05, 3), put(emblems.hide, -1.3, .75), put(emblems.hide, -.1, .8, tint="#c39a64"), put(emblems.hide, 1.1, .7, tint="#7c4a2c"),
                lamps.bulkhead(-2.2, z=2.35), backs.cooler(3.1, 2.95, run=.36), backs.steps(-2.9, 1.4), backs.pipes(3.9, 0, 6.6, ((4.5, -.6),)), backs.meter(-3.85)]),
    rearlow=[(-2.4, .02, boarded(1.4, 1.95, SAGE, "white")), (2.2, .0, Bared(1.5, .9, "#a98f66", low=True))],
    rearhigh=[(-2.5, 4.6, Window(1.0, 1.4, **SHUT, room="blind")), (2.3, 4.6, Window(1.0, 1.4, **SHUT, room="lamp"))], reargable=[(0, 7.3, vent(.8, .7, SAGE, "white"))],
    rearthings=[backs.grime(.6), put(emblems.hide, .35, .72, tint="#a8703f"), backs.lot("barrel", "drum_plastic", x=3.05), ends.weeds(-4., 4., .4)],
    endlow=[(-4.3, 1.2, rearwindow(.9, 1.1, "white", room="blind"))], endhigh=[(2.9, 4.5, Window(1.05, 1.65, **SHUT, room="sheer", extra=jalousies(SAGE))),
    (-3.9, 4.5, Window(1.05, 1.65, **SHUT, room="blind"))],
    endmarks=[lambda m, h: emblems.breast(m, 1.1, h, top=10.0, tint="#c98a68"), ends.at(-2.6, lambda m: backs.patch(0, 1.2, 1.8, 1.4, "#e9dcc0")(m, None)),
              ends.at(3.3, goods.pots, 0, n=2, plants=("geranium", "aloe"), z=0),
              ends.at(-3., thing("bench", 0, -.34, 0)), ends.weeds(-6.8, 4., .6)], belt=((-5., -2.), (-.2, 9.)),
)


def stack(m, h):
    """The chimney on the point of the gable, as masons with a sense of humour built them."""
    box(m, "stucco", (-.34, -.058, 9.3), (.34, .4, 10.1), bevel=.012, hide="b", tint=h.body), box(m, "stone", (-.42, -.13, 10.1), (.42, .48, 10.22), bevel=.016, tint=h.trim)
    box(m, "dark", (-.22, .05, 10.2), (.22, .32, 10.24), bevel=0, hide="b")


def hanging(m, x):
    """The boot, on a shelf of iron at the pier between the arches."""
    beam(m, "iron", (x, 0, 4.05), (x, -.62, 4.05), .06, .06, bevel=0, tint="black"), beam(m, "iron", (x, 0, 3.5), (x, -.5, 4.02), .045, .045, bevel=0, tint="black")
    box(m, "iron", (x - .34, -.62, 4.06), (x + .5, -.1, 4.1), bevel=.006, tint="black"), emblems.boot(m, x - .05, -.36, 4.23, 1.3)


LOOKS = dict(orbita=ORBITA, trompo=TROMPO, tacon=TACON)
