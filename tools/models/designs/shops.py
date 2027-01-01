"""The arcaded shops of Islas del Sol: the merchants' streets of the port. A shop under an arcade over the pavement, rooms above, each with its own story.

    no  shop               arcade                       above                                   top                                 colours                     what happened to it
    01  rum and spices     round arches, stout piers    flush, louvred shutters                 scrolled gable, clay tiles          butter, white, bottle       the oldest: render falling off coral stone
    02  straw hats, bags   chamfered timber posts       iron-railed gallery, lapped boards      two tiers of tin                    sky, white, coral           repainted every spring, salt gets it anyway
    03  watches, jewels    cut keystones, big blocks    flush, gabled windows between piers     parapet, urns, a stopped clock      cream stone, navy, gold     smart and clean, and barred at the back
    04  a bar              turned posts                 deep gallery, louvred blinds            big hip of rusty red sheets         coral, cream, teal          the most lived in
    05  a pharmacy         cast-iron columns, awnings   flush, boxes of geraniums               stepped gable, white slab roof      seafoam, white, green       scrubbed, but the iron weeps
    06  a tailor           round arches, one narrower   flush, with a round room on the corner  slate hip, a pointed tin spire      lilac, white, navy, gold    a good address with bad drains
    07  a cafe             slim columns in pairs        rooms set back behind a terrace         tiled hip, a baker's chimney        peach, white, bottle        the passion fruit has the upper hand
    08  a dive shop        one wide arch, one narrow    half flush, half a gallery              boat-shed gable of boards           sea green, royal, yellow    salt in everything
    09  lottery, phones    bare concrete posts          a gallery closed in bay by bay          parapet, a room never finished      yellow, turquoise, royal    the old front came down in a storm, then the money ran out
    10  linen, perfume     five arches, single columns  tall doors on small iron balconies      balustrade round a name stone       old rose, white, sage       kept by two sisters who never hurry

        the wall at +x                              the wall at -x                                the back
    01  a gate for barrels, RON painted upstairs    a loading door with its beam over a dead arch  a still, barrels, crates, a plank door
    02  a ladder, mats for sale by the metre        the hat and the sun, painted                  palm drying under a long tin roof
    03  blind arches, a clock painted in one        a sundial with a lamp of its own, coolers     bars, a camera, nothing to see
    04  a marlin as long as the wall                the ghost of the house next door              the kitchen's duct, kegs
    05  a louvred sleeping porch, tiles for syrup   herbs in tins on shelves                      a cistern, a sun of bottles set in mortar
    06  a second shop window, a tailor's tape       a side door, suits painted upstairs           the workroom's wall of glass, two dummies gone to seed
    07  the baker's chimney, his wood               a window that sells coffee, a cup above it    a striped awning over the kitchen door, sacks
    08  the sea down to its floor, portholes        two kayaks                                    a sliding door for boats, how high three floods came, a shower
    09  the red door to the flats, letterboxes      bare blocks with a lottery on them            a slab balcony that somebody added, and pigeons above it
    10  a closed balcony, a saint in a niche        jasmine up to the eave, jasmine water below   sheets, more jasmine round the door

The parts: shops_looks says what each is made of. shops_shell draws walls, shops_openings their windows, shops_front the arcades,
shops_upper the rooms above, shops_crowns gables, parapets and roofs. shops_trade and shops_trade2 are the shops themselves, shops_goods
and shops_wares what they sell, shops_signs what they write on their walls. shops_back and shops_back2 hold sides, backs and painted walls, shops_lanes what stands beside the
houses, shops_yard what only one trade would leave about, shops_ends the larger things on sides and backs, shops_life who lives in them. shops_thrift then sees to
it that each is made of as few stuffs as will do, and leaves out the faces that nobody can see.
"""
from types import SimpleNamespace

from shop.order import model

from . import shops_back, shops_back2, shops_trade, shops_trade2
from .shops_crowns import crown
from .shops_front import arcade
from .shops_looks import look_of
from .shops_shell import DECK, EAVE, body, footing, strings, strips
from .shops_thrift import thrift
from .shops_upper import upper

TRADES, BACKS = {**shops_trade.TRADES, **shops_trade2.TRADES}, {**shops_back.BACKS, **shops_back2.BACKS}


def build(m, n):
    look = SimpleNamespace(**look_of(n))
    m.under = look.under          # what shows where the render has gone: bricks in the old houses, blocks in the others
    footing(m, look)
    body(m, look)
    arcade(m, look)
    TRADES[look.trade](m, look)
    upper(m, look)
    if look.string:
        strings(m, look, y=look.string)
    if look.strips:
        strips(m, look, DECK + .1, EAVE, look.strips)
    if look.upskin == "boards":
        strips(m, look, DECK, EAVE, look.back, .1, .026, stuff="gloss")
    crown(m, look)
    BACKS[look.trade](m, look)
    thrift(m, look)


@model("sol_arcade_shop_{:02d}", (1, 2, 4, 6, 7, 8), dirt=1.1)
def shop(m, n):
    """A shop that salt and people have been at for a while."""
    build(m, n)


@model("sol_arcade_shop_{:02d}", (3, 5, 10), dirt=.7)
def smart(m, n):
    """One that somebody washes down."""
    build(m, n)


@model("sol_arcade_shop_{:02d}", (9,), dirt=1.5)
def poor(m, n):
    """One that nobody has time for."""
    build(m, n)
