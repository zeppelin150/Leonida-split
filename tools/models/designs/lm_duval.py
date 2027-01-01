"""Three famous fronts on the main street of Cayo Hueso, all in one block and no two alike.

                    Soggy Joe's                         The Stranded                          Instituto San Marcos
shape               one tall storey on a corner,        a tall arched centre under a low      two storeys: an open hall of five arches,
                    open to both streets                gable, lower wings, a deep canopy     a balcony across the front, a swept gable
walls               white brick between red piers,      white plaster with sky blue and       cream render, ochre feet, thin lines
                    a black foot                        turquoise fields                      of dark red
letters             oxblood paint with red neon bent    plum channel letters standing on      dark red letters raised on a bow over the
                    along it, green on dirty canvas     the canopy, black ones on a board     cornice, dates cut beside the window
top                 a black band, white urns, a mast    a pediment with turned finials,       two scrolls about a coat of arms, lidded
                    with two boards, coolers            tin over the long house behind        urns, a lamp, tiles over the hall
wear                canvas gone grey, rust from the     paint rubbed off everything one       clean and looked after, streaked below
                    stays, a yard nobody tidies         can reach, bulbs that are dead        the ledges, a back nobody is shown
on the pavement     paper boxes, a palm, lamp posts     a ticket booth, poster cases          plaques, a flag, a board with tonight's
                                                                                              recital
behind              kitchen yard: kegs, gas, bins       scene door, iron stair, an old        a walled court, outside stair, cistern
                                                        advertisement on the bare side
"""
from shop.order import model

from . import lm_duval_inst as inst
from . import lm_duval_joe as joe
from .lm_duval_inst_court import court
from .lm_duval_inst_crown import crown
from .lm_duval_inst_house import house as long_house
from .lm_duval_inst_loggia import loggia
from .lm_duval_inst_stair import stair_hall
from .lm_duval_inst_street import street as school_street
from .lm_duval_inst_upper import upper
from .lm_duval_joe_awning import awning
from .lm_duval_joe_hall import hall
from .lm_duval_joe_street import street
from .lm_duval_joe_yard import roof, yard
from .lm_duval_strand import FACE, front
from .lm_duval_strand_arch import arch
from .lm_duval_strand_canopy import canopy
from .lm_duval_strand_door import lobby
from .lm_duval_strand_house import house
from .lm_duval_strand_shop import shop
from .lm_duval_strand_yard import yard as backyard


@model("cayo_soggy_joe_s", dirt=.5, soil=.5)
def soggy_joes(m, n):
    """Open since noon, whichever noon that was: everything folded back, every lamp on, and the floor never quite dry."""
    m.under = "spallbrick"
    joe.outside(m)
    joe.pavement(m)
    with m.along((joe.SIDE, joe.FRONT), (joe.WEST, joe.FRONT)):
        awning(m)
    hall(m)
    roof(m)
    yard(m)
    street(m)


@model("cayo_the_stranded", dirt=.45, soil=.45)
def the_stranded(m, n):
    """The pictures stopped in the eighties. What is sold here now is towels, sun cream and umbrellas, under the best ceiling in town."""
    m.under = "spallbrick"
    with m.at(0, FACE, 0, turn=180):
        front(m)
        arch(m)
        canopy(m)
        lobby(m)
        shop(m)
    house(m)
    backyard(m)


@model("cayo_instituto_san_marcos", dirt=.34, soil=.4)
def instituto(m, n):
    """A school, a theatre and a place to be read to, built with what cigar makers could spare. The door is open and somebody is practising the same four bars."""
    m.under = "spallbrick"
    with m.at(0, inst.FACE, 0, turn=180):
        inst.front(m)
        upper(m)
        crown(m)
        loggia(m)
        stair_hall(m)
        school_street(m)
    long_house(m)
    court(m)
