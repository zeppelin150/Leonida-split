"""What each arcaded shop is made of: one dictionary a design, over what they have in common. See shops.py for the table in words.

sides, rear and front say which windows and doors stand where: on the long walls as (world y, height, unit), at 1 for the wall at +x and -1 for the other, each
with a list for the ground floor and one for the rooms above; in front x runs from 0 at the left to 10, behind it is world x.
"""
import math

import numpy as np

from parts.doors import Arch, Door
from parts.shopfront import Opening
from parts.windows import Window
from shop.outline import circle

from . import shops_life as life
from .shops_back import bars, time_ad
from .shops_ends import Porthole, corner_shop, sleeping, workroom
from .shops_goods import ventanita
from .shops_openings import Boarded, French, Slatted, bare, blind, both, boxed, closed, framing, gates, head, jalousie, louvred, planted, sash, walled
from .shops_shell import DECK, FRONT, Fallen, aloft, den, sealed
from .shops_signs import art, letters, onwall
from .shops_yard import saint

# lampsat: where lamps hang under the arcade. One of them should be more than 2.2 m from the strip lights in the shop windows, which lie round x = 2.3 and -2.3:
# what glows closer together than that gives one light after dark, which would then hang behind the wall and leave it black.
# sheds: how much of its render a house has lost beside what its age would bring, none where somebody has it mended at once. sound: nothing off the front.
BASE = dict(
    body="butter", ground=None, trim="white", shut="bottle", low="tan", inner="chalk", inside="chalk", ink="oxblood", iron="bottle", brackets="white", rail="white", roof=None, tin="silver", damp=None,
    skin="stucco", upskin=None, age=.5, dado=0., foot="coral", foottone=None, peak=0., groundage=None, reach={1: FRONT, -1: FRONT}, back=5., string=FRONT, strips=FRONT,
    skip=(), raw=(), sound=False, sheds=1., scars=(), keep=(), under="spallbrick", tiles=None, arcade="round", arcadehow={}, over="beams", sky="haint", beam=None, paving="saltillo", pavetint=None, kerb="stone", lamps="lantern", lampsat=(0.,), posts="chalk",
    life=None, upper="flush", upperhow={}, deck="grey", edge="white", crown="scroll", crownhow={}, onroof=("vent", "dish"), sides={1: ((), ()), -1: ((), ())}, rear=((), ()), front=())


BUTTER = "#ead9a9"          # the paint of that name goes mustard where the sun doesn't reach


def three(unit, ys=(-5.1, -1.2, 2.9), z=4.85):
    return [(y, z, u) for y, u in zip(ys, unit)]


# the designs ---------------------------------------------------------------------------------------------------------

def rum():
    a, b, c = (louvred(1.05) for _ in range(3))
    return dict(
        trade="bodega", body=BUTTER, damp="rising", peak=1.7, crown="scroll", onroof=("vent", "vent"),
        sides={1: ([(-3.3, 1.5, sash(.85, .85, (1, 1), extra=bars())), (.5, 0., Arch(2., 2.6, 1.6, "stucco", BUTTER, .16, (.2, .035, "stone", "white"), 16, gates())), (3.47, 0., Fallen(2.2, 1.35, BUTTER))], [(-5.2, 4.85, bare()), (5.2, 4.85, closed())]),
               -1: ([(-1.1, 0., Arch(2.1, 2.75, 1.75, "stucco", BUTTER, .15, (.2, .035, "stone", "white"), 16, walled())), (1.05, 0., Fallen(1.8, 1.05, BUTTER))],
                    [(-4.9, 4.85, Boarded()), (-1.1, 4.2, Door(1.25, 2.1, "plank", "bottle", double=True, step=False, knob=None, case="band", wide=.14, hood=None, trim="white", extra=aloft)), (4.4, 4.85, bare())])},
        rear=([(-2.4, .1, Door(.95, 2.1, "plank", "bottle")), (1.4, 1.2, sash(.9, 1.1, (1, 1)))], [(-3.2, 4.85, bare(.9, 1.5)), (0., 4.85, Boarded(.9, 1.5)), (3.2, 4.85, Boarded(.9, 1.5))]),
        front=[(1.81, 4.85, a), (5, 4.85, b), (8.19, 4.85, c)])


