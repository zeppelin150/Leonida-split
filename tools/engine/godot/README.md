# Island walkthrough (Godot 4.5)

A first-person look at Cayo Hueso and Islas del Sol in a real engine, with the game's own Leonida beside them as a white box. It is a viewer for our layout, not the GTA VI port: no models, textures or code here come from the game.

```
python3 tools/terrain/engine_export.py build/terrain cayo_hueso_3 tools/engine/godot/island
python3 tools/terrain/engine_export.py build/terrain islas_del_sol tools/engine/godot/sol
python3 tools/terrain/air_link.py build/terrain tools/engine/godot
python3 tools/leonida/pack.py CACHE leonida.geojson.gz tools/engine/godot/leonida
python3 tools/terrain/game_models.py tools/engine/godot
```

Then open this folder in Godot 4.5 and press F5. The `island/`, `sol/` and `leonida/` folders, `links.json` and `originals.json` are generated and not kept in git. Without `leonida/` the walkthrough runs with the two islands only.

An exported build can be one file or four. `split_pack.gd` takes the ground of each island out into its own `.pck`, for places that refuse big downloads, and `packs.gd` finds those files again when the program starts.

| Key | |
|---|---|
| WASD or arrows, Shift, Space | Move, run, jump |
| F | Fly; Space up, C down, Shift faster |
| In the water | Swim where you look; Space up, C down, Shift faster |
| E | Use things: buy a place, ride the goods lift, board the jet |
| 1 to 9, 0, - and = | Jump to a place where you are |
| [ and ] | Step through every place here |
| B | On to the next of the three: Cayo Hueso, Islas del Sol, Leonida |
| J | To the jet you can ride in, at whichever island you're on |
| L | Looking at one of the game's buildings on our islands: to the real one in Leonida, and back again |
| Tab | List of events: up and down to pick, Enter to start |
| V | Watch the event that is running; moving takes the camera back. On the jet: the next seat or outside view |
| T, P | Skip an hour, stop the clock |
| O | Change the weather: cloudy, rain, storm, fair, then back to changing by itself |
| G | Global light on or off (heavier) |
| M, N, U, R, F5 | Models from outside, see below: the next one, our stand-ins and back, its own light, tip it over, read the folder again |
| Esc | Free the mouse |

## One world

Both islands are loaded at once, as far apart as they are on the map, so you can fly from one to the other. `main.gd` holds them. The island you're nearer to sits at the middle of the world, because positions 14 km from the middle lose their fine digits and things would tremble. Halfway over, the middle moves to the other island and takes you with it; nothing on the screen moves. `island.gd` is everything that belongs to one island. The one you're at runs in full. On the other only the flights, the boats and the lights go on.

## Leonida

`leonida.gd` reads `leonida.bin`, a square of 512 m at a time, and answers what you're looking at. It uses the game's own metres, and `main.gd` moves it along when the middle of the world moves. The ground is one flat grid used for every square and bent to the real heights in the shader, which also paints the streets (`leonida_ground.gd`). Small things come in by 128 m squares round you and are solid within 110 m (`leonida_things.gd`). `leonida_marks.gd` has the names you see from the air, the bridge still to build and the edge of the hidden film set. [docs/gta6/real-map.md](../../../docs/gta6/real-map.md) says where it all comes from.

While you're there, the people and traffic on the islands stand still.

Look at a stand-in for one of the game's buildings and the label gives its size in the game and the place where the original stands. L takes you there (`originals.gd`, from `originals.json`), to its front if nothing is in the way, else to another side or above it. L again puts you back where you were.

## The jet

`ride.gd` is a private jet waiting at whichever island you're on. J takes you to its steps and E boards it. It pushes back, taxis, waits for the runway, takes off, crosses and parks by itself: three and a half minutes to Islas del Sol, in along the city's south shore, and about five back, over the old port, past Hacienda Tapia and in over Old Town. V goes from the right window to the left, the flight deck and two views from outside, and the mouse looks round. E skips ahead to the landing once it's in the air, skips the taxi to the stand after it, and lets you off.

`links.gd` flies the connectors and the two other private jets, and `link_plane.gd` moves any of them along its line. They take turns on the runways with the planes in `flights.gd`. `hops.gd` flies the seaplanes to Isla Rosa, which need no runway, only daylight and a calm sea.

## Models from outside

Any `.glb` in a `models` folder beside the program, named after a building, stands everywhere that building's stand-in stood: `ky_34_house_03.glb` replaces all 14 of them. That goes for scans of the game's houses, Rodin landmarks and, one day, models exported from a PC copy of the game. `model_file.gd` reads the file, makes lighter versions for the distance and a simple shape to bump into, and shrinks pictures past 4096. `models.gd` puts the copies on their lots.

The first guess squares it with the lot and stands it on the ground. A file within about twice the stand-in's size is taken to be in metres; anything else is sized to the lot. With one in view, the middle mouse button gives it a quarter turn, the wheel turns it a little, Ctrl and wheel size it, Alt and wheel lift it, and the right button slides it. That goes for every copy and is kept in `models/fits.json`.

[tools/engine/scan](../scan/HOW_TO_SCAN.txt) has the steps for scanning a house from a console, a script that does half of them, and `names_list.py`, which lists every name a file can have.

`boot.gd` starts the program. If there is an `update.pck` beside it, the files in there replace the built-in ones, so a change to the scripts is a few kilobytes to send.

## The scripts

`daytime.gd` runs the clock and the lights, `flights.gd` the aircraft, `duty.gd` the base routines and patrol boats, `party.gd` the dance floor, the boat parties and their music, `beacons.gd` the reef lights and the searchlights on Cayo Secreto, `places.gd` the buildings for sale and the lift, and `grass.gd` the grass near you. `life.gd` moves people and animals, `traffic.gd` drives the cars and buses, and `crowd.gd` draws only the copies near you. Moving people and cars have no collision; cars brake for you.

`where.gd` finds each island's files. `stage.gd` runs the events: each `ev_*.gd` is one script of steps with waits, built on `event.gd`, with its people, cars and boats lent by `cast.gd` and its smoke and spray by `puffs.gd`. `fleet.gd` sails every boat on its timetable, `weather.gd` changes the sky and the sea, `doors.gd` opens doors, `sounds.gd` makes every sound from scratch. [docs/gta6/events.md](../../../docs/gta6/events.md) describes the events.

`shots.gd` takes test pictures: run with `-- --shots` and see the top of the file.

Money starts at $2,000,000 and is only for trying the doors. What you own is saved in the app's user folder.

Look at a building to see which GTA VI model it stands in for, which landmark belongs there, or that we still have to model it.
