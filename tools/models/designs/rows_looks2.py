"""The houses of the second row: a bar whose roof leaks, a photographer's of 1962, an ice cream parlour with a clock."""
from parts.windows import Window, awning
from shop.solids import box

from . import rows_backs as backs
from . import rows_emblems2 as emblems
from . import rows_ends as ends
from . import rows_goods as goods
from . import rows_goods2 as more
from . import rows_lamps as lamps
from .rows_fronts import flaps, framebox, jalousies
from .rows_gables import clock
from .rows_goods import notices, put, thing
from .rows_house import WALK
from .rows_looks1 import painted
from .rows_signs import letters, nameboard, tubes
from .rows_trades import Snug, archwindow, backdoor, boarded, breezeblocks, frontage, rearwindow, servery, slatted, wideopen


def awned(x, z, w=1.5, out=.75, drop=.5, tint="red", second="white", **how):
    """A striped awning over a window."""
    return lambda m, h: awning(m, w, out, drop, tint, second, .19, x=x, z=z, **how)


# the bar that leaks -------------------------------------------------------------------------------------------------------------

LEAF = dict(tint="bottle", trim="cream")
GREEN = dict(style="casement", panes=(1, 3), case="band", trim="cream", sash="bottle")

GOTERA = dict(
    body="#dd8a62", trim="cream", accent="bottle", low="#8c4434", dado=.95, age=.65, under="spallbrick", ink="cream", inside="#e9b58c", sky="haint", over="beams",
    beam="bottle", paving="saltillo",
    face=6.95, back=4.9,
    arcade="arched", arcadehow=dict(shares=(1, 1, 1), wide=.66, end=.62, spring=1.98, band_=(.16, .035, "stone"), steps=14),
    upper="gallery", upperhow=dict(xs=(-.96, -.33, .33, .96), style="turned", rail="iron", top=6.28, kind="scroll", lace=.15, blinds=(2,), deck="grey"),
    porch=((4.9, 6.85), (6.84, 6.5)), porchhow=dict(finish="crimp", tint="#8d9a92", over=.34),
    brackets="bottle", iron="bottle", shade="bottle",
    front=[(-2.95, 3.95, slatted(1.25, 2.3, **LEAF)), (0, 3.95, wideopen(1.3, 2.3, "bottle", "cream", "lamp", "#c9d4b8", kind="louvre", turn=70)),
           (2.95, 3.95, slatted(1.25, 2.3, **LEAF))],
    eave=6.85, ridge=(6.75, -1.1, 8.95, 6.85), roof="ridge", roofhow=dict(onroof=("patch", "stack", "vent"), over=.3), crown="eaves", tiles="paletile", shoptop=3.66,
    shop=[(0, WALK, wideopen(1.7, 2.5, "bottle", "cream", ("bar", .5), "#b9784f", kind="louvre", deep=1.6)),
          (-2.85, WALK, wideopen(1.3, 2.45, "bottle", "cream", ("bar", .25), "#b9784f", kind="louvre")),
          (2.9, 1.05, servery(1.7, 1.2, tint="bottle", trim="cream", room=("bar", .8), goods=("bottle", "jar"), flap=104))],
    goods=[put(more.tabled, -1.5, chair="chair_blue", things=("glass", "bottle")), put(more.tabled, 1.42, chair="stool_white", chairs=1, top="red", r=.3, things=("glass",)),
           thing("stool_bar", 2.5, -.62), thing("stool_bar", 3.25, -.6), put(more.jukebox, -4.0), notices(3.95, 1.75, "bar_menu", size=.42),
           painted(("#7c2d22", "LA ÚLTIMA Y NOS VAMOS", "slab", .27, 0, 3.1), left=1.02), notices(-2.0, 1.95, "beer_ad", size=.4), thing("barrel", 4.05, size=.9)],
    hung=[lambda m, h: nameboard(m, "", 3.95, .82, 0, 4.1, "block", "bottle", "#24443a", "yellow", y=-.06, age=.5, hide=""), put(tubes, "LA GOTERA", .5, 0, 4.51, "red", y=-.115),
          lambda m, h: emblems.pails(m, (-3.75, -2.2, -.85, .35, 1.1, 2.35, 3.7), .95, 6.55)],
    rearface=-5.3, behind=(3.62, 4.3), behindkind="leanto", behindhow=dict(finish="crimp", tint="rust"),
    rearlow=[(-2.3, .05, backdoor(.95, 2.1, "bottle", trim="cream", hood=False)), (.6, 1.0, rearwindow(1.3, 1.1, "cream", "cream", "kitchen")),
             (3.2, 1.7, rearwindow(.6, .55, "cream", "cream", "dark"))],
    rearhigh=[(-2.4, 4.85, Window(1.0, 1.45, **GREEN, room="sheer", extra=flaps("bottle"))), (2.1, 4.85, Window(1.0, 1.45, **GREEN, room="dark"))],
    rearthings=[backs.grime(.6), backs.gas(-3.9, 2, ("orange", "silver")), backs.lot("drum_rust", "crate_wood", "crate_wood", "bin:green", x=-1.2),
                backs.hood(-2.3, 2.5, 1.3, drop=.2, finish="crimp", tint="#8d9a92"), backs.steps(-2.3, 1.5), lamps.bulkhead(-1.45, z=2.2),
                backs.pipes(2.2, 0, 3.4, ((2.4, -.6),)), backs.meter(4.0)],
    endhigh=[(2.9, 4.75, Window(.95, 1.5, **GREEN, room="sheer", extra=flaps("bottle"))), (-2.6, 4.75, Window(.95, 1.5, **GREEN, room="dark", extra=flaps("bottle", skew=5)))],
    endmarks=[ends.advert(-1.1, 2.37, 6.0, 2.4, "#28493f", ("#eee0bd", "LA GOTERA", "slab", .66, .43), ("#e5c35a", "AQUÍ LLUEVE ADENTRO", "block", .34, -.35),
                          ("#eee0bd", "DESDE 1951", "block", .18, -.82), edge="#e5c35a", left=.84, age=.25), ends.weeds(-6.6, 3.5),
                          ends.leaning(("stool_bar", 2.9, .4), ("crate_wood", 3.6, .35))],
    belt=((-7., 9.),),
)


