"""The houses of the sixth row: a small hotel under slates, a general store behind a front that is too tall for it, a dentist's in the Moorish taste."""
import math

from parts.windows import Window
from shop.solids import beam, box

from . import rows_backs as backs
from . import rows_emblems3 as emblems
from . import rows_ends as ends
from . import rows_goods as goods
from . import rows_goods2 as more
from . import rows_lamps as lamps
from .rows_fronts import balconet, flaps
from .rows_goods import notices, put, thing
from .rows_house import WALK
from .rows_looks1 import painted
from .rows_looks2 import awned
from .rows_signs import letters, nameboard, onwall, roofsign, tubes
from .rows_trades import archwindow, backdoor, boarded, lookin, rearwindow, rolled, servery, slatted, stocked, wideopen

# the hotel ----------------------------------------------------------------------------------------------------------------------------------

WINE, BRASS, SEA = "#8c2f33", "#d9b04a", "#2b4766"
TALL = dict(style="casement", panes=(2, 4), case="band", trim="white", sash="white", room="drapes")
BAYS = (-3.17, -1.06, 1.06, 3.17)

HOTEL = dict(
    body="#efe3c6", trim="white", accent=WINE, low="#cdbd98", dado=.9, age=.35, under="spallbrick", ink=WINE, inside="#f0e2c4", sky="white", over="beams", beam="white",
    paving="marble", face=6.95,
    iron="black",
    arcade="arched", arcadehow=dict(shares=(1, 1, 1, 1), wide=.5, end=.5, spring=2.25, band_=(.15, .035, "stone"), key=False, steps=13),
    front=[(x, 4.0, Window(1.05, 2.05, **{**TALL, "room": room}, extra=balconet("black", out=.36, more=.16, feet=False))) for x, room in zip(BAYS,
    ("drapes", "lamp", "sheer", "drapes"))],
    upperhow=dict(edge="stones", more=[*[awned(x, 6.28, 1.36, .66, .42, SEA, "cream") for x in BAYS],
                                       *[put(emblems.squid, x, 5.2, 1.2, tint="#3f9488") for x in (-2.115, 0, 2.115)]]),
    eave=6.85, crown="heavy", crownhow=dict(high=.34, out=.3, blocks_=True), roof="mansard",
    roofhow=dict(rise=2.25, inset=.85, dormers=(-.62, 0, .62), r=.4, onroof=("vent",), crest=None, tint="#d3dbe2"),
    shop=[(-1.06, WALK, wideopen(1.6, 2.5, "#5d2428", "white", ("lobby", .5), "#c9a877", kind="panel", deep=1.7)),          # behind an arch: the middle has a pier
          (-3.25, .6, lookin(1.75, 1.9, room=("lobby", .12), trim="#5d2428", tint="#5d2428", riser=.36)),
          (2.1, .6, lookin(2.9, 1.9, room=("dining", .5), trim="#5d2428", tint="#5d2428", riser=.36))],
    goods=[put(goods.trunk, .42, -.36, w=.95, tint="#6b4226"), put(goods.trunk, .39, -.36, WALK + .4, w=.8, h=.32, tint="#7c2d2f", turn=6),
           put(goods.trunk, .45, -.34, WALK + .72, w=.55, h=.24, tint="#a88a5a", turn=-9), put(goods.trunk, 1.28, -.34, w=.7, h=.5, tint="#3c5468"),
           put(goods.pots, -2.12, n=1, plants=("snake",), size=1.1), put(goods.pots, 4.05, n=1, plants=("snake",), size=1.15), put(goods.seat, 2.75, long=1.9, tint=WINE),
           put(goods.shiplamp, -2.12, -.25, 2.5, .36), put(goods.shiplamp, .05, -.25, 2.5, .36),
           painted((WINE, "BAR · BILLAR · BRISA", "plain", .17, 2.1, 2.86), left=1.), put(more.slate, -3.95, (("#e6c65a", "CAMA"), ("#f2efe2", "Y"), ("#9fd0e0", "CALAMAR"))),
           put(tubes, "CUARTOS", .24, -3.2, 2.74, "pink", step=.08, seg=3)],
    hung=[put(letters, "TRES CALAMARES", .4, 0, 3.58, "slab", SEA, side=BRASS, run=0, fine=.075, off=.03, deep=.06),
          lambda m, h: roofsign(m, "HOTEL", 1.15, 0, 10.05, 1.1, 9.15, "slab", WINE, side="#4d1a1c", glow="#ffdcae")],
    rearface=-5.35, behind=(3.95, 3.95), behindkind="deck", behindhow=dict(stuff="saltillo", solid=False, rail=backs.railing("white", "cross"),
    wash=("sheet", "sheet", "towel", "sheet")),
    rearlow=[(-3.1, .05, backdoor(.95, 2.1, WINE, "panel")), (-.9, 1.0, rearwindow(1.0, 1.2, "white", room="kitchen")),
             (1.0, 1.0, rearwindow(1.0, 1.2, "white", room="kitchen", iron=None)), (3.2, .05, boarded(1.3, 2.2, WINE, "white"))],
    rearhigh=[(-2.9, 3.98, slatted(1.0, 2.15, WINE, "white")), (0., 4.6, Window(1.0, 1.45, **{**TALL, "panes": (2, 3)})), (2.9, 3.98, slatted(1.0, 2.15, WINE, "white"))],
    rearthings=[backs.grime(.4), backs.hood(.05, 2.55, 3.4, drop=.2, finish="crimp", tint="#9aa39f"), backs.cooler(2.1, 2.75), backs.steps(-3.1, 1.5), backs.gas(-4.1, 2),
                backs.lot("carton", "carton", "bin:green", "bin", x=.15), backs.pipes(-1.95, 0, 3.7, ((2.3, -.5),)),
                lamps.bulkhead(-2.42, z=2.2)],
    endlow=[(1.4, 1.0, rearwindow(1.1, 1.5, "white", room="bar")), (-2.6, 1.0, rearwindow(1.1, 1.5, "white", room="office"))],
    endhigh=[(y, 4.0, Window(1.05, 2.05, **{**TALL, "room": room}, extra=balconet("black", out=.36, more=.16, feet=False))) for y, room in ((4.3, "lamp"), (.9, "drapes"),
    (-2.6, "sheer"))] + [(1.9, 7.35, Window(.8, 1.05, **{**TALL, "panes": (2, 2)})),
             (-1.4, 7.35, Window(.8, 1.05, **{**TALL, "panes": (2, 2)}))],
    endmarks=[*[awned(y, 6.28, 1.36, .66, .42, SEA, "cream") for y in (4.3, .9, -2.6)], *[awned(y, 2.95, 1.5, .7, .5, SEA, "cream") for y in (1.4, -2.6)],
              ends.turned(-5.2, backs.cooler, 0, 2.6), ends.at(3.4, goods.pots, 0, n=1, plants=("croton",), z=0),
              ends.weeds(-6.8, -4.)], belt=((-7., 9.),),
)


