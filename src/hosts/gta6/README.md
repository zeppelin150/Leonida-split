# GTA VI host: port contract

Nothing here runs yet. GTA VI is not on PC, and this project does not use the console-build translation layers or anything taken from console dumps. This file is the checklist for the day an official PC build and a script hook exist.

## Native features

GTA VI already has some systems the mod would otherwise provide. Declare them so the core stands down:

```lua
features = { detection = true, focus = true, adrenaline = true }
```

- `detection`: the game's own enemy detection arrows; the mod's suspicion meter and awareness model switch off.
- `focus`: apply the body's `focus` debuff as a cap on the game's Focus bar.
- `adrenaline`: implement `player.adrenaline_active()` so the game's Adrenaline item masks wound pain.

## Harness

`harness.lua` is a drafted `show_gear` for GTA VI: holster garments plus visible weapon attach points, with a bone-attached prop as the fallback. It needs a small runtime adapter of natives, listed at the top of the file. See `docs/gta6/harness.md`.

## What a host must provide

The core calls these and nothing else. Positions are `{ x, y, z }` tables; handles are whatever the game uses (integers in RAGE).

### `host.time`
| Function | Returns |
|---|---|
| `now()` | game timer in milliseconds, monotonic |
| `clock_hour()` | in-game hour, 0-23 |
| `clock_minute()` | in-game minute, 0-59 |
| `skip(minutes)` | move the game clock forward (clinic visits) |

### `host.player`
| Function | Notes |
|---|---|
| `ped()` | player ped handle |
| `position()` | player position |
| `is_dead()` | boolean |
| `wanted_level()` / `set_wanted(n)` / `clear_wanted()` | |
| `in_online_session()` | must be true in any online mode; the app suspends itself |
| `teleport(pos)` | dev menu only |
| `damage_events()` | hits since last call: `{ amount, kind = bullet/blade/melee/fall/vehicle/explosion, part, armored }` |
| `apply_effects(fx)` | every frame; see `leonida/body/effects.lua` for the fields |
| `damage(n)` / `kill()` / `stumble()` | |
| `armor()` / `set_armor(n)` | |
| `weapons(candidates)` / `set_weapons(list, candidates)` | read and set the carried weapons among the names the mod knows |
| `current_weapon()` / `equip_weapon(name)` | |
| `show_dressings(parts)` | body parts with clinic dressings; reuse Jason's bandage assets on each part |
| `show_gear(drawable, in_hand)` | show holstered weapons; GTA VI should use its own holster clothing pieces here |

### `host.world`
| Function | Notes |
|---|---|
| `spawn_ped(model, pos, heading)` | handle or nil; owns streaming |
| `spawn_vehicle(model, pos, heading)` | handle or nil |
| `delete(e)` / `release(e)` | release hands the entity back to the game |
| `exists(e)` / `is_dead(e)` / `position(e)` | |
| `give_weapon(ped, weapon_name, ammo)` | weapon names are game-specific strings |
| `attack_player(ped)` | hostile relationship plus combat task |
| `add_blip_coord(pos, opts)` / `add_blip_entity(e, opts)` / `remove_blip(b)` | opts: sprite, colour, name, route |
| `draw_marker(pos, radius, color)` | ground marker for interaction points |
| `peds_near(pos, radius)` | list of ped handles, excluding the player |
| `ped_kind(ped)` | `"player"`, `"cop"`, `"swat"`, `"army"`, `"hostile"` or `"civilian"` |

`host.world` also needs `sees_player(ped, range)` (line of sight within range) and `guard(ped)` (stand around unaware), and `host.player` needs `is_shooting()`.

### `host.combat`
`apply(ped, profile)` maps the fields in `leonida/combat/profiles.lua` (accuracy, health, armor, ability, movement, shoot_rate, see_range, pattern, flags) onto the game's ped functions.

### `host.ui`
`text(x, y, s, opts)`, `rect(x, y, w, h, color)`, `notify(s)`, `help(s)`, `subtitle(s, ms)`, `block_controls()`. Coordinates are screen fractions, top left origin. `opts`: scale, color, font (`"default"`, `"mono"`, `"title"`), align.

### `host.input`
`pressed(name)` for `ENTER BACK TAB ESC UP DOWN E J F6 F7 F8`, and `typed()` returning the characters typed this frame (A-Z, 0-9, space, `-`, `_`, `.`, `*`).

### `host.storage`
`read(key)` and `write(key, text)`.

### `host.log(msg)`

## GTA VI-specific work that has to happen first

1. **Script hook and native list.** Pick the PC script hook that emerges, confirm its scripting language (the core is plain Lua 5.1 that also parses as Luau), and map each host function to GTA VI natives.
2. **Story globals.** Find the globals that track story progress so the host can tell when the last chapter-four mission ends and call `app:offer_branch()`.
3. **Stopping the vanilla flow.** After the split, the main story must not advance. Options, roughly easiest first: hold the story flow script in a waiting state, block chapter-five mission triggers, or snapshot and restore the relevant globals.
4. **Character state for the time skip.** Wardrobe and hair changes, phone contacts, separate safehouse spawns for Lucia and Jason, and switching between them.
5. **Real cash.** Swap the mod wallet for the game's money once reading and writing it is understood.
6. **Interiors.** Repurpose existing interiors for the two homes first; new interiors wait for map tooling.
7. **Holsters and scars.** GTA VI shows a shoulder holster in cutscenes and already scars the characters. Find those clothing pieces and the scar system so `show_gear` and the body's scar list use the game's own assets instead of attached props.
8. **Weapon wheel.** GTA VI already limits what you carry. Decide whether the gear system replaces that limit or sits on top of it.
9. **The edge of the sea.** Past a line out at sea the game drains the player's vehicle and kills the player after 60 seconds; a boat's motor died 2.5 km off the coast. Hold that off while the player is between Leonida and our islands, and only there. See `docs/gta6/islands.md`.
10. **Content.** Rewrite `leonida_content` positions, models and weapons for Leonida. The mission, target, deck and property formats stay the same.
