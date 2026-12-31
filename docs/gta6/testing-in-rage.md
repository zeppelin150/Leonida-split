# Testing the islands in RAGE

What has been published about putting new places into GTA VI, what it means for Cayo Hueso and Islas del Sol, and where we can try them in Rockstar's engine. Read on 30 December 2026. Nothing from these projects was run, and none of it is in this repo.

## The short version

- **Writing map files is solved, for small places.** Our notes of 13 December said nobody could write GTA VI world files. Since then one open-source project has turned GTA V map mods into GTA VI map packs, with models, collision and placements, and stood on the result in the game: a garage, two houses and a footbridge.
- **We found no published island.** The Los Santos clip of 25 December has no download and no source, and its city is empty.
- **All of it runs on the leaked Xbox build.** There is no other way to run GTA VI on a PC today. This project doesn't use that build, so the last step waits for the PC version.
- **The input is ordinary RAGE map files**, the kind GTA V uses. We can make those now without any game files.

## What runs GTA VI on a PC today

Only the Xbox Series build that leaked in November 2026, through programs that stand in for the console. Every map editor, mod loader and multiplayer mod (SixM, now called FasterMP, included) sits on top of one of them. Mods load because the loader turns off the game's signature check in memory. The converters need that build too: they read the archive keys out of its executable, and they start new files from small ones of the game.

So we can use what these projects have written down, but not the tools themselves.

## What has been published

