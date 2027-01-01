# What the models we make ourselves have to be

Cayo Hueso is mostly the game's own models, and what those need is in [assets.md](assets.md#map-models). This page is for the rest: 122 designs on Cayo Hueso, 30 of them landmarks, and about 200 on Islas del Sol.

How Rockstar's own buildings are put together, going by the published format notes and the public list of model names, and what that means for our kit and the Rodin pipeline. Written 30 December 2026. No game files were opened for it. The next day we chose to build everything with our own kit, landmarks included; [models.md](models.md) says how that went.

## The short version

- Rockstar's walls are not one picture wrapped round one building. They are two tiling materials blended by painted vertex colour, with grime over them, decals on top, and a small colour palette stored in the model.
- A building is several models: a shell, a roof, details, decals, and pretend rooms behind the windows. The versions seen from far away are models of their own.
- Rodin gives one mesh with one unique texture. That suits the 30 landmarks and special props. It does not suit houses: 48 house and shop designs make up about 1,900 buildings on Islas del Sol alone.

## What the notes say

| Part | What is known | How sure |
|---|---|---|
| Base colour | sRGB picture, slot `diffusetex` | Confirmed |
| Normal map | slot `bumptex`, or one for each layer | Confirmed |
| Packed map | slot `speculartex`: red a mask, perhaps metal; green roughness or gloss; blue shading in the cracks | Inferred. Keep our maps separate until packing is certain |
| Walls and paving | the `standard_2lyr` family: two full texture sets. How much of the second shows is the vertex colour's alpha. The second set has its own UVs | Inferred from about 4,700 materials |
| Grime | a separate layer with its own opacity over both sets | Inferred |
| Decals | about 596,000 of 1.83 million material uses, close to a third | Confirmed |
| Ground | four layers blended by height, with a mask picture and a grass mask | Slot names confirmed |
| Colour variety | a palette in almost every map model, picked by the vertex colour's blue. Tinted parts have near-grey textures. A placement can pick another row for another colour scheme | Palette confirmed, how the row is picked is disputed |
| Window glass | only a layer of dirt. Reflections and rooms are added while the game runs | High |
| Detail levels | buildings usually hold one level. `x_lod` and `x_slod` are separate models, linked by the placements | Confirmed |
| Collision | separate and simpler, with a surface name on every polygon | Confirmed |

The names agree. Of 210,896 public model names, 7,745 have `dtl` (details), 4,722 `shl` (shell), 4,172 `roof`, 2,228 `decal` or `decals`, 1,990 `lod`, 3,450 `slod`, and 1,363 `fakeint` (pretend rooms).

For a sense of budget: one coastal block that a research group put back together had 59 pieces, 10 of them building shells, and 1.06 million triangles in all. That is about 18,000 a piece.

## What that means for us

| Kind | How to make it |
|---|---|
| Houses, cottages, shops, midrises, stilt houses | A kit: straight, window, door and corner walls at a fixed width, porch, posts, railings, stairs, roof slopes and gables, shutters, awnings. All of it uses the same few tiling materials, so any two pieces match |
| Tiling materials | Eight to start: painted boards, stucco, concrete block, poured concrete, corrugated metal, standing-seam roof, shingles, decking. Each as a clean and a worn set, for the two layers |
| Paint colours | Grey textures and a palette, so one house design comes in many colours without another texture |
| Wear | Vertex paint for the worn layer, then decals: rust streaks, water lines, cracks, posters, moss |
| Windows | Dirty glass and one box with a painted room behind it |
| Landmarks and one-off props | Rodin, then a cleaner mesh, separate maps, and a far version |

A Rodin model beside kit houses will look different unless it borrows their materials. Where a landmark has plain walls, put the kit's wall materials on them and keep the unique texture for ornament.

## Unreal Engine 5 as the bench

Both engines use physically based materials and trace their bounce light, so a wall that looks right under Unreal's sun has a good chance in RAGE. That makes it the right place to settle what our own models look like. The game's own can't be shown there: they exist only in Rockstar's files, and until we can take them from a PC copy we own, Unreal gets stand-ins.

- **One master material** that copies the layout above: two texture sets, two UV sets, vertex alpha for the blend, a grime layer, a palette tint. What we paint there carries over.
- **References are our own.** Captures from the console game, standing in Key Lento at 9:00, 13:00, 19:30 and at night, at head height. No game files go into Unreal. The leaked ones are not used here for anything.
- **What it can answer:** proportions, materials, wear, colour, how a kit house sits next to a landmark, how much work a block is.
- **What it can't:** how RAGE streams, when it swaps detail levels, its exposure and its colour grading, or whether a file loads.

## Sources

[GTA6-Asset-Info](https://github.com/zhangheng815323856/GTA6-Asset-Info) (`9f5bd4e`, GPL-3.0): parts 7, 9, 12 and 13. [0x52504639](https://github.com/SentinelInteractive/0x52504639) (`bc63f13`, MIT): `docs/map-render.md`. Model names from [gta6-hash-database](https://github.com/NotHGM/gta6-hash-database) (MIT).
