"""The houses of the fourth row: a barber's under a gable of sawn boards, the old customs house with its bell, a launderette of 1966."""
from parts import cloth
from parts.fittings import tube_light
from parts.windows import Window
from shop.solids import box, rod

from . import rows_backs as backs
from . import rows_emblems2 as emblems
from . import rows_ends as ends
from . import rows_goods as goods
from . import rows_goods2 as more
from . import rows_lamps as lamps
from . import rows_yards as yards
from .rows_emblems import arms
from .rows_fronts import both, flaps, framebox, head
from .rows_gables import gingerbread
from .rows_goods import notices, put, thing
from .rows_house import WALK
from .rows_looks1 import painted
from .rows_signs import letters, nameboard, onwall, words
from .rows_trades import alcove, backdoor, boarded, breezeblocks, lookin, rearwindow, slatted, stocked, ticket, wideopen

# the barber's --------------------------------------------------------------------------------------------------------------------

LEMON, NAVY = "#e9cf68", "#2f4f8f"
LIGHTS = dict(style="casement", panes=(2, 3), case="band", trim="white", sash="white", room="sheer")

BARBERIA = dict(
    body=LEMON, trim="white", accent=NAVY, low="#3f63a3", dado=.95, age=.45, under="spallbrick", ink=NAVY, inside="#f0dea0", skin="battens", sky="haint", over="boards",
    paving="brickfloor",
    pavetint="#c9b39a", face=6.95, back=4.9, foot="brick",
    arcade="timber", arcadehow=dict(xs=(-.97, -.34, .34, .97), z=3.37, style="turned", kind="scroll", drop=.17, reach=.55, stuff="brick"), brackets="white",
    upper="gallery", upperhow=dict(xs=(-.97, -.34, .34, .97), style="turned", rail="splat", top=6.21, kind="scroll", reach=.5, deck="grey"), rail=NAVY,
    front=[(-2.9, 3.95, slatted(1.15, 2.2, NAVY, "white")), (0, 3.95, wideopen(1.25, 2.2, NAVY, "white", "sheer", "#e7d9b0", kind="panel")),
           (2.9, 3.95, slatted(1.15, 2.2, NAVY, "white"))],
    eave=6.42, crown="eaves", parapet=False, tin="#a9b5b0", roof="saddle",
    roofhow=dict(rise=3.15, hidden=False, finish="seam", gap=.6, fore=6.72, over=.42, gable=[], onroof=("vent",),
                 more=[gingerbread, lambda m, h: box(m, "gloss", (-h.half, -.2, 6.42), (h.half, 0, 6.47), bevel=.01, cut=2., hide="f", tint="white"),
                       put(emblems.razor, -1.1, 7.05, 2.7)]),
    shop=[(.1, WALK, wideopen(1.4, 2.45, NAVY, "white", ("barber", .52), "#e9e2c8", kind="panel", deep=1.6)),
          (-2.45, .72, stocked(2.5, 1.8, ("barber", .25), ((("bottle", "jar"), .2, .5),), NAVY, NAVY, "white")),
          (2.75, .72, stocked(2.1, 1.8, ("barber", .8), ((("jar", "bottle", "bottle"), .2, .5),), NAVY, NAVY, "white"))],
    goods=[put(emblems.barberpole, 1.2, 1.25, 1.35), put(goods.seat, -2.45, long=2.1, tint=NAVY, stuff="paint"), thing("chair_cafe", 2.3), thing("chair_cafe", 3.1),
           painted((NAVY, "CORTE · AFEITADO · CHISMES", "slab", .24, 0, 3.0), left=1.08), notices(3.95, 1.7, "poster_domino", size=.5),
           lamps.hung(-2.45, 2.7, drop=.55, tint=NAVY)],
    hung=[lambda m, h: nameboard(m, "NAVAJA", 3.1, .62, 0, 3.96, "western", "#f6e7b0", NAVY, "#f6e7b0", y=-.06, second=None, hide="")],
    rearlow=[(-2.9, .05, backdoor(.95, 2.1, NAVY, "panel")), (3.72, 1.4, rearwindow(.85, .9, "white", room="kitchen", iron=None))],
    rearhigh=[(-2.4, 4.6, Window(.95, 1.4, **LIGHTS, extra=flaps(NAVY))), (2.2, 4.6, Window(.95, 1.4, **LIGHTS, extra=flaps(NAVY, skew=6)))],
    reargable=[(0, 7.3, Window(.8, 1.0, **LIGHTS))],
    rearthings=[backs.grime(.4), backs.steps(-2.9, 1.5), backs.hood(-2.9, 2.5, 1.4, finish="crimp", tint="#a9b5b0"),
                yards.goal(1.1), put(more.board, 1.1, 2.62, 1.7, .5, "PROHIBIDO", "JUGAR PELOTA", ink="#a3262e", tint="white", trim="#a3262e"), backs.cooler(.3, 4.7),
                lamps.bulkhead(-2.0, z=2.2), backs.lot("bin:navy", "tote", x=-1.9)],
    endlow=[(1.9, 1.0, Window(1.1, 1.4, **LIGHTS))], endhigh=[(-4.35, 3.95, backdoor(.95, 2.1, NAVY, "panel")), (1.9, 4.6, Window(.95, 1.45, **LIGHTS, extra=flaps(NAVY)))],
    endmarks=[ends.stairs(.55, -3.7, tint="white"), ends.leaning(("barrel", -2.2, .5), ("crate_wood", -3.0, .45)), ends.weeds(-6.8, 4.)], belt=((-7., 9.),),
)