# the photographer's ------------------------------------------------------------------------------------------------------------------

STEEL = dict(style="slider", case="none", trim="silver", sash="silver")

RELAMPAGO = dict(
    body="white", trim="chalk", accent="#7f9a98", age=.4, inside="#ece7dc", dado=0, over="none", sky="white", paving="paving", posts="coral", face=6.95, back=6.95,
    arcade="canopied", arcadehow=dict(xs=(-.9, -.22, .36), z=3.04, legs="vee", lamps=5, thick=.18),
    upper="screened", upperhow=dict(tower=(-4.05, -2.45, 9.75), size=.44, kind="diamond", z1=7.85, tile="#4fb3ad"),
    eave=7.45, roof="flat", roofhow=dict(onroof=("aerial", "condenser", "vent", "patch"), puddles=2, edge=.3,
                                         things=[(2.9, -3.6, lambda m: backs.tank(0, 0, 0, .8, tint="#35566f")(m, None))]), crown="eaves", shoptop=3.06,
    shop=[(.75, WALK, frontage(6.4, 2.55, door=.34, room="gallery", trim="silver", tint="#4fb3ad", base="tiles", ajar=0)),
          (-3.55, .75, servery(.9, 1.5, tint="white", trim="silver", room=("counter", .18), flap=0, goods=(), out=.16))],
    goods=[put(more.portraits, -3.55, 2.72, 4, 1, .26, .07), put(goods.showcase, -2.88, 1.55, .28, 1.3, ("notice",), tint="chrome"),
           put(goods.machine, 4.15, "vending", .62, 1.85, .5, y=-.02), put(more.slate, 2.6, (("#f2efe2", "CARNET"), ("#e6c65a", "BODAS"), ("#e88a7a", "MASCOTAS")))],
    hung=[*[put(letters, c, .66, -3.25, 8.02 - .84 * k, "heavy", "white", side="coral", deep=.09, off=.07, run=0) for k, c in enumerate("FOTO")],
          put(emblems.bolt, -3.25, 9.0, 1.05, -.2), put(letters, "Relámpago", .58, .98, 3.62, "retro", "coral", side="oxblood", deep=.1, off=.16, run=0, fine=.05)],
    rearlow=[(-3.2, .05, backdoor(.95, 2.1, "#4fb3ad", "flush")), (0, 1.3, Window(1.8, .7, **STEEL)), (3.0, 1.3, Window(1.2, .7, **STEEL))],
    rearhigh=[(-2.8, 4.9, Window(1.7, 1.2, **STEEL, room="blind")), (2.9, 4.9, Window(1.7, 1.2, **STEEL, room="blind"))],
    rearthings=[backs.grime(.4), lambda m, h: breezeblocks(m, -.75, .75, 4.35, 6.9, "white", .38, .12, -.1, "square"),
                lambda m, h: framebox(m, -.85, .85, 4.25, 7.0, .13, .1, "chalk"), backs.cooler(-1.5, 4.95), backs.cooler(1.55, 2.3),
                backs.pipes(4.2, 0, 7., ((4.6, -.7), (2.6, -.5))),
                backs.steps(-3.2, 1.3), backs.lot("bin", "carton", "tote", x=-2.2), backs.meter(1.35), lamps.bulkhead(-2.45, z=2.25)],
)


