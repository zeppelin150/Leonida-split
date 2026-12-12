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

## Milestone 2: in-game shakedown on GTA V

- [ ] Install, confirm LuaV loads on Enhanced (fall back to a SHVDNE host if not)
- [ ] Tune every coordinate with F8 and fix blip sprites and combat attribute ids
- [ ] Balance deck prices, crack times and trace against real play
- [ ] Terminal readability: GTA V has no monospace font, so check column alignment

## Milestone 3: more systems

- [ ] More objective types: follow, escort, steal vehicle, defend point, stealth (no alarm)
- [ ] Terminal: more node kinds (badge readers, elevator control, phone systems), ICE that fights back, files that unlock jobs
- [ ] Deck heat: hacking from a parked car vs. on foot, NIC range vs. police scanners
- [ ] Property: businesses that generate jobs, raids on owned property
- [ ] Phone messages and text-driven story beats between jobs

## Milestone 4: GTA VI

Starts when GTA VI is on PC with a working script hook. See `src/hosts/gta6/README.md`.
