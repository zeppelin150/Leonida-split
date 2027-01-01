"""The houses of the first rows: a ship chandler's, a pawn bank, a tackle shop."""
from parts.marine_more import anchor
from parts.windows import Window
from shop.letters import grown

from . import rows_backs as backs
from . import rows_ends as ends
from . import rows_goods as goods
from . import rows_goods2 as more
from . import rows_lamps as lamps
from . import rows_yards as yards
from .rows_emblems import arms, balls, hoist, irons, perch
from .rows_emblems4 import guitar
from .rows_fronts import balconet, both, flaps, head
from .rows_goods import notices, put, thing
from .rows_house import WALK, Bared
from .rows_tops import skylight
from .rows_signs import nameboard, onwall, swinging, words
from .rows_trades import backdoor, barred, bars, boarded, portal, rearwindow, servery, stocked, stockedfront, vent, wideopen


def painted(*layers, left=.84, fat=0., space=0., **how):
    """Words on a wall: (ink, text, font, height, x, z). fat thickens their strokes by so much on each side, for the hairlines of a roman face that one is to read
    from across the street."""
    thick = lambda word: grown(word, fat) if fat else word
    return lambda m, h: onwall(m, [(ink, thick(words(text, font, high, x, z, space=space))) for ink, text, font, high, x, z in layers], left, **how)


PLANKS = dict(style="casement", panes=(2, 3), case="band", trim="chalk", sash="chalk", extra=flaps("oxblood"), room="boxes")

CHANDLER = dict(
    body="#dbb878", trim="chalk", accent="oxblood", low="#8f5a3c", dado=1.05, age=.7, under="spallbrick", ink="#33424f", inside="#dfc38e", sky="white", beam=None,
    over="beams", paving="brickfloor",
    arcade="arched", arcadehow=dict(shares=(1, .62, 1), wide=.62, end=.62, spring=2.15, rise=.62, band_=(.24, .03, "oldbrick"), key=False, steps=12,
                                    cross=dict(spring=2.2, rise=.5)),
    front=[(-2.95, 4.5, Window(1.05, 1.75, **PLANKS)), (2.95, 4.5, Window(1.05, 1.75, **PLANKS)),
           (0, 3.98, boarded(1.35, 2.3)), (-1.55, 6.35, Bared(1.3, .7, "#dbb878"))],
    eave=7.2, crown="steps", crownhow=dict(top=10.9, count=4, foot=.6, year="1798", things=[
        (-1.75, 7.35, Window(.72, .9, "casement", panes=(2, 2), case="band", trim="chalk", sash="chalk", room="dark")),
        (1.75, 7.35, Window(.72, .9, "casement", panes=(2, 2), case="band", trim="chalk", sash="chalk", room="dark")),
        (0, 7.5, boarded(.95, 1.5, leaves=1))]),
    roof="saddle", roofhow=dict(rise=2.1, onroof=("stack",)), tiles="paletile",
    shop=[(0, WALK, wideopen(1.6, 2.5, "oxblood", "chalk", ("workshop", .78), deep=1.5)), (-2.75, .85, barred(1.7, 1.55, "black", "chalk", "chalk", room=("workshop", .25))),
          (2.75, .85, barred(1.7, 1.55, "black", "chalk", "chalk", room=("workshop", .6))), (-4.05, 1.15, Bared(.7, .9, "#dfc38e"))],
    goods=[painted(("#5d2b22", "CUERDAS · VELAS · FAROLES", "slab", .3, 0, 3.12)), put(goods.coils, 1.35, n=3), put(goods.coils, 1.95, n=2, r=.22, y=-.3),
           thing("barrel", -1.35), thing("barrel", -1.95, size=.85),
           put(goods.strung, 1.75, 3.9, 2.72, -.42, goods.shiplamp, n=4), put(goods.coils, 3.55, n=1, r=.3), thing("crate_wood", 3.6, z=.22),
           thing("lifering", -3.55, -.12, .95, size=.85), lamps.lantern(-1.2),
           notices(-3.95, 1.95, "tide_table", size=.34)],
    hung=[painted(("#33424f", "EFECTOS NAVALES", "slab", .46, 0, 3.27), left=1.05), put(hoist),
          put(irons, [(-4.0, 4.05), (-1.42, 4.05), (1.42, 4.05), (4.0, 4.05), (-2.2, 6.95), (2.2, 6.95)], size=.2)],
    rearface=-5., behind=(1.95, 1.95), behindkind="yard", behindhow=dict(
        doors=[(-2.7, .05, backdoor(1.2, 2.3, "oxblood", trim="chalk", hood=False)), (3.2, .95, rearwindow(1.1, 1.3, "chalk", "chalk", "boxes"))],
        things=[yards.spars(.1), put(anchor, 2.15, -.1, 1.16, 1.15), backs.pipes(-1.2, 0, 6.6, ((4.9, -.5), (2.8, .5))), backs.cooler(-.55, 4.9), backs.steps(-2.7, 1.9),
                lamps.bulkhead(-1.72, z=2.3), backs.lot("barrel", "barrel", x=3.1, y=-.95), put(goods.coils, -3.95, -.5, n=3, z=.02), backs.patch(.95, 6.3, 1.7, .9)]),
    rearlow=[(-1.9, .02, boarded(1.5, 1.95, "oxblood", "chalk")), (3.3, .0, Bared(1.3, .98, "#8f5a3c", low=True))],
    rearhigh=[(-2.7, 4.6, Window(1.0, 1.6, **{**PLANKS, "extra": None})), (2.9, 4.6, Window(1.0, 1.6, **PLANKS))], reargable=[(0, 7.5, vent(.8, 1., "oxblood", "chalk"))],
    rearthings=[backs.grime(.45), backs.lot("crate_wood", "bin_rusty", x=-.5)],
    endhigh=[(5.35, 4.5, Window(.95, 1.7, **PLANKS)), (-4.15, 4.85, Window(.8, 1.1, "casement", panes=(2, 2), case="band", trim="chalk", sash="chalk", room="dark"))],
    endmarks=[ends.scar(-4.75, 2.6, 3.5, 5.7), ends.weeds(-6.8, 4.)], belt=((2.75, 9.),),
)