| Project | Read at | Licence | What it gives us |
|---|---|---|---|
| [vicerpf](https://github.com/0x000NULL/vicerpf), `docs/FORMAT.md` and `docs/REFERENCE.md` | `83d0d66` | MIT | Layouts of collision, navmesh, water and height map tiles; a converter from RAGE map files; an honest list of what was tried in the game |
| [vi-interiors](https://github.com/PhialsBasement/vi-interiors) | `172e2ae` | GPL-3.0 | New rooms with their own walls and collision, in packs of their own, one JSON file each. Also places the game's own models from a list of names and positions, and hands out lists of every model and place on the map |
| [IMZ Map Editor](https://github.com/TheImZguy/IMZMapEditor), `data/props.txt` | `c1763fd` | MIT | Size and zero point of 15,017 plants and props |
| [Vice City Studio](https://github.com/DVS-code/Vice-City-Studio), `docs/09-map.md` | `acbf252` | GPL-3.0 | What happens when the game's own buildings are moved or copied |
| [VI:MP](https://github.com/VI-MP/VI-MP), `docs/MAPS.md` | `caaa0a9` | GPL-3.0 | Props placed from a list, 400 at once. Its own models load but the game still refuses to place them |
| [Vanta](https://github.com/VantaGTA6/Vanta), `docs/formats` | `1f4e7db` | GPL-3.0 | Format notes with a grade on every claim; a Blender round trip for placements |
| [0x52504639](https://github.com/SentinelInteractive/0x52504639) | `bc63f13` | MIT | Every resource type listed, with what is and isn't decoded |
| [No Man's Sea](https://github.com/Victorcin/NoMansSea), `nms_core.h` | `953aa87`, on 31 December | MIT | The two limits that kill motors out at sea, and how to switch them off ([islands.md](islands.md#the-world-box-has-to-grow)) |
| [awesome-gta6-reverse-engineering](https://github.com/Ahmet-Dedeler/awesome-gta6-reverse-engineering) | `dcad7cc` | CC0 | The index of all of it, with warnings about the fakes |

## What the converter takes, and what it leaves out

It reads GTA V Legacy files: `.ymap` (placements), `.ytyp` (definitions), `.ydr` (models), `.ybn` (collision) and `.ytd` (textures). They have to be the binary files; XML is not read.

| Limit | For us |
|---|---|
| 4,096 collision files and 512 MB of collision for a map | Cayo Hueso has land in about 360 squares of 120 m, and under 2,000 with the shallows. It fits |
| A model part that reaches 127 m from its zero point is cut into more props | Ground tiles have to be about 120 m. Two models on Cayo Hueso are bigger |
| Seen from 20 km at most | Enough |
| One picture for each triangle of ground, no blending | Hard edges between sand and grass |
| One converted map at a time | One island at a time |
| No water, no lights but its own ceiling lamps, no see-through parts, no working doors | Shallows, windows and palm leaves would be missing |
| No roads for traffic, no navmesh, no far-away versions | An empty island, as in the Los Santos clip |

It has been tried on houses, not on anything our size.

## Corrections to our own notes

### The 20 km box is probably not a limit

We took a 2048 × 2048 height map, 9.77 m a cell, for the edge of the world. vicerpf's notes give its name: it is `pause_map_heightmap`, the relief on the pause map. The systems that matter have grids of their own:

| Grid | Covers (metres) | Are our islands inside? |
|---|---|---|
| Navmesh, 128 m cells | x and y from −32,768 to 32,768 | Yes, both, with room to spare |
| Water and sea bed, 512 m tiles, 1 m a texel | x −13,312 to 3,072, y −9,216 to 24,576 | No. Cayo Hueso lies just south of it, Islas del Sol south and east |
| Height map, 512 m tiles of 64 × 64 cells | `tile_A_B` starts at x = A × 512 − 13,824 and y = B × 512 − 10,240; 1,476 tiles exist | They need new tiles. Whether the game takes names outside today's range is unknown |
| Fallback height map | 144 × 164 cells of 128 m | Unknown |
| Pause map relief | x −13,000 to 7,000, y −9,000 to 11,000 | No, but as far as we can tell only the pause map uses it |

Two things follow. The box may not have to be patched in the executable at all. And the water is now the main worry: outside its grid the game has only a fallback texture, and open sea bed in the data is 300 m down, so our shallow banks would probably be drawn as deep ocean until the grid is made larger. Its size and origin are in a data file (`watersystemheightmap.meta`), not in code.

A different limit does stop the player: motors die 2.5 km off the coast. It can be switched off ([islands.md](islands.md#the-world-box-has-to-grow)).

This is one project's reading. Its authors say they did not trace the code that reads the water grid, and we found no report of anyone placing something that far out.

### Navmesh tiles join by themselves

We thought links across tile borders were the hardest part of the navmesh compiler. According to the same notes, no polygon names one in another tile. Each tile ends in a strip along its edge, and the game joins the strips of two tiles when both are loaded. The rest of the tile is known now too: corners, edges, the polygon's box, and flags for water, road, pavement, interior, foliage, shelter and depth. As of those notes, no new or edited navmesh had been run in the game.

### The sea bed

A water tile is a 512 × 512 picture of the ground in 16 bits, `(v − 32768) / 40.96` metres, with the surface at zero. We already have that for both islands, at 1 m and 1.25 m.

## Where we can test

| Engine | Our land in it today? | What it tells us |
|---|---|---|
| GTA VI | Only on the leaked build, so no. On the PC version when it comes | Everything |
| Red Dead Redemption 2, through RedM | Yes, with a copy of the game on PC. Custom models with collision work, and [RedForge](https://github.com/Simomagy/RedForge) (`818f25c`, MIT or Apache-2.0) edits maps and rebuilds navmeshes from collision | Our terrain, buildings and collision under a newer RAGE than GTA V's, with its sea, sky and light; people walking on our navmesh. No cars, and it needs an export of its own |
| GTA V | Yes. Ruled out for map work on 27 December and again on 30 December | Least like GTA VI |
| Our Godot walkthrough | Running now. Any `.glb` named after a building takes the place of its stand-in, so scans of the real houses can stand on our streets ([assets.md](assets.md#seeing-the-real-ones-now)) | Size, layout, density, events, and how the game's own houses look on our lots. Nothing about RAGE |

## What to make next

Decision, 30 December 2026: Cayo Hueso uses the game's own models, so what has to be right is how we point at them. Exporting our stand-ins waits.

1. ~~The facts about the buildings and docks we place, the lots refitted to the real sizes, and each building's other pieces placed with its shell.~~ Done on 31 December 2026 from the published lists ([real-map.md](real-map.md)). The definition file that each model needs is in the lists too, but isn't in our map files yet.
2. **Collision for those buildings.** Theirs stays behind in the game's own files.
3. **RAGE map files for what is ours**: ground cut into 120 m tiles, and models as they get finished. No game files are needed. This is the input for a GTA VI converter, and most of the work for RDR2 is the same.
4. **A check that needs no game**: read the files back, count them, and compare every position and size with the island.
5. **On the day the PC version ships**: load one square of Cayo Hueso, then the whole island, and run the tests in [map-expansion.md](map-expansion.md#pc-launch-day-tests).