def hats():
    shut = lambda: Slatted(1.3, 2.3, "coral", leaves=2, pitch=.135, extra=framing("white"))
    return dict(
        trade="straw", sheds=.7, damp="clean", life=life.plaiters, body="sky", ground="white", groundage=.22, shut="coral", low="sky", dado=.85, upskin="boards", skin="stucco", iron="white", brackets="white", age=.45, reach={1: 5., -1: 5.}, string=None, strips=None,
        arcade="timber", arcadehow=dict(drop=.24), over="beams", beam="white", sky="haint", paving="brickfloor", lamps="tin", lampsat=(-2.9, 0., 2.9),
        upper="gallery", deck="grey", edge="white", crown="bullnose", crownhow=dict(sheet=1.05), roof="#aeb4b1", onroof=("vent", "vent", "patch"),
        sides={-1: ([(-5.3, 1.05, sash())], three((boxed(), boxed(shutters="louvre", shade="coral", pitch=.09), boxed()), (-5., -1.6, 2.4))),
               1: ([(-4.4, 1.05, sash())], three((boxed(), boxed(), boxed(shutters="louvre", shade="coral", pitch=.09)), (-5., -1.6, 2.4)))},
        rear=([(2.6, .1, Door(.95, 2.1, "panel", "coral")), (.5, 1.2, sash(1.2, 1.1))], [(-3.2, 4.85, boxed()), (.3, 5.3, boxed(.6, .7)), (3.1, 4.85, boxed())]),
        front=[(2.05, 3.94, shut()), (5, 3.94, Door(1.3, 2.3, "glass", "coral", double=True, step=False, knob=None, ajar=66., case="none", hood=None, trim="white", extra=both(framing("white"), den("lamp")))), (7.95, 3.94, shut())])


def jewels():
    tall = lambda: Window(1.1, 1.68, "casement", (1, 2), trim="#dcd6c4", sash="navy", case="band", wide=.15, hood=None, room="work", extra=head("peak", "#dcd6c4"))
    return dict(
        trade="jewels", sheds=0., damp="clean", life=life.flags, body="cream", trim="#dcd6c4", shut="navy", ink="navy", inner="cream", inside="cream", low="stone", age=.22, dado=0., foot="ashlar",
        arcade="rusticated", over="plaster", sky="white", paving="checker", lamps="lantern", lampsat=(-4.15, 4.15), crown="attic", onroof=("condenser", "hatch", "vent"), upperhow=dict(piers=(3.45, 6.55)),
        sides={1: ([(y, 0., Arch(2.25, 2.95, 1.825, "stucco", "cream", .1, (.2, .035, "stone", "#dcd6c4"), 16, f)) for y, f in ((-4.35, blind("cream", sash(1., 1.5, extra=bars()))), (-.9, blind("cream")), (2.55, blind("cream", paint=time_ad)))],
                   three((closed(1., 1.8, "navy"), bare(1., 1.8), bare(1., 1.8)), (-4.35, -.9, 2.55))),
               -1: ([(-4.6, 1.1, sash(1., 1.5, extra=bars()))], [(-4.6, 4.85, bare(1., 1.8)), (4.6, 4.85, closed(1., 1.8, "navy"))])},
        rear=([(-.4, .1, Door(1., 2.1, "flush", "navy")), (2.9, 1.3, sash(1., 1., extra=bars()))], [(-3.2, 4.85, bare(.95, 1.6)), (0., 4.85, bare(.95, 1.6)), (3.2, 4.85, closed(.95, 1.6, "navy"))]),
        front=[(1.9, 4.68, tall()), (5, 4.68, tall()), (8.1, 4.68, tall())])


