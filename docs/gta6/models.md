# Our own models, made in Blender without a window

Decision, 31 December 2026: what the game doesn't have, we build ourselves, as code that Blender runs in the background. It replaces the plan to have the landmarks generated in Rodin one by one. The workshop is `tools/models/`; its [README](../../tools/models/README.md) says how to run it and its [HANDBOOK](../../tools/models/HANDBOOK.md) how a model is made.

## Why not Rodin

A generated model is one mesh with one picture wrapped round it. Beside houses built from shared walls and paints it looks like a visitor, and a better window in one house does nothing for the next. Written as code, every model takes its windows, doors, roofs, railings and plants from the same shelf and wears the same few dozen materials. When the window on the shelf gets better, every house that uses it does, the next time it is built. It is also how Rockstar's own buildings are put together, as far as the format notes show ([model-spec.md](model-spec.md)).

The price is time at the start. The shelf had to be filled before the first house could be built.

## What they are measured against

Rockstar's own pictures of the game, 58 of them: [the Leonida Keys](https://www.rockstargames.com/VI/only-in-leonida/leonida-keys) and the other towns on its site, and the trailer stills of Key Lento kept by the [GTA Wiki](https://gta.wiki/Key_Lento). They are not in this repo. What they have in common became twelve points in the handbook that every model is checked against:

1. Real geometry for everything one can see the thickness of: boards, sills, slats, rafters.
2. Trim on every edge.
3. Old paint: faded in the sun, dirty near the ground, flaking in patches.
4. No two boards alike.
5. Six to ten materials on one house.
6. Two or three strong colours for the trim, a little faded.
7. Busy roofs: vents, patches, rust, a tarp, an aerial.
8. Clutter that says who lives there.
9. Air conditioners, meters, pipes and wires bolted on afterwards.
10. A tide line and barnacles on everything that stands in the sea.
11. Windows with a room behind them.
12. No perfectly sharp edge.

## How they hold up in a town

| | |
|---|---|
| Houses and shops | 15,000 to 45,000 triangles; those that stand by the hundred no more than about 33,000 |
| Landmarks | 60,000 to 150,000 |
| Large things that stand once | the two big hotels, the casino, the palace, the container ships, the jet on the sea floor, the forts: 150,000 to 410,000 |
| Hacienda Tapia | 622,000. The story's biggest scene happens there, and it can be walked through from the gate to the pool |
| Far away | each file holds a second version in one piece and one material, used from about 90 m |
| Pictures | shared by all models, so the folder is large once and each model small |
| Night | each file lists its lamps. Windows light up by themselves, about half of them |

## What came out of it

319 files: the 302 designs of the list, and 17 pieces that hang on them or that only an event needs, among them the bank's front before and after the shooting, its door and its window, the leaves of the hacienda's blue doors, the doors of the flats that get raided, the yacht as it looks after the fire, and the sunken jet's slide and raft. Together they have about 18 million triangles, and they share one folder of some 280 pictures. The extra pieces and their sizes are in `tools/models/extras.csv`.

Every file was looked at from the street, those with lamps by night as well, and searched by rays for holes, for cracks a few millimetres wide, for surfaces that flicker on each other and for dirt that hangs in the air. `forge.py check` does the same search, and `forge.py where` names the lines of code behind what it finds.

## Other looks for what stands most often

654 cottages from ten designs and 409 arcade shops from ten more: on one street you would soon see the same house twice. So the 76 designs that stand most often have other looks, 131 files in all, named `_b`, `_c` and so on after the design: `sol_clapboard_cottage_03_b`. A look keeps the size, the lot and the plan. It changes the paint of walls, doors and shutters, the posts, rails, brackets and skirts of the porch, what the roof is laid with, the panes of the windows, the names on signs and sterns, and most are mirrored as well. Sea rocks get another shape.

`tools/engine/looks.py` deals them out, each place getting the look whose nearest twin is farthest. About 1,900 places wear one. Half of the cottages had an exact twin within 80 m before and have it within 180 m now, and no two alike stand closer than 30 m.

`tools/engine/street.py` makes a small program of its own that shows some of them side by side, for a look without the islands.

## Boats at true size

The first boats were drawn to fill the lots the islands had laid out for them, and they looked like toys: sides up to a man's shoulders, pilothouses too small for the hull, ships as tall over the water as real ones are over their keel. In January 2027 every class was compared with real vessels whose sizes are published, and the boats were drawn again from those numbers. Lengths and beams in metres, heights from the sea:

| Boat | Before (beam × length, height) | Now | Measured on |
|---|---|---|---|
| Lobster boat | 3.8 × 11.5, 5 | 4.1 × 11.9, 5.3 | Keys trap boats of 38 to 43 ft |
| Shrimper | 6 × 19, 12 | 6.2 × 20.7, 13.8 | DESCO 68 and five more shrimpers of 60 to 75 ft |
| Dive boat | 4 × 13, 5.4 | 4.8 × 14, 7.5 | Newton 46 and her sisters |
| Coast guard cutter | 9.5 × 52, 17 | 10.4 × 64.2, 23 | the 210 ft Reliance class, from the measured drawings HAER DC-71 |
| Feeder | 20 × 118, 30 | 20.6 × 107, 24 | Tropic Express: five 40 ft bays |
| Container ship, bridge aft | 32 × 240, 52 | 32.2 × 240, 42 | Norfolk Express, Zim Kingston |
| Container ship, bridge forward | 40 × 300, 62 | 48.2 × 300, 50 | COSCO Shipping Danube |

The yachts, skiffs, pontoons, the submarine and the raft kept their length and changed in their decks, sides, houses and masts. Each of the three yachts has a saloon and a helm one can walk into. Hulls wear new pictures: gelcoat that mirrors unevenly, flat antifouling, ship's plating with its ribs showing.

Three boats came on top, for the player to own: a flybridge yacht of 62 ft in the Italian manner, and two hybrid cruisers of 42 and 56 ft with solar panels on the roof, 20.2, 12.8 and 17.1 m long over all. They have a helm whose wheel, throttles, switches and screens all work, an engine room one can service, and a cabin. Each comes as two files, one whole and one with every moving part by itself; [live-boats.md](live-boats.md) says how that works.

How to build a boat, the sizes of all nineteen classes with their sources, the sum for how many containers fit on a ship, and the scripts that measure a model against its class are in the skill `.claude/skills/building-boats/`. Two wrecks still have their first shape, the concrete ship and the broken freighter; their class pages say what to change.

## For GTA VI and Unreal

Nothing here depends on Godot. The files are ordinary glTF with base colour, normal and roughness maps, tangents, and paint and dirt in the vertex colours, which is close to what RAGE and Unreal both want. What a PC build of the game will still need is a converter into its own format, collision with surface names, and our `far` versions written out as separate `_lod` models.

## Landmarks

The 30 landmarks in [landmarks.md](landmarks.md) are modelled from public photos of the real buildings, looked at for shape and proportion only. No photo went into a texture. Sizes come from the table there, since the lots are laid out for them.
