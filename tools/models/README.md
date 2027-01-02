# Our own models

Everything the game doesn't have and we do: the houses, shops, boats, forts and landmarks of Cayo Hueso and Islas del Sol. They are written as code and built with Blender running without a window, the same way every time. `orders.csv` lists them with the size of each lot and how many copies stand on the islands; `extras.csv` has the loose pieces that events use, such as the hacienda's blue doors and the bank's windows.

How a model is made, and what it has to live up to, is in [HANDBOOK.md](HANDBOOK.md). Boats and ships have rules of their own, with true sizes and two scripts that check them: [building-boats](../../.claude/skills/building-boats/SKILL.md).

## Building them

You need Blender 4.4 or newer. `forge.py` looks for it in the usual places (Program Files, Downloads, the desktop), or set `BLENDER` to the path of `blender.exe`. Plain Python works too if it has `bpy`.

```
python tools/models/forge.py list                                  # what there is, and what is made
python tools/models/forge.py textures                              # make the pictures they wear; fetches the scans first (3 GB, once)
python tools/models/forge.py build                                 # build everything into build/models
python tools/models/forge.py build cayo_hacienda_01 --quick hero   # build one and take a quick look at it
python tools/models/forge.py shots cayo_hacienda_01 --views hero   # a good picture, by Blender
python tools/models/forge.py check                                 # sizes, holes, flicker, floating dirt, weights
python tools/models/forge.py where sol_villa_03                    # the lines of code behind its holes, flickering faces and floating dirt
python tools/models/forge.py dice sol_villa_03                     # draw it with other throws of the dice: does it work by luck alone?
python tools/models/forge.py pack "sol_villa_*" --to FOLDER        # zips to unpack beside the walkthrough
```

`textures` runs in ordinary Python and needs `pip install numpy scipy opencv-python pillow bpy`. If you only want to change a model, take the `textures` folder that came with the finished ones and leave this step out.

Most of the time a build takes goes into the shade in the corners. If there is a C compiler (`gcc` or `clang`), `forge.py` compiles `shop/rays.c` for it once and builds are about twice as fast. Without one Blender does the same work, with the same result.

Quick pictures take a second or two and don't need Blender. The first time, `forge.py` makes a small Python for them in `build/quick`, with `numba` and `Pillow`. Set `QUICK_PYTHON` if you have one already.

## Seeing them on the islands

Put the `.glb` files and the `textures` folder into the `models` folder beside `CayoHueso.exe`, together with `update.pck` from the same download beside the program itself. Start the walkthrough, or press F5 if it is running. The models load around you while you walk, nearest first.

- **M** jumps to the next copy of a model of ours
- **N** puts the old blocks back, to compare
- **F5** reads the folder again, so you can change a model, build it and see it without leaving the island

`update.pck` holds the walkthrough's newer scripts. Older copies of the program don't know how to read our files without it. `python tools/engine/make_update.py build` makes a new one, which `pack` then puts into every zip.

## Other looks

A file with a letter behind its number, such as `sol_villa_03_b`, is another look of `sol_villa_03`: the same house on the same lot, painted, railed and roofed another way. `designs/variants.py` says what each letter changes and `designs/variants_words.py` what its signs say. Build them like any other model. `tools/engine/make_room.py` then deals them out over the islands, and `update.pck` tells the walkthrough which place gets which. Where the file is missing, the first look stands there.

`python tools/engine/street.py build/models KitbashStreet.zip` packs a seafront with some of them side by side and a Windows program to walk along it.

## What a file holds

One mesh per model, named after it, in metres, with the front to -Z, where the walkthrough and Blender (+Y there) look for it. One material for each stuff. All models share the pictures in `textures`, so the folder is large once and each model small. Extra notes sit in the node's `extras`:

| | |
|---|---|
| `made` | `"shop"` for files that come from here |
| `solid` | for each part, which of its triangles you bump into or stand on. `shop/bumps.py` finds them by sending somebody for a walk about the model: where several meet them within a hand's width, the largest is kept. Usually 5,000, and up to 80,000 for a mansion or a fort; leaves and cloth are left out |
| `far` | the same model in one piece and one material, for copies more than about 90 m off: corners closer together than 6 cm joined, and each with the average colour, roughness and metal of its stuff. `stays` lists the few parts that are drawn with it as they are, such as windows, leaves and lamps. Models with five materials or fewer go without |
| `lamps` | where its lamps and neon tubes hang: three numbers for the place, one for how strong it is, three for the colour. The walkthrough puts real light at the nearest forty of them after dark |

Some materials are drawn by the walkthrough with shaders of its own: `atlas_rooms` and `atlas_halls` (rooms behind windows), `neon` and `lamp` (what is lit at night), `water` (pools) and `leaded` (church windows).

Colours are in the vertices: paint, shade in corners, and dirt near the ground. The pictures underneath are near white wherever a thing can be painted, which is how one set of boards makes houses in every colour.

For Unreal, import the same `.glb` files. The vertex colour has to be multiplied with the base colour in the material, and `atlas_rooms` and `atlas_halls` want an interior mapping node instead of our shader.

## Where the pictures come from

- Surfaces: [ambientCG](https://ambientcg.com) and [Poly Haven](https://polyhaven.com), all CC0. `pictures/scans.py`, `tiles.py`, `cloths.py` and the others name every scan.
- Small scanned things such as crates, crab pots and chairs: Poly Haven models, CC0, made light by `pictures/thinning.py`.
- Letters: fonts under the Open Font License from [google/fonts](https://github.com/google/fonts), named in `shop/letters.py`.
- Rooms, signs, carvings, leaves: drawn by the code in `pictures/`.

Nothing here comes out of a game, and no real company, product or person is named on a sign.

## The folders

| | |
|---|---|
| `forge.py` | the command line |
| `shop/` | the tools: meshes, solids, outlines, stuffs, letters, wear, export, pictures, checks |
| `parts/` | shared parts: walls, windows, doors, roofs, porches, signs, plants, boats, furniture |
| `pictures/` | how every picture set is made |
| `designs/` | the models themselves, one file or a few for each family |

`python tools/models/forge.py parts` prints every shared part with its arguments.
