"""The houses of the eighth row: a bakery with its bun in the gable, a house that has been about to open for eleven years, and a jeweller behind four columns."""
import numpy as np

from parts import gardens, plants, signs_more
from parts.mouldings import carved
from parts.props import prop
from parts.windows import Window
from shop.solids import beam, box

from . import rows_backs as backs
from . import rows_ends as ends
from . import rows_goods as goods
from . import rows_goods2 as more
from . import rows_lamps as lamps
from . import rows_shells as shells
from . import rows_site as site
from . import rows_yards as yards
from .rows_empty import Gaping, Nailed
from .rows_fronts import balconet, both, flaps, head, pilasters
from .rows_goods import notices, put, thing
from .rows_house import WALK
from .rows_looks1 import painted
from .rows_signs import letters
from .rows_trades import alcove, archwindow, backdoor, boarded, portal, rearwindow, servery, stocked, vent, wideopen

# the bakery -----------------------------------------------------------------------------------------------------------------------------------

PISTACHE, COCOA, ICING = "#b7cf8f", "#5b3626", "#f6ecd9"
PANES = dict(style="casement", panes=(2, 3), case="band", trim="white", sash="white")


def flowering(w, flowers="geranium"):
    """A box of geraniums on a sill, as its window's extra."""
    return lambda m, u: gardens.window_box(m, w, flowers, COCOA, plain=True)


def shelled(m, u):
    """A scallop of stone over a window."""
    carved(m, "shell", 0, u.h + .36, .66, y=-.02, bulge=.05, tint="white")


