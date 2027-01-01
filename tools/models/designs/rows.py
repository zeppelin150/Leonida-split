"""The rows of Islas del Sol: three trading houses shoulder to shoulder over one arcade, no two alike, built a century apart and owned by different people.

Twenty-four houses, each from a dictionary in rows_looks1 to 8. From left to right, as one sees them from the street:

    row  shop, name                          body, trim, accent                  what one knows it by from the far side of the square
    01   ship's chandler EFECTOS NAVALES     ochre, chalk, oxblood               stepped gable of 1798, an anchor on the hoist, the scar of a house that is gone
         pawnshop MONTE DE PIEDAD            stone, white, bottle and gold       columns in pairs, a balustrade with arms, three golden balls
         fishing tackle EL ANZUELO           turquoise boards, white, coral      tin roof on posts over the walk, a dorado on the ridge
    02   bar LA GOTERA                       terracotta, cream, bottle           arches under a veranda, buckets where the roof lets the rain in, neon
         photographer RELÁMPAGO, 1962        white, turquoise tiles              a screen of pierced blocks beside a tower, legs in a V
         ice cream POLO SUR                  pink, white, aqua                   round gable with a clock, a cone as tall as a man, a penguin
    03   cinema LUNA, 1938                   butter, white, teal and red         a round corner, speed lines, a moon on the blade, letters on the marquee
         books and pens EL TINTERO           sky, white, brown                   five arches on columns, a closed balcony of timber, an inkwell, a lookout
         FERRETERÍA, burnt out               ash, grey, old red                  bare rafters against the sky, soot, boards, a chain, timber shores
    04   barber NAVAJA                       lemon, white, royal blue            two galleries under sawn lace, a giant razor, stairs up the end
         customs house ADUANA, 1821          rose, cream, bottle                 a bell over the roof, arms over the arch, a flag, trunks
         launderette BURBUJA, 1966           white, orange, teal                 concrete fins, soap bubbles, an open hall with machines, tanks
    05   furniture EL TRONO, closed          faded sea green, grey, rust         tin sheets before the old front, half of them gone, a throne on the roof
         cigars PUROS DON HUMO, 1866         deep blue, white, yellow            a neck gable, low arches on cut piers, a cigar across the front
         records ONDA                        white, seafoam, coral               a pylon with the name down it, portholes, a record on the roof
    06   HOTEL TRES CALAMARES                ivory, white, sea blue              a roof of slates with round windows, red letters on top, three squid
         grocer LA FE CIEGA                  barn red boards, white, mustard     a false front with an eye that is shut, a cock on it, posts of logs
         dentist DR. MUELAS                  mint, white, plum                   pointed striped arches, a loggia, a green roof with a tooth on it
    07   cafeteria ÓRBITA                    peach, white, jade and orange       a folded roof, a window that leans out, a planet, an open bar
         dance hall TROMPO                   lilac, navy, yellow                 half a sun of coloured glass in a stepped top, a spinning top
         shoemaker TACÓN Y SUELA, 1834       sand, white, sage                   one wide arch and one narrow, a chimney on the gable, a giant boot
    08   bakery CARACOLA                     pistachio, white, chocolate         a bun in a round gable, twisted columns, an oven through the end wall
         a hole with money in it             bare blocks, blue board, orange     scaffolding, nets, a bathtub on a hoist, an opening put off three times
         pearls CASA NÁCAR                   grey blue, white, navy and brass    four columns as tall as the house, an oyster in the pediment

The walk under the arcade is open from one end to the other. Each house keeps the width that the stand-in gives it.
"""
from shop.order import model
from shop.solids import box, rod

from . import rows_backs, rows_tops
from .rows_arcades import arcade
from .rows_fronts import upper
from .rows_house import WALK, endwall, flank, footing, last, party, pavement, reaching, street
from .rows_looks import house
from .rows_trades import shop

FIRST = {1: -5.6, 2: -3.92, 3: -5.6, 4: -4.76, 5: -3.92, 6: -5.6, 7: -5.6, 8: -4.76}          # where the last two houses of a row meet, as in the stand-ins; the first two at 5.04
ROWS = {1: ("chandler", "pawnbank", "tackle"), 2: ("gotera", "relampago", "polosur"), 3: ("cineluna", "tintero", "ferreteria"),
        4: ("barberia", "aduana", "burbuja"), 5: ("poltrona", "humo", "onda"), 6: ("hotel", "colmado", "muelas"),
        7: ("orbita", "trompo", "tacon"), 8: ("caracola", "proximamente", "nacar")}          # from left to right, as one sees them from the street
LEANS = {1: ("tackle", -.8), 2: ("gotera", -.7), 3: ("ferreteria", -.7), 4: ("barberia", -.6), 5: ("humo", .7), 6: ("colmado", .8), 7: ("tacon", -.7), 8: ("caracola", -.6)}


def build(m, n):
    """The three houses of a row, the one at the world's -x end first, then what they share: the pavement, the walls between them and the pipes at their seams."""
    xs = -14., FIRST[n], 5.04, 14.
    houses = [house(name, xs[k], xs[k + 1], k - 1) for k, name in enumerate(ROWS[n][::-1])]
    for right, left in zip(houses, houses[1:]):
        right.reach[1] = left.reach[-1] = reaching(left, right)
    pavement(m, houses)
    for h in houses:
        with m.at(h.mid), leaning(m, h, LEANS.get(n)):
            stand(m, h)
    for right, left in zip(houses, houses[1:]):
        party(m, right.x1, left, right)
        seam(m, right, left)


def leaning(m, h, lean):
    """One house in a row may have gone down a little on one side: it leans on its neighbour."""
    return m.at(lean=lean[1] if lean and lean[0] == h.name else 0)


def stand(m, h):
    """One house, drawn about its own middle."""
    m.under = h.under
    footing(m, h)
    arcade(m, h)
    shop(m, h)
    upper(m, h)
    rows_tops.crown(m, h)
    rows_tops.roof(m, h)
    rows_backs.back(m, h)
    with street(m, h.face):
        for what in h.hung:
            what(m, h)
    if h.way:
        endwall(m, h, h.endlow, h.endhigh)
        if h.parapet:
            last(m, h)
        with flank(m, h.way * h.half, h.way):
            for what in h.endmarks:
                what(m, h)


def seam(m, one, two):
    """The pipe that takes the rain of two roofs down where their fronts meet."""
    x, y, top = one.x1, max(one.face, two.face) + .06, min(one.line[-1][1], two.line[-1][1]) - .35
    box(m, "steel", (x - .13, y - .1, top - .05), (x + .13, y + .12, top + .22), bevel=.012, hide="k", tint="grey")
    rod(m, "steel", (x, y, WALK), (x, y, top), .05, 8, cut=2., tint="grey")
    for z in (WALK + .5, WALK + 2.2, top - .6):
        box(m, "steel", (x - .075, y - .06, z), (x + .075, y + .055, z + .035), bevel=0, tint="grey")


@model("sol_arcade_row_{:02d}", (1, 2, 3, 4, 5, 6, 7, 8), dirt=1.1)
def row(m, n):
    build(m, n)

