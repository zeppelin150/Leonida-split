"""The houses of the third row: a cinema of 1938, a stationer's with a room of glass on its ridge, an ironmonger's that burnt out."""
from parts.signs_more import notice
from parts.windows import Window

from . import rows_backs as backs
from . import rows_deco as deco
from . import rows_ends as ends
from . import rows_emblems2 as emblems
from . import rows_empty as empty
from . import rows_goods as goods
from . import rows_goods2 as more
from . import rows_lamps as lamps
from . import rows_yards as yards
from .rows_fronts import boxed, flaps
from .rows_gables import lookout
from .rows_goods import notices, put, thing
from .rows_house import WALK, Bared
from .rows_looks1 import painted
from .rows_signs import letters, tilename
from .rows_trades import backdoor, boarded, rearwindow, stocked, wideopen

# the cinema ----------------------------------------------------------------------------------------------------------------------

BRIDE = dict(ground="#e9903c", picture="sail", title="LA NOVIA DEL HURACÁN", second="CON TODA LA ISLA", strip="#2a3f66")
PELICAN = dict(ground="#8fc4c9", picture="pelican", title="EL ÚLTIMO PELÍCANO", second="EN COLORES", strip="#a3262e")
SHIPS = dict(ground="#24324f", picture="sun", title="FARO SIN DUEÑO", second="ESTRENO", strip="#c8452c")
TEAL = "#2f8f8c"

CINELUNA = dict(
    body="#f0e0aa", trim="white", accent=TEAL, dado=0, age=.4, ink="oxblood", inside="#efe0b4", sky="white", over="plaster", paving="checker", pavetint="#d98a7c", face=6.95,
    corner=1.5, low="#2f8f8c",
    arcade="undercorner", arcadehow=dict(r=1.5, shares=(1, 1), z=2.92, flutes=4),
    upper="rounded", upperhow=dict(r=1.5, top=8.7, window=(4.75, 6.2), lines_=(6.9, 7.2, 7.5), ribbon=3.1, more=[
        put(deco.slabbed, .18, .78, 8.95, .16, tint=TEAL), put(deco.blade, .48, 4.3, 8.5, "LUNA", out=.95, high=.72, tint="#a3262e", crown=deco.moon),
        put(deco.glassblocks, 1.55, 2.55, 4.5, 7.8, .3), put(deco.porthole, 3.55, 5.15), put(deco.porthole, 3.55, 6.15), put(deco.porthole, 3.55, 7.15),
        put(deco.marquee, -1.5, 3.6, 2.98, 3.98, ("LA NOVIA DEL HURACÁN", "EL ÚLTIMO PELÍCANO  9:30"), out=.62)]),
    eave=7.45, roof="flat", roofhow=dict(onroof=("vent", "condenser", "patch", "hatch"), edge=.3), crown="eaves",
    shop=[(.75, WALK, deco.swingdoors(1.55, 2.4, "#a3262e")), (2.65, WALK, deco.swingdoors(1.55, 2.4, "#a3262e"))],
    goods=[put(deco.booth, -1.55), put(deco.case, -3.35, 1.75, 1.1, 1.6, **BRIDE), put(deco.case, 3.98, 1.75, .8, 1.3, **SHIPS),
           put(goods.pots, -.45, n=1, plants=("snake",), size=.9), painted(("#a3262e", "SALA REFRIGERADA", "retro", .24, 1.7, 3.0), left=1.13)],
    rearlow=[(3.0, .05, backdoor(1.5, 2.15, TEAL, "flush", double=True, hood=False)), (-2.6, .05, backdoor(.9, 2.1, "grey", "flush"))],
    rearhigh=[(-3.2, 5.4, Window(.6, .5, "fixed", case="band", trim="white", room="dark"))],
    rearthings=[backs.grime(.5, z1=7.4), backs.ladder(1.0, 0, 7.9), backs.cooler(-1.3, 5.6, size=1.35), backs.cooler(.02, 5.6, size=1.35),
                painted(("#8f8a7a", "SALIDA", "block", .26, 3.0, 2.62)), backs.hood(3.0, 2.95, 1.9, finish="crimp", tint="silver"), backs.pipes(-4.0, 0, 6.9),
                backs.lot("bin", "bin:green", "carton", "carton", x=-1.6), backs.meter(-1.95), lamps.bulkhead(4.2, z=2.45), backs.patch(-2.6, 6.1, 1.9, 1.)],
    endmarks=[deco.hoarding(-1.9, 5.5, 4.4, 2.35, **PELICAN), ends.at(-.2, deco.case, 0, 1.75, 1.1, 1.55, **SHIPS), ends.at(-2.0, deco.case, 0, 1.75, 1.1, 1.55, **BRIDE),
              ends.weeds(-6.8, 1.)], endlow=[(-5.0, .05, backdoor(.95, 2.1, TEAL, "flush"))], belt=((-7., 9.),),
)


