"""Six streets of Isla Rosa, each shut in a hurry with what was nearest. Everything that a man can hide behind, and the gap that he can run through, is
where the plan has it: the big thing from -5 to -.75, the gap to .3, then knee-high things, then a shoulder of concrete on the right.

      the big thing                                   right of the gap                      said to whom it may concern    colours
 01   a taxi, burnt out, one wing still yellow         a brown sofa to keep watch from       NO PASE, on a front door       rust, mustard, teal
 02   the juice man's cart, tipped on its side         a fridge, a washing machine           HOY NO HAY PASO                candy stripes, mint
 03   three cable drums, a word painted on each        desks out of the school               NO / HAY / PASO                raw wood, red
 04   a mixer and the wall it was meant for            cement gone hard in its sacks         PERDONE LAS MOLESTIAS          grey, orange
 05   a skiff on her side with nets over her           fish boxes full of sand, traps        ALTO                           blue, coral
 06   the school of motoring's car, upside down,       a bus bench that sells insurance      the bench does                 pale green, ochre
      with a lamp post across it
"""
from shop.order import model

from . import barricades_car, barricades_cart, barricades_drums, barricades_flip, barricades_mixer, barricades_skiff

KINDS = (barricades_car, barricades_cart, barricades_drums, barricades_mixer, barricades_skiff, barricades_flip)


@model("sol_barricade_{:02d}", range(1, 7), dirt=.9)
def barricade(m, k):
    """One of the six."""
    KINDS[k - 1].street(m)