# the customs house -----------------------------------------------------------------------------------------------------------------------------

ROSE = "#cf7f6e"
TALL = dict(style="casement", panes=(2, 4), case="band", trim="cream", sash="cream", room="lamp")

ADUANA = dict(
    body=ROSE, trim="cream", accent="bottle", low="#a8584c", dado=1.0, age=.6, under="spallbrick", ink="cream", inside="#e3b3a0", over="beams", beam="bottle", sky="white",
    paving="paving",
    pavetint="#d8cbb4", face=6.92,
    arcade="arched", arcadehow=dict(shares=(.62, 1.2, .62), wide=.86, end=.7, spring=1.95, rise=None, band_=(.24, .05, "stone"), steps=16),
    front=[(x, 4.35, Window(1.1, 1.95, **TALL, extra=both(head(kind, "cream"), flaps("bottle")))) for x, kind in ((-3.3, "point"), (3.3, "point"))] + [(0, 4.35,
    Window(1.5, 1.95, **{**TALL, "panes": (3, 4)}, extra=head("round", "cream")))],
    upperhow=dict(edge="stones"), eave=6.8, crown="belfry", crownhow=dict(high=.62, top=10.55, wide=2.1, hole=1.05, year="1821"), roof="ridge", ridge=(6.7, -1.6, 8.1, 6.85),
    tiles="stepped", tin="#f0eadd", roofhow=dict(over=-.3, onroof=("patch",)),
    shop=[(0, WALK, wideopen(1.9, 2.5, "#3f6f57", "cream", ("counter", .5), "#ecd2b4", kind="panel", deep=2.1)), (-1.75, 1.15, ticket(.75, .95)), (-3.0, 1.15, ticket(.75, .95)),
          (3.0, .9, rearwindow(1.5, 1.6, "cream", "cream", "office", iron="bottle"))],
    goods=[lambda m, h: nameboard(m, "FERRY", 1.9, .42, -2.38, 2.5, "slab", "cream", "bottle", "cream"),
           lambda m, h: nameboard(m, "LOTERÍA", 1.9, .42, 3.0, 2.72, "slab", "#f4d774", "#8c2f2a", "#f4d774"), put(goods.aboard, -4.0, front="tide_table"),
           put(goods.seat, 2.9, long=1.9, tint="bottle"),
           put(goods.trunk, 1.45, -.35, w=.85, tint="#7a4a2c"), put(goods.trunk, 1.4, -.35, WALK + .4, w=.7, h=.3, tint="#3d5a73", turn=8),
           put(goods.trunk, 4.35, -.35, tint="#8c6a3c", h=.55), notices(-2.38, 2.28, "map", size=.3), notices(4.35, 1.75, "notice", "tide_table", size=.3),
           lamps.lantern(-1.22, 1.22, z=2.5, size=1.25, tint="bottle")],
    hung=[put(arms, 0, 3.66, 1.1, "cream"), lambda m, h: flagstaff(m, 1.75, 5.1)],
    rearface=-5.2, behind=(3.5, 4.25), behindkind="leanto", behindhow=dict(finish="stepped", tint="#e9e1d2", flue=False),
    rearlow=[(-3.4, .05, boarded(1.5, 2.3, "bottle", "cream")), (-.4, 1.2, rearwindow(1., 1.1, "cream", "cream", "boxes", iron="bottle")),
             (2.8, 1.2, rearwindow(1., 1.1, "cream", "cream", iron="bottle"))],
    rearhigh=[(-2.6, 4.9, Window(1., 1.3, **{**TALL, "panes": (2, 3)})), (2.4, 4.9, Window(1., 1.3, **{**TALL, "panes": (2, 3)}))],
    rearthings=[backs.grime(.6), backs.patch(1.2, 2.4, 1.5, 1.2, "#e0c4b4"), backs.lot("crate_wood", "crate_wood", "barrel", "handtruck", x=-2.2), backs.meter(4.2),
                backs.pipes(-4.4, 0, 3.4), backs.cooler(1.2, 1.5), lamps.bulkhead(-2.35, z=2.4)],
)


def flagstaff(m, x, z, kind="sun", long=2.):
    """A flag on a pole that leans out from a front."""
    rod(m, "varnish", (x, .0, z), (x, -long * .62, z + long * .78), .025, 7), cloth.flag(m, x, -long * .6, z - .15, kind, 1.55, False)


