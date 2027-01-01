# Roadmap

## Milestone 1: framework on GTA V Enhanced (this commit)

- [x] Game-agnostic core with a host adapter
- [x] Data-driven missions: goto, eliminate, survive with waves, terminal, lose_wanted, wait
- [x] Combat tiers and ambient hardening
- [x] Property ownership with daily income, upkeep and stashes
- [x] Cyber deck built from store-bought parts, with programs and a workbench at home
- [x] GTFO-style terminal hacking against target networks, with trace, battery and RAM limits
- [x] Story flags and the chapter-four branch (dev-menu triggered)
- [x] Headless tests, standards check, packager, stubbed smoke test

## Milestone 1b: gear and body

- [x] Holsters, slings, rigs, bags, pockets; draw time; concealment; armour only from a plate carrier
- [x] Enemy awareness: unaware groups make you faster when your gun is visible (open carry, no police reaction)
- [x] Blood volume, bleeding, wounds by type and part, armour turning bullets into blunt trauma
- [x] Game-time healing, infection and sepsis, fractures, pain with adrenaline, scars
- [x] Treatment items and timed treatment, hospital after going down, debuffs and status HUD
- [x] Surplus stores and pharmacies

## Milestone 1c: v1 medical and native systems

- [x] Field kit is the hemostatic syringe only; it holds six game hours, then the wound reopens
- [x] Clinics: urgent care (no gunshots), back-alley doc, private surgeon with a retainer; visits cost money and time
- [x] Dressings shown on treated body parts (Jason's bandage pieces on GTA VI)
- [x] `host.features` so the mod defers to GTA VI's detection, Focus and Adrenaline

## Milestone 2: in-game shakedown on GTA V

- [ ] Install, confirm LuaV loads on Enhanced (fall back to a SHVDNE host if not)
- [ ] Tune every coordinate with F8 and fix blip sprites and combat attribute ids
- [ ] Balance deck prices, crack times and trace against real play
- [ ] Tune holster prop offsets and damage detection (bone ids, melee vs bullet)
- [ ] Balance bleed rates and healing against real fights
- [ ] Terminal readability: GTA V has no monospace font, so check column alignment

## Milestone 3: more systems

- [ ] More objective types: follow, escort, steal vehicle, defend point, stealth (no alarm)
- [ ] Terminal: more node kinds (badge readers, elevator control, phone systems), ICE that fights back, files that unlock jobs
- [ ] Deck heat: hacking from a parked car vs. on foot, NIC range vs. police scanners
- [ ] Property: businesses that generate jobs, raids on owned property
- [ ] Phone messages and text-driven story beats between jobs

## Milestone 4: GTA VI

Starts when GTA VI is on PC with a working script hook. See `src/hosts/gta6/README.md`.

- [x] Harness design and a drafted host module (`docs/gta6/harness.md`)
- [ ] Probe attach points, test holster garments and draw clips on the PC build
- [x] Map format research and island plan (`docs/gta6/map-formats.md`, `docs/gta6/map-expansion.md`)
- [ ] Run the map launch-day tests on the PC build (`docs/gta6/map-expansion.md`)

## Milestone 5: new area (island)

Map work targets GTA VI only; it is not prototyped on GTA V. The design work can go ahead now, and the in-game work follows the phases in `docs/gta6/map-expansion.md`.

Decision, 30 December 2026: **Cayo Hueso goes into the game first**, because most of it can use models that are already there. Islas del Sol follows, and most of its models have to be made. Until then both are our white box: laid out, populated and walked in the engine with our own stand-ins, which fix how big each piece has to be.

- [x] Cayo Hueso and Islas del Sol: terrain, seabed, roads and districts (`docs/gta6/islands.md`)
- [x] Block out buildings by district, with parking, planting, ships, wrecks, animals, people and traffic lanes on Cayo Hueso
- [x] Day and night, flights, patrols and first daily routines, as data the script host can use
- [x] The same for Islas del Sol, with its own set of buildings (`docs/gta6/islas-del-sol.md`)
- [x] Islas del Sol rebuilt as separate islands round a bay: city, resort and airport in the south, Isla Rosa in the north, a cruise pier at the city, seaplanes, and sights copied from the real Bahamas
- [x] Isla Rosa as a crowded working island held by a gang: midrises, stilt houses, a cargo port, a camp for displaced families; the boss's fortress on Cayo Secreto; Hacienda Tapia without its defences (`docs/gta6/islas-del-sol.md`)
- [x] First design for the fights there, the data a script needs, and two of them to watch: a block taken by day, the fortress raided at night (`docs/gta6/isla-rosa-fights.md`)
- [ ] The operations on Isla Rosa and Cayo Secreto in the mission framework: block states, no-strike ground, the counterattack, pressure on the southern islands
- [x] Fourteen events that play out by themselves on Cayo Hueso, a timetable for every boat, cargo ships offshore, and weather (`docs/gta6/events.md`)
- [x] Cayo Hueso at the west end of its chain and the atoll at the east; both islands in one world in the walkthrough, with connector flights, private jets and a jet you can ride between them
- [x] The game's own Leonida in the walkthrough as a white box, with both islands in place: ground, streets, water, 15,000 buildings and half a million small things, from published lists (`docs/gta6/real-map.md`)
- [ ] The bridge that joins the Overseas Highway to Leonida's own Keys (3.0 km)
- [ ] More events, places to own and buildings to walk into on Islas del Sol (Isla Rosa's midrises can already be walked)
- [ ] Player script for the events: what you can do about them and what they pay
- [x] Finished models for the 302 designs that are ours, built as code in headless Blender instead of Rodin (`docs/gta6/models.md`, `tools/models/`)
- [x] Other looks for the 76 designs that stand most often, dealt out so that twins stand far apart (`tools/models/designs/variants.py`, `tools/engine/looks.py`)
- [x] Real sizes and companion pieces for the game buildings and docks Cayo Hueso points at; every lot refitted; the plants and props that turned out the wrong size swapped (`docs/gta6/assets.md`)
- [ ] The definition file each of those models needs, named in our map files
- [ ] Collision for the game's buildings we place, which don't bring their own
- [ ] Lift the limit at sea on the PC version. Motors die 2.5 km out, so neither chain can be reached until then; how it works is known (`docs/gta6/islands.md`)
- [x] A models folder for the walkthrough: any `.glb` named after a building replaces our stand-in on both islands (`tools/engine/godot/README.md`)
- [x] Hacienda island, far keys, reef lights, boat parties, dive sites and three places to own
- [x] Every object exported in the game's layout, with a list of the models to make (`tools/terrain/handoff.py`)
- [ ] An editor for our own island on top of the walkthrough: pick, move, copy and delete objects, with hand edits kept apart from the generated ones
- [ ] RAGE map files for what is ours on Cayo Hueso: ground in 120 m tiles, and models as they get finished (`docs/gta6/testing-in-rage.md`)
- [ ] Grow the water grid to reach both islands, and test whether land outside the pause map's 20 km box needs a runtime patch at all (PC release)
- [ ] The last step for RAGE: our far versions as `_lod` models, collision with surface names, archetypes
- [ ] Navmesh compiler: collision → Recast → RAGE tiles
