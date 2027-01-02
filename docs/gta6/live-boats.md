# Boats the player owns

Two files come out of one design. `NAME.glb` is the whole boat at rest, like every other model: for copies and for far away. `NAME_live.glb` is the same boat, with the same origin, for the one the player owns. In it every moving part is a node of its own, and all the rest is the node `boat`. Both are in the file's own axes: x starboard, y up, z aft. The sea is at y = 0.

Try it with `cayo_helm_bench_01`, a raft with a helm, a sliding door and two engines under a hatch: `python3 tools/models/forge.py build cayo_helm_bench_01 --out FOLDER`.

## Parts

A node stands at its pivot and isn't turned. A node under another one rides on it. Names are unique, and the first number is the helm: `wheel_1`, `throttle_1_port`, `throttle_1_starboard` (one engine: `throttle_1`), `joystick_1`, `switch_1_nav_lights`, `start_1_port`, `stop_1_port`, `screen_1_2`, `compass_1`, `seat_1`, `door_saloon`, `hatch_engine`, `platform`.

Each has these `extras`:

| Key | What it says |
|---|---|
| `role` | wheel, throttle, joystick, switch, start, stop, compass, seat, door, hatch, platform, screen; and the helpers light, page, strut |
| `kind` | `turn` (degrees about the axis), `slide` and `press` (metres along it), `screen`, `show` (only there or not there) |
| `axis` | a direction. Turns follow the right hand, as in Godot |
| `from`, `to` | how far it goes. 0 is as the file has it. `to` is starboard, ahead, on, open |
| `label` | what the prompt calls it. Helpers have none |
| `box` | its lowest and highest corner about the pivot: to aim at, and as the body of a door or a lid |
| `station`, `side` | the number of the helm; `port` or `starboard` |

Some have more:

- **throttle**: `ahead`, the angle at which it goes into gear, the same ahead and astern. Less than that is neutral.
- **joystick**: leans about `axis` (ahead) and about `sideways` (to starboard), and turns about `twist` (clockwise).
- **switch**: `what`: nav_lights, deck_lights, cabin_lights, blower, bilge, horn, windlass, wipers, autopilot. `light` names a node to show while it is on. The file has all these lights showing, so hide them first. Start buttons have one, too, for a running engine.
- **screen**: one flat face with uv from 0, 0 at the top left to 1, 1, in a material that shines by itself. `size` is [width, height] in metres, `page` is chart, radar, engine or systems. On it rides `<name>_page`, a drawing of such a page. Hide it when the game draws on the face.
- **compass**: turn the card by her heading in degrees, 90 for east, and its N points north. The red line behind it shows where the bow is.
- **seat**: slides; `seat_1_roll`, the front of its cushion, folds up to lean on. A second place is `seat_1b`.
- **strut**: `follows` names the lid it belongs to, and `steps` has eleven values for 0, 1/10, 2/10 ... of the lid's way. Take what lies between them: degrees for the tube, metres for the rod that rides on it.
- **door**: shut in the live file, open in the boat at rest.

## The node `boat`

It has `made`, `solid` and `lamps` as every model has. `solid` leaves the moving parts out; they have their `box`. `lamps` are all that shine; use the rig's `lights` for those that a switch turns on.

## The rig

`extras.rig` of the scene:

| Key | What it holds |
|---|---|
| `stations` | `name`, `eye` (somebody in the seat), `look` (a point to look at), `stand` (feet, behind the wheel) |
| `lights` | `what`: nav, deck, cabin, anchor, underwater; `at`, `tint` |
| `service` | `what`, `at`, `label`, and `side` if it belongs to an engine |
| `engines` | `count`, `kind`: diesel or hybrid, `hatch`: the part one opens to get at them |
| `water` | `length` and `beam` at the waterline, `draught`, `outline`: points round her there, `low`: height of her lowest floor |
| `drive` | `kind`: planing or displacement, `cruise_knots`, `top_knots`, `mass_t` |
| `boarding` | where one steps aboard |

What there is to service: oil, dipstick, oil_filter, fuel_filter, impeller, belt, coolant, air_filter, motor (the electric one), strainer, water_trap, battery, inverter, generator, fire_bottle, bilge, panel.

A floor below y = 0 lies under the sea that the game draws. Keep the water out of `outline` while the player is aboard, or it stands in the engine room.

## For whoever draws a boat

`with m.part(name, at=, role=, kind=, axis=, to=(from, to), label=)` round what moves, `m.rig(...)` for the rest; places and axes are those of the frame at hand, and the shop turns them into the file's. Of `water` only `low` has to be given: the rest is measured. `forge.py build` names what is missing. The parts in `helms_more.py`, `engines.py`, `engine_room.py` and `openings.py` do all this by themselves.

## In the walkthrough

Every `NAME_live.glb` in the models folder whose name is in `BOATS` in `tools/engine/godot/live_berth.gd` lies at the jetty along the north side of the promenade on Cayo Hueso. Each adds a stop, so `[` from the first place goes to them. Without such files nothing changes. A boat that isn't the player's can be boarded, sailed and serviced all the same; only what they own is kept where they left it.

| Script | What it does |
|---|---|
| `live_boats.gd` | buys them, lets one step aboard, says what E does, remembers where they are (`user://boats.json`) |
| `live_berth.gd` | the jetty, the signs, names, prices and berths |
| `live_boat.gd` | one boat: her parts, switches and lights |
| `live_motion.gd`, `live_foam.gd` | how she moves, what stops her, her wake |
| `live_engines.gd` | engines, tanks, batteries, and how worn each service point is |
| `live_helm.gd` | the seat at the wheel and its keys |
| `live_screens.gd`, `live_page_*.gd`, `live_paint.gd` | the screens |
| `live_depth.gd` | the depth of the water, out of `ground.bin` |
| `live_extras.gd` | the dry hull, sounds, rain on the windscreen |
| `live_file.gd` | reads the file |
| `live_test.gd`, `live_test_tools.gd` | play all of it: `-- --shots --helm=cayo_sport_62_01`, or several names with commas between them |

At the wheel: W and S move the throttles, X puts them in neutral, A and D turn the wheel, the arrows are the joystick below 4.5 knots, the right mouse button looks closer, Q or the mouse wheel change the range of the chart, E works what is in the middle of the view and E on nothing, or Esc, gets up. Elsewhere on board E does everything, and held down it services what one looks at.