# the launderette ------------------------------------------------------------------------------------------------------------------------------------

TEAL, FLAME = "#2f9a94", "#ee8336"
SOAP = ((1.9, 5.3, .34), (2.35, 6.0, .22), (1.75, 6.35, .17), (2.5, 6.75, .3), (2.05, 7.35, .2), (2.75, 7.75, .14), (2.3, 8.2, .24), (1.95, 8.75, .12))

BURBUJA = dict(
    body="#e9ebe6", trim="white", accent=FLAME, dado=0, age=.45, inside="#eef0ec", over="none", sky="white", paving="tiles", pavetint="#c7d8d6", posts=FLAME, face=6.95,
    arcade="canopied", arcadehow=dict(xs=(-.92, -.31, .31, .92), z=3.05, legs="taper", lamps=6, thick=.22),
    upper="finned", upperhow=dict(n=9, out=.48, z0=3.85, z1=7.3, panel_=FLAME, other=TEAL, sill=4.85), eave=7.15, crown="eaves", roof="flat", shoptop=3.07,
    roofhow=dict(onroof=("condenser", "dish", "vent", "solar"), puddles=2, edge=.3,
                 things=[(-2.2, -3.4, lambda m: backs.tank(0, 0, 0, .9, tint="#e8ecea")(m, None)), (-.5, -3.7, lambda m: backs.tank(0, 0, 0, .9, r=.55, tint="#3a3f42")(m, None))]),
    shop=[(-1.3, WALK, alcove(5.4, 2.55, 2.3, "#e6efed", "white", back=TEAL, things=[*[put(more.washer, -2.2 + .74 * k) for k in range(5)],
    *[put(more.washer, x, z=z, w=.72, suds=m_) for x in (1.62, 2.36) for z, m_ in ((WALK, False), (WALK + .9, False))], put(more.folding, 1.9), put(tube_light, 0, -.6, 2.72, 2.),
    lambda m: box(m, "cement", (-2.62, -.66, 0), (2.8, 0, WALK), bevel=.012, cut=1.4, hide="fb"),
    lambda m: onwall(m, [(TEAL, words("JABÓN · AGUA · PACIENCIA", "retro", .26, 0, 2.1))], 1.)])),
    (3.2, .8, lookin(1.7, 1.75, room="office", trim="silver", tint=TEAL, base="tiles"))],
    goods=[put(goods.machine, 1.9, "vending", .62, 1.8, .5), thing("chair_plastic", 2.95, tint="orange"), thing("chair_plastic", 3.6, tint="orange"),
           notices(4.35, 1.7, "open", size=.3)],
    hung=[put(letters, "BURBUJA", .78, -1.2, 3.68, "retro", TEAL, side="#1d5f5b", deep=.1, off=.55, run=0, fine=.04),
          put(letters, "24 HORAS", .3, 2.9, 3.42, "block", FLAME, off=.02, run=0), put(emblems.bubbles, SOAP, y=-.48)],
    rearlow=[(-3.3, .05, backdoor(.95, 2.1, TEAL, "flush")), (1.55, 1.6, Window(1.7, .6, "slider", case="none", trim="silver", sash="silver")),
             (3.3, .05, boarded(1.4, 2.2, TEAL, "white"))],
    rearhigh=[(-2.6, 4.9, Window(1.5, 1.1, "slider", case="none", trim="silver", sash="silver", room="blind")),
              (1.6, 4.9, Window(1.5, 1.1, "slider", case="none", trim="silver", sash="silver", room="blind"))],
    rearthings=[backs.grime(.55), *[backs.flue(-2.1 + .62 * k, 2.55) for k in range(5)], backs.pipes(-4.2, 0, 7., ((4.6, .6), (2.5, .5))),
                backs.line_across((.85, 3.55), (4.3, 3.55), ("sheet", "sheet"), .9), backs.lot("drum_plastic", "drum_plastic", x=1.1), backs.lot("jug", "jug", x=2.3, gap=.22),
                backs.steps(-3.3, 1.4), backs.gas(4.3, 1), lamps.bulkhead(-2.62, z=2.1)],
    endhigh=[(-3.5, 4.9, Window(1.5, 1.1, "slider", case="none", trim="silver", sash="silver", room="blind"))],
    endmarks=[lambda m, h: breezeblocks(m, -3.6, -2.5, .3, 6.9, "white", .36, .12, -.1, "flat"), lambda m, h: framebox(m, -3.72, -2.38, .18, 7.02, .14, .12, TEAL),
              painted((TEAL, "LAVANDERÍA", "retro", .85, 1.9, 2.5), ("#ee8336", "AUTOSERVICIO", "block", .42, 1.9, 1.75), left=.85), ends.turned(.2, backs.cooler, 0, 5.1),
              ends.weeds(-6.5, 3.)], belt=((-7., 9.),),
)

LOOKS = dict(barberia=BARBERIA, aduana=ADUANA, burbuja=BURBUJA)
