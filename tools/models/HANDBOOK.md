# Making models

Every model is a short Python function that puts shared parts together. `forge.py` runs it in Blender without a window, ages it, writes `<model>.glb`, measures it and takes its picture. Better parts make every model better, so fix a part rather than work around it.

## The standard

The bar is what Rockstar has shown of Key Lento and the other towns in GTA VI. What those pictures have in common:

1. Anything you could put a finger behind is real geometry: lapped boards, shutter slats, balusters, brackets, rafter tails, roof seams, holes in breeze blocks.
2. Every edge has trim: corner boards, casings with sills and caps, fascias, drip edges, base and cap on every post.
3. Paint is old. It is chipped to grey wood along edges and low boards, dirty under eaves and sills, streaked below vents and coolers, green and brown near the ground.
4. No two boards match, ends are uneven, something has been replaced, something hangs a little crooked.
5. Six to ten materials on one building.
6. Two or three strong trim colours against a body colour, a little faded.
7. Roofs are busy: vents, stacks, ridge caps, coolers, dishes, patches, rust.
8. People live there: lamps, awnings, umbrellas, planters, hoses, crates, chairs, signs with raised letters, meters, conduits, washing.
9. Things are bolted together: post shoes, brackets, bolts, joists seen from below, stringers under stairs.
10. In the sea: piles with a dark tide band and barnacles.
11. Windows have depth: set back, with a room, blinds or curtains behind glass that reflects.
12. No edge is perfectly sharp.

Smart buildings (banks, hotels, the hacienda) follow the same list with less decay: clean paint, but still dirt in corners, streaks under sills and real mouldings.

## Conventions

- Metres. x runs along the front, **+y is the front**, z is up. The origin is the middle of the base at ground level.
- Keep to the size in `orders.csv`: lots are laid out for it. Roof overhangs may pass it as far as the stand-in's do. `forge.py check` complains when something is off.
- Ground can slope. Take foundations, piers and steps down as far as the stand-in goes (usually 0.5 to 1.2 m below zero; piles of things in the sea much further).
- Doors, floors and openings of places you can walk into, and anything the walkthrough puts on or in a building, must stay exactly where the stand-in has them. Read the stand-in's code (`tools/terrain/kit_*.py`) before you start.
- The word "Tiburón" is used nowhere. Invented names only, never real businesses or brands.
- File and function names, comments and docs: plain words, short. No file over 500 lines, no function with more than about nine branches. Comments say why, not what.

## A model

`designs/cottages.py` is the one to learn from: a small house finished to the standard, in short functions that the rest of its family shares. `designs/hacienda*.py` is a large one. The bare bones look like this:

```python
"""Cottages of Islas del Sol."""
from parts import porch, roofs, walls, windows
from parts.doors import Door
from parts.windows import Window
from shop.order import model
from shop.solids import beam, box


@model("sol_clapboard_cottage_{:02d}", range(1, 11), dirt=1.1)   # extra words go to finish(): dirt, tide, soil (a colour), ground, deep
def cottage(m, n):
    body = ["butter", "seafoam", "coral"][n % 3]
    spots = [(1.3, .75, Window(.85, 1.35, shutters="louvre", shade="teal")), (3.4, 0, Door(.92, 2.08, tint="teal", transom=.3))]
    with m.along((3.3, 2.2), (-3.3, 2.2), .6):                   # the front wall, seen from outside, left to right
        walls.siding(m, walls.gable(6.6, 2.75, 1.5), [u.hole(x, z) for x, z, u in spots], tint=body, age=.5)
        for x, z, u in spots:
            with m.at(x, 0, z):
                u.draw(m)
```

Names in `@model(...)` are plain text, and the numbers a written-out range or tuple: `forge.py` reads them without running the file.

Designs and parts may import only what Blender brings along, which is numpy and bpy. scipy, opencv and Pillow are for `pictures/`, which make the textures once.

Run `python3 tools/models/forge.py parts` for a list of all shared parts, file by file. `parts roofs porch` gives the arguments and the cost of everything in those files, and `parts palm` every part that speaks of a word. Read the part's code when in doubt; the files are short.

### Where to find it

Import the file and say where a thing comes from (`porch.rail`, not `rail`), because the same word means different things in different files.

| For | Look in |
|---|---|
| Wall faces, trim, wear | `walls`, `wear`, `windows`, `doors`, `porch` |
| A whole shop front, glass front or office floor in one call | `shopfront.front`, `modern.facade`, `modern.roomfront`; awnings and hatches in `shopfront`, `windows.awning` |
| What is behind glass | `room=` (see "Rooms behind glass"); `rooms`: `one_room` makes all windows of one room light up together at night |
| Smart stone: corners, surrounds, balustrades, columns, arcades, cornices, carving | `stone`, `mouldings`, `orders`, `fountains` |
| Forts, churches, ruins | `ramparts`, `ruins`, `screens` (grilles, breeze blocks, turned wood, iron gates) |
| Roofs and what stands on them | `roofs`, `roofs_more` (thatch, towers, domes, dormers, valleys, patched tin), `rooftop` (`spread` strews clutter over a slope), `clay` (the barrel tiles that `roofs` lays) |
| The same for whole streets, at a quarter to a half of the triangles: arches and piers over a pavement, turned posts, iron and board rails, valances, ceilings, joists, balusters | `arcades` |
| Light roofs for streets: barrel tile (`paletile`), whitewashed slabs (`stepped`), whole hipped and saddle roofs, gable walls with scrolled or stepped heads, urns, balls | `tops` |
| Signs | `signs` (boards, raised letters, neon), `signs_more` (painted on walls, banners, bunting, notices) |
| What is screwed on | `lamps`; `fittings`: meters, pipes, cables, rails, hooks, house numbers, a tap with its hose; gas bottles are in `household` |
| What people leave about | `props` (scanned things and ready heaps of them: `porch`, `junk`, `bins`, `cargo`, `seats`), `household`, `furniture`, `furniture_light`, `cloth`; pools are in `pools` |
| Plants | `gardens` (pots, beds, weeds, moss, leaves on the ground), `plants` (bushes, hedges, climbers, palms) |
| The water's edge and boats | `docks`, `hulls`, `hulls_more` (whole small boats, names, wrecks), `marine`, `marine_more` |
| Steel, sheds, tanks, yards, bases | `steel`, `steel_more`, `steel_tanks`, `yard`, `yard_more`, `yard_fences`, `military`, `military_more` |

