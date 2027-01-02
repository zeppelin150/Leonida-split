"""Where things stand on No Refunds, metres over the sea and along her, and her paints. Her fire (yachts_burnt.py) works from the same numbers."""
from . import yachts_form as form

DECK, FLY, ROOF = 1.85, 4.2, 6.3                 # cockpit and saloon; upper deck; underside of the black top
AFT, STEP = -8.4, 3.5                            # where the house begins, and where the low sole ends and the foredeck begins
LOFT, CEIL = 4.035, 3.96                         # underside of the upper deck; ceiling of the saloon
STERN = -11.24                                   # the after edge of the cockpit's sole; the stairs from the platform land behind it
STAIR = (1.94, .78, -10.5, -8.5)                 # up to the upper deck: its middle, how wide, foot and head
BLACK, PAD, RED, WHITE = "#25282b", "#b9532a", "#c8392b", form.WHITE


def nose(z):
    """The foremost point of house and upper deck at height z: one line of 24 degrees from the foot of the windscreen to the top of the coaming."""
    return 5.9 - (z - 2.72) * 2.25


# the house leaves .8 m free between itself and the bulwark on both sides, all the way to the foredeck: her hull draws in from y = 0 on, and so does it
HOUSE = form.Shell([(1.8, 1.99, 1.8, AFT, nose(1.8), 4.6), (2.9, 1.96, 1.77, AFT, nose(2.9), 4.55), (4.06, 1.86, 1.67, AFT, nose(4.06), 4.4)], nose=12, square=2.2)
RIM = form.Shell([(LOFT, 2.52, 2.5, -8.5, nose(LOFT) + .06, 3.3), (4.5, 2.52, 2.5, -8.5, nose(4.5) + .05, 3.2), (5.05, 2.46, 2.4, -8.5, nose(5.05) + .04, 3.1)], nose=12)
