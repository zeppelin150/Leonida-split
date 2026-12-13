# Leonida Split: design

A private, single-player story-branch mod. At the end of chapter four Lucia and Jason split up, the story jumps two years, and each of them gets a place of their own. From there the mod runs a new campaign of missions with harder combat, hacking jobs, new interiors and property ownership.

GTA VI is not on PC yet, so everything here is built to run on GTA V Enhanced first and to move over to GTA VI once a PC script hook exists. That shapes the whole architecture.

## Ground rules

- Offline story mode only. The mod never runs while GTA Online is active, and the GTA V entry script refuses to start if it detects a network session.
- Nothing is distributed. The repo stays private.
- No assets or files taken from console builds of GTA VI, and no reliance on the unofficial console-translation runtimes. The GTA VI port waits for the official PC release.
- No AI-cloned voices of the real cast. Story beats in the branch are carried by text, phone messages, existing voice lines and staging.

## Architecture

The code is split into a game-agnostic core and a thin per-game host adapter.

```
src/
  leonida/            core: pure Lua, no game calls, runs on Lua 5.1, LuaJIT and Luau
    core/             events, JSON, RNG, persistence, small utilities
    mission/          data-driven mission runner, objectives, spawner, launcher
    combat/           difficulty profiles and the combat director
    property/         ownership ledger and in-world property service
    deck/             cyber deck build, stores, home workbench
    gear/             holsters, rigs, bags, pockets, draw time, concealment
    body/             blood, wounds, healing, infection, pain, debuffs, treatment
    terminal/         target networks, terminal session, commands, view
    story/            story flags and the chapter-four branch controller
    ui/               list menu and the dev menu
    app.lua           composition root, wires everything to a host
  leonida_content/    missions, hack targets, deck parts and stores, properties
  hosts/
    gta5_luav/        GTA V Enhanced adapter (LuaV plugin on Script Hook V)
    gta6/             port contract for the future GTA VI adapter
tests/                headless tests against a fake host
tools/                standards, portability and native-name checks, packaging
```

The core only talks to the game through one table, the **host**. Every game call lives in `hosts/`. Porting to GTA VI means writing a new host; the mission framework, property system, hacking logic, combat rules and saved data carry over unchanged.

### Why Lua

The leading GTA VI framework that has appeared so far scripts in Luau, a superset of Lua 5.1. On GTA V, LuaV runs Lua 5.1 code through LuaJIT. Writing the core in the shared subset of Lua 5.1 and Luau means the same files can run on both. `tools/check_portability.py` enforces that subset (no `goto`, `//`, `continue`, `ffi`, `io`, `os`, `loadstring`, `setfenv` in the core).

The core is tested on Lua 5.1, LuaJIT and Lua 5.4. ScriptHook VI, the most complete GTA VI loader so far, runs Lua 5.5, so the core should run there with only a new host (see `docs/gta6/engine.md`).

The risk is LuaV itself: it is young, and its author has only tested it on GTA V Legacy. If it turns out to be unreliable on Enhanced, the fallback is a small C# host on Script Hook V .NET Enhanced that embeds a Lua interpreter and exposes the same host table. The core would not change.

### The host contract

`hosts/gta6/README.md` lists every function a host must provide. In short:

| Area | What it provides |
|---|---|
| `time` | game timer in ms, in-game clock hour |
| `player` | ped handle, position, dead check, wanted level, online check |
| `world` | spawn and delete peds and vehicles, weapons, combat tasks, blips, markers, nearby peds |
| `combat` | apply a difficulty profile to a ped |
| `ui` | text, rectangles, notifications, help text, subtitles |
| `input` | key pressed this frame |
| `storage` | read and write a named text blob |
| `log` | write a line to the console or log file |

## Systems

### Mission framework

A mission is a data table, not code: id, title, unlock requirements, start point, reward, fail rules, and an ordered list of stages. Each stage has one objective plus optional spawn groups. The runner moves through four states (idle, running, passed, failed), tracks every entity it spawns, and cleans them up on pass, fail or unload.

Objective types are registered by name, each in its own file:

- `goto`: reach a point within a radius
- `eliminate`: kill every ped in the named spawn groups
- `survive`: stay alive for a duration while waves spawn
- `terminal`: jack into a target network with the cyber deck and meet its goals
- `lose_wanted`: get the wanted level to zero
- `wait`: a timed beat, used for staging and text

Adding a new objective type means adding one file and registering it. Writing a new mission means adding one content file.

### Combat

Four tiers (street, crew, pro, elite) set accuracy, health, armor, combat ability, movement, shoot rate, firing pattern and behavior flags. Mission spawns choose a tier per group. The director can also harden ambient hostiles and police near the player, with a per-frame budget so it never scans the whole world at once. A global difficulty multiplier scales the numbers.

### Property ownership

The ledger keeps a wallet balance, the owned property list and daily income and upkeep. In-game day rollovers are detected from the clock and settle income into a per-property stash that the player collects in person. The service shows for-sale and owned blips and handles purchase prompts. The wallet is the mod's own balance for now. On GTA VI it should map to the game's real cash once the right functions are known.

### Cyber deck

Hacking needs a deck the character builds from parts bought at computer stores. Each slot drives one stat the terminal uses:

| Slot | Stat | Effect in the terminal |
|---|---|---|
| chassis | shielding | adds to stealth |
| cpu | power | CRACK and DECRYPT speed |
| ram | processes | jobs that can run at once |
| storage | capacity | GB of programs that fit |
| nic | range, stealth | how far from the target you can connect; slows the trace |
| battery | seconds | session length |
| crypto (optional) | level | highest file encryption DECRYPT can break |

Programs unlock commands: LOOPER (cameras), KILLSWITCH (alarms, sensors, timelocks), DECRYPTOR, SPOOFER (pushes the trace back once). Parts and programs are bought at stores, installed and loaded at the workbench in the character's home, and saved with the game. Stores are gated by story flags: two Digital Den branches open after the split, and a back-room fence in Sandy Shores opens after Jason's first job.

### Terminal hacking

Hacking is a typed command line in the style of GTFO's terminals. A job's target is a network defined in content: nodes with a security level and links, devices on each node (cameras, alarms, timelocks, doors), files with sizes and encryption, goals, and effects. The player types commands:

`HELP STATUS GOALS SCAN CONNECT CRACK LIST QUERY PING LOOP DISABLE OPEN DECRYPT DOWNLOAD PS KILL SPOOF CLEAR LOGOUT`

CRACK, DECRYPT and DOWNLOAD run as background processes, limited by RAM. Noisy actions raise a trace meter, damped by stealth. At 100% the connection drops and security is alerted. The battery runs down, and walking out of NIC range drops the link. TAB completes commands and ids, and UP/DOWN recall history.

When the player logs out, the target's `effects` turn what they did into mission vars. Later stages read them: in the bank job, guards only respond if `alarm_silenced` is not set, and a SWAT team arrives if `alarm_tripped` is. Hacking well changes the fight that follows.

The session logic has no game calls, so whole bank jobs run in the headless tests.

### Gear and holsters

Every weapon has to live somewhere on the body. Gear items provide:

- **Mounts**: ready-to-draw positions. Each mount accepts certain weapon classes and has a draw time and a concealment rating (hip holster 0.35 s, shoulder holster 0.6 s, ankle holster 1.1 s, rifle sling 0.8 s).
- **Pockets**: quick-access space for medical supplies.
- **Storage**: backpacks and duffels hold long guns and supplies, but nothing can be drawn from a bag, and digging an item out adds time.
- **Covers**: a jacket raises the concealment of whatever it covers.

Only weapons in mounts exist in the game's weapon wheel. A weapon you pick up goes to the fastest free mount that fits, then into a bag, or gets left behind if there's no room. Picking a weapon puts your hands empty for the draw time first, and arm injuries and pain stretch it. A plate carrier is the only source of armour, and it tops up at home. Holstered weapons that aren't under a jacket show on the body.

### Enemy awareness

