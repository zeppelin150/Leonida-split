# Adding an area to Leonida

How we would add new land to GTA VI, what stands in the way, and the order to work in. The formats themselves are in [map-formats.md](map-formats.md). This is a research plan that will run for months; update it as answers come in.

## What we're building

An island off the coast, populated with the game's own props, buildings and NPC types, plus new models from our generation pipeline where nothing in the game fits. An island beats pushing the map edge outward: the ocean and water rendering already exist, nothing has to be blended into Rockstar's terrain, and the only place our data has to join theirs is wherever we connect it (a bridge, a ferry route, a runway). Version one has no bridge.

We assumed it has to sit inside a 20 km world box. That now looks wrong: the box is the pause map's, and the grid that matters for us is the water's ([testing-in-rage.md](testing-in-rage.md#the-20-km-box-is-probably-not-a-limit)). It would be its own map group, switched on by the story branch.

## Target

![Expansion target: Leonida with the Bahamas, a Jacksonville-style city and the Springs](expansion-target.png)

The long-term target adds three regions: **the Bahamas**, and a northern landmass holding **Jacksonville** and **the Springs**, joined to Leonida by an isthmus rather than blended along the coast.

For comparison, the current Leonida (a reference map; the back and search buttons are from the phone screenshot it was taken from):

![Reference: Leonida as it is today](leonida-reference.png)

Set side by side, the new land in the target is:

- **The north**: everything above Lummox County, which is the northern edge today. Half Moon Bay, the Springs, Southern Ridge and the city in the north-east, which is Jacksonville. The target image labels that city Port Gellhorn, but Port Gellhorn is already a GTA VI place name, so the city needs its own name to avoid a clash. The target draws the north as continuous land; we build it as its own landmass joined by an isthmus.
- **The Bahamas**: the island chain south-east of Vice Dale County.
- **A long key chain** along the southern edge of the target, below the existing Keys. Not yet decided whether it is in scope.

The first two pieces, Cayo Hueso (Key West) and Islas del Sol (the Bahamas), are built as far as they can be without the game: terrain, roads, buildings, traffic, people, boats and wildlife on both, flights between them, and fourteen events on Cayo Hueso. See [islands.md](islands.md), [islas-del-sol.md](islas-del-sol.md) and [events.md](events.md). The newer overview map in `maps/overview.png` replaces the target image for size and position.

Build order, easiest first, because each one proves tooling the next needs:

1. **The Bahamas.** An island chain: no blending into Rockstar's terrain, no joining the road graph, reached by boat and plane. New work is the sea: shallow reef water, seabed collision, diving, boat paths. Resorts, marinas and small towns can reuse the Keys' assets. Offshore banks suit the hacking missions.
2. **The Springs.** On a new northern landmass that is built as its own island and joined to Leonida by a narrow **isthmus**, so the only blending is at that one neck of land. Mostly nature: instanced vegetation and little population. New here: the isthmus join (terrain, a road or two into the global graph, navmesh across the seam) and inland water.
3. **Jacksonville.** On the same northern landmass. A full city: dense buildings and LOD chains, interiors, traffic, pedestrian navmesh at scale, a river with bridges. Its highways reach the mainland only through the isthmus. Done last, on tooling proven by the first two.

The hard requirement was the world box (see the correction above; the water grid is the one to grow): we assumed land outside its 20 × 20 km won't work, and the plan as drawn needs about 22 × 29 km. We assume that means patching the game at runtime from a script-hook plugin, not only editing data; confirming that is the first launch-day test.

## Ground rules

- Building waits for the PC release and works only from our own install. The Xbox research in map-formats.md is a set of leads, not something we build from.
- We don't break the archive encryption. If the PC loader refuses unencrypted add-on content, we stop and look at the legal side before going any further.
- Rockstar's September 2026 guidelines forbid combining "maps, locations, characters, storylines, in-game assets" from one Rockstar title into another, so nothing comes from GTA V, RDR2 or IV. Reusing VI's own assets inside VI is fine. The guidelines quoted publicly don't ban new map areas built from our own assets. The mod stays private either way.

## Art is not the bottleneck

Our pipeline generates models with Hyper3D Rodin and pushes them into Blender. Rodin Gen-2 defaults to a quad-dominant mesh at medium density with PBR materials; it takes a polygon budget and exports GLB, FBX or OBJ, and Gen-2.5 adds a low-poly topology mode. What it hands over is a good source model, not a game asset. A "game-ready" stage in Blender has to add:

- **A LOD chain**: decimated versions down to a very simple distant one, with the HD → LOD → SLOD naming the engine expects.
- **Collision**: simplified bounds with the right surface ids, separate from the render mesh.
- **Material conversion**: Rodin's albedo, normal, roughness and metal maps converted to RAGE shader slots. Known for GTA V; unknown for VI until PC.
- **Vertex colours**: GTA uses them for shading and tint. A GTA V converter, PropConverter-V, does this and is a model to copy.
- **Archetype and placement data**: bounding box, LOD distance, flags, and the placements with their LOD parent links.
- **A consistent look**: texture density, wear and palette matched to Rockstar's, using in-game screenshots as Rodin references. An island built from generated models drifts from Rockstar's look unless the whole set is guided this way.

Terrain is the one piece Rodin won't make. Florida is flat; real elevation data for the Keys brought into Blender is a reasonable start.

Decision, 27 December 2026: map work is not prototyped on GTA V, because its world tools and engine are a generation behind. This stage stops at a clean Blender file until VI has an exporter. For reference, Sollumz does that job for GTA V: it reads and writes drawables, collision, map data and archetype definitions and handles LOD hierarchies across map files. When VI has a Blender exporter, only the last step changes, the same way the script host swaps.

## The overlays are the real work

A building only works in the game when the layers the engine runs on agree with it. The engine code (pathfinding, physics, traffic, the bird's flight) stays Rockstar's and acts on whatever data it loads, so the job is producing that data correctly. Some of its meaning can only be learned by watching the game run.

| Layer | What it does in the game | Known | To find out |
|---|---|---|---|
| Render geometry and LOD | What you see, near and far | Placements, LOD links, archetypes | How the engine fills gaps near the camera; bundle names |
| Collision | Standing, bullets, cars, footsteps, grip | Bounds layout, surface ids | Material flag bytes, one geometry pointer |
| Navmesh | Where NPCs walk and how they route | Tile layout, polygons, some flags | Edge records, links across tile borders, most flags, `CHVT` |
| Road graph | Traffic, lanes, speeds, junctions | Nodes, links, most flags | A few flags; how to join new roads to the global graph safely |
| Height map | Unknown: perhaps flying AI, water, distant terrain | Layout | What reads it and which of the two copies |
| Ambient life | Pedestrians, animals, birds, scenarios | Little | Nearly all of it |
| Audio zones, water, lighting | Sound, sea, sky and light pollution | Nothing yet | All of it. In GTA V, maps placed far from Los Santos had wrong skies because there was no light pollution there |

Navmesh links across tile borders matter most. A navmesh that is right inside every tile but doesn't join its neighbours leaves NPCs frozen at tile edges.

## How we fill the gaps

1. **Read the formats.** The community specs, kept current in map-formats.md.
2. **Change one thing and watch.** On the PC build, flip one navmesh flag on one polygon and see whether peds avoid it; remove one cross-tile link and see where they stop. Cheap, trustworthy, and how most of GTA V's formats were worked out.
3. **Targeted disassembly.** For what testing can't show, read only the engine functions that load and use navmesh tiles, collision and the height map, with Ghidra on the PC executable from our own install. A few hundred functions, not the whole game. It runs on a local machine; a full Ghidra analysis is too heavy for a cloud workspace.

## From blockout to the game

What we have now is a whitebox: the right things in the right places at the right size, wearing stand-in shapes. Getting it into RAGE is four separate jobs, and only the first is finished.

1. **Placements.** `tools/terrain/handoff.py` writes every object with its model name, world position, rotation and detail level, in the text form of GTA V's map files, one file per 512 m square, plus parked cars as car generators. GTA VI's format is an evolution of that one ([map-formats.md](map-formats.md)). When a writer for VI exists, this is its input.
2. **Models.** Objects named after Rockstar's models need nothing made: the game already has them and the file only points at them. Their sizes, facing and pivot points are read from the published lists of the real map ([real-map.md](real-map.md)), and `handoff.py` sets each one down by them, with the doors, lamps and details that go with it. For 54 models the angle is still a guess. Everything named `cayo_` has to be modeled, given detail levels and collision, and converted. The handoff lists them with sizes and counts.
3. **Ground.** The terrain, the seabed, the roads and the grass map are ours from end to end. They are cut into tiles in Blender and need the same conversion as models, plus surface types for footsteps and grip.
4. **The overlays** in the table above: navmesh, traffic lanes, scenario points for people and animals, water, the height map. The data behind each one is already saved in the repo's own form.

Jobs 2 and 3 can go on now up to the last step. That last step, writing files the game will load, waits for the PC version and an exporter.

## Generating navmesh

Rockstar builds navmeshes offline with internal tools, so we need our own generator. GTA V's community never had a good one: CodeWalker's navmesh editing stayed marked work-in-progress, and the author of a later navmesh exporter wrote that there had never been a proper way to export them. Most custom GTA V maps have no walking NPCs for that reason.

The plan is a navmesh compiler: collision geometry from Blender → Recast (the standard open-source navmesh generator, which outputs walkable convex polygons, the same shape RAGE uses) → RAGE 128 m tiles with flags, edges and cross-tile links. The collision and Recast half can be built and checked now, outside any game. Writing RAGE tiles waits for the VI format answers in the table above.

## What GTA V tells us to expect

- **Tooling comes late.** CodeWalker, the editor GTA V map mods depend on, started in early 2017, about two years after GTA V reached PC. The OpenIV team's Liberty City port had been in the works since GTA V launched.
- **Engine limits bite.** French Riviera V's Enhanced build can't load the whole map without crashing, possibly from ray-tracing limits; its Legacy build makes the traffic-path fix optional because it crashes in places. VI is a heavier, ray-traced engine, so expect tighter limits.
- **Empty maps are the norm.** A fan-made GTA 6 map in GTA V reused V's assets and had no traffic or pedestrians. Populating an area is the hard part.
- **Streaming custom content works.** MapLoaderAuto streams MapEditor XML maps by player location, so script-placed content is a usable fallback for small areas before full map tooling exists.

## Phases

| Phase | What | Needs |
|---|---|---|
| 0, now | Neutral island description in the repo (terrain, districts, placements, roads, NPC zones, interiors); game-ready Blender stage; Recast half of the navmesh compiler | Nothing from VI |
| 1, PC launch | Run the launch-day tests below; confirm formats on PC against map-formats.md | PC release |
| 2 | Script-placed dressing and reused interiors inside Leonida (the homes, clinics, hacking targets) | A script hook |
| 3 | GTA VI writers for placements, archetypes, interiors and collision; small new interiors | Phase 1 answers |
| 4 | The island: terrain, navmesh, roads, height map, ambient life | Navmesh and road-graph answers |

## PC launch-day tests

1. **Unencrypted add-on archive.** Build the smallest possible archive with one placed object, register it through a content manifest, and see if it loads. If it does, the encryption question is closed. If not, try the loose-file override route that VISE used on console.
2. **Format check.** Pick ten placements, one interior, one collision bound, one navmesh tile and a stretch of road graph, and compare them field by field with map-formats.md.
3. **Map group switch.** Disable an existing map group from script and confirm the area disappears, then re-enable it. That is the mechanism the island would use.
4. **Height map.** Edit a sample under open sea and see what, if anything, changes (water, flying AI, distant terrain).
5. **World box.** Find where Leonida's coastline sits inside the height map's box, then place one object and one navmesh tile just outside it and see whether they load, collide and get walked on. Then enlarge the box (height map bounds and rows first) and repeat. The plan as drawn depends on this working.
6. **The hidden film set.** Fly over (1792, -7168), west of Isla Rosa, with no scene playing. If there is only sea, ignore it from then on. If the hills are there, try to switch them off with `REMOVE_IPL`; don't move the set ([real-map.md](real-map.md)). Boats don't get there in the game as it ships: motors die about where the square begins.
7. **The edge of the sea.** On a console a boat's motor died 2.5 km off the coast. Find the two limits behind that on the PC version and hold them off inside our own area ([islands.md](islands.md#the-world-box-has-to-grow)). Then see what else stops: 5 km out, put down a person, a car and a boat, give each something to do, fire a shot and move the free camera. Without this neither chain can be reached.
8. **Limits.** Count pools and streaming budgets where they can be read, before we start stacking new objects.

## Open questions

- Does the PC loader accept unencrypted add-on archives or loose files?
- Is the world box fixed, and what happens to content outside the height map?
- How are navmesh edges and cross-tile links stored?
- What do `CHVT` resources hold?
- Which height-map copy does the game use, for what?
- How are ambient life and birds placed: scenario points, zones, or something new in VI?
- Can a new road join the global graph without rebuilding the whole thing?

## Sources

- Rodin Gen-2 settings: https://runware.ai/docs/models/hyper3d-rodin-gen-2/guides/topology-and-polygon-budget
- Rodin Gen-2.5: https://80.lv/partners/hyper3d
- Sollumz: https://github.com/Sollumz/Sollumz and https://docs.sollumz.org/
- PropConverter-V: https://github.com/LN-Development/PropConverter-V
- CodeWalker: https://github.com/dexyfex/CodeWalker and https://www.gta5-mods.com/tools/codewalker-gtav-interactive-3d-map
- Navmesh exporter note: https://www.gta5-mods.com/tools/navmesh-to-openformats-exporter
- French Riviera V: https://www.gta5-mods.com/maps/french-riviera-v
- MapLoaderAuto: https://www.gta5-mods.com/scripts/maploader-pro
- Liberty City and OpenIV: https://www.tweaktown.com/news/55700/liberty-city-coming-gta-thanks-new-mod/index.html
- Fan GTA 6 map in GTA V: https://gamesradar.com/games/grand-theft-auto/sick-of-waiting-for-gta-6-one-modder-has-put-its-map-into-gta-5-and-you-can-try-it-out-right-now
- Rockstar's mod guidelines: https://www.gamesradar.com/games/grand-theft-auto/ahead-of-gta-6-rockstar-releases-modding-guidelines-that-axe-new-missions-maps-ports-and-more-respect-our-games/
- Format research: see the sources table in map-formats.md
