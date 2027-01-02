# Drawing her

Everything is in metres. In the forge x runs across the boat (starboard is +x), +y is the bow, z is up and the sea is z = 0. Middle of the boat at y = 0. A model is a Python function in `tools/models/designs/` that gets an empty model `m` and puts parts into it; `tools/models/README.md` explains the forge itself.

## The hull

`hulls.hull(m, form, long=, wide=, paint=, bottom=, stripe=, sheer=, trims=, age=, **change)` draws the skin, the rail, the rubbing strake, the deck and the wear, and gives back `h`.

- Forms are in `parts/hull_lines.py`: lobster, shrimp, motor, yacht, cutter, ship, sub, skiff. The comment above them says what each number does.
- A number that comes from the form grows with the width. **A number you give is taken as it is**, so give all heights that you know: `free` (the rail amidships over the sea), `up` and `aft` (how much it climbs to the bow and to the stern), `low` (where it is lowest, 0 stern to 1 bow), `draught`, `well=(floor, y)` (a working deck at that height, as far forward as y), `wall` (how far the rail stands over the deck aft and forward), `rake`.
- Ask the hull where things are instead of typing heights twice: `h.rail(y)` gives half her width at the rail and the rail's height, `h.deck(y, x)` the deck, `h.out(y, z)` half the width of the skin, `h.ends` the stern and the bow.
- `with h.sheet(m, left) as s:` lays flat things on her side: in there x runs along the boat, z is up from the sea. `hulls_more.name`, `lettering`, `draughts`, `hawse`, `fenders` do the usual ones.

## The house

`marine.house(m, outline, z, high, lean, walls, tint, stuff, glass, rim, thick, edge, curve)` and then `marine.roof(m, top, z, over, brow, thick, crown, tint, edge, stuff)` on the outline it gives back.

- The outline runs against the clock seen from above, and its first wall (0) is the one that faces aft.
- `lean={2: .3}`: how far the head of wall 2 stands back from its foot, in metres; less than 0 leans it out.
- `walls={1: [(foot, head, from, to, count)]}`: a row of windows, foot and head in metres over z, from and to as shares of that wall, count panes. `None` leaves the wall out, `[]` leaves it whole.
- Put the foot of the house at the height of the side decks. Close the gap between it and the climbing deck with a strip that follows `h.rail(y)`; `below()` in `small_boats_dive.py` and `skirt()` in `small_boats_lobster.py` do that, and close the inside of the hull as well, which one sees through the windows.
- Ships have their own: `parts/ships_house.py` for blocks with rows of cabins, bridges, doors and stairs.

## What stands on her

`parts/marine.py`: railing, ladder, cleat, mast, boom, line, radar, dome, whip, light, hatch, porthole, helm, lifebuoy, coaming, windscreen. `parts/marine_more.py`: outboard, anchor, chain, coil, winch, davit, bitts, traps, trap_float, trawl, raft, fishbox, pad, hardtop, awning, rods. `parts/ships.py`: rails, lashings, mooring gear for ships. `designs/small_boats_gear.py`, `yachts_things.py`, `freighters_deck.py`: what one family of boats uses.

Use `stuff="chrome"` for polished rails, `"steel"` for painted ones. Pipes are 2.5 cm across on yachts, 3 to 5 cm on working boats and ships.

## The order that worked

1. Constants: the heights from her class. 2. Hull, and a scale drawing of it alone with the class lines. 3. House and roof, and the drawing again. 4. Mast, rig, rails. 5. Cargo and working gear at true size, with room for the crew to stand. 6. Names, wear. 7. Her other looks.

Budget in triangles, and what the finished ones have: skiffs 12,000, pontoons 26,000, working boats and dive boats 50,000, yachts of 27 m 60,000, the three-deck yacht 100,000, the cutter 120,000, a small container ship 90,000, a large one 160,000 to 210,000. The forge makes coarser versions for the distance by itself.

## Mistakes that cost time

- House corners that come out through the bow: the house stood on the sole. It belongs on the side decks.
- A name across a scupper or a porthole: lay out the side first, on paper.
- One strip of wear along a whole rail shows the same spots every metre. `marine.trim(..., slant=.3, fade=function)` runs it slantwise through its picture and thins it here and there.
- A large flat sheet laid on a long ship sinks into her plates in one place and floats in another. Forms with `snug=True` keep to the plates.
- Rope and wire are thin. At 1.5 cm a stay is right; at 4 cm it looks like a pipe.
