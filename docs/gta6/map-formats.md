# How GTA VI stores its world

What the public format research says about GTA VI's map: how the world is stored, how it is cut up for streaming, and what sits on top of the visible geometry (collision, navmesh, roads). Read this before designing any new area or map tooling. The plan for actually adding an area is in [map-expansion.md](map-expansion.md).

Everything here comes from documentation repos, summarised in our own words. It was all worked out from one retail **Xbox Series** install, from the data alone; the authors say none of it has been checked against game code. Treat every number as describing the Xbox build and every layout as a lead to confirm on PC. Sources and the commits they were read at are at the bottom.

## The short version

The map is data, not code. The executable is one compiled engine binary that streams world data in around the player; nothing about Leonida's layout lives in it. The world data is GTA V's format, evolved: the researchers identify structures by hashing GTA V's internal type names (`CMapData`, `CEntityDef`, `CBaseArchetypeDef`, `CMloArchetypeDef` ...), and those hashes match. Anyone who knows GTA V map modding (ymap, ytyp, ybn, ynv, ynd, MLO interiors) already knows the shape of this.

Update, 30 December 2026: small places can now be written, and have been stood on in the game, but only on the leaked Xbox build, which this repo doesn't use. Several gaps below are closed on paper. [testing-in-rage.md](testing-in-rage.md) has the news and the corrections; this page is still the overview of the formats as read on 13 December.

## What the world is made of

Counts are from the Xbox build.

| Part | GTA V equivalent | Size of it in VI |
|---|---|---|
| World map files (placements) | `.ymap` | 23,528 files placing 1.67 M objects |
| Interior definitions | MLO archetypes in `.ytyp` | 961 files, 540 K objects in interior-local space; 2,590 interior instances placed in the world |
| Prefab groups | none quite like it | 6,296 files, 39.6 K objects in group-local space; nothing found that places them yet |
| Object definitions (archetypes) | `CBaseArchetypeDef` | 278 K archetype hashes |
| Instanced props and grass | prop and grass instance lists | 906 K batches: 24.9 M prop instances, 219 M grass instances |
| Collision bounds | `.ybn` | about 87 K resources in `levels.rpf` |
| Navmesh | `.ynv` | one resource per 128 × 128 m tile in `navmeshes.rpf` |
| Road graph | `nodes*.ynd` | one global graph: 63,808 nodes, 145,518 links |
| Whole-world height map | none | one 2048 × 2048 grid in `common.rpf` (two copies) |

### Placements

A map file is a header (name hash, parent hash, flags, extents) plus an array of entities. Each entity carries:

- the archetype, which is the joaat hash of the model name;
- a world position in metres, Z up;
- a rotation quaternion stored as the **inverse** of the entity's rotation (interior instances store theirs as is, which is an easy bug to hit);
- XY and Z scale, flags, a GUID, and an extensions array for attached lights and particles;
- LOD fields (below).

Interior contents are not in the world map files. They sit in the interior definition files in interior-local coordinates, and the world places them only through interior instances. Rooms, portals and entity sets work as in GTA V; room 0 is still `limbo`.

### Detail levels (LOD)

Each entity has a LOD level: HD, LOD, SLOD1 to SLOD4, or ORPHAN_HD (full detail with no parent). Each link goes exactly one level up, children sit within half a metre of their parent on median, and names follow `x`, `x_lod`, `x_slod`. About a million HD entities hang off batched distant models named `<name>_batchlod` instead of a single parent entity. Most entities leave their own LOD distance at −1 and use the archetype's.

Two things matter for building: the coarse SLOD pieces are whole-area texture atlases at very low resolution, and some areas near the camera are covered only by SLODs in the files the researchers can read, so something else (an unknown streaming set) fills them in at runtime.

### Streaming grids and switchable map groups

The world is indexed on three grids: 1024 m, 512 m and 60 m cells, with the origin at the cell corner. The 60 m grid has 26,212 cells, and cells are packed into bundles of 1 to 63 cells holding roughly equal content, which look like the units the engine streams. The bundle names are not known.

On top of the grid are **map groups**: sets of map files that gameplay switches on and off. World-state rule files list them in Enable and Disable lists. This is how story progress changes the world, the same job IPLs did in GTA V, and it is the natural container for a new area: an island would be its own map group.

### Collision

Bounds are GTA V's `phBound` with small changes. Two kinds matter: geometry bounds (a quantised vertex list, polygons that are triangles, spheres, capsules, boxes or cylinders, a per-polygon material index, and a CPU BVH tree for fast queries) and composites that group children. Each material record starts with a surface id, and the surface id has been solved: it is `18 + elf(name) % 32749`, where `name` is the upper-case material name from the material XML. That is what drives footsteps, bullet impacts and tyre grip. The flag bytes after the surface id, and one geometry pointer, are not decoded.

