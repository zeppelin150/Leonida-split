# Toolchain research (December 2026)

## GTA VI on PC

- No official PC release date. GamesBeat reported a first-quarter 2027 window from unnamed sources. Take-Two's December takedown notices refer to a commercial PC release, and SteamDB logged new Rockstar North test app entries on December 9.
- The current GTA VI "PC" scene runs console builds through unofficial translation layers. Take-Two has issued large DMCA takedowns against it. This project stays out of it.
- Existing GTA VI tooling worth tracking for the eventual port: RPF9 archive explorers, native and hash databases, and VISE, a mod loader with hot-reloading Luau scripts plus C/C++ plugins. VISE's Luau API (`vise.on_tick`, `vise.native.call("NS::NAME", "sig", ...)`, `vise.storage`, sandboxed `require` from `scripts/lib/`) shows the likely shape of a GTA VI host.

## GTA VI systems the mod builds on (from guides, December 2026)

| GTA VI system | What it does | What the mod does with it |
|---|---|---|
| Stealth detection | An arrow or bar over an enemy fills while you're in their sight, faster if you stand still, then drains when you break line of sight; there's a short grace window before they react. Crouching and cover help, suppressors keep shots quiet | Mod turns its own suspicion meter off (`features.detection`); unaware mission groups are left to the game's AI |
| Weapon awareness | NPCs react to a drawn weapon; Jason and Lucia auto-holster in crowds; a visible weapon is one of the things police can identify you by | Gear concealment feeds into this rather than adding police rules |
| Wanted and Heat | Six stars; police track your appearance, outfit, vehicle, weapon, partner and CCTV | Untouched |
| Health, Stamina, Focus | Three bars. Health only partly regenerates; Zombix, food and sleep restore it. Combat Focus slows time and drains the Focus bar | Body debuffs cap stamina and focus instead of inventing new bars (`features.focus`) |
| Adrenaline | Consumable that briefly overpowers all stats, fills health and reduces damage taken | Also masks wound pain while active (`player.adrenaline_active`); its syringe model and animation are the base for the hemostatic syringe |
| Injuries | Visible wounds and bruises that heal over time; NPCs react to where they're hit. No limb injuries, and healing items only restore health | The body system adds the missing layer: bleeding, lasting wounds, fractures, infection, clinics |
| Weapon carry | Limited loadout; the rest goes in the car trunk or a garage weapon locker | Gear decides what fits on the body; the home stash maps to the weapon locker |
| Properties | Safehouses (sleep to restore health), garages with weapon lockers and stolen-goods deposits | Homes and workbench attach to safehouses |

## Rockstar's mod guidelines (September 10, 2026)

Single-player mods are tolerated. Story expansions, cross-game assets, platform ports, paid mods and unlicensed multiplayer are not. This mod changes the story, so it stays private and is never distributed. Modding GTA Online is bannable, so the mod suspends itself in any online session.

## GTA V Enhanced test bed

| Piece | Status |
|---|---|
| Script Hook V | Supports Enhanced (Alexander Blade, dev-c.com) |
| Script Hook V .NET Enhanced (SHVDNE) | Mature C# option for Legacy and Enhanced; the fallback host if LuaV is unreliable |
| LuaV | ASI plugin embedding LuaJIT, MIT licence, last updated January 2026. Author tested Legacy only; Enhanced untested |
| Lua Plugin (Reloaded, JM36) | Older Lua option; scripts are not compatible with LuaV |

### How LuaV works (read from its source)

- Every `.lua` file directly inside `<game>/lua/` becomes its own coroutine, resumed once per frame. A script yields the frame with `coroutine.yield()`.
- Natives are global tables by namespace: `PED.SET_PED_ACCURACY(ped, 60)`. Vector3 returns come back as `{ x, y, z }` tables. Pointer arguments such as `REMOVE_BLIP(Blip*)` take the value and return the updated value.
- Boolean arguments are type-checked: pass `true`/`false`, never `0`/`1`.
- Extra globals: `wasKeyPressed(vk)`, `isKeyDown(vk)`, `wasKeyReleased(vk)`, `worldGetAllPeds()` (and vehicles, objects, pickups), `setUnloadHandler(fn)`, `getGameVersion()`.
- `luaL_openlibs` is called, so `io` and `os` are available to scripts.
- Ctrl+Backspace reloads all scripts; Ctrl+Delete toggles the console window.

`tools/luav_natives.txt` is the namespace.name list extracted from LuaV's `natives.cpp`; `tools/check_standards.py` uses it to catch typos in host calls.

## Sources

- GTA VI stealth: https://www.wikigtavi.com/guides/gta-6-stealth and https://gtasix.org/en/walkthrough/stealth-takedowns-guide/
- GTA VI features overview: https://www.gtabase.com/articles/gta-6/gta-6-features-guide-all-gameplay-mechanics-explained
- GTA VI healing and Adrenaline: https://www.gtabase.com/gta-6/articles/how-to-heal-in-gta-6
- GTA VI stats: https://thegameswiki.com/gta6/wiki/stats

- Script Hook V .NET Enhanced: https://github.com/Chiheb-Bacha/ScriptHookVDotNetEnhanced
- LuaV: https://github.com/m3nd3zz/LuaV and https://www.gta5-mods.com/tools/luav
- VISE wiki: https://github.com/letilav0/VISE/wiki
- GTA VI RE index: https://github.com/Ahmet-Dedeler/awesome-gta6-reverse-engineering
