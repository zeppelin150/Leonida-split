# Close to a photograph

Paint and dirt are stored in the vertex colours and multiplied with the picture of the material, so one picture serves every paint. The pictures come from `tools/models/pictures/` and are drawn there to a true scale: how many metres one picture covers is written beside each `add(...)`.

## By material

**Gelcoat** (`gelcoat`, 4 m): moulded boats, yachts, hard tops. Almost no marks. Chalky and dull where the sun stands on it, glossy where people rub along it, so the reflections break up. White is never pure white: #e9e6da to #f0eee6. Dirt: thin grey runs under fittings, a yellow tinge above the waterline, black scuffs where fenders hung.

**Painted wood** (`strakes`): planks 12 to 18 cm wide. Paint cracks along the seams, comes off the rubbing strake and the rail in flakes as large as a hand, and is built up thick where it has been painted over every spring. Older layers show through in another colour.

**Steel** (`shipside`, 12 m): plates 2.4 m high, frames every 60 to 80 cm that show as faint ribs in low light, welds a finger wide. Squares of newer paint. Rust starts at edges, welds and scuppers and runs down in thin lines; the larger the ship, the smaller it looks beside her. Draught marks are figures 10 cm high for metres, 15 cm for feet.

**Bottom paint** (`antifoul`, `shipfoul`): matt, never shiny, with a green film near the surface. Real boats show 10 to 30 cm of it above the water when they are light.

**Glass**: dark from outside by day, with a hint of what is behind it. A pane needs depth: the frame, the thickness of the wall, something inside. A black plate reads as a hole.

**Aluminium and chrome**: rails mirror; brushed aluminium doesn't. Salt makes both dull near the deck.

**Decks**: working decks are painted with sand in the paint or covered with rubber mats, and worn to a path between the door and the gear. Teak is grey, not orange, unless somebody is paid to scrub it.

## Wear: where and how large

| Mark | Where it starts | Size on a boat | Size on a ship |
|---|---|---|---|
| Rust run | bolts, hinges, hawse, scuppers | 1 to 5 cm wide, 10 to 50 cm long | 2 to 10 cm wide, .5 to 2 m long |
| Flaked paint | rail, rubbing strake, edges of hatches | a hand | a dinner plate to a door, on plates only |
| Soot | exhaust | as wide as an arm | the top of the funnel |
| Scum line | at the water | 5 to 15 cm high | 20 to 50 cm high |
| Scuffs | where she lies alongside | 1 cm by 30 cm | 5 cm by 2 m |
| Gull droppings | roof, mast, hatch nobody uses | 2 to 5 cm | the same |

A mark that grows with the boat is what made ours look like models of boats. `wear.stain(m, kind, x, z, wide, high, much)` takes metres: give it these.

## What gives a small thing away

- Round things with too few sides: tyres, domes, buoys, funnels. Above half a metre across, 24 sides or more.
- Everything straight and new: hang a rope in a curve, lean a boathook, leave a hatch ajar.
- Everything spaced evenly. Group things, and leave calm places between the groups.
- Words that are too large. Names are 20 to 30 cm high on boats; registrations at least 7.5 cm by law, mostly 10 to 20.

Look at the model in the engine, not only in Blender: `tools/engine/street.py` puts models on a seafront, and the walkthrough has the docks.
