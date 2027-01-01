"""The houses of the fifth row: a furniture shop that closed, a cigar merchant's under a gable with a neck, a record shop from the years of the ocean liners."""
import math

from parts.arcades import Segment
from parts.signs_more import notice
from parts.windows import Window
from shop.solids import beam, box, tube

from . import rows_backs as backs
from . import rows_deco as deco
from . import rows_emblems3 as emblems
from . import rows_empty as empty
from . import rows_ends as ends
from . import rows_goods as goods
from . import rows_goods2 as more
from . import rows_lamps as lamps
from . import rows_yards as yards
from . import rows_emblems4 as grander
from .rows_fronts import balconet, both, jalousies
from .rows_goods import notices, put, thing
from .rows_house import WALK
from .rows_looks1 import painted
from .rows_signs import letters, nameboard, onwall, words
from .rows_trades import archwindow, backdoor, boarded, rearwindow, rolled, stocked, wideopen

# nobody sits here any more -----------------------------------------------------------------------------------------------------------

FADED, RUST = "#86ab9b", "#a4573b"


def throne(m):
    """The armchair on the roof and the irons it stands on."""
    for x in (-.8, .8):
        for y in (-.1, 1.35):
            beam(m, "steel", (x, y, 0), (x, y, 1.42), .08, .08, bevel=0, tint=RUST)
        beam(m, "steel", (x, -.1, .1), (x, 1.35, 1.35), .05, .05, bevel=0, tint=RUST), beam(m, "steel", (x, -.25, 1.42), (x, 1.5, 1.42), .1, .08, bevel=0, tint=RUST)
    emblems.armchair(m, 0, -.15, 1.46, 2.0, 1.55, 1.85, "#a5483d", turn=180, crown=True)


def lostairs(y0=2.6, y1=-1.9, top=3.9, n=11):
    """Where the outside stairs were: the stubs of their irons, a pale slope on the paint, and a door that opens on nothing."""
    def draw(m, h):
        a, b = h.way * y0, h.way * y1
        onwall(m, [("#c4cdbd", [[[(a, 0), (a + .35 * (1 if a < b else -1), 0), (b, top - .1), (b, top - .55)][::1 if a < b else -1]]])], .78)
        for k in range(n):
            t = (k + .5) / n
            x, z = a + (b - a) * t, top * t
            m.quads("cement", [[(x - .13, -.011, z - .12), (x + .12, -.011, z - .1), (x + .14, -.011, z + .1), (x - .11, -.011, z + .12)]])
            if k % 4 != 2:
                box(m, "rust", (x - .025, -m.rnd(.04, .1), z - .03), (x + .025, 0, z + .03), bevel=0, hide="f")
    return draw


