"""The fish fry at Punta Caracol: eight shacks that stand in two rows across an alley of tables, each painted louder than its neighbour.

Every one keeps the same bones, so that people can sit, order and walk in anywhere: a deck at .35 m over the whole lot, the front wall 2.8 m behind its
edge, a hatch 4.48 m wide with its counter 1 m above the floor, four stools before it, and the door beside it. What nobody shares is the rest:

    n  name         shape                                      colours                       what people remember
    1  CONCH KING   front sawn into a crown, tar roof behind   red and cream, royal, gold    the giant conch, the throne
    2  EL PULPO     low gable, tin porch rolled at its edge    violet, turquoise, orange     the octopus that holds the sign
    3  GOLDIE'S     gable to the street over a real porch      yellow, white, dark green     pies under glass, the tidy one
    4  BIG FISH     one slope, walls of flattened oil drums    every drum its own            a fish 5.7 m long on the roof, the smokehouse
    5  LA OLA       the stern of a boat, upside down, as roof  sea green, white, coral       rudder and screw in the air, keg stools
    6  SKY JUICE    a lime box behind a big thatched shelter   lime, magenta                 the neon cloud, loudspeakers, coconuts
    7  DE ROSA      patched tin that sags, a corner missing    pinks, greys, tarpaulins      a tin rose as high as a man, soup on an open fire
    8  TIA LOLA     a stucco house with a bell gable           cobalt, oxide red, yellow     her roof with the washing on it, tiles everywhere

3 and 8 are well kept, 1, 2, 5 and 6 are worn by salt and feet, 4 was made of scrap to begin with and 7 has been through seven storms.

shacks_base, _kitchen, _things and _shells hold what several of them use. The conch stands are in shacks_stands, and the mango stand on Cayo Hueso in
shacks_mango, with its fruit in _fruit and the back half of a pickup in _trailer.
"""
from shop.order import model

from . import shacks_fish, shacks_goldie, shacks_juice, shacks_king, shacks_lola, shacks_ola, shacks_pulpo, shacks_rosa

PLACES = {1: shacks_king.draw, 2: shacks_pulpo.draw, 3: shacks_goldie.draw, 4: shacks_fish.draw, 5: shacks_ola.draw, 6: shacks_juice.draw, 7: shacks_rosa.draw, 8: shacks_lola.draw}


@model("sol_fry_shack_{:02d}", range(1, 9), dirt=1.1)
def fry_shack(m, n):
    PLACES[n](m)
