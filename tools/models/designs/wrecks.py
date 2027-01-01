"""Wrecks round the islands, and what floats about after one."""
from shop.order import model

from . import wrecks_concrete, wrecks_floats, wrecks_governor, wrecks_jet, wrecks_plane, wrecks_ship, wrecks_subs


@model("cayo_narco_sub_{:02d}", range(1, 2), ground=None, dirt=.5)
def narco(m, n):
    """La Invisible: sixteen metres of fibreglass that nobody is meant to see."""
    wrecks_subs.afloat(m, n)


@model("cayo_wreck_narco_sub_{:02d}", range(1, 2), dirt=.4, soil="#a39a7c")
def sunk_sub(m, n):
    """One that didn't make it, and its load."""
    wrecks_subs.sunk(m, n)


@model("cayo_wreck_freighter_{:02d}", range(1, 2), dirt=.4, soil="#a39a7c")
def vandenbilt(m, n):
    """Broken in two over a bowl of sand, twenty-two metres down. She has two copies, so no name is left to read on her."""
    wrecks_ship.freighter(m)


@model("sol_concrete_ship_{:02d}", range(1, 2), ground=-5., dirt=.4, soil="#a39a7c")
def sapphire_hope(m, n):
    """Aground since 1926: a bar that outlived the law it was built to dodge."""
    wrecks_concrete.hope(m)


@model("cayo_drowned_governor_{:02d}", range(1, 2), dirt=.3, soil="#a39a7c")
def governor(m, n):
    """He told the sea to stay where it was."""
    wrecks_governor.governor(m)


@model("cayo_life_raft_{:02d}", range(1, 2), ground=None, dirt=.3)
def raft(m, n):
    """Flight 419's: half a roof, no captain."""
    wrecks_floats.raft(m)


@model("cayo_jet_escape_slide_{:02d}", range(1, 2), ground=None, dirt=.3)
def slide(m, n):
    """It worked. Everybody says so."""
    wrecks_floats.slide(m)


@model("cayo_fishing_board_{:02d}", range(1, 3), ground=None, dirt=.25)
def board(m, n):
    """A paddle board rigged for fishing: the first with a bite out of it, the second as it was that morning."""
    wrecks_floats.board(m, whole=n == 2)


@model("sol_sunk_cargo_plane_{:02d}", range(1, 2), dirt=.35, soil="#a39a7c")
def late_delivery(m, n):
    """La Puntual, due in 1947 and not in yet."""
    wrecks_plane.punctual(m)


@model("cayo_wreck_jet_419_{:02d}", range(1, 2), dirt=.35, soil="#a39a7c")
def flight_419(m, n):
    """Air Manana's: everyone got out, nobody got a refund."""
    wrecks_jet.flight(m)