# the general store ---------------------------------------------------------------------------------------------------------------------------------

BARN, MUSTARD = "#a5483a", "#dca63a"
SASHES = dict(style="sash", panes=(2, 2), case="band", trim="white", sash="white", room="sheer")


def blind_faith(m, h):
    """An eye that is shut, and the five lashes of it, over the name."""
    arc = lambda r, a, b, n: [(r * math.cos(math.radians(a + (b - a) * k / n)), 8.98 + r * math.sin(math.radians(a + (b - a) * k / n))) for k in range(n + 1)]
    lid = [(x * 1.25, z) for x, z in arc(.42, 200, 340, 12)] + [(x * 1.25, z) for x, z in arc(.34, 340, 200, 12)]
    lashes = [[[(1.25 * .4 * math.cos(a) - .025, 8.98 + .4 * math.sin(a)), (1.25 * .6 * math.cos(a) - .012, 8.98 + .6 * math.sin(a)),
                (1.25 * .6 * math.cos(a) + .012, 8.98 + .6 * math.sin(a)), (1.25 * .4 * math.cos(a) + .025, 8.98 + .4 * math.sin(a))]] for a in (math.radians(d) for d in (215,
                242, 270, 298, 325))]
    with m.at(0, -.03):
        onwall(m, [("white", [[lid], *lashes])], .95)