Doors, windows, walls, porches and fences have grown most, so here they are once more, by what one needs:

| For | Call |
|---|---|
| Windows and doors by the dozen: upper floors, backs, motels, rows | `windows`: `Window(plain=True)`, `shutter(plain=True)`; `doors`: `Door(plain=True)`; `arched`: everything there takes `plain=True` |
| Windows with their shutters closed, one or both | `windows`: `Window(shutters="louvre", shut="lr")` (or "board"); with a round head `arched`: `Arched(kind="blind")` |
| Metal frames round windows and doors | `windows`, `doors`: `Window`/`Door(case="band", stuff="steel", wide=.05)`; in a thin or glass wall also `Door(lining=)` |
| Openings with a round, flat or pointed head, in render, boards or brick: windows, French doors, front doors under a fanlight, shutters to match | `arched`: `Arched`, `half_leaf`, `fanlight` |
| Front doors between side lights, glazed leaves folded back from a porch, rows of small lights | `arched`: `Entrance`, `Folding`, `open_leaf`, `toplights` |
| Bay windows of old houses, one storey or two, on brackets or on the ground | `bays`: `bay`, `behind` |
| What a house stands on: a low wall with barred arches or vents | `bays`: `foundation`, `Vent`; under porches `porch`: `skirt` |
| Front doors and halls of smart buildings: revolving and glass doors, glass walls one sees through, stone hung in slabs, coffered and smooth ceilings with lamps, glass blocks, round windows | `smart`: `revolving`, `glassdoors`, `glassfront`, `cladding`, `coffers`, `soffit`, `glassblocks`, `roundwindow` |
| Walls that bend: round corners and bows with windows, thin slabs, parapets, ship's rails and beds that follow them | `bends`: `Way`, `bent`, `ribbon`, `brow`, `parapet`, `shiprail`, `bed` |
| A porch or gallery that goes round a corner in a curve | `bends`: `Way`, `banister` (its docstring says what the floor, beam, ceiling and roof are made with) |
| Round towers, straight or leaning, with doors, windows and painted or winding stripes: lights, stair towers | `bends`: `shaft`, `on_shaft`, `girdle` |
| Two concrete fronts that meet at a corner; square bars seen from behind | `modern`: `facade`, `bars(back=True)` |
| Board-and-batten walls | `walls`: `battened` (`planks(batten=.05)` is rougher and dearer) |
| Wooden walls with the paint gone in one or two places; false fronts with steps, sagging or dipping tops | `walls`: `siding`, `planks`, `battened` with `spots=2` or `spots=[(x, z)]` |
| Old and neglected walls: render fallen off in sheets, salt on brick; old brick floors of courts, wharves and lanes | `old_walls`: `peeled`, `salted`, `paved` |
| Painted steps and porch floors worn by feet | `porch`: `steps(worn=.7)`; `porch_more`: `decking(walked=[(x, y), ...])` |
| Cornices and string courses round the free corner of a building, or with flat ends on a thin wall | `mouldings`: `cornice`, `course`, `moulding` with `back=.4` or `back=0` |
| Pierced block screens: a few square metres, or whole walls of them | `screens`: `breeze` (patterns diamond, square, wide, slots, round are the cheap ones), `breezewall` |
| Pierced breast walls of balconies, galleries and flat roofs, straight or round a bow | `screens`: `breast` (star, leaves, clover, rings, slots) |
| Porches beyond the plain one: floors and ceilings of any outline, fat balusters, sawn and iron rails, screened bays, arches, sunbursts and corbels, gable timbers, column groups | `porch_more`: `decking`, `ceiling`, `balusters`, `openwork`, `lacerail`, `screened`, `arch`, `sunburst`, `corbel`, `truss`, `group` |
| Ways up to a door: back stoop, ramp, outside stair, brick steps | `porch_more`: `stoop`, `ramp`, `stair`; `porch`: `steps` (`plain=True` for a whole storey); `masonry`: `bricksteps` |
| Wooden fences for front and back yards | `fences`: `pickets` (seven heads, or a cap rail; `poor` yards, `plain` for streets), `boarded` (dog-eared, flat, shadow, lattice on top, level), `gate` (`posts=None` between the posts of an `arbour`), `arbour`, `ranch`, `roped` (pilings and rope), `fencepost`, `pales` |
| Iron railings with gilded points on a low wall, and the gate between stone piers: government houses, churches, rich gardens | `fences`: `railings`, `irongate` |
| Cast iron rails with a repeating pattern: balconies, galleries and roofs of grand houses, hotels and halls | `ironwork`: `castrail` (lens, rings, fans); `bar`, `coil`, `ring`, `knob` for a pattern of your own |
| Bricks and stones laid one by one, for where a player stands close: walls, piers, arches over openings, rough coral walls | `masonry`: `bricks`, `brickpier`, `brickhead`, `rubble` |
| Paths, patios and bed edges of old brick and flagstone | `masonry`: `brickwalk`, `flags`, `crazy`, `stepping`, `edging` |
| Painted tiles in the Spanish manner: pictures over many tiles, the tiled foot of a wall (patterned, or a plain glaze with a paint name as `stuff`), tiled fronts of stone steps | `tilework`: `tilepicture`, `dado`, `risers` |
| What the rain leaves below a gutter or a ledge, dark where it spills and nearly clean between | `arcades`: `runs` |
| Something long on a tower that narrows: a sign, a stain, a ladder | `bends`: `on_shaft(lean=True)` |
| Lighter forms for upper floors and far sides: stone balusters, buttresses without carving | `arcades`: `balusters(plain=True)`; `ramparts`: `buttress(plain=True)` |
| Arches round a square whose ends meet at the corners; long mouldings high up in few pieces | `arcades`: `arches(ends=...)`; `mouldings`: `moulding(joint=0, cut=9)` |
| An opening with a soft-edged trim board beside it: begin the inner faces 22 mm further out, or a slit shows along the board's edge | `walls`: `reveals` |

