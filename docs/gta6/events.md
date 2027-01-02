# Things that happen on the islands

Sixteen events that play out by themselves, a timetable for every boat, and weather. Fourteen are on Cayo Hueso and the last two are on Islas del Sol. They run in the Godot walkthrough (`tools/engine/godot/`), where you watch them. Nobody plays them yet: "the player" in the notes below is a stand-in figure.

In the walkthrough, Tab lists the events and Enter starts one. V watches whichever is running, and moving takes the camera back. Left alone, they also start by chance, one at a time, at the hours below.

## The events

| Event | Script | Hours | Chance in a day | Fair weather only |
|---|---|---|---|---|
| Flight 419 goes down | `ev_flight.gd` | 8:00 to 16:00 | 5% | yes |
| Bank robbery in Old Town | `ev_bank.gd` | 10:00 to 16:00 | 12% | |
| Raid on the Livestock flats | `ev_raid.gd` | 20:00 to 4:00 | 14% | |
| Shark attack on divers | `ev_deep.gd` | 11:00 to 15:00 | 18% | yes |
| Pickpockets at the cruise port | `ev_port.gd` | 9:00 to 10:00, lasts all day | 75% | yes |
| Yacht fire in the harbor | `ev_yacht.gd` | 6:00 to 22:00 | 2% | |
| Narco boat intercepted | `ev_narco.gd` | 5:00 to 23:00 | 40% | yes |
| Narco submarine passing | `ev_narco.gd` | any | 22% | |
| Martillo and the pier fisherman | `ev_fishing.gd` | 8:00 to 19:00 | 14% | yes |
| Martillo and the surfboard fisherman | `ev_fishing.gd` | 8:00 to 18:00 | 7% | yes |
| Martillo sinks a dive boat | `ev_deep.gd` | 10:00 to 16:00 | 4% | yes |
| Martillo hunts a swimmer | `ev_deep.gd` | 9:00 to 18:00 | 6% | yes |
| The dealer at the dance floor | `ev_night.gd` | 21:00 to 23:00 | 80% | |
| House parties across the island | `ev_parties.gd` | 19:00 to 20:00, lasts all night | 70% | yes |
| Merryweather takes a block of Isla Rosa | `ev_block.gd` | 6:00 to 18:00 | 30% | |
| Night raid on Cayo Secreto | `ev_fort.gd` | 0:00 to 4:00 | 20% | yes |

- **Flight 419.** A 747 takes off, meets a flock of pelicans, loses its engines and ditches off the south beach. It floats for a while, and sixteen boats and jet skis take the passengers to the beach. Then it sinks mostly whole and stays as a dive site.
- **The bank.** Four robbers in Banco Guardia, the old Casa Guardia building. Police block the street and come off worse. The front windows go, people are caught in the open, and a Merryweather APC drives over from the key and takes the front of the building apart. The front is repaired the next morning.
- **The raid.** Two vans, four men in each, up the stairs at both ends of a block of raised flats. They meet at one door and kick it in. Two or three of them die, and most of the people inside. The van that leaves with fewer people is stopped by the police. The other goes round the block and swaps to a car left in a yard.
- **The block.** On Isla Rosa. Merryweather and a stand-in for Jason go through the gang's own yard, five down the alley and four over the roof. The design it belongs to is in [isla-rosa-fights.md](isla-rosa-fights.md).
- **The night raid.** Four swimmers land on the side of Cayo Secreto with no dock, lie in the rocks while the beach patrol goes past, and go in by the gap in the wall. They cut the generator and every searchlight goes out. One guard gets to the bell by the generator, both barracks empty into the yard, and the boss leaves by his own dock while they fight behind his house. A Valkyrie takes the four off from the north corner of the yard.
- **The pickpockets.** Five thieves work the cruise passengers while police walk the square. Most are caught. One or two get away at closing time and take the wallets to a trailer on Livestock Island you can walk into.
- **The yacht.** Smoke, then fire. The fire boats' water is what sinks her. Two mornings later the flat sign boat comes out with its crane, lifts her and tows her away.
- **Narco boats.** A go-fast far offshore with a helicopter over it and two cutters closing. The crew dump bales, then give up. They are either towed in or get away.
- **Narco submarines.** A low grey hull heading north-east. Two more lie sunk and can be found.
- **Martillo** is one very large hammerhead. He pulls a man off Mile End Pier by his own line, takes another off a surfboard, lands on a dive boat and sinks it, and comes for a swimmer who has speared too many fish. He sometimes misses.
- **The dealer** sells at the dance floor in a hood from ten, walks to an open jeep at ten past two and drives it to an old house in Old Town. The ground floor is a lab, and you can walk in.
- **House parties** start on Livestock Island and move four times, picking up people, ending at the Cigar Baron's House at sunrise. Never at the hacienda.