Leonida is open-carry, so carrying a visible gun never draws police attention. What it changes is how enemies read you. Mission groups can spawn unaware (`aware = false`): they stand around until they make you. Every unaware enemy with line of sight builds suspicion. Unarmed or concealed, it builds slowly, so you can walk right up. A gun on your hip or in your hand gets you made in a second or two. Firing within earshot, or hurting any of them, alerts the whole group at once. On GTA V a suspicion bar shows at the top of the screen while it's building. GTA VI already has this (a detection arrow over each enemy that fills while you're in their sight), so on GTA VI the mod turns its own meter off and leaves detection to the game.

### Using the game's own systems

GTA VI already ships a lot of what this mod needs: stealth detection, Health, Stamina and Focus bars, Adrenaline, weapon carry limits and garage weapon lockers, visible wounds that heal. The rule is to plug into those, not rebuild them. The host declares what the game provides in `host.features`, and the core skips its own version of anything marked native. See `docs/RESEARCH.md` for what each GTA VI system does.

Gear is bought at surplus stores, put on at home, and stored per character. Weapons still come from the game's gun stores.

### Body and injuries

The body system is built so that gunfights are frightening and their consequences last.

- **Blood**: 5,000 ml. Wounds bleed in real time; below 2,700 ml you start collapsing, and at 2,000 ml you die. An untreated torso round kills in a few minutes.
- **Wounds** by type and body part: gunshot, graze, laceration, blunt trauma. Severity comes from the damage dealt. Armour turns a bullet into blunt trauma.
- **Field treatment** is one item in v1: the hemostatic syringe, stabbed into the wound (on GTA VI it reuses the game's adrenaline syringe model and animation). It stops the bleeding for six game hours, then the wound reopens at 30% unless a clinic has closed it. Using it takes a couple of real seconds and you can't move while you do.
- **Clinics** do everything else: clean and dress, close wounds, set and cast fractures, antibiotics, pain management, transfusions and surgery to speed recovery. Urgent care is always open but won't touch gunshot wounds. A back-alley doc opens up through Jason's contacts. A private surgeon takes a $25,000 retainer and does everything. A visit costs money and moves the clock forward. Dressed wounds show on the body; on GTA VI that reuses Jason's bandage pieces on whichever parts are dressed.
- **Healing runs on game time**: a gunshot a clinic has closed takes about a week of game days, and one that's only been syringed never really heals. Open wounds get infected, then septic. Gunshots always scar, and the scars are recorded for the host to show.
- **Fractures** from limb hits and falls: an untreated broken leg kills your sprint and slows you to a limp until a clinic casts it. An arm fracture shakes your aim and slows your draw.
- **Pain** builds from every wound. Adrenaline masks most of it for a minute after a hit, and on GTA VI the game's own Adrenaline item masks it while it lasts.
- **Debuffs** go to the host every frame: sprint lock, walk speed, injured walk, aim shake, blood-loss blur, and no health regeneration while wounds are open. Focus also drops, which slows hacking.
- **Hospital**: if you go down, you wake up patched (bleeding stopped, wounds closed, blood topped up) with a bill, but the healing time still has to pass.

Tuning lives in `leonida_content/medical.lua`.

### Story branch

Story state is a set of persisted flags. The branch controller has three states: vanilla, offered and split. Taking the split applies the time skip: it sets the flags that unlock branch missions and the two separate homes.

On GTA V this is triggered from the dev menu. On GTA VI it needs three things that do not exist yet: a map of the story-progression globals, a way to detect the end of the last chapter-four mission, and a way to stop the vanilla flow from advancing. Those are the first research tasks once the PC version ships.

### Persistence

One JSON file per save slot, written through `host.storage`. Sections: `settings`, `wallet`, `clock`, `story`, `story_flags`, `property`, `deck`, `gear` and `body` (both per character), `missions` (completed ids and times). Writes are throttled and happen on mission end, purchase and unload.

## Coding standards

- At most 500 lines per file
- Source under `src/`
- Cyclomatic complexity under 10 per function

`tools/check_standards.py` checks all three plus the portability rules, and verifies that every native the GTA V host calls exists in LuaV's binding list.