CARACOLA = dict(
    body=PISTACHE, trim="white", accent=COCOA, low="#8ba56b", dado=.95, age=.5, under="spallbrick", ink=COCOA, inside="#eceaca", sky="#f0e9cf", over="beams",
    beam="#8a5f41", paving="tiles",
    face=6.96, tiles="paletile",
    arcade="columned", arcadehow=dict(shares=(1, 1, 1, 1), r=.185, style="twisted", spring=2.3, band_=(.13, .03, "stone")),
    upper="flush", front=[(-2.95, 4.5, Window(1.1, 1.65, **PANES, room="sheer", extra=both(flaps(COCOA), head(), flowering(1.2)))),
                          (0, 4.06, Window(1.2, 2.15, "casement", panes=(2, 4), case="band", trim="white", sash="white", room="lamp",
                                           extra=both(flaps(COCOA), shelled, balconet("black")))),
                          (2.95, 4.5, Window(1.1, 1.65, **PANES, room="sheer", extra=both(flaps(COCOA, skew=3), head(), flowering(1.2, "periwinkle"))))],
    eave=7.0, crown="gable", crownhow=dict(shape="shell", top=10.45, wide=.2, more=[lambda m, h: shells.pastry(m, 0, 8.93, 1.02),
                                                                                         put(letters, "CARACOLA", .66, 0, 7.18, "lobster", COCOA, side="#3a2117", run=0,
                                                                                         fine=.045, deep=.07, off=.03)]),
    roof="saddle", roofhow=dict(rise=2.1, onroof=("vent",)),
    shop=[(-3.2, .95, alcove(1.75, 1.5, .85, "#efe3c4", "white", "smooth", "bare", things=[put(shells.breadwall, 1.75)])),
          (-.98, WALK, wideopen(1.35, 2.45, COCOA, "white", ("cafe", .7), "#d9c79a", kind="panel", deep=1.5)),
          (1.1, .75, stocked(1.75, 1.7, ("cafe", .35), ((("bread",), .2, .1), (("bread", "bread", "cake"), .26, .1)), "white", COCOA, "#efe3c4", riser=.5, base="tiles")),
          (3.25, 1.15, archwindow(1.1, 1.45, "#eceaca", "white", "white", "papered"))],
    goods=[put(shells.trolley, .02, -.28), put(shells.crusty, 2.15, -.28, n=2), put(more.tabled, 3.25, -.55, chairs=2), put(goods.aboard, -4.15, front="cafe_board"),
           put(more.loaves, -2.0, -.26), lamps.hung(-2.07, 1.1, 3.25, drop=.5, tint=COCOA),
           painted((COCOA, "HORNO DE LEÑA", "block", .17, -3.2, 2.86), left=1.13), painted((COCOA, "PAN CALIENTE", "block", .17, 1.1, 2.86), left=1.13)],
    hung=[painted((COCOA, "PANADERÍA", "carved", .26, 0, 3.46), left=1., fat=.008)],
    rearlow=[(-3.0, .05, backdoor(1.0, 2.1, COCOA)), (.35, 1.05, servery(1.6, 1.2, tint=COCOA, trim="white", room=("cafe", .75), goods=None)),
             (3.0, 1.3, rearwindow(1.1, 1.1, "white", room="kitchen"))],
    rearhigh=[(x, 4.7, Window(1.0, 1.45, "sash", panes=(1, 1), case="band", trim="white", sash="white", room=room)) for x, room in ((-2.7, "blind"), (0, "sheer"),
    (2.7, "sheer"))], reargable=[(0, 7.45, vent(.8, .7, COCOA, "white"))],
    rearthings=[backs.grime(.7), backs.steps(-3.0, 1.4), put(goods.sacks, -1.62, -.28, n=2, z=0, fill=("cream", "#efe3c8")),
                backs.flue(-1.2, 3.3), backs.meter(-4.15), backs.pipes(4.1, 0, 7., ((3.2, -.6),)), backs.lot("bin", x=3.5),
                backs.lot("crate_wood", x=2.0), lamps.bulkhead(-2.3, 1.45, z=2.45),
                painted((COCOA, "PAN DE AYER", "block", .2, .35, 2.78), (COCOA, "A MITAD DE PRECIO", "block", .13, .35, 2.52), left=1.1)],
    endlow=[], endhigh=[(-3.9, 4.5, Window(1.1, 1.65, **PANES, room="sheer", extra=flaps(COCOA, skew=3))), (2.9, 4.5, Window(1.1, 1.65, **PANES, room="lamp", extra=flaps(COCOA)))],
    endmarks=[lambda m, h: shells.oven(m, -1.4, h), lambda m, h: plants.bougainvillea(m, wall=(4.35, 0, 2.05, 3.7), hang=.7),
              ends.at(-4.7, lambda m: shells.woodpile(m, -1.1, 1.1, .8, r=.125)), ends.turned(-4.7, backs.hood, 0, 1.75, 2.7, .75, .3, "crimp", "#8d8f86"), ends.weeds(-6.8, 3.4)],
              belt=((-7., -1.72), (-1.08, 9.)),
)


# the house that is being built --------------------------------------------------------------------------------------------------------------------

def plastic(m, u):
    """Sheeting where a window is to go, stapled to the frame that came without one."""
    nets = [[(x * u.w / 2, .05 + .03 * np.sin(5 * x + 3 * z), z * u.h) for x in np.linspace(-1, 1, 6)] for z in np.linspace(0, 1, 4)]
    m.grid("plastic", nets, None, None, tint="#cfdde0")


RAW = ("cement", "#6b665e")          # the rooms, which have not been plastered

