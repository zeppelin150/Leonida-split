"""Templo del Agua: a pyramid seven steps high that no Maya has ever seen, ordered by telephone in 1994, with three slides, a fall, a lagoon and a gift for lawsuits."""
from .resort_temple_body import body
from .resort_temple_fall import fall
from .resort_temple_slides import slides
from .resort_temple_stairs import stairs
from .resort_temple_top import front_sign, shrine
from .resort_temple_yard import yard


def water_temple(m):
    yard(m)
    body(m)
    shrine(m), front_sign(m)
    stairs(m)
    slides(m)
    fall(m)
