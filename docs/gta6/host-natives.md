# Host contract → GTA VI natives

Each function the core calls (see `src/hosts/gta6/README.md`), with the GTA VI native that should implement it. Names, signatures and grades are from the ScriptHook VI NativeDB, Xbox 1.0.2.1 (CC BY 4.0). **Everything here must be re-checked on the PC build.** Grades: `verified` (seen working in game) > `corroborated` > `inferred` > `guide` (unchecked guess).

## Time

| Host | GTA VI native | Grade |
|---|---|---|
| `time.now` | `MISC.GET_GAME_TIMER() -> int` | verified-high |
| `time.clock_hour` / `clock_minute` | `CLOCK.GET_CLOCK_HOURS()`, `CLOCK.GET_CLOCK_MINUTES()` | verified-high |
| `time.skip` | `CLOCK.ADD_TO_CLOCK_TIME(hours, minutes, seconds)` | corroborated |

## Player and body

| Host | GTA VI native | Grade |
|---|---|---|
| `player.ped` | `PLAYER.PLAYER_PED_ID()` | verified-medium |
| `player.position` | `ENTITY.GET_ENTITY_COORDS(entity, alive)` | verified-medium |
| `player.is_dead` | `ENTITY.IS_ENTITY_DEAD(entity)` (one argument on VI) or `PED.IS_PED_DEAD_OR_DYING` | corroborated |
| `player.teleport` | `ENTITY.SET_ENTITY_COORDS(entity, Vector3, x, y, z, clearArea, f)` | verified-medium |
| health read / write | `ENTITY.GET_ENTITY_HEALTH`, `GET_ENTITY_MAX_HEALTH(entity, p1)`, `SET_ENTITY_HEALTH(entity, hp, killer, b, b)` | verified-high / verified-medium |
| `player.damage_events` | `PED.GET_PED_LAST_DAMAGE_BONE(ped, int*)`, `ENTITY.HAS_ENTITY_BEEN_DAMAGED_BY_ANY_PED`, `ENTITY.CLEAR_ENTITY_LAST_DAMAGE_ENTITY`, `WEAPON.CLEAR_PED_LAST_WEAPON_DAMAGE` | corroborated. No `HAS_ENTITY_BEEN_DAMAGED_BY_WEAPON` named yet, so bullet vs melee needs another route |
| `player.kill` | `SET_ENTITY_HEALTH(ped, 0, ...)` or `PED.APPLY_DAMAGE_TO_PED` | verified-medium / corroborated |
| `player.stumble` | `PED.IS_PED_RAGDOLL`, `SET_PED_CAN_RAGDOLL`; no `SET_PED_TO_RAGDOLL` named yet | gap |
| `player.armor` / `set_armor` | not named yet; armour is probably an inventory garment (`garment_armortorso*`) | gap |
| `player.is_shooting` | `PED.IS_PED_SHOOTING(ped)` | corroborated |

### Debuffs (`apply_effects`)

| Effect | GTA VI native | Grade |
|---|---|---|
| regen | `PLAYER.SET_PLAYER_HEALTH_RECHARGE_MULTIPLIER(player, rate)`; also `PED._SET_HEALTH_RECHARGE_MULTIPLIER` | corroborated / guide |
| stamina | `PED._GET_PED_STAMINA`, `_CHANGE_PED_STAMINA`, `_SET_STAMINA_DEPLETION_MULTIPLIER`, `_SET_STAMINA_RECHARGE_MULTIPLIER` (RDR2 names) | guide |
| stat caps (Health/Stamina/Focus) | `ATTRIBUTE.GET_ATTRIBUTE_RANK(ped, index)`, `SET_ATTRIBUTE_BASE_RANK` | corroborated; attribute indices unknown |
| move_rate | `PED.SET_PED_MOVE_RATE_OVERRIDE(ped, value)` | corroborated |
| limp | `PED._FAKE_SET_PED_LOCO_INJURED(ped, enabled, f)`: a built-in injured walk | guide, but exactly what we want |
| wound visuals | `PED._SET_PED_ACTIVATE_WOUND_EFFECT(ped, p1, boneId, vec, vec, f)`, `_UPDATE_PED_WOUND_EFFECT`, `APPLY_PED_DAMAGE_PACK(ped, hash, dmg, mult)`, `APPLY_PED_BLOOD_DAMAGE_BY_ZONE`, `CLEAR_PED_BLOOD_DAMAGE[_BY_ZONE]`, `CLEAR_PED_DAMAGE_DECAL_BY_ZONE` | guide / corroborated |
| aim_shake | `CAM.SHAKE_GAMEPLAY_CAM(int shakeName, intensity)` (shake is an int id on VI, not a string), `STOP_GAMEPLAY_CAM_SHAKING` | corroborated |
| blur | `GRAPHICS.SET_TIMECYCLE_MODIFIER_STRENGTH`, `CLEAR_TIMECYCLE_MODIFIER` (setter by name not found yet) | corroborated |
| focus | Focus bar: the old dead-eye natives survive (`PLAYER._SET_PLAYER_DEAD_EYE_AURA_BY_HASH`, `_IS_PLAYER_FREE_FOCUSING`); the bar itself is probably an ATTRIBUTE | guide |
| sprint lock | no `SET_PLAYER_SPRINT` named; stamina depletion is the likelier lever | gap |

## Weapons and gear

