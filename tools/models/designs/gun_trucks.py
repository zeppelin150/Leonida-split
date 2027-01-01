"""The gang's gun trucks on Isla Rosa: four pickups that worked for a living until somebody welded a post into the bed.

     what it is                      what it was                          what one sees from afar
01   a small pickup of the eighties  a fishmonger's, sea green            a stop sign for a shield, a rust red door from another truck, his fish on its side
02   a long bed of the nineties      a show truck, dark red with gold     plate over its windows and doors, sandbags on the bonnet, a bull bar, four lamps
03   a square four-wheel drive       the customs', cream and green        no roof and no doors, a spare on its bonnet, a snorkel, a whip with a flag
04   a flat-nosed lorry              a fruit carrier's, blue and yellow   painted boards round the bed, a parasol, a saying over its windscreen

Wheels, the post, the barrel and the floor the gunner stands on are where the blocks had them (kit_rosa_street.gun_truck): three men belong to each.
"""
from shop.order import model

from . import gun_trucks_boxy, gun_trucks_flat, gun_trucks_long, gun_trucks_small


@model("sol_gun_truck_{:02d}", range(1, 5), dirt=.9)
def gun_truck(m, n):
    """One of the four."""
    (gun_trucks_small, gun_trucks_long, gun_trucks_boxy, gun_trucks_flat)[n - 1].truck(m)
