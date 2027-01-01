"""El Colonial, the grand hotel of 1922: seven floors the colour of a seashell's inside, a tower with a loggia, two wings with one each, a garden on an arcade, a porch for
carriages, and in every other window somebody who has come to report on a war that never quite starts."""
from .resort_hotel_arcade import arcade, ground, porch
from .resort_hotel_back import back
from .resort_hotel_garden import garden
from .resort_hotel_roof import roof
from .resort_hotel_tower import tower
from .resort_hotel_walls import walls


def grand_hotel(m):
    ground(m)
    walls(m)
    tower(m)
    arcade(m)
    porch(m)
    garden(m)
    back(m)
    roof(m)