# the stationer's ---------------------------------------------------------------------------------------------------------------------

WOOD = "#5b3a26"
BLUE = dict(style="casement", panes=(2, 4), case="band", trim="white", sash="white", room="drapes", extra=flaps(WOOD))

TINTERO = dict(
    body="#8cb4d0", trim="white", accent=WOOD, low="#587a91", dado=.9, age=.5, under="spallbrick", ink="#33291f", inside="#d5e3e4", sky="white", beam=None, over="beams",
    paving="saltillo",
    pavetint="#d9b391", face=6.9,
    arcade="columned", arcadehow=dict(shares=(1, 1, 1, 1, 1), r=.15, spring=2.28),
    front=[(-4.15, 4.35, Window(1.05, 1.85, **BLUE)), (4.15, 4.35, Window(1.05, 1.85, **BLUE))],
    upperhow=dict(edge="stones", strings=True, more=[boxed(-2.35, 2.35, z0=4.25, z1=6.45, n=5, slats="#7a5236", lit=(1, 2), tin="paletile")]),
    eave=7.1, ridge=(6.9, -1.3, 8.5, 7.1), roof="ridge", tiles="shingle", tin="#8f8f8a", roofhow=dict(onroof=("vent", "patch"), over=.42), crown="eaves",
    shop=[(0, WALK, wideopen(1.7, 2.5, WOOD, "white", ("counter", .5), "#d8c9a4", kind="panel", deep=1.7)),
          (-2.7, .62, stocked(2.5, 1.85, ("pharmacy", .19, .42, .63), ((("magazine",), .28, .3), (("spine",), .26, .06)), WOOD, WOOD, "#2f5a4a")),
          (2.7, .62, stocked(2.5, 1.85, ("pharmacy", .81, .42, .63), ((("pencils", "magazine", "magazine"), .28, .4), (("spine",), .26, .06)), WOOD, WOOD, "#7a2f2a"))],
    goods=[put(more.newsrack, 4.55, 1.3, 1.45), put(more.bookstall, -4.55, 1.2), thing("stool_bar", 3.55, -.3, size=.8),
           painted(("#33291f", "LIBROS · SELLOS · PLUMAS · CARTAS DE AMOR", "slab", .2, 0, 3.02), left=1.08), notices(4.55, 2.15, "newspaper", "map", size=.4, gap=.5),
           lamps.hung(-2.7, 2.7, drop=.6),
           put(more.slate, 1.3, (("#f2efe2", "CARTAS DE AMOR"), ("#e6c65a", "dos pesos"), ("#f2efe2", "DE DESPEDIDA"), ("#e88a7a", "gratis")))],
    hung=[put(tilename, "EL TINTERO", 0, 3.48, .5, "#1d3d66", "#f4ecd6", "#c8862e"), put(emblems.inkwell, 3.0, 4.15, 1.15, .75)],
    rearface=-5.4, behind=(3.95, 3.95), behindkind="deck", behindhow=dict(stuff="saltillo", solid=False, rail=backs.railing("white"), wash=()),
    rearlow=[(-3.9, .05, backdoor(.95, 2.1, WOOD, trim="white")), (-1.2, 1.0, rearwindow(1.1, 1.2, "white", room="office")),
             (1.6, 1.0, rearwindow(1.1, 1.2, "white", room="boxes")), (4.0, 0, Bared(1.3, .84, "#587a91", low=True))],
    rearhigh=[(-3.2, 3.98, boarded(1.2, 2.2, WOOD, "white")), (-1.1, 4.7, Window(1.0, 1.4, **{**BLUE, "extra": None})), (3.7, 4.7, Window(1.0, 1.4, **{**BLUE, "extra": None}))],
    rearthings=[backs.grime(.45), backs.pipes(.2, 0, 3.8, ((2.4, .5),)), backs.cooler(2.95, 2.5), backs.steps(-3.9, 1.5), backs.lot("carton", "carton", "crate_wood", x=2.4),
                backs.gas(-2.6, 2), lamps.bulkhead(-3.2, z=2.2), put(yards.loft, 1.45, .58, name="CORREO AÉREO")],
    roofmore=[lambda m, h: lookout(m, .6, -1.3, 7.75, 2.5, 1.65, tin="#9a4a3c", sash=WOOD)],
)