Roofs, plants, cloth and the ground have as much to them:

| For | Call |
|---|---|
| The ground round a house: thin grass with trodden ways and bare spots that fade into one another, tipped shell or gravel with a ragged edge, old asphalt with mends, cracks and weeds | `grounds`: lawn (all in one), turf, path, bald, clumps, rim, yard, asphalt, mend, crack |
| A camouflage net over a tent, a lorry, crates; one on poles of its own | `nets`: camouflage(under=...); `military`: camonet |
| Chimneys: plain, Spanish, old with a shoulder, up a gable's wall; lead round anything that comes through a ridge, hip or valley | `chimneys`: chimney, shouldered, over, leads |
| What stands on a roof: strewn, or one thing where you want it, no higher than allowed, a whirlybird on a ridge; weather vanes | `rooftop`: spread(top=...), stand (on one slope, slopes[0], by function or name, with arguments), turbine (without slope on a ridge); `tops`: vane |
| What lies on a roof: mends (new sheets between the seams of a seamed one), gulls' splashes, standing water | `rooftop_mends`: patch, mess, puddle (also through `rooftop`) |
| How high a covering stands, plates, boots and mortar round a foot, drips below it | `rooftop_foot`: HIGH, LIES, seal, boot, streak |
| What years and storms leave on a roof: streaks, soot and moss, newer shingles, a blue tarpaulin under laths, boards over a hole | `roofs_small`: rained, reshingled, tarped, Worn, patched(boards=...) |
| White step roofs of people who drink the rain | `tops`: limewashed (whole, mitred corners); finish "stepped" in any roofs.Style, how=dict(under=True) where one sees it from below |
| Clay slopes that end in the open and are seen from behind or from a flat roof | any roofs.Style in "claytile" or "paletile" with how=dict(shut=True); `clay`: head |
| Gable walls that stand up over a roof, dirt below their coping, open arches in them, windows above one another | `tops`: gablewall(through=True), washed, scrolled, steps |
| Light clay roofs of shops, ridge tiles in dark mortar, lumps at the tops of hips | `tops`: slope, hip(step=...), saddle, ridgetiles(mortar=...), peaks; finish "paletile" in any roofs.Style |
| Roofs over a gallery or a porch: curled sheet metal, light; with rafters, curled or bell-shaped | `tops`: curled; `roofs_more`: porch_roof |
| Wide shelters under waved sheets, seen from below, at 90 triangles a metre of eave | `sheets`: corrugated(coarse=True), in a Style how=dict(coarse=True) |
| Roofs that let light through, tin with skylights, copper, white and sand shingles, waved sheets by the hundred | `roofs`: finishes "milky", "copper", "paleshingle" in any Style; `sheets`: corrugated(mix=..., plain=True, under=True); `roofs_small`: patio (milky or corrugated) |
| Flat roofs of any outline: old felt, white paint, the white skin of new ones; spouts where you want them | `roofs`: flat(finish="tar"/"coated"/"membrane", outline=..., felt=...); `roofs_more`: terrace(at=..., fall=...) |
| Palm leaf: whole roofs, tall ones with round ends, a sunken one, new leaf among the old | `thatch`: thatch, palapa, bell, Sunk, courses, roll, rake, mended, fringe |
| Old Key West roofs: stamped tin, crests, sawn gable boards, a hip with a flat top | `tin`: finish "tin" in any roofs.Style, hipped, crests, cresting, verge, shingles |
| Small houses' roofs and gables: gablet, clipped gables, folded roof or broken pitch, slats, round shingles, sunburst, gutter into a drum | `roofs_small`: gablet, clipped, clipped_wall, folded, louvres, scales, sunburst, drain, canvas |
| Slats: a triangle for a gable, a rectangle on a wall, an opening full of them | `roofs_small`: louvres; `machines`: louvres; `stone`: Louvre |
| Eaves in one run, edge and peak of a gable, light roofs, own paint for hips, another style behind, a tin roof seen from below, the frame of a dormer | `roofs`: eaves, rim, knot, Style(plain=True, cap=..., sawn=..., how=dict(under=True)), gable(back=...), cap(under=...), on |
| Palms, a silver one too, small trees with a trunk (a broad mango, a silver buttonwood), logs with sawn ends, loose shrubs | `plants_more`: palm, royal, datepalm, cabbage, bismarck, palmetto, tree(tint=..., bark=...), trunk(sawn=True), shrub |
| A bed of any outline grown full, ground cover, what hangs over an edge, a green wall | `planting`: thicket, carpet, spill, living_wall |
| Bushes, hedges, climbers from one root or along a wall, bananas, arecas | `plants`: bush(tint=..., green=...), hedge, climber(foot=..., green=...), bougainvillea(fade=...), banana, areca, traveller, fanpalm(lean=...) |
| What clings to walls, trees, wires and piles: creeping fig, orchids (in a pot, a basket, on a trunk), Spanish moss, seaweed at the tide line | `clinging`: fig, orchid(wall=...), moss, seaweed, weedy (also through `gardens`) |
| Leaf cards, stems and flowers for a plant of your own | `leaves`: cards (tint by name), cell, stalk, blooms, bow |
| Pots, a round planter of bricks with a young palm, baskets, flower boxes under a window or on a rail, low plants, big leaves beside a wall, a bed's edging, blades on a lawn in the sun, dead leaves on level ground or a hill | `gardens`: potted ("palm", "brick"; "orchid"), pot, hanging_basket, window_box(back=True), spiky, leafy(wall=...), tuft, blades, litter(on=...), bed, kerb |
| Washing in a given order, on pegs or hangers; tarpaulins and striped sails; cloth that lies: rags, beach towels, piles, rolls, a sheet thrown over things, tablecloths by the dozen | `cloth`: washing(order=True, hangers=True), tarp(second=..., stripes=...), dropped, folded, rolled, laid, tablecloth(plain=True); solids take the stuff "canvas" |
| Clay tiles laid one by one, ridge covers | `clay`: half_tile(shut=..., free=True), barrels, bed(tint=...), rake, head; light ones `tops`: ridgetiles(stop="both"), verge; cheaper barrel tile: how=dict(real=False) in a Style |

