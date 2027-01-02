---
name: building-boats
description: Builds, resizes and checks boats and ships for Leonida Split at true size and close to photo-realistic, with our headless Blender forge in tools/models. Use it whenever a task touches anything that floats or that has to fit something that floats - skiffs, pontoons, lobster and shrimp boats, dive boats, yachts, cutters, container ships, barges, submarines, wrecks - and for their pilothouses, decks, rigging, cargo and crews, for how many containers a ship can carry, and for the size of docks, berths, cranes and lifts beside them. Use it too when somebody only says that the boats look off, too tall, too small or like toys, or names one boat.
---

# Building boats

A boat is judged by its proportions before anything else. People who have never been aboard one still see at once that a wheelhouse is too small or a side too high, and no paint hides it. So the sizes come from real vessels, they are written down before anything is drawn, and a script compares the result with them.

The commonest faults, all of which our first boats had:

- **Sides too high.** On a working boat the rail aft is less than a metre over the water, because traps and nets come over it by hand. Ours reached a man's shoulders.
- **Pilothouse too small.** Drawn as a box in the middle of a deck. Real ones leave a foot's breadth to walk on either side and take a quarter to half of the boat's length.
- **Heights taken from the keel.** Published heights of ships usually are. Take away the draught, or she stands ten metres too tall.
- **Storeys as tall as in a house.** From deck to deck a yacht has 2.4 to 2.55 m, a cutter 2.45, a container ship's house 3.
- **Wear that grows with the boat.** A rust run is as wide as the bolt it starts from, on a skiff and on a freighter. Marks as large as a door turn a ship into a toy.
- **Cargo drawn to fill the deck** instead of the deck drawn to carry the cargo.

## The order of work

1. **Find her class** in [references/sizes.md](references/sizes.md) or with `python3 .claude/skills/building-boats/scripts/check_boat.py --list`, and read her page in `references/classes/`: real vessels with their sources, proportions, what makes her recognisable, how she wears, what models of her usually get wrong.
   If there is no class for her, make one first; the end of `sizes.md` says how. Leave a number out rather than guess it, and say so.
2. **Look at photographs** of the real thing, from abeam, from the bow, from the stern and of the deck. [references/photos.md](references/photos.md) lists free ones for every class. Measure on the one from abeam, as shares of her length. This is the step that gets skipped, and it is the one that matters.
3. **Write her numbers down** at the top of the design file, before drawing: length, beam, draught, the sole people stand on, the rail aft, amidships and at the bow, the house (from, to, half its width, the height of its roof), the mast. Every other height is worked out from these, so that changing one moves what hangs on it.
4. **Work out the cargo**, if she carries any, before her length is fixed: see below.
5. **Draw her.** [references/drawing.md](references/drawing.md) says which part does what. Designs made this way from top to bottom: `small_boats_lobster.py` (a small working boat), `small_boats_dive.py` (an upper deck), `yachts_cutter.py` (a ship after measured drawings, with openings in her sides), `freighters_feeder.py` (a ship built round her containers), all in `tools/models/designs/`.
6. **Measure her.** `check_boat.py NAME` compares her with her class. `scale_drawing.py NAME --class KEY --out drawing.png` draws her without perspective with the lines of her class in red and somebody of 1.76 m beside her; with `--photo ref.jpg --ends BOW,STERN --sea DOWN` a real one stands above her at the same length (the pixels where the real boat begins and ends, and her waterline). Look at the drawing, not only at the numbers.
7. **Look at her from where the player stands**: 1.7 m over a dock, 5 to 15 m away, from the bow and from the quarter, and once from her own deck. `forge.py check NAME` finds holes, flicker and things that hang in the air.
8. **Fit her into the islands**: see the last section.

A difference from her class is fine if you can say why: the party pontoon is as wide as they are ever made because seven people dance on her. Write the reason down where the number stands.

## Cargo decides the ship

A 40 ft container is 12.19 m long, 2.44 wide and 2.59 high. That never changes, so the ship has to follow.

    python3 .claude/skills/building-boats/scripts/check_boat.py --fits --long 107 --beam 20.6

takes off the bow, the stern, the house and the crane, and says how many 40 ft bays fit lengthwise, how many rows across and how many tiers, with the sums, and how much longer she would have to be for one more bay. It gives the right number for nine real ships of 95 to 366 m whose bays were counted; between 125 and 230 m nothing was counted, so look at photographs there. A medium ship for our ports is 107 m long and holds five bays; six take about 120 m. [references/containers.md](references/containers.md) has the rules behind it.

The same goes for anything else with a fixed size: cars are 4.5 m, lath lobster traps .81 by .61 by .43 m, trawl doors 2.1 to 2.4 m, scuba tanks .18 by .66 m, a helicopter needs a deck half as long again as itself. [references/yardsticks.md](references/yardsticks.md) lists many more, with their sources.

