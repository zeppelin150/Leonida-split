"""Stands the crews of sailing boats on the decks our models have. The islands were peopled with stand-ins, whose decks lie at other heights, and a boat may have been drawn
anew at her true size since. Whoever would stand in a wall, a winch or the sea steps to the nearest free spot on deck."""
import numpy as np

from shop import people

STEPS = (.35, .7, 1.05, 1.4, 1.75, 2.1, 2.6, 3.2)          # how far somebody looks for a free spot, a little further each time
ROOM, UP, DOWN = .24, 1.1, 1.9                             # an arm's width to the next wall; how far above and below the old deck the new one may lie


def _deck(rays, spots, old):
    """How high the deck lies at each spot, -9 where there is none near the old height."""
    spots = np.asarray(spots, float)
    down = np.tile([[[0, 0, -1.]]], (len(spots), 1, 1))
    at = np.column_stack([spots, np.full(len(spots), old + UP)])
    far = np.min([rays.first(at + (x, y, 0), down, UP + DOWN)[0][:, 0] for x, y in ((0, 0), (.1, .05), (-.05, .1), (-.1, -.05), (.05, -.1))], 0)
    return np.where(far < 1e9, old + UP - far, -9.)


def stood(rays, x, y, z):
    """Where somebody goes who stood at x, y on a deck z high: the same spot if it is free, else the nearest that is, or nothing."""
    ring = [(0., 0.)] + [(r * np.sin(a), r * np.cos(a)) for r in STEPS for a in np.linspace(0, 2 * np.pi, 17)[:-1]]
    spots = np.array(ring) + (x, y)
    deck = _deck(rays, spots, z)
    around = np.percentile(deck[deck > -9], 20) if (deck > -9).any() else 0          # the deck itself, not a hatch, a table or a stack of traps on it
    good = (deck > .1) & (deck < around + .2)
    good[good] = people.walls(rays, np.column_stack([spots, deck])[good]) > ROOM
    return None if not good.any() else (*spots[np.argmax(good)], float(deck[np.argmax(good)]))


def aboard(town, boats, models):
    """Moves the crews of a list of boats. models: which of ours each kind of boat is; where there are several they take turns by the boat's number. Gives back how many
    stand elsewhere now, and how many found no place."""
    moved = lost = 0
    for boat in boats:
        _, kind, number = boat["title"].replace("-", "/").split("/")
        if kind not in models:
            continue
        rays = town.seen(models[kind][int(number) % len(models[kind])])
        for one in boat["crew"]:
            spot = stood(rays, *one[1:4])
            if spot is None:
                lost += 1
            elif max(abs(a - b) for a, b in zip(spot, one[1:4])) > .02:
                one[1:4] = [round(v, 2) for v in spot]
                moved += 1
    return moved, lost
