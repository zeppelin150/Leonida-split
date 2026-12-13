# Leonida Split

Private single-player story-branch mod. At the end of chapter four Lucia and Jason split up, the story jumps two years, they each get their own place, and a new campaign starts: harder combat, a cyber deck built from store-bought parts, GTFO-style terminal hacking against bank security systems, property ownership, holsters and carried gear, and a SCUM-style body system where wounds bleed, get infected and take game days to heal, with clinics you unlock for treatment.

GTA VI isn't on PC yet, so the framework runs on **GTA V Enhanced** first and is built to move to GTA VI later. The game-specific code lives in `src/hosts/`; everything else is plain Lua that doesn't care which game it's in.

**Offline story mode only.** The mod suspends itself in any online session. Keep this repo private: it is not for distribution.

## Install on GTA V Enhanced

1. Install [Script Hook V](http://www.dev-c.com/gtav/scripthookv/) (the build with Enhanced support).
2. Install [LuaV](https://www.gta5-mods.com/tools/luav): `LuaV.asi`, `lua51.dll` and the `lua` folder go into the game folder.
3. Build the mod and copy it in:
   ```
   python3 tools/package.py
   ```
   Copy everything inside `dist/gta5/` into the GTA V Enhanced folder (next to `GTA5_Enhanced.exe`).
4. Start story mode. A feed notification confirms the mod loaded.

LuaV's author has only tested it on Legacy. If it misbehaves on Enhanced, the plan is a small Script Hook V .NET Enhanced host; see `docs/DESIGN.md`.

## Keys

| Key | What it does |
|---|---|
| F4 | Gear: weapons and where they sit, space left, armour; at home change gear and pack supplies |
| F5 | Body: blood, pain, each wound and fracture; use a hemostatic syringe on a bleeding wound |
| F7 | Dev menu: switch Lucia/Jason, trigger the chapter-four split, add cash, starter deck, start jobs, teleport, difficulty |
| E | Use: buy property, collect stash, browse a computer store, workbench, start a job |
| J | Jack in when a hacking job asks for it |
| F6 | Show or hide the deck terminal |
| F8 | Write your position to the LuaV console (for placing content) |
| Ctrl+Delete | LuaV console window |
| Ctrl+Backspace | Reload scripts |

In the terminal: type commands, ENTER runs, TAB completes, UP/DOWN recall history, ESC hides the deck. `HELP` lists commands.

## Quick test path

1. F7, Story, Trigger end of chapter four, then pick "Split up".
2. F7, Add $10,000 a few times, then Teleport to a Digital Den and buy parts (or F7, Give starter deck parts).
3. Teleport to Lucia's apartment, use the workbench to install parts and load programs.
4. Start "Night Deposit" from the job marker near her building. Park across from the Fleeca branch, press J, and hack it.

The starter deck will get traced on the vault. That's intended: upgrade the CPU, buy KILLSWITCH and DECRYPTOR, add a crypto module, and get more storage.

## Development

```
lua5.1 tests/run.lua                      # headless tests (also: luajit, lua5.4)
python3 tools/check_standards.py          # 500 lines/file, complexity < 10, portability, LuaV native names
python3 tools/package.py && (cd dist/gta5 && luajit ../../tests/smoke_gta5.lua)
```

Adding content:
- Mission: a file in `src/leonida_content/missions/`, listed in `src/leonida_content/init.lua`
- Hack target: a file in `src/leonida_content/targets/`
- Deck parts, programs, stores: `src/leonida_content/deck.lua`
- Properties: `src/leonida_content/properties.lua`

All GTA V coordinates are approximate. Stand where something should go, press F8, and paste the logged position.

## Docs

- `docs/DESIGN.md`: architecture and systems
- `docs/RESEARCH.md`: toolchain findings and sources
- `docs/ROADMAP.md`: what's done and what's next
- `src/hosts/gta6/README.md`: what the GTA VI port needs
- `docs/gta6/`: research notes on GTA VI's engine, natives, assets and story
- `CLAUDE.md`: project notes for AI coding sessions