Nothing shows blood. People who are shot fall over.

## How they are built

`tools/terrain/event_*.py` works out where everything happens and writes it into the placements file: routes on real lanes and over real water, ways on foot that go round buildings, spots to stand that nobody else is using, camera positions with a clear view. The scripts in the walkthrough only play it. If the island changes, run `populate.py` again and the events move with it.

An event script is a list of steps with waits between them. It asks for cars, boats and people by name and gives them back when it ends. A port to GTA VI keeps the staging data and rewrites the steps with the game's own tasks.

Every event ran start to finish without errors, and each was watched on screen. Four times a second, everyone in it was also checked against every building, to find people walking through walls. The party guests did, and so did the squad in the block fight. Both now go round.

## Boats and their hours

Where a boat is depends only on the clock (`fleet_plan.py`), so skipping hours puts everything where it belongs.

| Boats | Out | Back | Stay in for |
|---|---|---|---|
| Dive boats, one for each of seven sites | 5:30 to 8:00, by distance, on site from about 8:30 to 15:30 | 18:00 to 21:00 | rain |
| Eight shrimp boats | 3:30 to 5:00, dragging deep water all day | by 20:40 | storms |
| Four lobster boats | 5:00 to 6:00, five stops at their traps | 16:00 to 20:00 | storms |
| Raft-ups off Boca Grande and in the Marqués | 8:30 to 10:00 | by 22:30, silent from dark | rain |
| Nine yachts, between fourteen anchorages | 7:30 to 10:00 | evening | rain |
| Mega yachts, two to seven at once | stay for days, leave and come back | | |
| Cruise ships | one a day, one every second day | | |
| Coast Guard and Merryweather boats | day and night | | |

Until their day starts, the raft-ups' boats lie off the east side of Livestock Island, nearest the far keys.

No two boats share a place. Each gets its own spot at anchor, lying with its bow to the wind, and berths face open water so nobody is shut in. The fleet is planned twice: once to see where everything lies, and again so that every route goes round it. `fleet_check.py` then follows each hull along its whole round, turning as it turns in the engine, and lists any that crosses land, a quay, a dock or another boat. The list is empty on both islands.

Dive boats and shrimpers leave from the new port on Fleming Key, outside the breakwater (`keys_port.py`): three docks, a fish house, an ice house, a fuel dock, nets and traps. No cargo ship calls there.

**Cargo ships** pass offshore on a five-day cycle: seventeen sailings in four lanes, some with the bridge at the stern and some with it forward. The nearest lane is 2.9 km south of the island. The northern one turns south between the Marqués atoll and Islas del Sol, at least a kilometre from both, and passes 600 m south of Leonida's own Keys; past the airport there all four keep at least 1.2 km offshore. The hulls are ours and simple:

| Hull | Size | Model |
|---|---|---|
| Container ship, bridge aft | 240 × 32.2 m | `cayo_container_ship_aft_01` |
| Container ship, bridge forward | 300 × 48.2 m | `cayo_container_ship_fwd_01` |
| Feeder, bridge forward, five 40 ft bays | 107 × 20.6 m | `cayo_feeder_ship_fwd_01` |
| Bulk ship | 142 × 22 m | Vice City's port has one, `po_02c_cargo_ship_hull_01` |
| Coaster | 68 × 11.5 m | `prefab_am_cargo_ship_s_bow_01` and its other pieces |

## Weather

`weather.gd` changes the sky, the light, the sea and the sound: fair, cloudy, rain and storm, picked for each stretch of the day. O steps through them, starting with cloudy. In rain the beaches, the promenade, the boat parties and the yachts empty. In a storm the working boats stay in too, and it thunders.

## Evenings at Hacienda Tapia

From half past six until three about sixty guests stand about in the courtyard, round the pool, in the forecourt and out at the pavilion on the west beach. It isn't an event and there is nothing to trigger. The towers, the boom and the patrol boats that used to be here are on [Cayo Secreto](islas-del-sol.md#cayo-secreto).