# the ice cream parlour -----------------------------------------------------------------------------------------------------------------------



def retired(m, h):
    """The penguin that stood over the door until 1994 looks out over the wall of the terrace, on a crate of his own."""
    with m.at(0, h.rearface + 7. - .12, 3.97):
        box(m, "bare", (.32, -.36, 0), (1.08, .04, .42), bevel=.008, hide="b", tint="#b9a581")
        emblems.penguin(m, .7, .42, 1.55, scoop=None, coat="#71828a", beak="#c9a06a"), more.board(m, .7, .98, .62, .24, "JUBILADO", tint="#f0ece2", ink="#a8475a", trim=None,
            y=-.13)


ROUND = dict(body="#e6a5ad", trim="white", sash="white", room="sheer")

POLOSUR = dict(
    body="#e6a5ad", trim="white", accent="#5fb5b2", low="#f0ece2", dado=1.15, lowskin="tiles", age=.3, under="spallbrick", ink="#a8475a", inside="#f0c9c6", sky="white",
    over="boards",
    paving="checker", pavetint="#e9b7bb", face=6.92,
    arcade="arched", arcadehow=dict(shares=(.82, 1.2, .82), wide=.7, end=.7, spring=2.2, rise=.8, band_=(.2, .04, "stone"), key=False, steps=16),
    front=[(x, 4.35, archwindow(1.15, 1.95, **ROUND)) for x in (-3.55, 0, 3.55)], eave=6.75, crown="gable",
    crownhow=dict(shape="clock", top=10.15, urns=.7, more=[lambda m, h: clock(m, 0, 8.65, .62, trim="white", at=(3, 52)),
    painted(("#a8475a", "POLO SUR", "script", .52, 0, 7.45), left=1.13)]),
    roof="saddle", roofhow=dict(rise=1.9, finish="seam", onroof=("vent", "turbine")), tin="#9db9b3",
    shop=[(0, WALK, wideopen(1.8, 2.45, "#5fb5b2", "white", ("icecream", .78), "#f4e9dc", kind="panel", deep=1.5)),
          (-3.15, .95, servery(2.1, 1.3, tint="#5fb5b2", trim="white", room=("icecream", .3), flap=0, goods=("cups", "jar"), top="marble")),
          (3.15, .55, Snug(1.5, 2.0, "glass", tint="white", double=True, case="band", trim="white"))],
    goods=[put(more.freezer, 1.55, w=.95), put(more.tabled, 4.1, top="#5fb5b2", chair="chair_white", chairs=1),
           put(more.tabled, 2.95, top="red", chair="chair_white", chairs=1), put(more.slate, -1.45, (("#f2efe2", "HOY COCO"), ("#f0a8b8", "MAÑANA"), ("#9fd0e0", "VEREMOS"))),
           notices(-4.6, 1.8, "cafe_board", size=.4),
           lambda m, h: awning(m, 2.5, .8, .42, "#c8404a", "white", .2, x=-3.15, z=2.72),
           painted(("#a8475a", "COCO · MANGO · GUAYABA · TAMARINDO", "slab", .22, 0, 3.05), left=1.05), lamps.globe(-1.2, 1.2, 4.35, z=2.45)],
    hung=[put(letters, "HELADERÍA", .44, 0, 3.47, "slab", "#a5304a", side="#f4e3dd", run=0, off=.03, deep=.07), put(emblems.icecream, 1.78, 4.15, 2.25),
          put(emblems.penguin, -1.78, 4.25, 1.65), *[awned(x, 6.52, 1.55, tint="#c8404a") for x in (-3.55, 0, 3.55)]],
    rearface=-5.5, behind=(3.95, 3.95), behindkind="deck", behindhow=dict(stuff="terracotta", wash=()),
    rearlow=[(-3.4, .05, backdoor(.95, 2.1, "#5fb5b2", "panel")), (-.4, 1.1, rearwindow(1.2, 1.1, "white", room="kitchen", iron="white")),
             (3.1, 0, boarded(1.5, 2.2, "#5fb5b2", "white"))],
    rearhigh=[(-2.6, 4.0, slatted(1.1, 2.2, "#5fb5b2", "white")), (2.4, 4.7, Window(1.0, 1.4, "casement", panes=(2, 2), case="band", trim="white", sash="white", room="sheer",
    extra=jalousies("#5fb5b2")))],
    rearthings=[backs.grime(.35), backs.cooler(1.25, 2.6, size=1.2), backs.cooler(4.25, 2.7), backs.pipes(-1.7, 0, 3.8, ((2.5, .5),)),
                backs.hood(-3.4, 2.5, 1.4, finish="crimp", tint="#9db9b3"), backs.steps(-3.4, 1.5), backs.lot("tote", "tote", x=-.75, gap=.96),
                backs.lot("jug", "bin:aqua", x=.95, gap=.6), backs.gas(-4.6, 1),
                lamps.bulkhead(-2.5, z=2.2), retired],
    endhigh=[(3.9, 4.6, Window(.95, 1.5, "casement", panes=(2, 2), case="band", trim="white", sash="white", room="sheer", extra=jalousies("#5fb5b2"))),
             (-1.2, 4.6, Window(.95, 1.5, "casement", panes=(2, 2), case="band", trim="white", sash="white", room="drapes", extra=jalousies("#5fb5b2")))],
    endmarks=[ends.blinded(2.1, 0, 1.5, 2.3, tint="#d99aa2", stuff="brick"), ends.blinded(-3.2, .9, 1.2, 1.5, tint="#d99aa2", stuff="brick", sill=True),
              ends.advert(-.45, 2.45, 2.7, 1.9, "#f1e3cf", ("#a5304a", "POLO SUR", "script", .36, .42), ("#2f7f82", "HELADOS DE", "block", .2, -.1),
                          ("#2f7f82", "AGUA DE MAR", "block", .26, -.44), edge="#5fb5b2", left=.8, age=.3),
              ends.creeper(-6.9, -2.4, 3.4, .75), ends.weeds(-1., 4.3)], belt=((-5.5, 9.),),
)

LOOKS = dict(gotera=GOTERA, relampago=RELAMPAGO, polosur=POLOSUR)