def marlin():
    shut = lambda: Slatted(1.3, 2.3, "teal", leaves=2, pitch=.125)
    return dict(
        trade="bar", under="spall", life=life.late, body="cream", ground="coral", shut="teal", low="oxblood", dado=.95, brackets="teal", rail="cream", trim="cream", age=.85, reach={1: 5., -1: 5.}, string=None, strips=None, inner="coral",
        arcade="timber", arcadehow=dict(style="turned", wide=.18, kind="scroll", reach=.5), over="boards", sky="aqua", paving="terracotta", lamps="fan", lampsat=(-2.5, 2.5),
        upper="gallery", upperhow=dict(style="turned", rail="splat", top=6.66, blinds=(0, 3), frieze=True), deck="brown", edge="teal",
        crown="hip", crownhow=dict(y1=FRONT - .1, rise=2.1, over=.5, sheet=1.), roof="#a5714f", onroof=("stack", "patch", "patch", "dish"),
        sides={1: ((), three((closed(.95, 1.5, "teal"), bare(.95, 1.5, panes=(1, 2)), closed(.95, 1.5, "teal")), (-5., -1.6, 2.4))),
               -1: ((), [(-5.4, 4.85, bare(.95, 1.5, panes=(1, 2))), (3.9, 4.85, Boarded(.95, 1.5, "teal"))])}, scars=[(-1, -3.9, 2.4)],
        rear=([(-3.1, .1, Door(.95, 2.1, "screen", "teal", extra=den("kitchen"))), (.2, 1.3, Window(1.1, .9, "jalousie", trim="white", case="band", wide=.1, hood=None))],
              [(-3.2, 4.85, bare(.9, 1.4, panes=(1, 2))), (.4, 5.4, bare(.6, .6, style="sash", panes=(1, 1))), (3.1, 4.85, Boarded(.9, 1.4, "teal"))]),
        front=[(1.9, 3.94, shut()), (5, 3.94, Door(1.3, 2.3, "panel", "teal", double=True, step=False, knob=None, ajar=62., case="band", hood=None, trim="cream", extra=den("sill"))), (8.1, 3.94, shut())])


def pharmacy():
    tall = lambda: louvred(1.05, 1.95, "green", extra=planted("white"))
    return dict(
        trade="pharmacy", sound=True, sheds=.45, damp="clean", body="seafoam", shut="green", iron="bottle", ink="bottle", low="white", age=.35, peak=1.75, foot="concrete",
        arcade="iron", over="boards", sky="white", paving="tiles", pavetint="#d9dccf", lamps="tube", lampsat=(0.,), crown="steps", roof="#e4e1d4", onroof=("vent",),
        sides={1: ([(-4., 1.15, sash(.9, 1.3)), (-1.5, 1.15, sash(.9, 1.3))], [(-2., 5.02, Opening(6.3, 1.5, sleeping)), (4.2, 4.85, closed(1., 1.8, "green"))]),
               -1: ([(-5., 1.15, sash(.9, 1.3)), (.6, 1.15, sash(.9, 1.3))], three((bare(1., 1.8), closed(1., 1.8, "green"), closed(1., 1.8, "green"))))},
        rear=([(3.2, .1, Door(.95, 2.1, "panel", "green")), (-.2, 1.25, sash(1.3, 1.1))], [(-3.2, 4.85, closed(.9, 1.6, "green")), (0., 4.85, bare(.9, 1.6)), (3.2, 4.85, bare(.9, 1.6))]),
        front=[(1.9, 4.92, tall()), (5, 4.92, tall()), (8.1, 4.92, tall())])


def tailoring():
    hooded = lambda: louvred(1.05, 1.64, "navy", extra=head("peak"))
    bay = lambda: Window(.94, 1.8, "sash", (2, 2), "white", case="band", wide=.1, hood=None, room="work")
    return dict(
        trade="tailor", damp="rising", body="#c9bcd6", shut="navy", ink="navy", age=.4, foot="ashlar", arcadehow=dict(shares=(.62, 1, 1), spring=2.15, rise=1.05), paving="paving", lamps="lantern", lampsat=(-2.9, 0.),
        upper="turret", bay={7: bay(), 0: bay(), 1: bay(), 2: None, 6: None}, tin="#59636c", crown="notched", roof="#66707a", onroof=("vent", "vent"), reach={1: 4.75, -1: FRONT}, skip=((1, 1),),
        sides={1: ([(-3.6, 1.75, sash(.8, .8, (1, 1), extra=bars())), (1.75, .1, Opening(2.7, 2.45, corner_shop))], [(-4.9, 4.85, closed(1., 1.75, "navy")), (-1.3, 4.85, bare(1., 1.75)), (2.2, 4.85, louvred(1., 1.75, "navy"))]),
               -1: ([(.5, .1, Door(.9, 2.1, "plank", "navy"))], [(-5., 4.85, closed(1., 1.75, "navy")), (5., 4.85, bare(1., 1.75))])},
        rear=([(-2.8, .1, Door(.95, 2.1, "panel", "navy", transom=.42, extra=sealed)), (1.9, 1.2, sash(1.3, 1.1))], [(-3.5, 4.85, bare(.9, 1.55)), (1.2, 4.72, Opening(4.7, 1.72, workroom))]),
        front=[(5.1, 4.85, hooded()), (8.25, 4.85, hooded())])