POLTRONA = dict(
    body="#9fb5a6", trim="#cfcbbd", accent=RUST, low="#7b8a80", dado=.95, age=.95, ink="#55615a", inside="#a9b3a4", over="none", sky="#c9c8bd", paving="cement",
    pavetint="#a8a59b", posts="#7fa396", face=6.9,
    arcade="canopied", arcadehow=dict(xs=(-.93, -.31, .31, .93), z=3.02, legs="pipe", lamps=5, thick=.2, tint="#cfcbbd", burning=(3,)),
    upper="slipcover", upperhow=dict(top=8.45, low=3.62, tint=FADED, gone=((4, 1), (5, 1), (4, 2), (5, 2), (6, 2), (5, 0), (11, 0), (12, 0), (11, 1), (13, 2)),
                                     loose=((6, 1), (12, 1)),
                                     more=[put(letters, "EL TRONO", .8, -.6, 6.75, "heavy", "#d8d0bb", side="#6b6a62", deep=.09, off=.2, run=.9, lost=(5,)),
                                           put(letters, "MUEBLES", .42, -2.35, 5.72, "block", "#d8d0bb", side="#6b6a62", off=.2, run=0, lost=(2, 6))]),
    front=[(-1.55, 4.4, empty.Nailed(1.15, 2.1, count=5)), (2.55, 4.4, empty.Nailed(1.15, 2.1, sheet_=True))], eave=7.15, crown="eaves", roof="flat", shoptop=3.04,
    roofhow=dict(onroof=("vent", "patch", "aerial", "mess"), puddles=3, edge=.35, things=[(1.3, 3.75, throne)]),
    shop=[(-2.55, WALK, rolled(3.1, 2.55, "#9aa39b", "#8b9189", bent=.5)), (0.25, WALK, empty.Nailed(1.15, 2.2, count=6)), (2.75, WALK, rolled(2.9, 2.55, "#9aa39b", "#8b9189"))],
    goods=[lambda m, h: notice(m, "tag_a", 2.6, 1.35, 1.5, hold="stuck", y=.05), lambda m, h: notice(m, "tag_d", -3.2, 1.5, .9, hold="stuck", y=.05),
           put(more.board, .25, 1.5, 1.0, .66, "SE VENDE", "555-0147", lean=-4, y=-.09),
           lambda m, h: emblems.armchair(m, 2.55, -.14, WALK - .03, 2.1, .85, .92, "#7d8f5a", wood="brown", seats=3),
           thing("cat", 2.15, -.55, z=WALK + .36, turn=150.), thing("binbag", -1.15, -.3), thing("binbag", -1.5, -.42, turn=60), thing("carton", -.75, -.35),
           thing("rocker", -3.9, -.55, turn=215.), ends.posters(.3, 2.35, .6, .2, 1, ("for_rent",))],
    hung=[], rearlow=[(-2.5, .05, rolled(2.5, 2.3, "#8f8b80", "#8b9189", bent=.35)), (.5, 1.1, empty.Nailed(1.2, 1.1, count=4)),
                      (3.0, .05, backdoor(.95, 2.1, RUST, "flush", hood=False))],
    rearhigh=[(-2.3, 4.7, empty.Nailed(1.1, 1.4, sheet_=True)), (.5, 4.7, Window(1.0, 1.4, "casement", (2, 3), case="band", trim="#cfcbbd", sash="grey", room="dark")),
              (3.1, 4.7, empty.Nailed(1.1, 1.4, count=5))],
    rearthings=[backs.grime(.95, z1=7.), backs.ladder(1.75, .9, 7.5, tint=RUST), put(emblems.mattress, -.55, -.16, lean=3),
                put(emblems.mattress, -.05, -.34, lean=-5, tint="#cfc4ae", stripe="#a8796b"), lambda m, h: notice(m, "tag_b", 1.95, 1.3, 1.3, hold="stuck"),
                backs.lot("binbag", "bin_rusty", x=3.8, gap=.44), ends.weeds(-4.2, 4.2, .9), backs.patch(-.95, 6.1, 1.3, .8)],
    endlow=[(3.8, .9, empty.Nailed(1.0, 1.4, count=5, deep=.14))], endhigh=[(-2.65, 3.98, boarded(1.0, 2.1, RUST, "#cfcbbd"))],
    endmarks=[lostairs(), ends.advert(1.0, 5.75, 5.6, 2.7, "#c3b48d", ("#7c3b2f", "EL TRONO", "slab", .63, .62), ("#4a5b50", "MUEBLES · CAMAS", "block", .38, -.22),
                                      ("#4a5b50", "TODO A PLAZOS", "block", .38, -.8), left=.76, edge="#7c3b2f", age=.55), ends.weeds(-6.8, 4.4, .8),
                                      ends.creeper(-6.9, -4.4, 4.6, .7)], belt=((-7., 9.),),
)


# tobacco --------------------------------------------------------------------------------------------------------------------------------

SEA, SUN = "#3d6797", "#e3b23c"
PANES = dict(style="casement", panes=(2, 3), case="band", trim="white", sash="white", room="lamp")

def drying(m, h):
    """Racks on the terrace where the leaf of the year hangs in the wind."""
    for y, a, b in ((.55, -3.9, -1.2), (.85, 1.3, 4.1)):
        for x in (a, b):
            beam(m, "bare", (x, y, 3.96), (x, y, 5.95), .06, .06, bevel=0), beam(m, "bare", (x, y - .35, 3.96), (x, y, 4.9), .05, .05, bevel=0)
        for z in (5.9, 5.1):
            beam(m, "bare", (a - .12, y, z), (b + .12, y, z), .045, .045, bevel=0)
            for k in range(6):
                emblems.leaves(m, a + (b - a) * (k + .5) / 6, y, z - .02, 4, .68, m.pick(("#8a5a2e", "#9c7a3a", "#7d6a34")))


