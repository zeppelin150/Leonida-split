# Sizes

One line for each class: what to build. All heights are metres over the sea. The rail is measured at the bow, amidships and at the stern; the house from its front to its after end as shares of her length, counted from the bow. The page behind the name has the real vessels these numbers come from with their sources, the proportions in detail, what makes her recognisable, how she wears, and the mistakes models of her usually have. `classes.json` holds the same numbers for `check_boat.py`: change both together.

| Class | Ours | Long | Beam | Draught | Rail | House | House top | Highest point |
|---|---|---|---|---|---|---|---|---|
| [Wooden Caribbean fishing skiff with an outboard, 21 ft](classes/skiff.md) | `sol_wooden_skiff_01 to 06` | 6.4 | 1.85 | 0.17 | 0.85 / 0.52 / 0.52 |  |  | 1.2 |
| [Party pontoon, 30 ft](classes/pontoon.md) | `cayo_pontoon_party_01 to 02` | 9.5 | 3.05 | 0.36 |  |  |  | 2.6 |
| [Florida Keys lobster and crab boat, 38 ft](classes/lobster_boat.md) | `cayo_lobster_boat_01` | 11.5 | 3.9 | 0.9 | 1.65 / 0.97 / 0.85 | 24% to 54% | 2.85 | 5.5 |
| [Keys dive charter boat, 46 ft](classes/dive_boat.md) | `cayo_dive_boat_01` | 14 | 4.88 | 0.95 | 1.95 / 1.28 / 1.17 | 16% to 47% | 3 | 7 |
| [Gulf shrimper, double-rigged, 68 ft](classes/shrimp_boat.md) | `cayo_shrimp_boat_01` | 20.7 | 6.1 | 2.1 | 3.2 / 1.7 / 1.9 | 17% to 49% | 4.6 | 13.7 |
| [Hybrid cruiser with a solar roof, 42 ft](classes/hybrid_cruiser.md) | `cayo_hybrid_42_01` | 12.8 | 4.15 | 0.8 | 1.65 / 1.5 / 1.4 | 33% to 74% | 3.05 | 3.9 |
| [Hybrid cruiser with a solar roof and a flybridge, 56 ft](classes/hybrid_cruiser.md) | `cayo_hybrid_56_01` | 17.1 | 4.9 | 1.25 | 2.35 / 2.05 / 1.8 | 31% to 75% | 5.95 | 6.9 |
| [Italian flybridge yacht, 62 ft](classes/sport_62.md) | `cayo_sport_62_01` | 20.2 | 5.16 | 1.75 | 2.75 / 2.65 / 2.5 | 29% to 74% | 6.8 | 8.2 |
| [Fast flybridge motor yacht, 88 ft](classes/yacht_fast.md) | `cayo_yacht_01` | 27 | 6.2 | 2 | 2.9 / 2.7 / 2.5 | 28% to 81% | 6.5 | 8.5 |
| [Old wooden motor yacht of two storeys, 88 ft, with a steadying sail](classes/yacht_classic.md) | `cayo_yacht_02` | 27 | 6 | 2.7 | 4.1 / 2.6 / 2.7 | 31% to 73% | 7 | 13.5 |
| [Three-deck motor yacht, 157 ft](classes/mega_yacht.md) | `cayo_mega_yacht_01` | 48 | 9.5 | 2.65 | 4.6 / 3.1 / 2.9 | 21% to 81% | 10 | 15 |
| [Coast guard cutter with a flight deck, 210 ft Reliance class](classes/cutter.md) | `cayo_coastguard_cutter_01` | 64.2 | 10.4 | 3.2 | 6.8 / 5.1 / 5.1 | 25% to 58% | 12.35 | 23 |
| [Small Caribbean container ship with her house at the bow and two cranes](classes/feeder.md) | `cayo_feeder_ship_fwd_01` | 107 | 20.6 | 4.2 | 7.4 / 4.7 / 4.7 | 9% to 17% | 14.8 | 24.7 |
| [Panamax container ship of the 1990s, house aft](classes/container_aft.md) | `cayo_container_ship_aft_01` | 245 | 32.2 | 5.6 | 10.5 / 8.8 / 8.8 | 71% to 76% | 31 | 43.4 |
| [Twin-island container ship, bridge a third from the bow, funnel far aft](classes/container_fwd.md) | `cayo_container_ship_fwd_01` | 300 | 48.2 | 5.6 | 13.5 / 11.5 / 11.2 | 35% to 39% | 40 | 47 |
| [Smugglers' low-profile vessel, loaded](classes/narco_sub.md) | `cayo_narco_sub_01` | 16 | 2.6 | 1.25 |  |  |  | 1.15 |
| [Aircraft life raft for 20 persons with its canopy up](classes/liferaft.md) | `cayo_life_raft_01` | 3.6 | 3.6 | 0.05 |  |  |  | 1.45 |
| [Wreck of a concrete freighter of 1919, aground](classes/concrete_ship.md) | `sol_concrete_ship_01` | 85.9 | 14 | 5 |  |  |  | 9.7 |
| [Steel freighter broken in two on the sea floor](classes/freighter_wreck.md) | `cayo_wreck_freighter_01` | 81.8 | 12.25 | 0 |  |  |  | 21.9 |

## Notes

- **Skiff**: the motor is the highest thing on her, unless she has a canopy or carries lamps.
- **Pontoon**: nearly every one is 2.59 m wide, because that is what may go on the road. Ours has the widest made, for the seven people who dance on her.
- **Shrimper**: the folded outriggers are higher than the mast.
- **62 ft yacht and 56 ft hybrid**: the house top is the top of the hard top, as on the fast yacht.
- **Hybrids**: no real one has exactly these lengths; the numbers lie between neighbours, see their page.
- **Old motor yacht**: of two storeys, like a converted trawler. The wooden ones of the 1920s have one storey and a rail only 1.7 m high amidships; their sizes are on the same page.
- **Cutter**: the smallest real one with a flight deck. Without it, draw a 46.8 m Sentinel. Nothing real lies in between.
- **Container ships**: drawn light, so their hulls stand higher out of the water than the published draught suggests. See [containers.md](containers.md) before changing a length.
- **The two wrecks** still have the shape of our first version: the concrete ship should be a rib cage that carries one long deck, and only her front 52 m still stand; the freighter should be 82 m long, in two halves, without bright paint. Their pages say how.

## Adding a class

Three real vessels with published length, beam and draught, a photo from abeam to measure on, then a page in `classes/` with the same headings, a line here, an entry in `classes.json` and her photos in [photos.md](photos.md). Say where every number comes from; leave out what you could not find.
