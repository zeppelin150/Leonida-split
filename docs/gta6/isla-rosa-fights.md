# Fighting on Isla Rosa and Cayo Secreto

A first design for the part of the campaign where Jason and Merryweather go after the gang that runs Isla Rosa and the pirates that work out of it. It covers the ground, how a block is fought over, the people who live there, the operations, and what the script needs. Nothing here is in the mod's Lua yet. The town, its defences, its patrols and its crowd are built and can be walked now, and one block fight can be watched ([below](#watching-one)).

![Who holds what, block by block](maps/isla-rosa-fight-map.jpg)

## The situation

The gang holds the middle and the east of the island: the midrises on the hill, the fishing harbor, the only road through La Ventana, and the port. The west is held by the people who live there. They closed three streets, and they stand watch at the barricades themselves. Between the two lie seven burnt-out blocks that belong to nobody. Several thousand people who lost their homes there live on the football pitch, in the schoolyard and up the beach behind it.

The gang's fast boats work the strait between Isla Rosa and the southern islands. That is what brings in Merryweather. The city, the resort and the airport are to the south, and the people who own them want the gang to come no further. Nobody hires Merryweather to help Isla Rosa. The contract pays by the block, and Jason goes along because he wants the man on Cayo Secreto.

The satire is aimed at them: the clients, the contract, the resort where you can see the smoke from the pool. It is not aimed at the people on the island, who are neighbors with jobs, names and a football match on Sundays.

## The ground

58 blocks. Cross streets never line up, so nobody sees or shoots further than a block or two along one.

| Quarter | Blocks | Held by | Roofs with a stair | Things to get behind | What it's like to fight in |
|---|---|---|---|---|---|
| Barrio Perlero | 7 | neighbors | none | few | Stilt houses and trade yards. No fighting is planned here |
| La Cancha | 5 | neighbors | 1 | few | The camp. No fighting, ever |
| Los Quemados | 7 | nobody | 11 | 88 | Shells to move through, long views, no floors you can trust. Where you learn the rules |
| Los Bloques | 15 | gang | 67 | 194 | The main fight. Midrises round yards, on a slope |
| Puerto Rosa | 10 | gang on the corners | 17 | 63 | Dense low houses, the market, the harbor. The most people |
| La Marea | 4 | neighbors, who pay the toll | none | none | Houses over mud on narrow walks. No cover at all |
| Zona Franca and Punta Hierro | 10 | gang | none | 52 | Factories and yards, longer distances, trucks |
| Muelle Grande | the quay | gang | the cranes | 25 stacks of containers | A maze at ground level and three cranes you can climb over it |

The midrises are why it works on foot. Each has a real stair at one end from the street to the roof, open galleries along the front, a bay at the bottom you can walk through to the yard, and a few homes with the door open and two rooms to fight through. Eleven of the fifteen blocks in Los Bloques have an alley through the middle. In the other four, the open bays are the only way across. Boards join some roofs, where two are level and close enough.

In every yard there is a wall, a water tank, a cooking shed or a heap of rubble about every six metres, first on one side and then on the other. Walls and tanks stop a bullet. Washing only hides you.

## How a block is fought over

A block is the unit of everything: the map, the contract, the save game. Each one has a side that holds it, a number of men, and one thing that makes it hard, which you can usually see from the last block you took.

1. **Look.** From a roof you already hold, or from the street. The things that matter are the lookout on the roof, the gun truck, which bays are open, and who is in the yard that isn't part of this.
2. **Pick a way in.** There are always at least two of these: down the alley, through a bay, up the stair and over the roofs, or along the galleries.
3. **Take the thing that makes it hard.** A gun truck owns an alley until somebody is above it or behind it. A lookout who gets a shot off brings the next patrol, about a minute away.
4. **Clear the homes that are open.** Two rooms, one door, one window. This is the close work, and where the plate carrier earns its weight.
5. **Hold it.** The gang comes back once, by the street nearest the harbor, within a few minutes. After that the neighbors take down the wall across their own street, and the line on the map moves.

