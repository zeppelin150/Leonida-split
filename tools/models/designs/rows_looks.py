"""The houses of the rows, one dictionary each, in rows_looks1 to 8: their colours, their fronts, their shops, their backs. rows.py puts three of them side by
side and says which.

What a word means: body, trim, accent are the paints; inside the wall under the arcade, low its foot up to dado; skin what the walls are made of (upskin
upstairs); lowskin what that foot is made of; under what shows where render has come off (spall is block, spallbrick an older house); over what hangs over the
walk, sky its paint, beam that of its beams; tiles, tin what the roof wears; rearface where the back wall of the rooms stands, behind the height of the
kitchen's roof at the back and at that wall; endlow, endhigh, endmarks what the house shows where the row stops, belt the stretches of that wall which have a
moulding. Places run from the middle of the house.
"""
from types import SimpleNamespace

from . import rows_looks1, rows_looks2, rows_looks3, rows_looks4, rows_looks5, rows_looks6, rows_looks7, rows_looks8
from . import rows_halls
from .rows_house import BACK, DECK, FRONT
from .rows_tops import line_of

PLAIN = dict(body="cream", trim="white", accent="bottle", inside=None, low="grey", dado=.9, lowskin="stucco", skin="stucco", upskin=None, age=.5, ink="navy",
             paving="saltillo", pavetint=None, over="beams", sky="haint", beam="white", foot="coral", foottone=None,
             posts="white", brackets=None, rail=None, iron="black", shade="bottle", tiles="paletile", tin=None,
             face=FRONT, corner=0., back=None, roofto=None, tilework="white", porch=(), porchhow={}, arcade="arched", arcadehow={}, upper="flush", upperhow={}, front=(),
             eave=7., ridge=None, crown="eaves", crownhow={}, roof="flat", roofhow={}, roofmore=(), parapet=True,
             shop=(), shoptop=None, goods=(), hung=(),
             rearface=BACK, behind=(DECK, DECK), behindkind="deck", behindhow={}, rearlow=(), rearhigh=(), reargable=(), rearthings=(), reartone=None, under="spall",
             endlow=(), endhigh=(), endmarks=(), belt=((BACK, 9.),))

LOOKS = {name: look for file in (rows_looks1, rows_looks2, rows_looks3, rows_looks4, rows_looks5, rows_looks6, rows_looks7, rows_looks8) for name, look in file.LOOKS.items()}


def house(name, x0, x1, way):
    """One of them on its place in a row."""
    h = SimpleNamespace(**{**PLAIN, **LOOKS[name], "name": name, "x0": x0, "x1": x1, "way": way})
    h.mid, h.half, h.w = (x0 + x1) / 2, (x1 - x0) / 2, x1 - x0
    for word, other in (("upskin", h.skin), ("inside", h.body), ("brackets", h.trim), ("rail", h.trim), ("back", h.face), ("roofto", h.back or h.face)):
        if getattr(h, word) is None:
            setattr(h, word, other)
    h.line, h.reach = line_of(h), {}          # reach: how far the walls to its neighbours go, by side; rows.py knows
    over = {"hipped": .08, "folded": h.roof == "folded" and h.way and rows_halls.lift(h)}.get(h.roof)
    h.ending = [(h.rearface, h.eave + over), (h.back, h.eave + over)] if over else h.line          # the same at an open end of the row
    return h
