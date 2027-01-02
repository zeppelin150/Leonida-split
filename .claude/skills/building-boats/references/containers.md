# Containers decide the ship

A box never changes its size, so a ship's length, beam and the height of her bridge follow from how many she carries.

| Box | Long | Wide | High |
|---|---|---|---|
| 20 ft | 6.058 m | 2.438 | 2.591 |
| 40 ft | 12.192 | 2.438 | 2.591 |
| 40 ft high cube | 12.192 | 2.438 | 2.896 |
| 45 ft high cube | 13.716 | 2.438 | 2.896 |

(ISO 668.)

## Lengthwise: bays

One bay is one 40 ft box long and as wide as the ship. From one bay to the next:

| Ship | From bay to bay | Gap | Why |
|---|---|---|---|
| small, up to about 130 m | 13.1 m | .9 m | the covers of two hatches meet; nobody works between the stacks |
| Panamax, 32.2 m wide | 14.1 m | 1.9 m | a walkway to lash the boxes from |
| 40 m wide and more | 14.5 m | 2.3 m | a lashing bridge as high as two or three boxes |

What else takes length: the bow before the first box 10 m on a small ship and 18 to 20 on a large one; the house 8 to 12 m; the engine casing 5 to 10; a crane of a small ship about 7 m, with a 20 ft box beside it; a small ship's mooring deck 10 m. On large ships the last box hangs over the mooring deck and ends 1 to 1.5 m from the transom.

`check_boat.py --fits` does the sum. These are the ships it was held against:

| Ship | Size | Bays of 40 ft | Rows | Counted on |
|---|---|---|---|---|
| Kathrin | 95.0 x 13.2 m, house aft, no crane | 5 | 5 | the length of her hold |
| A2B Spirit | 101.1 x 18.2, house aft, no crane | 5 | 7 | photographs |
| **Tropic Express** | **106.7 x 20.6, house at the bow, two cranes** | **5** | **7** | photographs |
| Corvo | 119.8 x 20, house aft, two cranes | 6 | | the drawing of a ship of her size |
| Tropic Sun | 121.2 x 22, house at the bow, two cranes | 6 | | one small photograph |
| Norfolk Express | 244.9 x 32.2, house aft | 15: eleven ahead of the house, four behind | 13 | photographs of her and of Zim Kingston |
| Zim Kingston | 260.1 x 32.3, house aft | 16 | 13 | her 16 hatches |
| COSCO Shipping Danube | 299.9 x 48.2, bridge forward, funnel aft | 18: six, nine, three | 19 | photographs |
| CMA CGM G. Washington | 366 x 48.2, bridge forward, funnel aft | 22 | 19 | the report on her accident |

The first three also have a slot for 20 ft boxes. Nothing between 125 and 230 m was counted for this sum. Ships of that size often have two or three cranes standing between the bays, each of which takes 3.4 m more: one of 179 m has 9 hatches, one of 200 m has 10.

Our own Panamax is the exception in the fleet: her house and her engine casing stand one behind the other over the stern, with no bays behind them, so she carries 12 where a real ship of her length carries 14 or 15.

So one bay more or less is 13 to 15 m of ship. That is why real ships come in steps: 92, 107, 121 m; 231, 245, 260 m. Our medium ship is the one of 107 m with five bays.

## Across: rows

2.48 m a row, box and gap. Large ships carry boxes over their whole beam: 32.2 m is 13 rows, 48.2 m is 19. So do small ones with the house aft: 5 rows at 13.2 m, 7 at 18.2. Small ones with the house at the bow stow them between side walls and keep a walkway of 1.5 m on top of each: 7 rows at 20.6 m.

## Up: tiers

- The lowest box stands on posts or hatch covers, 2 to 3 m over the deck of a large ship, with a dark walkway under the outermost row. On small ships with high side walls only the roof of the first tier shows.
- Whoever steers has to see the sea two ship's lengths ahead, at most 500 m (SOLAS V/22). So the stacks are low at the bow and grow towards the bridge: 3, 4, 4, 4, 5, 5, 5, 5, 6, 6, 6 on a Panamax. Behind the bridge nothing is in the way, and they stand higher than in front of it.
- Six tiers at the most at 32 m of beam, eight or nine at 48 m, up to five on a small ship.

## Heights: from the sea, not from the keel

Published heights are mostly measured from the keel, because they decide which bridge a ship fits under. A Panamax is 54 m from keel to masthead, but 11 to 12 m of that are under water. Two of our ships once stood 5 and 11 m too tall for that reason. Take away her draught first.

| Over the sea | 107 m | 245 m | 300 m |
|---|---|---|---|
| Deck edge amidships | 4.6 | 8.5 | 12.3 |
| Underside of the lowest box | 1.6 (behind the side wall) | 11.5 | 15.4 |
| Wheelhouse roof | 14.8 | 31 | 40 |
| Funnel | 14 | 38.5 | 38.4 |
| Masthead | 24.7 | 43.4 | 46.8 |

Sources and everything else about the three: [feeder](classes/feeder.md), [Panamax](classes/container_aft.md), [twin-island](classes/container_fwd.md).

## Boxes that look right

- Half of them dark red-brown, the rest blue, grey-white, yellow-brown, green, orange, no two reds alike. Each firm's boxes stand together, because they were loaded together.
- Dull paint, rust in the corrugations, a dent here and there. Doors with four bars on one end.
- Daylight through the gaps between bays. Without it a ship is a brick.