STONE = "#d6caad"
TALL = dict(style="casement", panes=(2, 4), case="band", trim="white", sash="bottle", room="drapes")

PAWNBANK = dict(
    body=STONE, trim="white", accent="bottle", low="#a9c0a4", dado=1.0, age=.3, under="spallbrick", ink="bottle", inside="#f4ecd6", over="plaster", sky="white",
    paving="checker", face=6.9,
    arcade="colonnade", arcadehow=dict(pairs=2, r=.17, end=.72, frieze="bottle"),
    front=[(x, 4.15, Window(1.15, 2.05, **TALL, extra=both(head(kind, "white"), balconet("bottle")))) for x, kind in ((-3.35, "point"), (0, "round"), (3.35, "point"))],
    upperhow=dict(edge="stones"),
    eave=6.75, crown="balustrade", crownhow=dict(raised=(2.5, .5), crest=arms), roof="flat",
    roofhow=dict(onroof=("condenser", "vent", "aerial"), edge=.45, things=[(-1.6, -3.4, lambda m: skylight(m, None, 2.6, 1.7))]),
    shop=[(0, WALK, portal(1.75, 3.0, "#4f9070", "white")), (-3.25, .6, stocked(1.7, 2.4, ("jewels", .2), ((("watch", "necklace"), .27, .1), (("radio", "vase"), .3, .1)),
                                                                                "bottle", "#2f5a45", "oxblood", extra=bars("bottle", .17))),
          (3.25, .6, stocked(1.7, 2.4, ("jewels", .8), ((("vase", "watch", "watch"), .24, .1), (("necklace", "vase"), .32, .1)), "bottle", "#2f5a45", "navy",
                             extra=bars("bottle", .17)))],
    goods=[thing("table_long", -3.05, -.47, size=.9), thing("tv", -3.62, -.4, WALK + .684, turn=188.), thing("radio", -3.02, -.34, WALK + .684, turn=174.),
           thing("camera", -2.5, -.5, WALK + .684, turn=215.), thing("cannon", 3.15, -.62, turn=92.),
           put(more.board, 1.72, 1.02, .62, .32, "CAÑÓN", "POCO USO", tint="bottle", trim="#f0c75e"),
           put(goods.showcase, 4.6, 1.75, .62, .95, ("notice", "map"), rows=2), lamps.lantern(-1.27, 1.27, z=2.5, size=1.15, tint="bottle"),
           put(guitar, -4.55, 1.5, 1.05, "#d8954e", lean=3), put(guitar, 1.72, 1.55, 1.05, "#b9503a", lean=-3)],
    hung=[painted(("#12301f", "MONTE DE PIEDAD", "carved", .31, .017, 3.545), ("#f6d06a", "MONTE DE PIEDAD", "carved", .31, 0, 3.562), left=1., fat=.01, space=.14),
          put(balls, 4.85, 5.75, .72),
          put(swinging, "PRÉSTAMOS", -3.22, 2.5), put(swinging, "EMPEÑOS", 3.22, 2.5)],
    rearlow=[(-3.0, .05, backdoor(.95, 2.15, "bottle")), (.2, 1.0, rearwindow(1.2, 1.4, "bottle", room="office")), (3.1, 1.0, rearwindow(1.2, 1.4, "bottle"))],
    rearhigh=[(x, 4.55, Window(1., 1.6, "sash", case="band", trim="white", sash="bottle")) for x in (-3.0, .2, 3.1)],
    rearthings=[backs.grime(.35), backs.pipes(-1.3, 0, 6.5, ((4.5, .7),)), backs.cooler(1.65, 4.4), backs.meter(-4.2), backs.steps(-3.0, 1.5),
                backs.hood(-3.0, 2.75, 1.5, finish="seam", tint="bottle"), backs.lot("bin:green", "bin:bottle", x=-1.9), lamps.bulkhead(-2.2, z=2.2)],
)