And the things that stand, hang and lie about:

| For | Call |
|---|---|
| Cars that stand about | `cars`: car (saloon, wagon, coupe, pickup, van; a taxi with sign=, on blocks or flat tyres, burnt out), `wheels_more`: covered_car |
| Lorries | `lorries`: lorry (box, flat, stakes, tipper, tank or bare frame; its deck is 1 m up) |
| Bicycles, mopeds, carts, trailers | `wheels`: bicycle, moped, hand_cart, wheelbarrow, trailer, trolley, rolling, spoked; `wheels_more`: pickup_bed, golf_cart, vendor_cart, wooden_wheel |
| Lamps | `lamps`: bulb, gooseneck, bulkhead, floodlight, tube_light, coach_lantern, spanish_lantern, onion_lantern, hurricane, globe, ball (gate piers), bowl, downlights, chandelier, ceiling_fan, string_lights, party_lights, lamp_post, streetlamp, path_light, beacon, gas (neon along a line), lens (lighthouse); `lights=False` for a lamp that only glows, `plain=True` for a light form |
| Animals | `animals`: cat, dog, iguana; `birds`: hen, cock, gull, pelican; to make another one `bodies`: limb, draw, put, bead, toes |
| Household things | `household`: crate, plastic_crate, coolbox, pail, pallet, broom (also straw=True), folded, bottles, door_mat, wind_chime, extinguisher, gas_bottles, trap, trap_float, floats, coil; `household_more`: fridge, fridge_door, washer, sewing_machine, keg, guitar, telescope, sandals, battery, phone, flashlight, sawhorses, lumber, potting_bench, wreckage, oars |
| Cheap furniture in any paint | `furniture_light`: chair, folded_chairs, rocker, stool, bench, swing, sofa, sunbed, hammock, table, round_table |
| Courtyards | `jars`: jar, citrus, wall_pots |
| Kitchens and food | `kitchen`: pot, ladle, basin, wash_tub, jerrycan, chopping_board, knife_block, fish, fish_tray, hung_fish, chicken, bananas, herbs, strings, scale, candles; outdoors `resort`: grill_counter |
| Market | `market`: stall, tray, picking_crate, card, pineapple, plantains, seedling, fruit, heap, skin (fruit by name: mango, limes, papayas ...) |
| Serving hatches and the kitchen behind | `hatches`: hatch (back=[...], plain=), kitchen, shelf, fryer, stove, fridge, cooler, pans, chalk, doorway, beads (parted=), padlock |
| What shops sell | `trades`: goods by name for rooms.row, rooms.shelves(rows=) and shopfront.display(goods=): bread, buns, cake, record, magazine, pencils, shoes, sunhat, necklace, watch, vase, radio; show_case, tiers, sacks, bale, bread_basket, record_bins, news_rack, postcards, clothes_rail, cloth_bolts, freezer, barber_chair, jersey, necklaces |
| Bars, bands, clubs | `barroom`: taps, back_bar, slush, drink, drinks, cups, confetti, jukebox, drum_table, bell, marlin; speaker, speakers, amp, mic, cymbal, drum_kit, steel_pan, congas, piano, decks, mirror_ball, spotlight |
| Games and playgrounds | `games`: pool_table, cue_rack, dominoes, draughts, arcade, pinball, tennis_table, hoop_board, goal, volley_net, swings, seesaw |
| Hotels, beach clubs, yachts | `resort`: cabana, canopy, furled, daybed, egg_chair, wicker_chair, bar_swing, bathtub, wine_cooler, fruit_bowl, towel_rolls, towel_pegs, beach_bag, suitcase, hat_box, luggage_cart, torch, slat_screen, grill_counter |
| Beach and water sport | `beach`: surfboard (long=3.2, half=.38 is a paddle board), board_rack, kayak, paddle, mask, fins, wetsuit, air_tanks, swim_ring, inflatable, lilo, beach_ball, paddling_pool, water_slide, shower, driftwood, glass_float, hung_net, blown_sand, lawn_flamingo; `shells`: conch, conches, midden; `rowboats`: dinghy (over=True lies keel up) |
| Pools | `pools`: raised_pool where the ground isn't cut, pool with --dug, surround, stadium, pool_ladder, diving_board, pool_lamps, skimmer, lilies, compass_rose |
| Pavements and back doors | `street`: wheelie_bin, paper_box, name_board, street_cabinet, queue_rope, cellar_doors; on a wall cash_machine, intercom, brass_plates, camera, poster_case (art= for anything behind glass, 6 cm deep), fire_valves, standpipe, rubbish_chute |
| Machines behind and on top of buildings | `machines`: transformer, generator, louvres, bin_store, sack_truck; on roofs big_dish, helipad, wind_sock, sun_heater |
| Building sites and clearing out | `site`: stepladder, paint_tins, scaffold, mixer, blocks, heap, rebar, starter, cones, tape, roof_sheet, mattress, loose_door, boarded_up |
| Coats of arms, cut-outs, bunting fans, wreaths | `crests`: arms, relief, cutout (neon=, back=), fan, leaves and studs (back=True where they stand free), bottle_ends; `drawings`: eighteen more drawings for every picture= in signs, signs_more and crests |
| Menus and small boards in any language | `signs_more`: chalkboard, plank_menu, sandwich(lines=); `signs`: lettered, board(plain=True) |
| Writing and thin things on uneven walls | `signs_more`: painted(laps=, small= for the paint of the second line), mural(laps=) on lapped boards; `letters`: flat(over=letters.onto(m)) on cloth, tin or boards, which finds the folds by itself (stuff 'smooth' on cloth and tin, 'wallpaint' for worn paint), creases and skin for shapes of your own, bowed for a word in an arc; `fittings`: proud |
| Coloured glass, dark houses, cheap shelves | `rooms`: glazed (bronze, blue, sea, smoke, rose), room='unlit' where nobody lives, row(kinds=('spirit',)) for half bottles, kind 'spine' for books |
| Pipes and ropes that close on themselves | `fittings`: loop, also round sharp corners |
| Scanned things in another colour | `props`: prop(stuff='plastic' or 'tin' or 'smooth', tint=...), light=True for a quarter of the triangles |
| Counters and rails round corners | `shopfront`: counter (boards, panel, tiles, bamboo, iron), footrail; `fittings`: pipe_rail, also down stairs |