PROXIMAMENTE = dict(
    body="#bdb8ac", trim="#a9a498", accent="#2d5f8f", dado=0, age=.75, skin="block", upskin="block", inside="#aaa59a", over="slab", sky="#b9b4a8", paving="cement",
    foot="cement", face=6.95, parapet=False,
    arcade="raw", upper="site", upperhow=dict(top=7.1, bay=(-4.5, 1.5), more=[lamps.warning((-4.5, -.98, 4.3), (1.5, -.98, 4.3))]),
    front=[(-3.2, 4.6, Gaping(1.25, 1.6, 0, True, "#8c857a", shut=True, lining=RAW)), (-.2, 4.6,
    Window(1.25, 1.6, "casement", panes=(1, 1), case="band", trim="#b08a5c", sash="#b08a5c", room="dark", extra=plastic)),
           (3.15, 4.72, Window(1.35, 1.5, "slider", case="none", trim="silver", sash="silver", room="boxes"))],
    eave=7.1, crown="eaves", roof="unfinished", roofhow=dict(things=[(-3.05, 5.85, site.gallows), (1.9, -3.9, site.lunch), (-2.3, 1.2, lambda m: site.blocks_(m, 0, 0, 0, 4, 4))]),
    goods=[site.boarding, put(site.deadline, 2.55), put(site.mixer, -3.2, -.45), put(site.barrow, -1.75, -.2), put(site.blocks_, .9, -.3),
           *[thing("sack_cement", x, y, z, 90) for x, y, z in ((-.5, -.3, WALK), (-.48, -.3, WALK + .175), (-.52, -.3, WALK + .35))],
           thing("stepladder", 3.95, -.34), thing("bucket", 1.75, -.35), lamps.bare(-1.9, 1.5, z=3.7, drop=.6),
           notices(-.15, 1.72, "poster_music", "danger", "poster_domino", "poster_music", size=.52, gap=.56,
           hold="stuck", y=-.078), notices(-3.0, 1.95, "poster_regatta", "poster_marlin", size=.56, gap=.62, hold="stuck", y=-.078)],
    rearface=-7., rearlow=[(-3.1, .05, boarded(1.2, 2.1, "#a5743f", "#b08a5c", 1)), (0., 1.2, Gaping(1.2, 1.1, 0, True, "#8c857a", shut=True, lining=RAW)),
                           (2.9, 1.2, Nailed(1.2, 1.1, "#c9a878", True, 1))],
    rearhigh=[(-2.9, 4.7, Gaping(1.1, 1.4, 0, True, "#8c857a", shut=True, lining=RAW)), (0, 4.7, Gaping(1.1, 1.4, 0, False, "#8c857a", shut=True, lining=RAW)),
              (2.9, 4.7, Window(1.1, 1.4, "slider", case="none", trim="silver", sash="silver", room="boxes"))],
    rearthings=[put(site.chute, 1.45, 5.6), put(more.debris, 1.45, -.3, 1.7, .4, .5, 0, "block"), backs.meter(-4.0), backs.lot("drum_rust", x=-1.6),
                put(site.blocks_, -.9, -.22, 0, 2, 3, 1), backs.ladder(4.1, 0, 7.7)],
)


# the jeweller ------------------------------------------------------------------------------------------------------------------------------------

NAVY, VERDIGRIS = "#27406b", "#7fa59b"
TALL = dict(style="casement", panes=(2, 3), case="band", trim="white", sash="white")


def vitrine(w=2., h=1.7):
    """A window with necks and boxes in it, behind plate glass in brass."""
    return alcove(w, h, .8, "#f3ead9", "white", "canvas", "canvas", things=[shells.jewels, lambda m: shells.glazing(m, w, h, .8 - .1)], back="#fbf4e6")


def clipped(m, x, y=-.45, z=WALK, plain=False):
    """A ball of box in a white tub."""
    box(m, "stone", (x - .25, y - .25, z), (x + .25, y + .25, z + .46), bevel=.02, tint="white")
    box(m, "stone", (x - .29, y - .29, z + .4), (x + .29, y + .29, z + .48), bevel=.014, tint="white")
    beam(m, "bare", (x, y, z + .44), (x, y, z + .8), .06, .06, up=(0, 1, 0), bevel=0, tint="#6b5340")
    with m.at(x, y, z + .72):
        plants.bush(m, "ficus", .66, .68, wild=0, plain=plain)


def night(m, h=None):
    """What watches over it."""
    prop(m, "camera", 3.95, -.12, 3.3, 160, light=True)


