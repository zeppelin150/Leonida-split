"""The places that the events happen in and that one can walk into: Banco Guardia in its five pieces, the stash house and the pickpockets' trailer, with the
broken glass and the heap of wallets that go with them. Each has files of its own, dens_*.py; the stand-ins are in tools/terrain/kit_dens.py."""
from shop.order import model

from . import dens_bank, dens_front, dens_glass, dens_loot, dens_stash, dens_trailer


@model("cayo_banco_guardia_front_{:02d}", (1, 2), dirt=.8)
def front(m, n):
    """The bank's street wall: 1 as it stands, 2 after the shooting."""
    dens_front.street_front(m, n == 2)


@model("cayo_banco_guardia_window_01", ground=None)
def window(m, n):
    """One of the bank's four street windows. Its origin is the middle of its foot."""
    dens_glass.window(m)


@model("cayo_banco_guardia_door_01", ground=None)
def door(m, n):
    dens_glass.doors(m)


@model("cayo_window_glass_01", dirt=.2)
def broken_glass(m, n):
    """What falls out of a window when it is shot at."""
    dens_glass.broken(m)


@model("cayo_banco_guardia_01", dirt=.7)
def bank(m, n):
    """The bank without its street front."""
    dens_bank.bank(m)


@model("cayo_stash_house_01", dirt=1.1)
def stash(m, n):
    dens_stash.house(m)


@model("cayo_wallet_pile_01", ground=None, dirt=.2)
def wallets(m, n):
    """A heap of other people's wallets."""
    dens_loot.pile(m)


@model("cayo_hideout_trailer_01", dirt=1.1)
def trailer(m, n):
    """Where the pickpockets of Duval Street live, learn and count."""
    dens_trailer.trailer(m)