def coffee():
    tall = lambda: French(1.15, 2.35, trim="white", wide=.12)
    return dict(
        trade="cafe", damp="rising", body="peach", shut="bottle", ink="oxblood", inner="cream", age=.5, arcade="paired", lamps="tin", lampsat=(-3.1, 0., 3.1), over="beams", beam="bottle", sky="cream", paving="saltillo",
        upper="garden", back=4.6, reach={1: 4.6, -1: 4.6}, strips=4.6, tiles="terracotta", tilestint=None, crown="hip", crownhow=dict(rise=1.75, over=.42, finish="paletile", row=6.3, y1=4.6, pitch=.36), onroof=("vent", "vent"),
        sides={-1: ([(-5.3, 1.1, sash()), (2.35, 1.08, Opening(1.5, 1.12, ventanita))], three((closed(), louvred(), closed()), (-5.2, -2., 1.6))), 1: ([(-4.6, 1.05, sash()), (-.2, 1.05, sash())], three((Boarded(), Boarded(), bare()), (-5.2, -2.2, 1.)))},
        rear=([(1.9, .1, Door(.95, 2.1, "screen", "bottle", extra=den("kitchen"))), (-.6, 1.25, sash(1.2, 1.))], [(-3.2, 4.85, Boarded(.9, 1.5)), (0.2, 4.85, bare(.9, 1.5)), (3.2, 5.2, bare(.7, .8, style="sash"))]),
        front=[(1.9, 3.98, tall()), (5, 3.98, tall()), (8.1, 3.98, tall())])


def diving():
    return dict(
        trade="dives", sound=True, under="spall", life=life.salt, body="#8ec9c1", shut="royal", ink="royal", inner="white", trim="white", age=.75, arcadehow=dict(shares=(2.1, 1), spring=2.3, rise=1.15), over="boards", sky="white", paving="concrete", pavetint="#b5b0a4", lamps="tin", lampsat=(-3.7, .3),
        upper="halved", back=5., reach={1: FRONT, -1: 5.}, skip=((-1, 1),), deck="grey", edge="yellow", rail="white", boards="yellow", crown="boards", peak=2.15, roof="#a9b3b0", onroof=("turbine", "patch", "vent"), mural=diver,
        sides={1: ((), [(y, 5.15, Porthole(.46, "#8ec9c1", "royal", room)) for y, room in ((-5.2, "home"), (-2.1, "work"), (1., "home"), (4.1, "home"))]), -1: ([(-4.9, 1.1, sash())], three((bare(1., 1.6, panes=(1, 2)), Boarded(1., 1.6, "royal"), bare(1., 1.6, panes=(1, 2))), (-5., -1.6, 2.4)))},
        rear=([(1.6, .1, Door(.95, 2.1, "flush", "royal"))], [(-3.2, 4.85, bare(.9, 1.5, panes=(1, 2))), (0., 4.85, Boarded(.9, 1.5, "royal")), (3.2, 4.85, bare(.9, 1.5, panes=(1, 2)))]),
        front=[(1.45, 4.85, louvred(1., 1.6, "royal", panes=(1, 2))), (6.3, 3.94, Door(1.3, 2.3, "glass", "royal", double=True, step=False, knob=None, case="band", hood=None, trim="white", extra=aloft)), (8.6, 4.85, bare(1., 1.5, panes=(1, 2)))])


def diver(m):
    """The name over the arch, and as large as a cartwheel the sea with a manatee and her calf in it, which somebody's nephew painted."""
    letters(m, "DOS TANQUES", .42, 2.5, 4.34, "heavy", "royal", "#16304f", fine=.03)
    x, z = 3.76, 5.9
    bubbles = [[circle(r, 9, x + a, z + b)] for r, a, b in ((.05, -.82, .5), (.035, -.74, .64), (.06, -.62, .78), (.04, .62, -.3), (.03, .7, -.2))]
    below = lambda wide: [[np.array([(x + .99 * math.cos(a), z + .99 * math.sin(a)) for a in np.linspace(1.5 * math.pi - wide, 1.5 * math.pi + wide, 11)])]]
    dark = {k: "#56646f" for k in ("grey", "slate", "silver", "black")}          # the shade along their backs: the same beast once more, a hand's breadth higher
    onwall(m, [("white", [[circle(1.09, 30, x, z)]]), ("#3d8fa9", [[circle(1.02, 30, x, z)]]), ("#2f7392", below(1.02)), ("sand", below(.62)),
               *art("manatee", x + .05, z + .33, 1.68, dark), *art("manatee", x + .03, z + .27, 1.64), *art("manatee", x - .04, z - .36, .9, dark), *art("manatee", x - .06, z - .4, .87), ("white", bubbles)], .95, 1.7, swing=.06, base=4)