## Pilothouses

- It stands on the side decks or on the main deck, never on the sole inside the hull: the sides of a bow lean inwards below the rail, and the corners of a house drawn down to the sole come out through them.
- Somebody of 1.8 m has to stand in it: 2.0 to 2.4 m from sole to roof on boats, 2.3 to 2.5 on ships.
- Window sills are about 1.0 to 1.3 m over the sole the helmsman stands on, the panes .6 to .85 m high. Check with a view from the wheel that one sees over the bow rail.
- Front windows come in three or more planes, or in a curve. Working boats lean them back 10 to 40 degrees; ships lean theirs forward at the top, so that they don't mirror the instruments. Navy ships have single panes with white steel between them, not a band of glass.
- The roof runs past the walls: a hand's breadth at the sides, two to four at the front, and on inshore boats one to two and a half metres aft over the working deck, on two posts.
- What stands on the roof has true sizes too: aerials 2.4 m, scanner domes .45 to .6 m across (1.4 m on a 48 m yacht), liferaft canisters .9 to 1.45 m.
- Frames round the glass are 2 to 3 cm of dark rubber or aluminium. Thick painted frames make it a playhouse.

## Rooms one can walk into

The three yachts have a saloon and a helm one can enter. `tools/models/designs/yachts_inside.py` is the kit they share: openings in the walls with a lining and reveals, panes that are dark from outside and clear from inside, floors, ceilings with lamps, a sliding door that stands open, a helm. `yachts_fast_house.py` shows how it is used.

- The game takes the collision from the mesh. The player is 1.8 m tall and .7 m wide: doors .95 by 1.95 m, 2.0 m under the ceiling, ways of .8 m, steps of .22 m at most.
- `walkable.py FILE.glb X,Y,Z X,Y,Z solid` says whether one can walk from one spot to the other, and where one gets stuck. Try it from the stern to every room.
- The collision keeps one triangle for every .22 m it can see from above. A tread narrower than that may drop out of it, so draw each tread as one whole board, and try every stair again with `solid` after any change near it. Trim on stairs is best made of `canvas`, which nobody bumps into.
- Look by day and by night, from the dock and from inside. A room that reads well in a preview can be a black hole in the engine.
- Headroom counts over every tread of a ladder, too: 1.8 m free under the edge of the hatch.
- What lies below decks stays behind a shut door until somebody needs it.

## Boats the player will own

The owner wants the player to own, drive, repair and operate boats, in the clean modern style of the Cranchi 62 and the Greenline 40. A design says which of its pieces move with `m.part(...)` and tells the walkthrough the rest with `m.rig(...)`; `forge.py build` then also writes `NAME_live.glb`. [docs/gta6/live-boats.md](../../../docs/gta6/live-boats.md) has the agreement.

`parts/helms_more.station()` is a whole helm, `parts/engines.diesel()` an engine, `parts/engine_room.py` what stands round it, `parts/openings.py` hatches, doors and a bathing platform. `designs/cayo_bench.py` uses all of them in a hundred lines.

## Close to a photograph

[references/finish.md](references/finish.md) has the details for gelcoat, painted wood and steel. In short:

- Keep the surface plain and let it mirror unevenly. A welded side shows faint ribs 60 to 75 cm apart; that is the strongest sign of a real ship.
- Put wear where there is a cause: under bolts, scuppers, the hawse, the exhaust; along the rubbing strake; at the waterline. Nowhere else.
- Keep marks small: rust runs 1 to 8 cm wide and up to half a metre long on a boat, a metre or two on a ship; flakes as large as a hand.
- Use the things the class is known by, at true size and in their right place, rather than more things.
- By day glass is a dark mirror, and one only guesses at the room behind it.

## Fitting her into the islands

A boat that changes size changes the places that know her:

- `tools/models/orders.csv`: her size. `tools/terrain/fleet_types.py`, `keys_ships.py`, `outer_types.py` and `rosa_types.py`: the size of her stand-in and her lot.
- Crews: `tools/engine/make_room.py` puts the crews of sailing boats onto the deck they find and out of the way of whatever stands there (`crews.py`). Events that use her have fixed heights in their `ev_*.gd`: look there yourself.
- Her berth: does she still lie clear of the dock and of her neighbours? `tools/terrain/fleet_check.py` follows every sailing boat.
- Her other looks (`_b`, `_c`) in `designs/variants.py` are drawn from her by changing paints and words, so the names of paints and texts they exchange have to stay.

Then build her and her looks, run the checks of the repository, and take a picture of her at her berth in the walkthrough beside something whose size everybody knows.
