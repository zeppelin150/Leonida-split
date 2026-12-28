# GTA VI reference notes

What the public GTA VI research community has worked out about the game, boiled down to what this mod needs. Read these before writing any GTA VI host code or content.

| File | What's in it |
|---|---|
| [engine.md](engine.md) | How GTA VI's scripts and engine work: the C# script VM, statics instead of globals, flow flags, the RDR2-style inventory and attribute systems |
| [host-natives.md](host-natives.md) | Every host function this mod needs, mapped to the GTA VI native that should implement it, with how sure the name is |
| [harness.md](harness.md) | Hypothetical build for visible holsters and harnesses: evidence, attach-point and prop routes, mount map, open questions |
| [assets.md](assets.md) | Game assets the mod can reuse: holsters, medical dressings, arm sling, Adrenaline and Zombix, weapon families |
| [story.md](story.md) | Chapters, the chapter-four mission run, and how the branch should hook in |
| [map-formats.md](map-formats.md) | How the world is stored: placements, LOD, streaming grids, map groups, interiors, collision, navmesh, road graph, height map, content manifests; what blocks building |
| [map-expansion.md](map-expansion.md) | Plan for adding an island: art pipeline, the overlay layers, navmesh compiler, phases, PC launch-day tests, open questions |
| [islands.md](islands.md) | Cayo Hueso and Islas del Sol: size, world box expansion, roads, districts, how to build them |
| [landmarks.md](landmarks.md) | The 30 real Key West buildings to model, the color key, and how every other building gets made |

## Where this comes from

All of it was researched against the **console builds** (Xbox Series 1.0.2.1 and PS5 01.002.001). Some of that work depends on an executable that leaked on 23 November 2026. The notes record names, signatures and file layouts; they contain no game files, no keys and nothing decrypted, and the mod's rules stay the same: no console-dump runtimes, no leaked binaries, and the GTA VI port waits for the official PC release. PC builds will differ (new native table, possibly new hashes), so every entry here is a lead to confirm on PC, not a fact about it.

| Source | Licence | Used for |
|---|---|---|
| [ScriptHook VI NativeDB](https://github.com/modpapi/scripthook-vi) (`nativedb/db/1794606036`, Xbox 1.0.2.1) | CC BY 4.0 for the database; GPL-3.0 code | Native names, signatures, confidence; asset and weapon name tables; script VM notes from its docs |
| [gta6-hash-database](https://github.com/NotHGM/gta6-hash-database) (`data/save`) | MIT | Story mission names, item ids (Adrenaline, Zombix, garments) |
| [awesome-gta6-reverse-engineering](https://github.com/Ahmet-Dedeler/awesome-gta6-reverse-engineering) | CC0 | Map of the tooling scene |
| Guides (GTABase, VGC, meowdb and others) | n/a | Chapter structure and mission order |
| [GTA6-Asset-Info](https://github.com/zhangheng815323856/GTA6-Asset-Info), [0x52504639](https://github.com/SentinelInteractive/0x52504639), [leonidaforge/research](https://github.com/leonidaforge/research), [rpf9-research](https://github.com/JoshRob297/rpf9-research) | GPL-3.0 / MIT | World and map formats (documentation only); commits pinned in map-formats.md |

> GTA VI NativeDB from [ScriptHook VI](https://github.com/modpapi/scripthook-vi), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The tables in host-natives.md are a filtered selection of it.

**Deliberately not used:**
- `OnlyMoisties/gta6-native-db`: its README says it must not be read or processed by AI tools, and it has no licence. Its names also show up merged into other databases; where a name's only source is that table, it is left out here.
- `DurtyFree/gta-vi-data-dumps`: no licence file yet.
- Decompiled script dumps and anything distributed from the leaked executable.

## Confidence levels (from the NativeDB)

When a note quotes a native, it keeps the database's grade:

- `verified-*`: someone called it in a running game and checked the effect.
- `corroborated`: a name from the GTA V/RDR2 lineage confirmed by its position in the code.
- `inferred-*`: named from position and signature.
- `guide`: a third-party name nobody has checked against the binary. Treat as a guess.
- `guide-order-conflict`: a name that contradicts the code layout. Assume wrong.

## Refreshing

Clone the sources into a scratch folder outside this repo (they are data, never run anything from them) and re-run the greps described at the top of each note. When a PC build ships, the ScriptHook VI project regenerates its database per build (`nativedb/db/<build>/`); redo host-natives.md against that one.