COLMADO = dict(
    body=BARN, trim="white", accent=MUSTARD, low="#7c352c", dado=0, age=.7, under="spallbrick", ink="white", skin="boards", inside="#e4d6b6", over="none", sky="#d9cdb0",
    paving="dock",
    pavetint="#b3a68c", foot="block", foottone="grey", face=6.97, back=4.74, posts="#8a7358",
    arcade="timber", arcadehow=dict(xs=(-.97, -.5, -.18, .32, .97), z=3.0, style="log", wide=.2, reach=0, block=.12, stuff="block"),
    upper="pent", upperhow=dict(z0=4.3, z1=3.38, out=.36, finish="crimp", tint="#a39a88"), porch=((4.74, 4.3), (7.3, 3.33)), tin="#857263",
    front=[(x, 4.75, Window(.95, 1.35, **SASHES, extra=flaps(MUSTARD, skew=k))) for x, k in ((-3.5, 0), (0, 0), (3.5, 5))],
    eave=6.45, crown="falsefront", crownhow=dict(top=9.45, shoulder=.55, middle=.6, step=.8,
    more=[painted(("white", "COLMADO", "slab", .74, 0, 7.98), (MUSTARD, "LA FE CIEGA", "slab", .5, 0, 7.16), left=1.13, y=-.028), blind_faith,
          lambda m, h: emblems.vane(m, 0, .02, 9.45, .85)]),
    roof="saddle", roofhow=dict(rise=1.5, fore=4.97, finish="tar", onroof=("vent",), closed=True), shoptop=4.15,
    shop=[(0, WALK, wideopen(1.9, 2.45, MUSTARD, "white", ("grocer", .55), "#c9a46c", kind="boards", deep=1.8)),
          (-3.35, 1.0, servery(2.1, 1.25, tint=MUSTARD, trim="white", room=("grocer", .2), goods=("jar", "bottle", "jar"))),
          (3.3, .8, stocked(2.3, 1.65, ("grocer", .8), ((("carton", "jar"), .2, .3), (("carton",), .24, .1)), "white", MUSTARD, "#7c352c"))],
    goods=[put(goods.trays, -2.0, -.42, ("#e8a33a", "#7fa84a"), size=.115), put(goods.trays, 2.5, -.42, ("#c8453a", "#f0cf52", "#8db24c"), size=.115), put(goods.sacks, 3.85, n=2),
           put(goods.brooms, 4.75), put(goods.basket, -4.75, -.35, full="#b98a4a"), put(goods.basket, -4.25, -.3, r=.18),
           put(goods.strung, -1.9, -1.1, 3.35, -.3, lambda m, x, y, z: emblems.leaves(m, x, y, z, 6, .42, "#e3c53f"), n=2), notices(4.75, 2.0, "soda_ad", size=.55),
           thing("rocker", -3.1, -.62, turn=160.), lamps.bare(-1.35, 1.7, z=3.9, drop=.95),
           put(more.slate, 1.28, (("#f2efe2", "HOY"), ("#e6c65a", "MANGO"), ("#9fd08a", "AGUACATE"), ("#e88a7a", "CREO")))],
    rearface=-5.1, behind=(3.3, 4.25), behindkind="leanto", behindhow=dict(finish="crimp", tint="#8f8674"),
    rearlow=[(-3.6, .05, backdoor(.95, 2.05, MUSTARD, hood=False)), (-1.0, 1.1, Window(1.4, .9, "slider", case="band", trim="white", room="kitchen")),
             (2.3, .05, rolled(2.7, 2.5, "#7f8f8a", "#8c8577", up=.9))],
    rearhigh=[(-3.2, 4.75, Window(.95, 1.25, **SASHES)), (.2, 4.75, Window(.95, 1.25, **SASHES)), (3.4, 4.75, Window(.95, 1.25, **SASHES))], reargable=[],
    rearthings=[backs.grime(.6), backs.hood(-3.6, 2.5, 1.3, drop=.2, finish="crimp", tint="#8f8674"), backs.steps(-3.6, 1.4), lamps.bulkhead(-2.85, .62, z=2.3),
                put(more.crates, .35, ("#b06a3a", "#5f7f54", None, "#b06a3a")), put(more.crates, 3.95, (None, "#8a5a33")), put(goods.sacks, 2.1, n=2),
                backs.lot("handtruck", x=4.75), backs.gas(-4.9, 2, ("orange", "orange")), backs.meter(-2.5), ends.weeds(-5., 5., .5)],
)


# the dentist's ------------------------------------------------------------------------------------------------------------------------------------------

MINT, PLUM = "#a3d0b6", "#6f3b62"

def casts(m, x, z=1.72, n=5, wide=1.3):
    """Plaster casts of the lane's jaws, put out to dry on a shelf. 200 triangles."""
    goods.shelf(m, x - wide / 2, x + wide / 2, z, .24, "paint", "white")
    a = [math.radians(v) for v in (200, 245, 295, 340)]
    for k in range(n):
        with m.at(x + (k - (n - 1) / 2) * wide / (n + .3), -.13, z, m.rnd(-25, 25)):
            for p, q in zip(a, a[1:]):
                beam(m, "smooth", (.07 * math.cos(p), .03 + .09 * math.sin(p), .035), (.07 * math.cos(q), .03 + .09 * math.sin(q), .035), .035, .07, bevel=0, tint="#f4efe2")


