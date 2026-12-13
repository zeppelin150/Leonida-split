# Leonida Split: notes for AI coding sessions

Private single-player GTA VI story-branch mod. Lucia and Jason split after chapter four, the story jumps two years, and a new campaign runs with a cyber deck and terminal hacking, gear and holsters, a SCUM-style body system and clinics, and property. It is prototyped on GTA V Enhanced because GTA VI has no PC release yet.

## Read first

- `docs/DESIGN.md`: architecture and every system
- `docs/gta6/`: what is known about GTA VI's engine, natives, assets and story. Check here before guessing how GTA VI does something
- `src/hosts/gta6/README.md`: the host contract and native features list
- `docs/ROADMAP.md`: what's done and next

## Rules

- Offline story mode only; the app suspends itself in any online session.
- The repo stays private. Nothing is distributed.
- No console-build runtimes, leaked executables, decrypted archives or dumped game files. GTA VI host work waits for the official PC release. Research notes (names, signatures) are fine.
- Don't use `OnlyMoisties/gta6-native-db` (its author forbids AI processing) or unlicensed dumps. Credit the ScriptHook VI NativeDB (CC BY 4.0) when quoting it.
- No AI-cloned voices of the real cast.
- Use GTA VI's own systems where they exist (detection arrows, Focus, Adrenaline, inventory, holster and dressing garments) instead of rebuilding them; declare them in `host.features`.

## Code layout and standards

- `src/leonida/`: game-agnostic core. Plain Lua that must run on Lua 5.1, LuaJIT, Lua 5.4/5.5 and Luau. No `io`, `os`, `ffi`, `goto`, `//`, `continue`, game natives, or trailing `require(...)` in table constructors (Lua 5.4 returns two values); `%d` only with whole numbers.
- `src/leonida_content/`: data (missions, targets, gear, medical, clinics, stores, properties).
- `src/hosts/gta5_luav/`: the only place GTA V natives appear. `src/hosts/gta6/`: the port contract.
- Team standards: max 500 lines per file, source under `src/`, cyclomatic complexity under 10 per function.
- New systems follow the existing pattern: pure state module(s) plus a `service` module for world glue, wired in `app.lua`, tested headlessly with `tests/fake_host.lua`.

## Commands

```
lua5.1 tests/run.lua && luajit tests/run.lua && lua5.4 tests/run.lua
python3 tools/check_standards.py
python3 tools/package.py && (cd dist/gta5 && luajit ../../tests/smoke_gta5.lua)
```

All three must pass before committing.

## Owner preferences

- Plain prose in docs; no AI-sounding filler.
- Gunfights should feel dangerous; injuries have lasting consequences.
- Leonida is open carry: visible guns don't draw police, only enemy awareness.
- v1 field medicine is the hemostatic syringe only; everything else happens at clinics.