Fights are short and go badly fast. The rules in [DESIGN.md](../DESIGN.md) stand: injuries last, the hemostatic syringe is the only medicine in the field, and it only stops the bleeding. Clínica Santa Rosa treats anyone, in the order they came in. Guns stay outside.

**Merryweather's help is real and limited.** Four to eight men who can hold, flank and be told where to go. The Valkyrie on the picket cay can make one pass with the door gun or lift you off a roof, not both, and will not fire within 60 m of no-strike ground. Mortars and rockets are not offered. Men who go down can be reached and brought back. If they aren't, the squad is short on the next operation.

## The people in the middle

By day about 2,900 people are out and about 90 of the gang. After ten at night it is about 400 people and 150 of the gang, because nobody who can help it is on the street. Both are tables of hours in the data, so an operation can be planned round them: a dawn start means empty yards and lines at the water points; a night start means clear streets, more patrols and searchlights.

**No-strike ground.** The camp, the clinic, the school, the church, the soup kitchen and every water point, with room round each, are marked green on the map and with white sheets on poles in the town. The rules:

- Merryweather won't fire into it, and the squad stops if Jason does.
- The gang uses that. Three of its gun trucks stand within 35 m of it, where a miss lands among people. You have to move, not shoot.
- A neighbor who is hurt by you ends the operation, and the block goes back. No fine, no wanted stars. The barricade in the west is shut the next time you come to it.
- Nobody on the island is worth points, and nobody asks to be rescued.

**What the neighbors do.** They go indoors when they see a squad, and that is also a warning to the gang. If you have been careful they tell you things: which stair is blocked, where the truck went, whose cousin is on the roof. If you haven't, the shutters stay down. The watch at the barricade lets you through, holds blocks you have cleared, and does not work for you.

**Relief.** The aid ship ties up at Muelle Grande every other day, and the gang takes a share of what comes off it. Four trucks run from there to the camp and the clinic through La Ventana, where they are stopped. Three jobs come from that: get the trucks through the toll, keep the ship's berth open for the hours it needs, and bring the clinic what it is short of by sea when the road is shut. They pay nothing, and they are what makes the neighbors talk to you. The aid group doesn't want armed men in the camp, and says so.

## Operations

| | Operation | Where | Time | What it is |
|---|---|---|---|---|
| 1 | The picket | Merryweather's cay, 300 m off the west point | any | Meet the squad, choose a kit, cross at night in two boats, walk in through Barrio Perlero. No shooting. You are stopped and searched at the neighbors' barricade |
| 2 | Los Quemados | 7 blocks | dawn | Cross the burnt blocks to the gang's barricade. Lookouts at long range, one barricade, one counterattack. Teaches bounds, stairs and the syringe |
| 3 | The hill | Los Bloques, 15 blocks | several nights | The main fight, in any order you like as long as each block touches one you hold. The gang's own yard, B8 on the map, is in the middle with a gun truck in it |
| 4 | The harbor | Puerto Rosa | early morning | Take the harbor gate before the fleet comes back for the market. The most people, the least shooting: two trucks and a toll, with a time limit set by the fishing boats |
| 5 | The toll | La Ventana | any | One road, a rock bridge, a toll at each end, two nests. By the road, along the cliff, or from the water below |
| 6 | Muelle Grande | the port | night, when the cargo ship is in | Board the ship, find what came with the cargo, open it or sink it. The cranes are the high ground for both sides |
| 7 | The raiders | the strait | after dark | Their boats go out at half past seven and are back before five. Catch them at sea or burn them where they lie, by the half-cut ship on the breakers' beach |
| 8 | Cayo Secreto | the boss's island | your choice | The last one, below |

Boarding deserves its own test. The index has a cargo ship with rooms inside it (`cargo_ship_m_bridge_int_01_shell_01`, `cargo_ship_m_cabin_int_01_shell_01`), so the game may already have a ship you can fight through.