NACAR = dict(
    body="#c6d1d9", trim="white", accent=NAVY, dado=0, age=.28, under="spallbrick", inside="#dde5e8", over="plaster", sky="white", paving="marble", face=6.96, back=6.05, iron="gold",
    arcade="giant", upper="rooms", front=[(0, 4.0, Window(1.35, 2.45, **TALL, room="drapes", extra=both(head("round"), balconet("black")))),
                                          *[(x, 4.45, Window(1.2, 2.0, **TALL, room="drapes", extra=head("point"))) for x in (-2.95, 2.95)]],
    eave=8.0, crown="portico", crownhow=dict(z=7.05, top=10.6, frieze=NAVY, more=[lambda m, h: shells.oyster(m, 0, 8.95, .92)]), roof="saddle",
    roofhow=dict(rise=2.3, finish="seam", gap=.63, onroof=("vent",)), tin=VERDIGRIS,
    shop=[(0, WALK, portal(1.7, 2.75, NAVY, "white", "point", style="glass", room="jewels")), (-2.95, .75, vitrine()), (2.95, .75, vitrine())],
    goods=[put(clipped, -1.5), put(clipped, 1.5), put(shells.runner, 0, .05, 2.3), night, lamps.lantern(-1.5, 1.5, z=2.75, size=1.5),
           painted(("#8a6a2a", "PERLAS", "carved", .24, -3.05, 2.92), left=1., fat=.006), painted(("#8a6a2a", "DESDE 1920", "carved", .2, 3.1, 2.92), left=1., fat=.005)],
    hung=[put(letters, "CASA NÁCAR", .38, 0, 7.5, "carved", "gold", side="#8a6a2a", run=0, fine=.07, deep=.05, off=-.03),
          *[put(shells.pearls, (a, .35, 6.35), (b, .35, 6.35), .55, 8) for a, b in ((-3.97, -1.87), (-1.27, 1.27), (1.87, 3.97))]],
    rearlow=[(-3.4, .05, backdoor(1.0, 2.15, NAVY, "flush")), (-.6, 1.3, rearwindow(1.1, 1.2, "white")), (2.9, 1.3, rearwindow(1.1, 1.2, "white"))],
    rearhigh=[(x, 4.6, Window(1.05, 1.7, "sash", panes=(1, 1), case="band", trim="white", sash="white", room="blind")) for x in (-2.95, 0, 2.95)],
    reargable=[(0, 8.3, vent(.9, .8, "white", "white"))],
    rearthings=[backs.grime(.25), backs.steps(-3.4, 1.5), backs.cooler(1.2, 2.9), backs.meter(-4.3), backs.pipes(4.25, 0, 7.6, ()),
                lambda m, h: prop(m, "floodlight", -2.3, -.2, 3.3, 180, light=True),
                put(shells.heap, 2.75), yards.bench(-.55, 1.7, tint="#c9b79a"), put(goods.basket, .62, -.34, 0, .25, .3, "#8f9298"),
                put(goods.basket, 1.12, -.42, 0, .22, .26, "#a19d92"), lambda m, h: goods.pots(m, -2.3, -.26, 1, .5, ("snake",), .9, 0)],
    endlow=[(-4.6, 1.3, rearwindow(1.1, 1.4, "white")), (2.2, 1.3, rearwindow(1.1, 1.4, "white"))],
    endhigh=[(x, 4.45, Window(1.15, 2.0, **TALL, room=room, extra=head())) for x, room in ((-4.6, "blind"), (-1.2, "drapes"), (2.2, "drapes"))],
    endmarks=[pilasters((-4.2, -.5, 2.9, 6.76), 0, 7.8, .44, .1, "white"), ends.at(-1.2, clipped, 0, -.34, 0, True),
              ends.advert(-1.2, 2.5, 2.9, 1.75, "#3a5479", ("#f0e6cf", "SE COMPRAN", "block", .25, .46), ("#e3c070", "PERLAS", "slab", .44, -.03),
                          ("#f0e6cf", "Y DIENTES DE ORO", "block", .2, -.58), left=.93, edge="#e3c070", age=.1),
              ends.at(3.55, lambda m: signs_more.notice(m, "no_parking", 0, 1.9, .36, "plate")), ends.weeds(-6.8, 3.4, .25)],
)

LOOKS = dict(caracola=CARACOLA, proximamente=PROXIMAMENTE, nacar=NACAR)