| Host | GTA VI native | Grade |
|---|---|---|
| `weapons` | `WEAPON.HAS_PED_GOT_WEAPON(ped, hash, p2, onlyPlayerInventory)`, `IS_PED_CARRYING_WEAPON` | corroborated |
| `current_weapon` | `WEAPON.GET_CURRENT_PED_WEAPON(ped, Hash*, slotIndex, deadCheck)` | corroborated |
| `equip_weapon` | `WEAPON.SET_CURRENT_PED_WEAPON(ped, hash, equipNow, attachPoint, b, b, command)` | corroborated |
| holstered state | `WEAPON._IS_PED_CURRENT_WEAPON_HOLSTERED(ped)` | guide |
| `set_weapons` | inventory-based: `_REMOVE_WEAPON_FROM_PED_BY_GUID`, `INVENTORY.*` (`_INVENTORY_GET_INVENTORY_ID_FROM_PED`, `_INVENTORY_EQUIP_ITEM_WITH_GUID`, `_INVENTORY_GET_INVENTORY_ITEM_EQUIPPED_IN_SLOT`); `GIVE_WEAPON_TO_PED` not named yet | guide |
| `show_gear` | holster garments through inventory slots, and weapon attach points made visible (see harness.md and `src/hosts/gta6/harness.lua`) | designed, untested |
| `show_dressings` | `medicaldressing_*` garments (assets.md) through the same inventory slots | to research |
| adrenaline_active | the Adrenaline item is `consumable_pocket_bullshark_001`; an active-effect check isn't named yet | gap |

## Enemies and world

| Host | GTA VI native | Grade |
|---|---|---|
| `world.exists` / `is_dead` | `ENTITY.DOES_ENTITY_EXIST`, `IS_ENTITY_DEAD` | corroborated |
| `world.delete` / `release` | `ENTITY.DELETE_ENTITY(Any*)`, `SET_ENTITY_AS_NO_LONGER_NEEDED(Any*)` | corroborated |
| `world.spawn_ped` / `spawn_vehicle` | **no `CREATE_PED` native**: spawning goes through the game's own script wrappers. ScriptHook VI exposes `CreatePed` / `CreateVehicle` via per-build script offsets, and its core has a `ped_create` profile | runtime-specific |
| models | `STREAMING.REQUEST_MODEL(hash, p1)`, `HAS_MODEL_LOADED`; model keys are 64-bit `mm3` hashes on VI, joaat in scripts | corroborated |
| `combat.apply` | `PED.SET_PED_ACCURACY`, `SET_PED_COMBAT_ABILITY`, `SET_PED_COMBAT_ATTRIBUTES(ped, id, on)`, `SET_PED_COMBAT_MOVEMENT`, `SET_PED_SHOOT_RATE`, `SET_PED_FIRING_PATTERN`; `SET_AI_WEAPON_DAMAGE_MODIFIER` | corroborated |
| `attack_player` | `PED.SET_PED_RELATIONSHIP_GROUP_HASH`, `TASK.TASK_COMBAT_PED(ped, target, hash, int, flags, threatFlags)` (6 args on VI), `SET_PED_KEEP_TASK` | corroborated |
| `guard` | `TASK.TASK_GUARD_CURRENT_POSITION(ped, patrol, defensiveRadius, setArea)` | corroborated |
| `sees_player` | `PED.CAN_PED_SEE_PED_CACHED(ped, target)`, `ENTITY.HAS_ENTITY_CLEAR_LOS_TO_ENTITY(a, b, b2, traceType)` | corroborated. With `features.detection` the game handles this anyway |
| `peds_near` | `PED.GET_CLOSEST_PED(...)`; no pool enumerator named | runtime-specific (ScriptHook VI helpers) |
| `ped_kind` | `PED.IS_PED_A_PLAYER`, `GET_RELATIONSHIP_BETWEEN_PEDS -> Hash` (returns a hash on VI) | corroborated |
| wanted | `PLAYER.GET_PLAYER_WANTED_LEVEL` (verified-medium), `VI_RAISE_PLAYER_WANTED_LEVEL` (inferred), `CLEAR_PLAYER_WANTED_LEVEL` (verified-medium); `LAW.GET_WANTED_SCORE`, `LAW.ARE_WITNESSES_ACTIVE` | as noted |

## Map and UI

| Host | GTA VI native | Grade |
|---|---|---|
| blips | RDR2-style: `MAP.BLIP_ADD_FOR_COORDS(blipHash, coords)`, `MAP.BLIP_ADD_FOR_ENTITY(...)`, `MAP.BLIP_ADD_MODIFIER`, `HUD.SET_BLIP_SPRITE(blip, hash, b)`, `HUD.REMOVE_BLIP(Any*)` | corroborated |
| text, rectangles | no `BEGIN_TEXT_COMMAND_*` or `DRAW_RECT` named. GTA VI's UI runs on UI apps and data binding. Use the mod runtime's overlay (ScriptHook VI GPU menu, VISE canvas) for the terminal, menus and HUD | runtime-specific |
| `input` | `PAD.IS_CONTROL_JUST_PRESSED(control, Hash action)`, `PAD.DISABLE_CONTROL_ACTION(control, Hash, b)` (actions are hashes on VI) | verified-high |
| `in_online_session` | no clean session check named; ScriptHook VI has a fail-closed online guard | runtime-specific |

## Story control

| Need | GTA VI native | Grade |
|---|---|---|
| detect end of chapter four | `_HAS_FLOW_FLAG(Hash)` | scout-high |
| read story state | `VI_GET_SCRIPT_ARRAY_BY_NAME`, `VI_GET_SCRIPT_ARRAY_ELEMENT_BY_NAME`, `SCRIPT.DOES_SCRIPT_WITH_NAME_HASH_EXIST`, thread iterator | verified-descriptive / corroborated |
| mission stats | `STATS.CHAL_MISSION_IS_GOAL_COMPLETE(missionHash, goalHash)` | inferred-medium |

See story.md for how these fit together.
