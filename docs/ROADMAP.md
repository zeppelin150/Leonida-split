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

- [x] Cayo Hueso and Islas del Sol: terrain, seabed, roads and districts (`docs/gta6/islands.md`)
- [ ] Block out buildings by district
- [ ] One finished Old Town block through the Rodin pipeline, to measure cost per block
- [ ] Expand the world box from 20 × 20 to about 21 × 27 km (PC release)
- [ ] Game-ready Blender stage after the Rodin pipeline (LODs, collision, materials, vertex colours, archetypes)
- [ ] Navmesh compiler: collision → Recast → RAGE tiles