## Cayo Secreto

The house on the hill has what used to stand round Hacienda Tapia: watchtowers with searchlights, rock and cast concrete at the water's edge, spikes in the shallows, a floating boom with one gap at the dock, two fast boats going round. Inside that is a wall with a walk along the top and eight towers, two barracks, a generator, an ammunition store and a radio mast. About sixty men.

It is built to be taken like an outpost, by whatever way you worked out from the water:

| Way in | Why | Why not |
|---|---|---|
| The gate | The track from the dock goes straight to it. A truck could | Two men, a gun truck inside, a nest below, and everybody hears it |
| The breach | A stretch of wall came down in a storm and was filled with wire and sandbags. The trees have grown back there and nowhere else | The generator is 44 m inside, with an alarm on the way |
| The north rocks | No dock, no track, no light but the towers | Two swimmers at a time, through the spikes, between two rounds of the beach patrol |
| The helipad | Straight in, and the way out is there too | Four gun nests, until something is done about them |

- **Four alarm posts**: dock, gate, house, generator. A man who sees you runs for the nearest. If he gets there, both barracks empty and the two boats come in.
- **The generator** runs the searchlights, the alarm and the gate. It can be switched off, cut from the deck, or blown up. The last one brings people to it.
- **The ammunition store** goes up if it is shot at, and takes the north barracks' side of the yard with it.
- **The wall** can be walked once you are on it. A stair goes up every side.
- **Dogs** are inside with the beach pairs, not outside.

The boss is in the house or on the helipad, depending on how loud it has been and for how long.

## Stopping it going south

The gang pushes back while the player does something else. Once a week of game time without an operation against them, the raiders reach one step further: first the strait, then La Linterna and the wrecks, then La Salina, then Cayo Viejo, which has no wall and no guards. At each step the day boats stop going there, and the people on that island say why. Taking blocks, burning boats or closing the port pushes it back a step. If it ever reaches Cayo Viejo there is an operation to take it back, in a village where every house has a family in it.

## Use what the game has

Detection arrows, Focus, Adrenaline, the inventory, holsters and the dressing garments are GTA VI's and go in `host.features`. So should squad orders and cover, if the game has them when the PC release comes out. What we add is the state of each block, the rules about no-strike ground, the counterattack, and the pressure south.

## Watching them

Both are on the Tab list in the walkthrough, on Islas del Sol. Jason is a stand-in without a helmet in each.

**"Merryweather takes a block of Isla Rosa"** (`ev_block.gd`, staged by `event_rosa.py`) is B8, the gang's own yard. Five men go down the alley from wall to wall, four climb three floors of stair to the roof, and the gun truck stops everything until somebody is above it. One man is hit, and gets the syringe. What is left of the gang drives off east, toward the port. It takes about 100 seconds and is never quite the same twice.

**"Night raid on Cayo Secreto"** (`ev_fort.gd`, staged by `event_fort.py`) is the breach, reached by the north rocks, at half past two in the morning. Four swimmers wait in the rocks for the beach patrol, shoot the two men on the wall, and cut the generator. The searchlights are out from then on. One man gets to the bell, both barracks empty, and the boss leaves by the dock. It takes about three minutes.

## Data for the script

`fight_map.py` reads the finished town and writes `isla_rosa_fight.json`:

- every block: number, quarter, who holds it, outline, alley ends, and for each midrise the foot of its stair, the bay through it, its floors and the height of its roof
- every post of either side, with position, height and heading
- every patrol's line, how many men, and whether it is out all day or only after dark
- the boards between roofs, and the no-strike ground as outlines
- Cayo Secreto's wall, towers, alarms, nests, generator, store and ways in

Positions are metres from the middle of the map. Add `world_centre` for the game's own.

## Not decided

- What Jason is told at the start, and when he finds out who is paying.
- Whether the player can work for the neighbors instead, without Merryweather.
- How many men the gang can lose before it stops coming back, and whether it ever does.
- Whether Lucia is on the other side of any of this.