MUELAS = dict(
    body=MINT, trim="white", accent=PLUM, low="#6fa58b", dado=1.0, lowskin="azulejo", age=.4, under="spallbrick", ink=PLUM, inside="#d3e6d3", sky="white", over="plaster",
    paving="azulejo",
    face=6.95, back=5.05, roofto=6.95, tilework="white",
    arcade="moorish", arcadehow=dict(n=3, stripe=PLUM, cross=dict(spring=2.2, rise=.8)),
    upper="loggia", upperhow=dict(n=5, stripe=PLUM, top=7.38, more=[lambda m, h: nameboard(m, "DR. MUELAS", 3.9, .56, .95, 4.44, "roman", "white", PLUM, BRASS, y=-.06, high=.7,
    hide=""),
    lambda m, h: shelf(m, -2.55), lambda m, h: emblems.tooth(m, -2.55, -.44, 4.0, 1.55)]),
    front=[(-2.6, 3.95, slatted(1.1, 2.2, PLUM, "white")), (0, 3.95, slatted(1.3, 2.3, PLUM, "white")), (2.6, 3.95, slatted(1.1, 2.2, PLUM, "white"))],
    eave=7.3, crown="eaves", roof="hipped", ridge=(7.3, .1, 9.2, 7.3), roofhow=dict(finish="tin", over=.42, step=.33, wide=.46), tin="#4f8f76", parapet=False,
    shop=[(0, WALK, wideopen(1.5, 2.5, PLUM, "white", ("clinic", .55), "#e4ece2", kind="panel", deep=1.6)),
          (-2.7, 1.1, lookin(1.9, 1.5, room=("clinic", .15), trim=PLUM, tint=PLUM, riser=.36)), (2.7, 1.1, rearwindow(1.5, 1.5, PLUM, "white", "blind", iron="white"))],
    goods=[thing("chair_white", 1.75, -.36), thing("chair_white", 2.4, -.36), painted((PLUM, "EXTRACCIONES SIN DOLOR (CASI)", "plain", .18, 0, 3.08), left=1.),
           notices(3.85, 1.85, "notice", size=.36), put(goods.pots, -1.25, n=1, plants=("fern",), size=1.), put(goods.pots, 3.65, n=1, plants=("fern",), size=1.),
           put(goods.seat, -2.8, long=1.5, tint=PLUM), lamps.globe(-1.12, 1.12, z=2.55, tint=BRASS)],
    rearlow=[(-2.9, .05, backdoor(.95, 2.1, PLUM, "panel")), (-.4, 1.1, rearwindow(1.1, 1.2, "white", room="office", iron="white")),
             (2.3, 1.1, rearwindow(1.1, 1.2, "white", room="boxes", iron=None))],
    rearhigh=[(-2.2, 4.6, archwindow(.95, 1.6, MINT, "white", room="sheer")), (1.2, 4.6, archwindow(.95, 1.6, MINT, "white", room="lamp"))],
    rearthings=[backs.grime(.45), lambda m, h: emblems.armchair(m, 1.1, -.08, -.04, .86, .66, 1.1, "#5f7f74", wood="silver", turn=-9), backs.cooler(-1.5, 2.7),
                backs.steps(-2.9, 1.5), backs.lot("bin", "carton", x=-1.35), backs.pipes(3.6, 0, 6.6, ((4.4, -.5), (2.2, -.5))), backs.patch(-3.62, 3.0, .8, .8, "#8fbf9f"),
                put(casts, .95, wide=1.1),
                backs.pots_row(2.2, plants=("croton", "fern")), lamps.bulkhead(-2.22, z=2.2)],
    endlow=[(-3.9, .05, backdoor(.95, 2.1, PLUM, "panel"))], endhigh=[(-2.9, 4.6, archwindow(.95, 1.6, MINT, "white", room="drapes")),
                                                                      (1.8, 4.6, archwindow(.95, 1.6, MINT, "white", room="drapes"))],
    endmarks=[ends.at(-.4, goods.pots, 0, n=2, plants=("croton", "aloe"), z=0), ends.turned(-2.2, backs.meter, 0), ends.weeds(-6.6, 2.),
              painted((PLUM, "SACAMUELAS", "block", .66, -1.4, 2.75), (PLUM, "SIN DOLOR · CASI", "block", .34, -1.4, 1.98), left=.88)], belt=((-7., 9.),),
)


def shelf(m, x):
    """What the tooth stands on."""
    box(m, "stone", (x - .62, -.9, 3.86), (x + .62, .02, 3.99), bevel=.02, hide="f", tint="white")
    for s in (-.4, .4):
        beam(m, "stone", (x + s, 0, 3.45), (x + s, -.72, 3.84), .12, .12, bevel=.01, tint="white")
        beam(m, "stone", (x + s, -.03, 3.35), (x + s, -.03, 3.86), .14, .07, up=(0, 1, 0), bevel=.01, tint="white")


LOOKS = dict(hotel=HOTEL, colmado=COLMADO, muelas=MUELAS)
