"""The places the player can buy and walk about in: a brick warehouse, the grow room under it, an old house in the Old Town and a modern one by the water.

Each has files of its own, owned_*.py. Doors, lifts, lamps and workbenches stand where tools/terrain/keys_owned.py looks for them; the stand-ins are in kit_owned.py."""
from shop.order import model

from . import owned_conch, owned_grow, owned_modern, owned_store
from .owned_rooms import tin_is


@model("cayo_home_conch_01", dirt=.3, deep=.42)
def conch(m, n):
    """The Conch House: a captain's house of 1889, with money in it again."""
    with tin_is(m, "owned_sheet"):
        owned_conch.house(m)


@model("cayo_home_modern_01", dirt=.25, deep=.42)
def modern(m, n):
    """Casa Salina: two white slabs, a wall of reef stone and a palm that was there first."""
    with tin_is(m, "owned_sheet"):
        owned_modern.house(m)


@model("cayo_grow_room_01", dirt=.45, deep=.5)
def grow_room(m, n):
    """The room under the brick store: rows of plants under pink and white lamps. One only ever sees it from inside."""
    with tin_is(m, "owned_sheet"):
        owned_grow.room(m)


@model("cayo_owned_warehouse_01", dirt=.45, deep=.45)
def warehouse(m, n):
    """Dry Storage Co.: a brick store that keeps other people's things."""
    with tin_is(m, "owned_sheet"):
        owned_store.house(m)
