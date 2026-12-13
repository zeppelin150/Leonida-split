# Harnesses and visible holsters on GTA VI

This is a hypothetical build. None of it has run in the game, because GTA VI is not on PC yet. It sets out what the game does now, what we found in the game data that suggests more is there, and how the mod would put holstered weapons on Lucia's and Jason's bodies once a PC build and a script hook exist. The code is `src/hosts/gta6/harness.lua`, driven by the map in `src/leonida_content/gta6_harness.lua` and tested against a stand-in runtime in `tests/test_gta6_harness.lua`.

## What the game does today

In what Rockstar has shown, a handgun appears in the player's hand when drawn and is otherwise out of sight. Rockstar has said each character can carry two concealed handguns, that long guns are carried visibly on the back or in the hand, and that people around you react to a weapon they can see. So the game draws a line the mod cares about: a long gun is visible and a handgun is hidden, with nothing in between. Nobody on the street can see a holstered pistol, because there is no holstered pistol to see.

The data says the engine can do more than that.

## Evidence the pieces exist

**Holster garments.** The model names include waist, shoulder and leg holsters cut for both the male and female body, as listed in [assets.md](assets.md): `holsterswaistpolice`, `holstersshoulderpolice`, `holsterslegtactical`, their tactical and utility variants, and belt attachments for police, military, harness and fanny-pack rigs. These are garments in the same sense as a shirt, so they go on through the inventory's dressing slots rather than being bolted to a bone.

**NPCs already carry holstered guns.** The ambient combat animations name where the gun comes from: `belt_back` is the most common, then `belt_front`, `belt_right`, `belt_thigh`, `sling_back` and `clutch` (a purse or bag), split into short-arm, long-arm and knife classes and into aggressive and timid versions. Police use `belt_right` and `belt_thigh`. Civilians mostly draw from the small of the back or the front of the waistband, which fits the open-carry Florida the game is parodying.

**The player has positional draw animations.** Under `gameplay@inventory@gen@weapons@equip@normal@` there are standing, crouched and cover variants for left and right hands, named by where the hand goes: `1h_shldr_hi` (high on the shoulder, a shoulder rig), `1h_mid_btm_hrzntl` (low on the hip), `1h_mid_btm_angl_dwn` (angled down along the thigh), `1h_front_top_hrzntl` (high on the chest), `1h_mid_top_hrzntl`, `1h_handgun`, `1h_melee`, `2h_carry_hi`, and a separate `conceal@` set. A game that only ever conjures a gun into the hand has no use for a shoulder-height draw, so either these serve cutscenes and mission scripting or a fuller holster system sat behind them at some point.

**Weapons live at attach points.** From the ScriptHook VI NativeDB (CC BY 4.0):

| Native | What it suggests |
|---|---|
| `WEAPON.SET_CURRENT_PED_WEAPON(ped, hash, equipNow, attachPoint, ...)` | Equipping names the attach point the weapon goes to |
| `WEAPON.GET_PED_WEAPON_GUID_AT_ATTACH_POINT(ped, attachPoint, ...)` | Each attach point holds one weapon, by inventory GUID |
| `WEAPON.GET_CURRENT_PED_WEAPON_ENTITY_INDEX(ped, attachPoint)` | A weapon at an attach point has a world object |
| `WEAPON._SET_PED_WEAPON_ATTACH_POINT_VISIBILITY(ped, attachPoint, visible)` | That object can be shown or hidden; used by ten game scripts |
| `WEAPON._IS_PED_CURRENT_WEAPON_HOLSTERED(ped)` | The game tracks a holstered state |
| `ENTITY.ATTACH_ENTITY_TO_ENTITY`, `ENTITY.GET_ENTITY_BONE_INDEX_BY_NAME` | Manual attachment still works, as in GTA V |
| text token `~INPUT_TOGGLE_HOLSTER~` | A holster input exists |

This is the Red Dead Redemption 2 model, where a revolver really sits in the holster on the hip and a rifle on the saddle, each at a numbered attach point. The likeliest reading is that GTA VI keeps the same plumbing and simply hides the handgun attach points. The integer values for each point are not known yet; RDR2 used small integers for the hand, the left and right pistol holsters, the knife and the back.

