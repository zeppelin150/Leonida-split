"""Box ships that sail past Cayo Hueso and lie at Muelle Grande: an old one with everything at the stern, a new one of 300 metres with its bridge far forward, and the islands' own feeder.

The bow is at +y and the sea at z = 0. Decks are 9, 11 and 4.7 m up.

                 aft_01 "Concha Soledad"              fwd_01 "Brinewell Fortuna"              feeder_fwd_01 "Dona Caridad"
  shape          house of 6 decks over the stern,     slim house of 9 decks a third from      house of 2 decks at the bow, all deck behind it,
                 open bridge wings on struts           the bow, closed wings, shield at bow    two yellow cranes to port
  hull           faded sea blue, older name shows      charcoal, orange line, orange foot      red lead, white line, rides high: her bulb is awash
  funnel         orange with a shell, behind house     blue with a star, far aft on its own    blue with a pelican, low, at the stern
  seen first     a stack that fell in a storm hangs    a motor yacht riding on the boxes       second-hand cars and a yellow school bus on her hatches
                 over her side, beach balls all over
  wear           thirty years: runs of rust, patches   three years: nearly clean, scratched    knocked about by every quay of the islands
"""
from types import SimpleNamespace as Choice

from shop.order import model

from . import freighters_aft, freighters_feeder, freighters_fwd

AFT = Choice(long=240, wide=32.2, deck=9., paint="#39697c", bottom="#7d3b2d", boot="white", kerb="white", decks="#74412f", age=.8, ink="white", house="#e6e1d3", house_half=13.1, decks_up="#5f7f6c",
             trim="#c8703a", mast="#c9a13a", funnel="#c8612c", hatches="#8d4a36", coaming="#c9c4b6", bridges="#c9a13a", lash_floors=1,
             name="CONCHA SOLEDAD", port="CAYO HUESO", name_high=1.5, name_at=.365, name_drop=2., anchor_y=103., sign_z=4.1, calm=.42,
             bulb=(2.75, 4.5, .55), shape=dict(up=1.6, flare=1.25, fine_low=2., lift=0.))


@model("cayo_container_ship_aft_01", ground=None)
def aft(m, n):
    freighters_aft.ship(m, AFT)


FWD = Choice(long=300, wide=48.2, deck=11., paint="#3a3e43", bottom="#56717b", boot="#c9662f", kerb="#c9662f", decks="#56655f", age=.25, ink="white", house="#eceae2", house_half=12.6, decks_up="#56655f",
             trim="#2d6389", mast="white", funnel="#2d6389", hatches="#5b6a70", coaming="#8f9a9c", bridges="#b9bcb6", lash_floors=2, sheer="#c9662f",
             name="BRINEWELL FORTUNA", port="PORT GELLHORN", name_high=1.7, name_at=.34, name_drop=2.6, anchor_y=131., sign_z=4.6, calm=.34,
             bulb=(3., 5., .6), shape=dict(up=2.6, flare=1.25, fine_low=2., lift=0., draught=5.6, rake=11., band=.9, boot=(1.7, 2.3, 0), nose=.5, tuck=.4))

FEEDER = Choice(long=107, wide=20.6, deck=4.7, paint="#9a4438", bottom="#33413f", boot="white", kerb="white", decks="#5f7062", age=.9, ink="white", house="#e2d3a4", house_half=7.2, decks_up="#7d4435",
                trim="#2f7f7a", mast="white", funnel="#2f6f8c", hatches="#47685a", coaming="#c4b88f", bridges="#e2d3a4", lash_floors=1,
                name="DOÑA CARIDAD", port="MUELLE GRANDE", tugs=(-.34, .08), name_high=.8, name_at=.27, name_drop=1.15, anchor_y=46.2, sign_z=2.5, calm=.6,
                bulb=(1.75, 3.2, .95), shape=dict(up=2.1, flare=1.1, fine=4.6, fine_low=2.4, lift=0., draught=4.2, boot=(.75, 1.1, 0), rake=5.5))


@model("cayo_container_ship_fwd_01", ground=None)
def fwd(m, n):
    freighters_fwd.ship(m, FWD)


@model("cayo_feeder_ship_fwd_01", ground=None)
def feeder(m, n):
    freighters_feeder.ship(m, FEEDER)
