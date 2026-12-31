# The game's own map, measured

![Leonida with Cayo Hueso and Islas del Sol in place](maps/leonida.jpg)

The broken red line is about where a boat's motor dies ([islands.md](islands.md#the-world-box-has-to-grow)).

Since 31 December 2026 the walkthrough holds the whole of Leonida as a white box, in the same world as our islands. Every building is a plain block at its real place, height and size, and says its name in the game when you look at it. `tools/leonida/` makes it from two published sources.

| Source | Licence | What it gives us |
|---|---|---|
| `vi-interiors-lists-1.0.2.1.tar.xz`, on the [vi-interiors releases page](https://github.com/PhialsBasement/vi-interiors/releases) (59 MB) | GPL-3.0 project | 2,209,434 placed objects with position, turn and scale; 1,339,478 models with name, box, draw distance and definition file |
| `leonida.geojson.gz` in [opengtamap-db](https://github.com/mKenfenheuer/opengtamap-db) | Open Database License 1.0, © OpenGTAMap contributors | Streets, coastline, lakes, 9,896 building outlines, land cover, street and place names |

The lists are names and numbers. They hold no models and no textures. They were read out of the Xbox build, like most of what these notes rest on, so expect small differences on PC. They stay out of this repo, and so does what `pack.py` makes from them. What is kept here is the numbers we use for our own islands: `tools/terrain/game_models.json` for 505 buildings and docks, and `game_props.json` for plants and street furniture.

## What the lists don't say

- **Streets.** The game keeps them in the ground. The drawn map has them, and the two line up: half the street lights stand within nine metres of a street's middle.
- **Living trees.** About 600 are listed, most of them palms with lights on. The rest only show as logs and stumps.
- **Names of everything.** 14,331 larger objects have no known name. Most of those are far copies of whole blocks; about 1,000 are real buildings.
- **The ground round Southwind and Mile Zero.** The terrain pieces there aren't in the lists. Its height comes from the things that stand on it.

## How it's worked out

| Module | What it does |
|---|---|
| `lists.py` | Reads the lists into arrays that load in a second |
| `ground.py` | The height of the ground every 8 m. Each 64 m tile of terrain says how low and how high it reaches, and 350,000 posts, bins and lamps say where the ground is at their feet. With a tenth of those held back, the median error is 6 cm and nine in ten are within 60 cm. The marked hilltops agree: Mount Kalaga is 403 m on the map and 401 here |
| `chart.py`, `land.py`, `waters.py` | The drawn map, land and sea, what covers the ground, and the level of each lake and canal. The big lake lies at 20 m and the canals step down from it |
| `kinds.py`, `pieces.py`, `blocks.py` | Which of the listed things are buildings, piers, tanks, masts, ships or signs. Far copies, details, cables, interiors and boxes with streets through them are left out. A box is cut to the drawn outline where there is one, without the slices of its neighbors that a box on the slant takes in. Where nobody has drawn an outline, doors and lamps that agree on an angle give the building its own sides |
| `streets.py` | How high every street runs. Lamps, cones and barriers on a raised freeway stand on its deck in a smooth line, so each street takes the smoothest way that passes most of what stands beside it. About 86 km of street and 14 km of rail run on decks |
| `terrain.py`, `paint.py`, `mesher.py`, `props.py`, `pack.py` | The finished ground, its pictures, the triangles, half a million small things, and the file the engine reads |
| `overview.py`, `stops.py` | The picture above, and the places to stand in the walkthrough |
| `measure.py` | True sizes, walls, fronts and parts of the buildings our islands use, and where each one stands |

```
python3 tools/leonida/lists.py LISTS_FOLDER CACHE
python3 tools/leonida/pack.py CACHE leonida.geojson.gz tools/engine/godot/leonida
python3 tools/leonida/overview.py CACHE leonida.geojson.gz build/terrain leonida.jpg
python3 tools/leonida/measure.py CACHE leonida.geojson.gz
```

The packing takes a minute and a half and makes 62 MB.

## What the names' first letters mean

| Prefix | Where |
|---|---|
| `ky_` | The Leonida Keys |
| `tr_abi_02_` | Southwind, the town nearest to Cayo Hueso |
| `tr_abi_18_` | Mile Zero Air Station, with real barracks, hangars and offices |
| `lo_rtrk_01_` | The Coast Guard base |
| `tw10_`, `tw4_` | Port Gellhorn, Capri |
| `vk_` | Gloriana Key |
| `ap_` | Vice City International |
| `lo_pen_01_` | An airfield near Port Gellhorn |

## Things worth knowing for the mod

- **A turn in the lists is the wrong way round.** Take the inverse of the quaternion. Checked against 5,449 turned buildings and their drawn outlines.
- **Most buildings stand once and were made in place.** Their own turn is zero and their box is drawn along the compass, so it's bigger than a building that stands at an angle. To put one somewhere else, turn it back first. `measure.py` finds how it stands from its doors, wall lamps and window rooms, which do have a turn.
- **Water pieces stand at their surface**, with the depth below.
- **The bridge to Leonida is 3.0 km**, from the end of our highway (-7210, -10240) to the shore of Mile Zero Air Station (-7342, -7239).
- **There is something out at sea west of Isla Rosa.** Between (1024, -8192) and (2560, -6144) the game keeps the set of a telenovela, 2.5 km from the nearest real land: a mansion (`telenovela_mansion_01`), a roadside diner (`telenovella_diner_01`) and a street of houses (`tnovella_houses` and others) on hills 50 to 100 m high, with pylons and a water tower. The mansion, the diner and two houses have interiors. It is probably where *El Destino Extiende Sus Alas* was shot, the soap opera on the in-game channel Megamundo, but the lists don't name the show. A cruise ship for cutscenes, `am_cutscene_cruiseship_01`, is in the same square at sea level, right where one of the hills stands. Both can't be there at once, so the game most likely loads each only for its own scenes. The diner's files are also named `sea_tr_05_imap_telenovella_diner`, and `imap` is Rockstar's word for map pieces that scripts switch on and off. Moving the set isn't worth it: 3,964 objects in 28 map files are the easy part, but its collision (at least 26 files for the street alone), its lights, its place in the streaming lists and the positions of actors and cameras would all have to move by the same amount, and nobody has published how to read the scene files. Our own islands move by changing one pair of numbers. Islas del Sol was moved on 31 December 2026 to get clear of it: the nearest cay now stands 790 m from the edge of the square, where it was 85, and none of our boats goes in. The player can't get there by boat in the game as it ships, because motors die about 2.5 km off the coast. With that limit lifted, as our islands need, they can. If the hills turn out to be in plain sight, the mod can try to switch them off: the published function names have a `REMOVE_IPL`, marked as inferred.
- The terrain ends at y -8,704. Cayo Hueso lies south of that, and most of Islas del Sol does too.

![The white box in the walkthrough](maps/leonida-white-box.jpg)