## The build

Two routes, chosen per mount.

**Route A, the game's own attach points.** Holster a pistol, ask the game which attach points hold weapons, and make those points visible. The game then draws the real weapon in its real place, swaps it to the hand with the right animation, and hides it again when it is drawn. This is the version worth having: it costs almost nothing per frame, it survives cutscenes, and the gun is the same object the player is about to fire. `harness:probe()` walks attach points 0 to 15 and logs which are filled; the first PC session holsters a pistol, runs it, and writes the result into `attach_point` in the map.

**Route B, a prop on a bone.** If the attach points are fixed to places that don't match a holster, or the visibility native refuses, the harness spawns a copy of the weapon model and attaches it to a bone with an offset, as the GTA V host does now. The map carries a bone, offset and rotation for every mount so this works from day one. It is the uglier version: the prop is a separate object, so the hand draw has to hide it at the right frame.

Either way the holster garment goes on through the inventory, so the leather is there whether or not a gun is in it. A holster with nothing in it stays on the body, which is how it should look after you've dropped your gun in a fight.

### Mount map

| Gear mount | Garment (Jason / Lucia) | Draw animation | Matching NPC carry |
|---|---|---|---|
| Hip | `holsterswaistpolice_mr1` / `_fr1` | `1h_mid_btm_hrzntl` | `belt_right` (police) |
| Shoulder | `holstersshoulderpolice_mr1` / `_fr1` | `1h_shldr_hi` | none; cutscene rig |
| Thigh (new) | `holsterslegtactical_mr1` / `_fr1` | `1h_mid_btm_angl_dwn` | `belt_thigh` (police) |
| Appendix (new) | none, inside the waistband | `conceal@1h_handgun` | `belt_front` (civilian) |
| Small of back | none | `conceal@1h_handgun` | `belt_back` (civilian) |
| Chest rig | `beltattachmentharness` (Jason only) | `1h_front_top_hrzntl` | none |
| Knife, left belt | none | `1h_melee` | knife class |
| Rifle sling | game default | `2h_carry_hi` | `sling_back` |
| Ankle | no asset; prop only, or drop it | `conceal@1h_handgun` | none |

Long guns on the back are left entirely to the game, since it already shows them. The thigh and appendix holsters are new in the gear data and on sale at the outfitter; the GTA V host has bone anchors for both, so they can be tried there now.

### Where it meets the rest of the mod

The gear system already decides which weapons are hidden: a hip or shoulder holster under a jacket or overshirt is concealed, an appendix holster under a shirt is mostly concealed, a thigh rig never is. The harness only draws what the loadout says is visible, and hides a holster's gun while it is in the hand.

Because Leonida is open carry, a visible pistol does not bring the police. It does change what enemies notice. With `features.detection = true` the game's own detection runs, and the open question is whether GTA VI's NPCs react to a weapon object they can see on your belt the way they react to a rifle on your back. If they do, the harness gets the open-carry behaviour for free: a visible holster makes guards and gang members wary, a jacket over it lets you walk in. If they don't, the mod's exposure value feeds the awareness model as it does on GTA V.

Draw time already varies by mount in the gear data (a thigh rig is quick, a shoulder holster under a coat is slow). On GTA VI the positional draw clip plays instead of the generic one, so the delay has a matching motion.

## Open questions for the first PC session

1. The integer values of the attach points, and whether a handgun point can be made visible at all. `probe()` answers the first; trying the visibility native answers the second.
2. Whether holster garments go through an inventory slot the script hook can set, or need the character's outfit system.
3. Whether the `1h_*` equip clips are selectable by script, or tied to an item property in the item database.
4. Whether NPC detection counts a visible holstered weapon, which decides how much of the open-carry logic the game already does.
5. Whether the story scripts hide or strip attach points around cutscenes, in which case the harness re-applies after each one.

Answers go back into the map and this note. Nothing here should be taken from console dumps or leaked builds; the answers come from the PC release.