HUMO = dict(
    body=SEA, trim="white", accent=SUN, low="#2c4b70", dado=.9, age=.5, under="spallbrick", ink="white", inside="#d9c9a3", sky="white", over="beams", beam=None,
    paving="brickfloor", face=6.95,
    arcade="arched", arcadehow=dict(shares=(1, 1.25, 1), wide=.68, end=.6, spring=2.46, rise=.42, kind=Segment, raw="cut", band_=(.2, .03, "stone"),
                                    cross=dict(spring=2.2, rise=.7)),
    front=[(x, 4.3, Window(1.1, 1.85, **PANES, extra=jalousies(SUN))) for x in (-2.95, 2.95)] + [(0, 3.98,
    Window(1.25, 2.2, **{**PANES, "panes": (2, 4)}, extra=both(jalousies(SUN), balconet("black", out=.5, feet=False))))], upperhow=dict(edge="stones"),
    eave=6.75, crown="gable", crownhow=dict(shape="neck", top=10.55, year="1866", drop=.95,
                                            things=[(x, 7.15, archwindow(.62, 1.0, SEA, "white", room="dark", panes=(2, 2))) for x in (-1.75, 1.75)] + [(0, 7.25,
                                            archwindow(.85, 1.35, SEA, "white", room="lamp", panes=(2, 3)))], urns=.34, wide=.2),
    roof="saddle", roofhow=dict(rise=2.2, onroof=("patch", "vent")), tiles="paletile", tin="#b5805f",
    shop=[(0, WALK, wideopen(1.5, 2.45, "#6b4426", "white", ("cigars", .5), "#c8a878", kind="panel", deep=1.6)),
          (-2.75, .75, stocked(2.1, 1.7, ("cigars", .2), ((("carton",), .16, .3), (("jar", "carton"), .24, .2)), "#6b4426", "#6b4426", "#7a2f2a", back="#d9c08a")),
          (2.75, .75, stocked(2.1, 1.7, ("cigars", .85), ((("carton",), .14, .4), (("carton", "vase"), .22, .2)), "#6b4426", "#6b4426", "#7a2f2a", back="#d9c08a"))],
    goods=[put(goods.strung, -3.9, -1.5, 2.95, -.42, emblems.leaves, n=6), put(goods.strung, 1.5, 3.9, 2.95, -.42, emblems.leaves, n=6), thing("barrel", -1.25, -.42),
           lamps.lantern(-1.2, 1.2, z=2.3, tint="brown"),
           thing("rocker", 1.5, -.55, turn=150.), thing("barrel", 4.0, -.4, size=.85), put(more.crates, -4.0, names=("#8a5a33", None, "#8a5a33")),
           notices(4.0, 1.8, "poster_domino", size=.42)],
    hung=[lambda m, h: nameboard(m, "PUROS DON HUMO", 5.2, .42, 0, 3.275, "western", "#54301c", "#f1dfae", SUN, y=-.05, high=.72), put(emblems.cigar, -2.1, 6.6)],
    rearface=-5.4, behind=(3.95, 3.95), behindkind="deck", behindhow=dict(stuff="terracotta", solid=True, wash=()),
    rearlow=[(-2.9, .05, boarded(1.4, 2.2, "#6b4426", "white")), (.1, 1.0, rearwindow(1.1, 1.2, "white", room="boxes")), (2.9, 1.0, rearwindow(1.1, 1.2, "white", iron=None))],
    rearhigh=[(-2.3, 3.98, boarded(1.1, 2.15, SUN, "white")), (2.3, 4.6, Window(1.05, 1.45, **PANES, extra=jalousies(SUN)))],
    rearthings=[backs.grime(.5), backs.above(lambda m, h: grander.breast(m, .1, h, w=1.3, out=.4, shoulder=6.3, top=10.0, neck=.66, foot=3.96, tint="#c98a68")),
                lamps.bulkhead(-1.95, z=2.35), drying, backs.pipes(4.0, 0, 3.8, ((2.3, -.6),)), backs.lot("barrel", "crate_wood", "crate_wood", "sack_cement", x=-.6),
                backs.meter(-4.0),
                backs.cooler(1.5, 2.6)],
)


# records --------------------------------------------------------------------------------------------------------------------------------

FOAM, CORAL = "#8ecdb9", "#e8735c"
GLASSY = dict(style="casement", panes=(4, 2), case="none", trim="white", sash=CORAL, room="drapes")


def turntable(y=-.3, z=.75):
    """The mural at the end: half a record that rises over the yard like a sun, and its rays."""
    def draw(m, h):
        x, rings = h.way * y, ((3.0, CORAL), (2.55, "#f3e3c3"), (2.1, FOAM), (1.65, "#2b3a55"), (1.2, "#1b2438"), (.62, CORAL), (.12, "#f3e3c3"))
        half = lambda r: [[[(x + r * math.cos(math.pi * k / 26), z + r * math.sin(math.pi * k / 26)) for k in range(27)]]]
        onwall(m, [(paint, half(r)) for r, paint in rings] + [("#2b3a55", words("SUBE EL VOLUMEN", "retro", .38, x + .35 * h.way, z + 3.86))], .84)
    return draw


def glowline(m, h):
    """Two lines of neon along the edge of the arcade, green over pink."""
    for z, paint in ((3.31, "#ff7a5c"), (3.24, "#7df0c8")):
        for k in range(4):
            a = -h.half + .1 + (h.w - .2) * k / 4
            tube(m, "neon", [(a + .03, -.06, z), (a + (h.w - .2) / 4 - .03, -.06, z)], .014, 5, tint=paint)