For yards, ships, forts and the sea bed:

| For | Call |
|---|---|
| Plain iron fences without a wall, flat, straight through or with points, and the gate in them: schools, parks, pools, car parks | `iron_fences`: fence, gate |
| Glass walls, long low windows, rooms at their true size, factory windows of small panes | `glasswalls`: glass_wall, low_window, single, gable_glass, planned, behind, folds, iron_window, bars, sash |
| Ribbed steel sheets, flashings, dents, words on ribs; rust that eats the paint of anything drawn inside | `steel_sheets`: sheeting, flashing, ribbed, on_ribs, askew, mark, weathered, rusting |
| Signs, rust and marks on tanks; ends for round bars | `steel_tanks`: painted, written, round_mark, aged; `steel`: lids |
| Forklift, plastic barrels, foam cannon, goods lift | `depot`: forklift, barrel, monitor, goods_lift |
| Old masonry: arches, vaults, broken tops, missing bricks, whitewash, roots | `vaults`: Span (an arch's size), face, opening, jamb, voussoirs, lining, barrel, rib, shell, ragged, filling, spots, missing, mended, bared, whitewash, roots |
| Walls brought down, rubble, broken concrete posts with their iron | `ruins`: ruin, rubble, stump |
| Old guns, carriages, rails, shot | `cannons`: barrel, ship_gun, field_gun, fort_gun, rails, lying, post_gun, balls |
| Old stone quays | `quays`: wall, stair, ladder, ring, lantern |
| Numbers and shape of hulls | `hull_lines`: FORMS, Hull |
| Deck gear for ships of 40 to 250 m | `ships`: rail, deck_rail, hatch, bitts, roller, windlass, vent, breakwater, ports, sticks, blocks |
| A ship's house: cabins, steel doors and windows, bridge, side lights, radar mast, funnel, lifeboats | `ships_house`: cabins, door, window, bridge, sidelight, mast, funnel, lifeboat |
| Buoys and boards on piles that mark a channel | `seamarks`: buoy, marker |
| Life on the sea bed: corals, sponges, fans, shells, crusts, rust, drifts of sand, anything sunken | `seabed`: brain, pillars, plates, staghorn, elkhorn, barrel, tubes, fan, whips, barnacles, mussels, crust, rusticles, drift, grown, strewn, overgrown |

Some things exist twice. Scanned ones from `props` are best close to the eye; the built ones take any colour and come cheaper. One trap on a porch is `props.trap`, a stack of them `marine_more.traps`. A mooring post is `docks.bollard`, a street post `fittings.bollard`. A cleat on a boat is `marine.cleat`, on a dock `fittings.cleat`. Furniture in `rooms` is only for the pictures behind windows.

Many parts take `plain=True` or `light=True`: fewer triangles for the same outline. Use it for whatever stands above head height, at the back, or on a model with many copies.

### Boats

Read the [building-boats](../../.claude/skills/building-boats/SKILL.md) skill first: true sizes for every class with their sources, pilothouses, cargo, wear, and two scripts that measure a boat against its class.

A boat floats at z = 0 with its bow towards +y. Give `ground=None` to `@model`, so it isn't dirtied as if it stood on earth. Floors in her stay above z = 0, or the sea shows inside. `hulls.hull` and `hulls_more.skiff` return the hull, and most other boat parts want it: it knows her outline at any height (`hulls.room`, `hulls.loop`), so cabins, seats and stripes follow her shape. `tide=` in `@model` paints the dark band on things that stand in the sea; boats don't need it.

### Parts that move

`with m.part("wheel_1", at=(x, y, z), role="wheel", kind="turn", axis=(0, 0, -1), to=(-540, 540), label="Wheel"):` round whatever is drawn makes it a part of its own in a second file, `<model>_live.glb`, for the boat the player owns; `m.rig(...)` tells the walkthrough what else it has to know. Everything inside is drawn about the pivot. `m.live` is True while that file is drawn, and parts take more care then. The plain file has it all at rest. See `docs/gta6/live-boats.md`, and `designs/cayo_bench.py` for an example.

### Frames

- `with m.at(x, y, z, turn=, tip=, lean=, size=, mirror=)`: everything drawn inside is moved there. Degrees: turn about z, tip about x, lean about y. They nest.
- `with m.along(a, b, z)`: a wall's own frame. x runs from a to b, z up, **outside is -y**, y goes into the building. Walk round a building counter-clockwise (seen from above), inside on your left, and every wall faces out: front `(w/2, d/2) to (-w/2, d/2)`, left end `(-w/2, d/2) to (-w/2, -d/2)`, back `(-w/2, -d/2) to (w/2, -d/2)`, right end `(w/2, -d/2) to (w/2, d/2)`.
- `with m.facing(origin, x, y)`: any frame, from two directions. z comes out of the face.

### Chance

Use `m.rnd(a, b)`, `m.pick(list)`, `m.chance(p)` and `m.dice` (numpy), never `random`, and don't loop over a `set` of names, whose order changes from run to run: a model must come out the same every time. Variants differ by `n`; give each its own colours, clutter and wear, and a different arrangement where it's cheap.

Whoever changes a shared part that finished models use keeps their dice as they were, or every model that has it comes out a little different: `dice.aside` adds a piece without throwing, `dice.spend` throws what an old piece threw and draws nothing, `dice.shaped` moves a part's corners (a cushion pressed flat on a board). Lists of things by name that designs may add to are `names.Names`: a name that there isn't stops with those there are, and one that there is keeps its meaning.

### Solids (`shop/solids.py`)

`beam` squared timber from a to b, `post` upright, `rod` round bar, `box` block with softened edges, `plate` flat piece sawn to an outline (x and z), `sweep` moulding along a path with mitred corners, `lathe` turned piece, `tube` pipe through points, `panel` wall face with holes, `floor` level surface. Below them: `m.grid`, `m.quads`, `m.put`, and `m.place(kit, spots)` to stamp copies of another `Model`. `shop/outline.py` has flat shapes: `oblong`, `rounded`, `circle`, `arc`, `arch`, `grow`, `clip`.

`hide=` leaves out faces nobody sees. In `box` the letters are l r (left, right), f k (front +y, back -y), t b (top, bottom). In a wall's frame the side one looks at is the back, so a thing that leans on the wall hides f. `beam` has no front: its l r t b are the four sides of the stick as seen by somebody who stands beyond b and looks back along it to a, and s leaves its lower edges sharp. The grain of timber follows the longer way of each side of a `box` and the length of a `beam` by itself.

Every call takes the model, then the stuff, then the shape, and ends with the look: `tint=` a paint name from `shop/colour.py`, a hex code or sRGB numbers; `vary=` how much pieces differ. A tint with a colour for each corner is a numpy array of N rows in linear light: make its rows with `shop.colour.tint(name)`, which turns any of the other forms into linear numbers.

A rod is `rod(m, stuff, a, b, r, seg, cut)`: after the number of sides comes how often it is cut across, not the radius of its far end (that is `taper=`, a share of the first).

### Stuffs (`shop/stuffs.py`)

What things are made of. Tintable ones are near white: paint, gloss, stucco, smooth, block, whitebrick, concrete, stone, grit (small even gravel: crushed shell, white marl, grey chippings), seam, steel, iron, membrane (the white skin of a modern flat roof), canvas, plastic, tiles. Natural ones keep their colour; leave tint alone or use light greys: bare, dock, dark, ply (brown with age), freshply (straight from the yard: storm boards, a new wing), cinder, brick, redbrick and tanbrick (pressed, with pale mortar), oldbrick, coral, ashlar, rubble, travertine (slabs, for walls and floors), zinc, rust, claytile, shingle, thatch, tar, terracotta, paving, terrazzo and so on. Trunks are `palmbark` (ringed, for palms) and `bark` (smooth and flaking, for other trees), with the grain along them like all timber; `mown` is grass cut short: a putting green at '#9cc25c', a lawn in the sun at '#8fa45c', plastic grass at '#7bb070'; `foil` is crinkled foil, for lagged pipes, a grow room's walls or a rescue blanket. `milky` is the fibreglass sheet over every second patio: it lets light through, is seen from both sides, and wants `fade=.7` and a pale tint. A furnished house comes to between fifteen and thirty stuffs, which is fine: the walkthrough draws copies in the distance as one piece. Don't use a stuff for a single small thing when another one in the model would do. Add a stuff only if nothing fits, registered from your own parts file with `shop.stuffs.add`, and a picture set of its own: a file in `pictures/` with `SETS` (see `pictures/scans.py` for recipes and `pictures/tools.py` for help). Only CC0 scans and OFL fonts.

Every piece takes its picture from another place, so that two boxes side by side don't show the same spots. Bricks, blocks and slabs should run on instead: set `m.still = True` while you draw the pieces of one wall, and False again afterwards. Keep them in one frame (`with m.at(...)` or `m.along(...)`), because that is where the picture is hung up.

### Rooms behind glass

`room=` of a window, a door or a shop front says what is behind it. Choose what fits the house. A name from the last column picks one of several for each window, so that no two are alike.

| Kind | Names | A group that deals them out |
|---|---|---|
| Curtains, blinds and small rooms, for windows of houses | `sheer`, `blind`, `halfblind`, `lamp`, `drapes`, `gap`, `sill`, `bamboo`, `dark`, `office`, `kitchen`, `papered`, `boxes`, `shade`, `floral`, `glow` | `home`, `poor`, `work`, `hotel` |
| Wide rooms | `shop` (shelves and shirts), `desks`, `bar`, `lobby` | `tower` |
| Shops | `grocer`, `pharmacy`, `dive`, `jewels`, `gallery`, `cigars`, `barber` | |
| Food and drink | `cafe`, `icecream`, `dining` (white tablecloths), `club` (neon and a mirror ball) | |
| Public rooms | `clinic`, `counter` (three clerks' windows: customs, tickets, police, post), `workshop` (an outboard motor, drums, tools) | |
| Smart houses and hotels | `suite` (a wide bed), `living` (pale sofas, the sea through the far doors) | |

The sixteen names in the last four rows are pictures twice as wide as high, made for shop fronts and large windows; an upright window shows a slice of one. `suite` and `living` are for big glass: a villa, a hotel, a yacht. These sixteen have their lamps on by day as well, so a shop under an arcade is not a black hole at noon; the small rooms only get a little of the light that comes in elsewhere. Pictures in `build/models/textures/rooms_c.jpg` and `halls_c.jpg`.

### Night

Windows with a room behind them light up by themselves after dark, about half of them. Everything in the stuffs `lamp` and `neon` shines, and the walkthrough puts a real light there, as strong as the lump of glass is big. So hang lamps where people would: by the front door, under a porch or a gallery, over a shop sign, in a yard. One or two are enough for a cottage, five to ten for a shop or a bar. A string of bulbs counts as one faint light every two metres. The walkthrough has forty such lights for everything that is near, so `check` counts a model's and complains above fourteen. What only has to glow, such as a screen, lit digits or a pilot light, goes in the stuff `led`: it shines and lights nothing round it.

Look at every model after dark once: `forge.py quick NAME --night --views hero,eye:...` draws it with the moon, the lamps and the lit rooms of the walkthrough, as fast as by day (`<model>_hero_night_q.jpg`). As there, lamps shine through walls, because forty lights with shadows would be too many. What to look for: a door or a stair that stays black, a wall burnt white by a lamp too close to it, three colours of neon fighting over one front, a big building with one dark side that people walk past. About half of the windows are lit; which ones is thrown by the dice and by where the house stands.

### Wear

`finish` runs by itself: it shades corners and dirties everything near the ground and under things. On top of it lay real marks from `parts/wear.py`: `stain` (drip, rustwide, rustrun, soot, blot, moss, oil, mud), `band` (streaks from an edge, splash from the ground), `patches` (chips, spall, rustspots over an area). Pale marks are two parts of their own, because the grime picture stays dark whatever tint it gets: `splat` lies on a level place (birds, dried salt, spilled paint), `runs` has run down a wall. Siding, planks, stucco and roofs already do theirs; `age=` sets how much. For rust that runs down from a lamp or a hook a strength near .5 is enough. A `stain` wider than high wants `flat=True`, or its streaks are pulled out sideways like brush strokes.

Give `band` and `patches` the same `holes=` as the wall, and they stop at doors and windows. Without them dirt hangs in the air in front of every recess. All these marks are cut out at half strength, so a tint or a `fade` that takes them below .5 makes them vanish altogether: for fainter wear ask for less of it, or choose a paint closer to the wall's. Holes are rectangles; `wear.arch(x, z, w, h)` gives an arched opening as a list of them, so that the dirt also lies in the corners beside the arch. Round a tower or a rounded corner `wear.wrap(m, "streaks", way, z, h)` does what `band` does along a straight wall.

Render that falls off does so in a few places: at the foot, at the corners, under the ends of window sills. `patches(m, "spall", ..., big=1., low=age)` gathers it there and leaves the rest of the wall calm; `walls.render` does that by itself. Give it the whole wall, up to real edges: where the area ends in the middle of a wall, the damage would stop along a ruler. If you can't, name the sides past which the wall goes on, `runs_on="lr"`, and it thins out there. What shows underneath is concrete block. Set `m.under = "spallbrick"` before you draw the walls of an older house, or `"spallraw"` for a quay or a yard of bare concrete.

## Budgets

| What | Triangles |
|---|---|
| Houses, shops, sheds | 15,000 to 45,000 |
| Landmarks, big hotels, hero buildings | 60,000 to 150,000 |
| Houses that stand by the hundred | 15,000 to 32,000 |
| Rocks, wrecks, buoys and posts that stand by the hundred | 500 to 8,000, fewer the more there are |
| Small props | 500 to 5,000 |

Hacienda Tapia is the exception at several hundred thousand: there is one of it, you walk through it, and a whole mission happens inside.

Spend them where people stand: fronts, porches, doors, rails. Use `bevel=0` and `end="none"` on small or hidden pieces, `hide=` for faces nobody sees, and never model what is inside a closed building.

## Looking at it

```
. /home/user/env/blender/bin/activate        # here in the cloud; on a desktop with Blender installed nothing is needed
python tools/models/forge.py standin sol_villa_03 --views hero,back
python tools/models/forge.py build sol_villa_03 --quick hero,near
python tools/models/forge.py quick sol_villa_03 --views back,eye:-3:15:1.7:0:5:1.6,-25:4:.35:0:5:1.6
python tools/models/forge.py shots sol_villa_03 --views hero --samples 16
```

There are two ways to take a picture, with the same options and views. `quick` takes about a second for each view on one core and waits for nobody. Sun, shadows, sky light, paint and wear are as in Blender; what it only guesses at is light thrown from wall to wall, and glass. Work with it. `shots` is Blender itself: one picture at a time on the whole machine, with everybody else waiting. Keep it for the last picture of a finished model, and for rooms and glass if you doubt the quick one.

In a quick picture anything **magenta** is the back of a one-sided face. In the game it is a hole you look through. Close every patch of it you can see from where a player can stand. Single dots and hairlines along an edge are not worth the time. `--forgive` leaves the magenta out.

`build` and `check` look for such holes by themselves: from a dozen places round the model, from above its corners, and from wherever one can stand on its porches, under its arcades and in its courtyards. They name the three worst, each with a place to look at and a place to look from, which you can hand to `quick` as `eye:` view to see it. Common ones: a board or a coping whose underside or end was hidden with `hide=` and can be seen after all, a wall without its back where an open door or a lane lets one see it, a parapet with only its street side.

They also look for **flicker**: two faces that lie in one plane and look the same way, such as a sign whose back board ends flush with the wall, a rug laid at exactly the floor's height, or two walls that run into each other at a corner. A game draws now one and now the other, dot by dot. Keep such faces at least a millimetre apart, or end the one behind a little earlier. Pairs that look alike don't count, and neither does what nobody can see.

And they look for **dirt that hangs in the air**: streaks, chips and rust that run on across a door, over a window recess or past the end of a wall, with nothing behind them within five centimetres. Usually `holes=` is missing, or a band is longer than its wall.

With `--fine`, `check` and `where` also look for **hairlines**: cracks a few millimetres wide, where a door's leaf stops short of its frame or a wall of its corner. They count them in pixels, as somebody would see them who stands a few steps off. A line of a thousand pixels is a bright thread down a whole door, and worth closing: let one piece run a few millimetres into the other.

`python3 forge.py where NAME` builds a model and names the lines of code behind its holes, its flicker and its floating dirt, largest first. Bring holes under .04 square metres, and flicker under .3 for a house and 1 for a landmark, with no single spot as large as a hand where a player walks by.

`python3 forge.py dice NAME` draws a design six times with other throws of the dice. Every change in a shared part shifts the throws that come after it, so a design that only works by luck breaks in somebody else's hands: an empty list to pick from, a slope too short for its last row. Run it once when a model is finished.

`python3 forge.py people NAME` says who comes to a model on the islands and where: those who stand, sit and lie about, people who pass on the sidewalk, soldiers on their rounds, everybody in the story events, and parked cars, all in the model's own metres. The walkthrough puts them where the stand-in leaves room. Ask before you design, so that benches, seats and floors end up where people use them, and ask again when the file is there: then it also names everybody who would stand in a wall, in the air or in the floor, or sit on nothing, and who didn't with the stand-in.

To try a part on its own, write a small script that calls `shop.demo.show("name", draw, views=..., quick=True)`; it saves to `build/demo`.

Views:

- a name: hero, eye, front, left, right, back, top, low, near, plan
- `eye:x:y:z:tx:ty:tz`: stand at one point and look at another. This is what a player sees, so use it most: z is 1.7 above the floor. The lens is 24 mm unless you add a number (35 is calmer). These pictures get brighter in dark rooms, as an eye would.
- `turn:up:close`, or `turn:up:close:x:y:z`: degrees round from the front, degrees up, how close (1 fits the whole model), and what to look at

`--water 0` puts the sea round it instead of ground. `--dug` leaves the ground open under it, for pools and pits. `--clay` shows the bare shape. `--with cayo_hacienda_door_01:-8:14.75:.6:82` hangs another model in the picture, at a place and turned by so many degrees.

Pictures land in `build/shots`: `<model>_<view>_q.jpg` from `quick`, `<model>_<view>.jpg` from `shots`. Open them and look hard: compare with the standard above, point by point.

Common faults to look for: gaps where roof edges and walls meet, parts floating or sunk in, windows cut by posts, doors with no step or landing, everything the same age, flat unbroken walls, colours too dark or too clean, two faces in the same plane flickering (keep at least 3 mm between layers), a floor or lawn at exactly z = 0, which fights with the picture's own ground and comes out black (lay it at .02 or higher, or use `--dug`), huge triangles with no corners for shade to land on (use `cut=`).

## Another look of a model

`shop/mixes.py` draws a finished design again with changes, so a variant needs no walls of its own:

```python
with mixed(m, mirror=True, paint={"butter": "peach", "gloss:white": "teal"}, words={"THE RUSTY GAFF": "CONCH HOUSE"},
           swap={porch.rail: dict(style=turn(picket="cross")), roofs.Style: dict(finish="seam"), "cottages_frame.PORCH": 4.2}):
    draw(m, number)
```

- `paint`: one paint for another, by name or number, everywhere or on one stuff. `walls` is a function for the paint of boards, render and block, for designs whose walls have a number of their own
- `words`: what a sign says instead, the whole text
- `swap`: other arguments for a part (`turn` changes what the design gave), another function in its place, or another number in a file
- `mirror`: left and right change places. Writing stays readable. Don't mirror what is dug into the islands' ground, such as the villas' pools

A `roofs.Style` has to be made while the house is drawn, not when its file is read, or a swap comes too late for it. Look at every variant once: a colour that works on one house can be wrong on the next.