SEA = "#7cc0b4"
SASHES = dict(style="sash", panes=(2, 2), case="band", trim="white", sash="coral", room="sheer")

TACKLE = dict(
    body=SEA, trim="white", accent="coral", low="#3f8580", dado=0, age=.75, under="spallbrick", ink="coral", skin="boards", over="none", sky="white", paving="dock",
    pavetint="#d9c6a4", foot="block",
    foottone="grey", face=6.97, back=4.74,
    arcade="timber", arcadehow=dict(xs=(-.97, -.14, .42, .97), z=3.08, odd=(2,), kind="curve", drop=.16), brackets="coral",
    upper="pent", upperhow=dict(z0=4.35, z1=3.46, out=.36, finish="crimp", tint="#9a5a4a"), porch=((4.74, 4.35), (7.3, 3.42)), tin="#b9b3a6",
    front=[(-2.5, 4.75, Window(1.0, 1.45, **SASHES)), (0, 4.75, Window(1.0, 1.45, **SASHES)), (2.5, 4.75, Window(1.0, 1.45, **{**SASHES, "room": "papered"}))],
    eave=6.75, roof="saddle", roofhow=dict(rise=2.1, hidden=False, finish="crimp", gable=[(0, 7.15, vent(.9, .9, "coral"))], onroof=("patch", "vent")), parapet=False, shoptop=4.2,
    shop=[(-1.45, WALK, stockedfront(4.4, 2.5, .72, ("dive", .5), ((("jar", "carton"), .24, .3), (("sunhat", "carton"), .34, .1)), "white", "coral", "#3f8580")),
          (1.85, 1.0, servery(1.5, 1.15, tint="coral", trim="white", goods=("jar", "carton")))],
    goods=[lambda m, h: nameboard(m, "CARNADA VIVA", 2.3, .44, 1.85, 2.94, "slab", "white", "coral", "white"), put(goods.machine, 3.35, "ice_chest", .8, 1.0, .6, y=-.04),
           put(goods.floats, -3.8, -.12, 3.3, n=6), put(goods.floats, 3.74, -.12, 3.4, n=6),
           thing("bucket", 1.45), thing("crate_plastic", 2.15, tint="royal"), notices(3.3, 1.75, "bait_ad", size=.5), lamps.bare(-1.45, 1.85, z=4., drop=1.)],
    hung=[lambda m, h: perch(m, "EL ANZUELO", h.face - h.back + .2, 8.95, 9.45, long=3.3)],
    rearlow=[(-3.2, .05, backdoor(.9, 2.05, "coral", hood=False)), (-.6, 1.05, Window(1.5, .95, "slider", case="band", trim="white")), (2.9, 1.0, Window(1., 1.3, **SASHES))],
    rearhigh=[(-2.6, 4.7, Window(1., 1.4, **SASHES)), (1.4, 4.7, Window(1., 1.4, **SASHES))], reargable=[(0, 7.2, vent(.8, .8, "coral"))],
    rearthings=[backs.hood(-3.2, 2.6, tint="coral", finish="seam"), backs.steps(-3.2, 1.4, .0), backs.meter(-1.85), backs.pipes(3.95, 0, 4.9, ((4.4, -.5),)),
                yards.fish((-.3, 3.5), (3.5, 3.45)), yards.bench(1.05), backs.lot("crate_plastic:royal", "bin", x=2.35), lamps.bulkhead(-2.5, z=2.25),
                lambda m, h: yards.bird(m, -3.05, -.42, 2.44, 25, 1.5, "#cfd5d8", "white")],
    endhigh=[(3.2, 4.75, Window(.95, 1.4, **SASHES)), (-1.2, 4.75, Window(.95, 1.4, **SASHES)), (-5.2, 4.75, Window(.7, .9, **SASHES))],
    endmarks=[ends.leaning(("crate_wood", 1.2, .4), ("drum_plastic", 2.2, .45)), ends.weeds(-6.5, 1.),
              painted(("#f2ead6", "ANZUELOS · CARNADA", "block", .62, 1.7, 2.5), ("#e98a73", "PLOMOS · HIELO · CUENTOS", "block", .36, 1.7, 1.78), left=.98)],
)

LOOKS = dict(chandler=CHANDLER, pawnbank=PAWNBANK, tackle=TACKLE)
