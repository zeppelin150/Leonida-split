"""The seat of a small state, on Isla Capitana: three pink houses round a square, a bronze man in the middle of it, the governor on his hill, and the tower that gives
them all their water.

model                      what one sees of it from far off                        what it is about                                       where
sol_parliament_01          white roof, clock tower under a green dome, columns     four clocks that don't agree; the front is painted     sol_state_parliament.py
                                                                                  for the holiday, the sides are last year's
sol_parliament_02          flat roof behind urns, five arches under a balcony      the Senate sits outside, on garden chairs; its fire    sol_state_senate.py
                                                                                  stair came off a ship
sol_parliament_03          two towers, Justice on the point of the gable           one pan of her scales has gone; cells and the van's    sol_state_courts.py
                                                                                  cage are at the back
sol_government_house_01    a terrace, columns two floors high, a glass wing        one of the four columns came after the storm, without  sol_state_house.py
                                                                                  flutes; the glass house leaks into a tin bath
sol_libertador_statue_01   bronze gone green, an arm to the sea                    a gull has nested in the hat in his other hand         sol_state_liberator.py
sol_water_tower_01         a riveted tank on six laced legs                        CAPITANA half gone, telephone masts bolted on          sol_state_tower.py
"""
from shop.order import model

from . import sol_state_courts, sol_state_house, sol_state_house_life, sol_state_liberator, sol_state_parliament, sol_state_senate, sol_state_tower


@model("sol_parliament_01", dirt=.75, deep=.8)
def parliament(m, n):
    sol_state_parliament.draw(m)


@model("sol_parliament_02", dirt=.75, deep=.8)
def senate(m, n):
    sol_state_senate.draw(m)


@model("sol_parliament_03", dirt=.8, deep=.8)
def courts(m, n):
    sol_state_courts.draw(m)


@model("sol_libertador_statue_01", dirt=.6, deep=.4)
def liberator(m, n):
    sol_state_liberator.draw(m)


@model("sol_water_tower_01", dirt=.9, deep=.6)
def water_tower(m, n):
    sol_state_tower.draw(m)


@model("sol_government_house_01", dirt=.75, deep=.8)
def government_house(m, n):
    sol_state_house.house(m), sol_state_house_life.life(m)