ONDA = dict(
    body="#f1ede2", trim="white", accent=FOAM, low=FOAM, dado=.62, lowskin="tiles", age=.45, ink="#2b3a55", inside="#e6efe6", over="plaster", sky="white", paving="checker",
    pavetint="#bcdccf", face=6.95,
    arcade="streamlined", arcadehow=dict(shares=(1, 1.15, 1), wide=.66, end=.62, z=2.92, flutes=4),
    front=[(x, 4.75, Window(2.3, 1.35, **GLASSY)) for x in (-3.0, 3.0)], upper="deco",
    upperhow=dict(top=8.15, pylons=((-.95, .95, .34, 10.45, FOAM), (-1.45, -1.05, .2, 9.35, CORAL), (1.05, 1.45, .2, 9.35, CORAL)),
                  brows=((-4.5, -1.75, 6.25, .5), (1.75, 4.5, 6.25, .5)), lines_=((4.45, .07, CORAL), (3.84, .12, "white")),
                  waves=((7.55, .12, 1.26, FOAM), (7.3, .12, 1.26, CORAL)),
                  more=[*[put(letters, c, .92, 0, 9.55 - 1.14 * k, "retro", CORAL, side="#a8442f", deep=.12, off=.36, run=0) for k, c in enumerate("ONDA")],
                        *[put(deco.porthole, x, 6.85) for x in (-3.9, -3.0, -2.1, 2.1, 3.0, 3.9)]]),
    eave=7.1, crown="eaves", roof="flat", roofhow=dict(onroof=("condenser", "dish", "vent", "hatch"), tone="#c4c7be", puddles=2, edge=.3,
    things=[(3.1, 4.9, lambda m: emblems.record(m, 0, 1.75, 1.3, rim="#ff7a5c"))]),
    shop=[(-.1, WALK, wideopen(1.5, 2.4, CORAL, "white", ("club", .5, .62, .4), "#d5e6dd", kind="panel", deep=1.7)), (-2.95, .78, stocked(2.9, 1.75, ("club", .28, .46,
                                                                                                                                                      .47),
                                                                                                                                                      ((("radio",), .28,
                                                                                                                                                        .25),
                                                                                                                                                        (("record",), .31,
                                                                                                                                                         .15)), "silver",
                                                                                                                                                         CORAL, "#2f6f66")),
          (2.85, .78, stocked(2.9, 1.75, ("club", .72, .46, .47), ((("record",), .31, .3), (("radio",), .28, .1)), "silver", CORAL, "#2f6f66"))],
    goods=[put(emblems.sleeves, -3.7), put(emblems.sleeves, -3.2), put(emblems.sleeves, -2.7), put(more.jukebox, 1.42, tint="teal", glow="yellow"),
           put(emblems.loudhorn, -1.2, 2.72), put(emblems.loudhorn, 1.0, 2.72), notices(4.6, 1.75, "poster_music", size=.5),
           painted(("#2b3a55", "SE ARREGLAN RADIOS", "retro", .24, 0, 3.12), left=1.), put(goods.seat, 3.1, long=1.5, tint=CORAL)],
    hung=[put(letters, "DISCOS", .44, -3.15, 3.42, "retro", CORAL, side="#a8442f", run=0), put(letters, "RADIOS", .44, 3.15, 3.42, "retro", CORAL, side="#a8442f", run=0),
          glowline],
    rearlow=[(-3.5, .05, backdoor(.95, 2.1, FOAM, "flush")), (0, 1.0, rearwindow(1.3, 1.1, "white", room="boxes")), (3.2, 1.0, rearwindow(1.3, 1.1, "white", room="office"))],
    rearhigh=[(-2.6, 4.7, Window(1.3, 1.2, **{**GLASSY, "panes": (3, 2), "case": "band"})), (2.6, 4.7, Window(1.3, 1.2, **{**GLASSY, "panes": (3, 2), "case": "band"}))],
    rearthings=[backs.grime(.5, z1=7.), backs.cooler(-1.3, 2.7), backs.cooler(.2, 5.2, size=1.3), backs.steps(-3.5, 1.5),
                yards.sets(.95, 8), lamps.bulkhead(-2.82, z=2.25), backs.lot("crate_plastic", "crate_plastic", "bin:teal", x=-1.9),
                backs.gas(4.5, 1), backs.pipes(4.1, 0, 7., ((4.5, -.6),))],
    endhigh=[(-3.4, 4.75, Window(1.3, 1.35, **{**GLASSY, "panes": (3, 2)}))], endmarks=[turntable(), ends.turned(-5.3, backs.cooler, 0, 2.9),
    ends.at(3.9, goods.showcase, 0, 1.5, .9, 1.25, ("poster_music",), tint="chrome"), ends.weeds(-6.7, 3.)], belt=((-7., 9.),),
)

LOOKS = dict(poltrona=POLTRONA, humo=HUMO, onda=ONDA)