### Navmesh

One 128 × 128 m tile per resource, with an identity transform and a bounding box. Vertices are 16-bit values scaled into the tile box. Polygons are convex fans with an area id, an index range, a cell box and 32-bit flags. Known flags: `0x2000` is road surface; `0x1000` most open ground; `0x10000` a narrow band, maybe rail or paths; two more look like vegetation or cover and road shoulders. Not decoded: the **edge records** (how polygons connect, inside a tile and across tile borders), most flag bits, a separate triangle-adjacency point graph, and resources tagged `CHVT`. A second research set says polygon decode is not implemented there at all.

### Roads

Unlike GTA V, the traffic paths are one global graph in `levels.rpf`, not per-area files. Nodes carry position, a 51-bit flag set (34 named: Junction, Stop, GiveWay, Bridge, InTunnel, Elevated, WaterNode and so on), an address, a street name hash, a speed limit in m/s and a road class; links carry a target, a length, lane counts each way and flags (dead ends, two-way, unpaved). Boat paths are nodes at z = 0.3. Adding roads means editing Rockstar's graph, not dropping in a file.

### World height map

Correction, 30 December 2026: this grid is the relief on the pause map, not the edge of the world ([testing-in-rage.md](testing-in-rage.md#the-20-km-box-is-probably-not-a-limit)).

A whole-world surface height map: 2048 × 2048 samples, each covering 9.77 m, over a world box of x −13,000 to 7,000, y −9,000 to 11,000, z −50 to 500. Heights are 8-bit (2.16 m per step); anything outside the stored runs is sea. Buildings show up in it, so it is a surface map, not bare terrain. There are two copies on the same grid that differ slightly, and what the game uses either for is unknown. New land would presumably need to appear here too, and any island has to sit inside this box unless the box can be changed.

### How content gets loaded

Content is declared by the same manifest system GTA V's DLC packs use (`CDataFileMgr__ContentChangeSetDef` and `CDataFileMgr__ContentDef` XML), which mounts named groups of archives. The engine resolves paths through a mount table of path prefixes to devices; mounting a prefix that already exists appends another device to it, so several sources can share a prefix. On paper an add-on area would be registered the way GTA V add-on maps are. Nobody has tested that on VI.

### Scripts

746 compiled script programs, 167 MB unpacked. One research set has the container and instruction boundaries decoded with a 530-opcode table, but no semantics and no writer. None of it matters for map work; it matters for story control (see [engine.md](engine.md)).

## Gaps that block building

1. **No writers** (as of 13 December; since then placements, definitions, models and collision have been written, navmesh tiles and roads have not). Every format above is read-only today. A new area needs writers for map files, archetypes, interiors, collision, navmesh tiles, the road graph and the height map, and a way to package them.
2. **Encryption.** Archive tables are encrypted with a 13-round AES-family cipher in CBC mode; the key comes from material in the executable and is not published. Reading works around it. Whether the PC loader accepts unencrypted add-on archives, as GTA V always has, is the first thing to test on PC. See [map-expansion.md](map-expansion.md#pc-launch-day-tests). This project does not break the encryption.
3. **Xbox only.** Textures use Xbox tiling and BCPack hardware compression, which PC will not. Map structures will probably carry over; confirm field by field.
4. **The overlays are only partly decoded.** Navmesh edges and flags, collision material flags, a few road flags, the `CHVT` resources and the height map's two copies are unknown. These decide whether NPCs can walk, cars can drive and physics behaves on new ground, so they are the main research target.

## Sources

Read on 13 December 2026. Clone them into a scratch folder outside this repo; they are documentation, but never run anything from them.

| Source | Commit | Licence | What it covers |
|---|---|---|---|
| [GTA6-Asset-Info](https://github.com/zhangheng815323856/GTA6-Asset-Info) (snapshot of TrinitronClient's offline repo; the SixNG format spec) | `9f5bd4e` | GPL-3.0 | Placements, LOD, batches, streaming grids, interiors, collision, navmesh, roads, height map |
| [0x52504639](https://github.com/SentinelInteractive/0x52504639) | `5586ff5` | MIT | RPF9 container, cipher constraints, script container, open questions on placement assembly and navmesh decode |
| [leonidaforge/research](https://github.com/leonidaforge/research) | `37484de` | GPL-3.0 | Engine notes: archive opening, devices and the mount table |
| [rpf9-research](https://github.com/JoshRob297/rpf9-research) | `122b0f9` | GPL-3.0 | Archive content tree and the content manifests |

Deliberately not used: the repos' raw sample data and anything under a `cryptography` folder, data dumps, file-name databases, and the map converters that move Rockstar's VI content into GTA V or FiveM.