def luck():
    return dict(
        trade="phones", under="spall", raw=(0, -1), life=life.lodgers, body="#d9c384", ground="#e0cd95", trim="chalk", shut="royal", ink="royal", low="royal", dado=.85, inner="turquoise", age=.95, foot="cinder", back=5., reach={1: 5., -1: 5.}, string=None, strips=None,
        arcade="concrete", over="plaster", sky="chalk", paving="concrete", pavetint="#a8a499", lamps="tube", lampsat=(-2.4, 2.4), posts="#b9b5a6", upper="closed", deck="grey", edge="chalk", iron="white", crown="unfinished", onroof=("tank", "dish", "dish", "condenser"),
        sides={1: ([(-2.2, .1, Door(.95, 2.1, "flush", "red", step=False, case="band", hood=None, trim="chalk", extra=sealed))], [(-5., 4.85, jalousie(1., 1.4, case="band")), (1.5, 4.85, closed(.95, 1.4, "turquoise"))]),
               -1: ([(-5., 1.2, sash(.9, 1.1, (1, 1)))], three((closed(.95, 1.4, "turquoise"), bare(.95, 1.4, panes=(1, 2)), closed(.95, 1.4, "red")), (-5., -1.9, 2.2)))},
        rear=([(-1.9, .1, Door(.9, 2.1, "flush", "red")), (2., 1.25, sash(1., 1., (1, 1)))], [(-2.5, 3.96, Door(.85, 2.05, "flush", "turquoise", step=False, case="band", hood=None, trim="chalk", extra=aloft)), (-1., 4.85, bare(.9, 1.4, panes=(1, 2))), (2., 5.2, bare(.7, .8, style="sash", panes=(1, 1))), (3.9, 4.85, closed(.9, 1.4, "turquoise"))]),
        front=[(8.5, 3.94, Door(.95, 2.1, "panel", "royal", step=False, ajar=58., case="band", hood=None, extra=den("lamp")))])


def sisters():
    tall = lambda: French(1.05, 2.2, .34, (1, 3), trim="white", shutters="louvre", shade="sage", pitch=.14, extra=head())
    return dict(
        trade="linen", sound=True, sheds=.6, damp="clean", life=life.sisters, body="#dfb3ac", shut="sage", ink="#4f6149", inner="white", age=.3, arcade="slender", over="plaster", sky="white", paving="marble", pavetint="#d6cfc0", lamps="lantern", lampsat=(0.,), foot="stone",
        upper="balconies", upperhow=dict(xs=(1.9, 5, 8.1)), iron="#4f6149", crown="balustrade", onroof=("vent",),
        sides={1: ([(-5.2, 1.1, sash(.95, 1.35)), (-1.3, 1.1, sash(.95, 1.35)), (2.3, 1.3, Arch(.66, 1.12, .79, "stucco", "#dfb3ac", .24, (.085, .03, "stone", "white"), 14, saint))], [(-5.2, 4.85, closed(1., 1.75, "sage")), (3.5, 4.85, bare(1., 1.75))]), -1: ([(-4.6, 1.1, sash(.95, 1.35)), (.2, 1.1, sash(.95, 1.35))], three((Boarded(1., 1.75, "sage"), bare(1., 1.75), Boarded(1., 1.75, "sage")), (-5.1, -1.2, 3.5)))},
        rear=([(2.4, .1, Door(.95, 2.1, "panel", "sage"))], [(-3.2, 4.85, Boarded(.9, 1.55, "sage")), (0., 4.85, bare(.9, 1.55)), (3.4, 5.2, bare(.7, .8, style="sash"))]),
        front=[(x, DECK + .18, tall()) for x in (1.9, 5, 8.1)])


LOOKS = {1: rum, 2: hats, 3: jewels, 4: marlin, 5: pharmacy, 6: tailoring, 7: coffee, 8: diving, 9: luck, 10: sisters}


def look_of(n):
    """Everything that is to be known of one design."""
    return {**BASE, **LOOKS[n]()}
