# How GTA VI works under the hood

Summarised from the ScriptHook VI docs (`docs/SCRIPT_MODDING.md`, `docs/NATIVEDB.md`, `docs/SCRIPTING.md`) and the shape of its NativeDB. All of it is static analysis of the Xbox 1.0.2.1 executable unless it says otherwise.

## Engine lineage: RAGE 9, closer to RDR2 than GTA V

The native namespaces give it away. Alongside the GTA V ones (PED, ENTITY, PLAYER, WEAPON, TASK, HUD...) there are RDR2-era systems:

| Namespace | What it is (from RDR2 and the VI names) | Why it matters here |
|---|---|---|
| `ATTRIBUTE` | Per-ped attribute ranks (`GET_ATTRIBUTE_RANK`, `SET_ATTRIBUTE_BASE_RANK`) | Likely where Health, Stamina and Focus caps live; body debuffs should push on these, not invent bars |
| `INVENTORY`, `ITEMDATABASE`, `ITEMSET` | Item inventory with GUIDs, slots and "equipped in slot" | Weapons, garments and consumables are inventory items. Gear and holsters should go through this |
| `LAW` | Wanted score, witnesses, law dispatch, guard zones (`ARE_WITNESSES_ACTIVE`, `_IS_GUARD_PED_INVESTIGATING`) | The Heat and witness system |
| `PERSCHAR` | Persistent characters with outfits and schedules (`VI_GET_PERSISTENT_CHARACTER`, `_SET_PERSCHAR_OUTFIT`) | Story characters; possibly how Lucia and Jason are kept when not played |
| `ANIMSCENE`, `PROPSET`, `VOLUME`, `DATABINDING`, `UIAPPS` | Cutscene-style scenes, prop sets, trigger volumes, UI data binding, UI apps | Staging, triggers and native-looking UI later on |

Weapons are inventory items too: `SET_CURRENT_PED_WEAPON` takes an **attach point**, there are `..._BY_GUID` variants, and `_IS_PED_CURRENT_WEAPON_HOLSTERED` exists. That is the RDR2 model, where a weapon sits in a holster or on the back slot as a real attachment. The gear system's mounts should map onto those attach points instead of attaching props by hand like the GTA V host does.

## Scripts are compiled C#

The big change from GTA V. GTA VI keeps RAGE's VM-and-natives design but the script language is **a compiled C# subset**: the engine registers .NET types (`System.String`, `Dictionary`2`, `Task`, `IAsyncStateMachine`...) and story code is full of async methods. About 745 compiled programs ship with the game.

What follows from that:

- **There is no GTA V-style global array.** Shared state lives in the statics of shared modules, addressed as (module, field offset). "Find the story global" becomes "find the static in the flow module".
- **Named script data is reachable by name hash.** VI-only natives `VI_GET_SCRIPT_ENTITY_BY_NAME`, `VI_GET_SCRIPT_ARRAY_BY_NAME`, `VI_GET_SCRIPT_ARRAY_ELEMENT_BY_NAME`, `VI_GET_SCRIPT_AREA_BY_NAME` (all `verified-descriptive`) read named entities, arrays and areas.
- **Story flow uses flow flags.** `_HAS_FLOW_FLAG(Hash flagKey)` and `_REGISTER_FLOW_FLAG` (`scout-high`, unconfirmed) look like the story-progress flags. These are the first thing to probe for detecting the end of chapter four.
- **The engine can patch its own scripts.** Patch programs carry entries that either tail-jump a function to new code or replace a type's virtual method, applied when the target links. This is the sanctioned-by-design route to changing story behaviour (stopping chapter five from starting) once someone can build a patch program.
- **Natives have no names in the executable.** Each program carries its own handler offsets; names come from the NativeDB's analysis, which is why confidence grades matter.

## Mod runtimes (console builds today)

| Runtime | Languages | Notes for this mod |
|---|---|---|
| ScriptHook VI | **Lua 5.5**, JavaScript, .NET 10 | Natives as functions (`SetEntityCoords` / `ENTITY.SET_ENTITY_COORDS`), `Wait(0)` per frame, one fiber per script, `require` from the script's folder. Out-params come back as extra return values. Story mode only, fail-closed online guard |
| VISE | Luau + C/C++ | Hot reload, 6,800+ natives bound, canvas/phone app APIs |
| vicehook, VIper, Keystone | C++ / Rust plugins | ScriptHookV-style loaders |

The core of this mod is plain Lua that runs on Lua 5.1, LuaJIT and Lua 5.4 (tested), so it should drop into ScriptHook VI's Lua 5.5 runtime or VISE's Luau with only a new host. Two Lua 5.3+ traps the tests now catch: `require` returns two values (so a trailing `require(...)` in a table constructor adds a junk entry), and `%d` refuses non-integer floats.

## Practical consequences for the GTA VI host

1. Use the game's systems wherever they exist (`host.features`): stealth detection, Focus, Adrenaline, inventory, holster attach points, medical dressing garments.
2. Expect to need two layers: natives for behaviour (health, stamina, wanted, spawning) and, for story control, flow flags plus script statics or a patch program.
3. Confirm every `guide` name in a running PC build before relying on it.
