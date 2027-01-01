"""The ring of water round Hacienda Tapia: walls, stairs, two channels to the sea with their grates, the bridge and the gatehouse.

Every edge, level and opening is where kit_manor.py has it, because sharks swim in here and guards walk beside it. The south channel is the north one
turned half round. Sizes come from the map's own numbers: 62 x 50 inside, 82 x 70 outside, channels eight metres wide at x = 40 and -40.
"""
from shop.order import model

from . import tapia_moat_bridge as bridge
from . import tapia_moat_gate as gate
from . import tapia_moat_life as life
from . import tapia_moat_sluice as sluice
from .tapia_moat_wall import LEFT, RIGHT, STOP, Leg, kits, stairs

IX, IY, OX, OY, AT, GAP, FAR = 62., 50., 82., 70., 40., 4., 116.


def legs():
    """All the walls, the water always on the right hand."""
    i, o = (LEFT, LEFT), (RIGHT, RIGHT)
    inner = [Leg((-IX, -IY), (IX, -IY), i), Leg((IX, -IY), (IX, IY), i, [(IY - 4.2, IY + 4.2)], box=True), Leg((IX, IY), (-IX, IY), i, box=True), Leg((-IX, IY), (-IX, -IY), i, [(40.8, 43.)], stair=(43., 58.))]
    west = Leg((-OX, -OY), (-OX, OY), o, [(112., 114.2)], stair=(97., 112.))
    outer = [west, Leg((-OX, OY), (AT - GAP, OY), (RIGHT, LEFT)), Leg((AT + GAP, OY), (OX, OY), (LEFT, RIGHT)), Leg((OX, OY), (OX, -OY), o, [(OY - 4.2, OY + 4.2)]),
             Leg((OX, -OY), (GAP - AT, -OY), (RIGHT, LEFT)), Leg((-AT - GAP, -OY), (-OX, -OY), (LEFT, RIGHT))]
    look = dict(top=.3, low=-7.1)
    sides = [Leg((s * (AT - GAP), s * OY), (s * (AT - GAP), s * FAR), (LEFT, STOP), [(12., 15.6)], **look) for s in (1, -1)]
    sides += [Leg((s * (AT + GAP), s * FAR), (s * (AT + GAP), s * OY), (STOP, LEFT), [(30.4, 34.)], **look) for s in (1, -1)]
    return inner, outer, sides


@model("cayo_hacienda_moat_01", dirt=.9, ground=None)
def moat(m, n):
    stamps = kits()
    for part in legs():
        for leg in part:
            leg.draw(m, stamps)
    with m.along((-IX, IY), (-IX, -IY)), m.at(43., 0, 0):
        stairs(m)
    with m.along((-OX, -OY), (-OX, OY)), m.at(112., 0, 0, mirror=True):
        stairs(m)
    bridge.bridge(m)
    gate.gatehouse(m)
    for at, turn in ((AT, 0), (-AT, 180)):
        with m.at(at, 0, 0, turn=turn):
            sluice.channel(m, turn == 0)
    life.things(m)