# burnt out ---------------------------------------------------------------------------------------------------------------------------

ASH = "#c2b899"

FERRETERIA = dict(
    body=ASH, trim="#a39c8b", accent="#8c3b30", low="#7c7263", dado=.95, age=.95, under="spallbrick", ink="#8c3b30", inside="#a89f88", over="beams", beam="#2b2624",
    sky="#5a504a", paving="cement",
    pavetint="#9a958c", face=6.97,
    arcade="arched", arcadehow=dict(shares=(1, 1), wide=.72, end=.64, spring=2.1, rise=.82, raw="oldbrick", band_=None, key=False, steps=12),
    upper="gutted", front=[(-2.75, 4.45, empty.Gaping(1.15, 1.75)), (0., 4.45, empty.Nailed(1.15, 1.75, count=5, deep=empty.THICK)), (2.75, 4.45, empty.Gaping(1.15, 1.75))],
    upperhow=dict(more=[empty.orphan(0., 4.3)]), eave=6.95, roof="ruin", crown="eaves",
    shop=[(.3, WALK, empty.chained(1.8, 2.5)), (-2.5, .85, empty.Nailed(1.9, 1.5, sheet_=True)), (2.9, .85, empty.Nailed(1.7, 1.5, count=6))],
    goods=[ends.posters(-1.58, 1.6, .56, 1.3, 3, ("poster_music", "poster_crab", "poster_regatta")), lambda m, h: empty.licks(m, .3, 2.6, 2.6, 1., gap=.92),
           lambda m, h: empty.licks(m, 2.9, 2.35, 2.4, 1.2, gap=.87), put(more.debris, 2.7),
           put(more.debris, -3.3, w=1.1, h=.3), notices(2.9, 1.7, "danger", size=.55), thing("drum_rust", -1.0), thing("binbag", 1.75, -.3), thing("binbag", 1.5, -.55, turn=70),
           lambda m, h: notice(m, "tag_c", -.95, 1.5, .9, hold="stuck")],
    hung=[put(letters, "FERRETERÍA", .5, 0, 3.4, "slab", "#a5483b", lost=(4, 8), run=.9, deep=.05), lambda m, h: empty.licks(m, -1.95, 2.95, 2.6, 1.3, .8),
          lambda m, h: notice(m, "tag_a", -3.75, 1.2, .8, hold="stuck", y=-.06)],
    rearlow=[(-2.6, .05, empty.Nailed(1.0, 2.1, count=7)), (.6, 1.0, empty.Gaping(1.2, 1.2, shut=True, soot=1.)), (3.0, 1.0, empty.Nailed(1.1, 1.2, sheet_=True))],
    rearhigh=[(-2.3, 4.6, empty.Gaping(1.1, 1.6, soot=.2)), (1.9, 4.6, empty.Gaping(1.1, 1.6, soot=.35))],
    rearthings=[backs.grime(.9), put(more.debris, .7, -.3, 2.4, .56, .62), backs.lot("drum_rust", "bin_rusty", x=-1.5),
                lambda m, h: notice(m, "tag_b", -.9, 1.7, 1.5, hold="stuck"), ends.weeds(-4., 4., .8)],
    endmarks=[empty.shores(-4.2, -.2, 3.4), ends.creeper(-6.9, -3.4, 5.6, .8), ends.posters(1.6, 1.6, 1.9, 1., 4), ends.weeds(-6.9, 4.4, .8),
              lambda m, h: goods.shiplamp(m, h.way * 3.4, -1.18, 1.3, .32, "red", "#ff4a30")], belt=((-7., 9.),),
    endhigh=[(1.6, 4.5, empty.Gaping(1.1, 1.7, deep=.14, soot=.45)), (-2.4, 4.5, empty.Nailed(1.1, 1.7, count=4, deep=.14))],
)

LOOKS = dict(cineluna=CINELUNA, tintero=TINTERO, ferreteria=FERRETERIA)
