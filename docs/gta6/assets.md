# GTA VI assets the mod can reuse

Names from the ScriptHook VI name tables (`names/models.tsv`, `names/weapons.tsv`, CC BY 4.0 for the selection; the strings belong to Rockstar) and the gta6-hash-database item table (MIT). `fr1` is a female body (Lucia), `mr1` a male body (Jason).

## Holsters (real garments, not props)

GTA VI ships holsters as wearable pieces. These are what `show_gear` should equip instead of attaching floating weapon models like the GTA V host does.

| Asset | Our gear item |
|---|---|
| `holsterswaistpolice_mr1_000/001`, `holsterswaistpolice_fr1_000` | Hip holster |
| `holsterswaisttactical_fr1_000` | Hip holster (tactical) |
| `holstersshoulderpolice_mr1_000` (plus `_alt_00`), `holstersshoulderpolice_fr1_000` | Shoulder holster |
| `holstersshouldertactical_fr1_000` | Shoulder holster (tactical) |
| `holsterslegtactical_mr1_000`, `holsterslegtactical_fr1_000` | Thigh holster: add as a new mount between hip and ankle |
| `holsterslegutility_fr1_000` | Thigh utility rig |
| `backpacksling_fr1_000/001` | Backpack |
| belt attachments: `garment_beltattachmentpolice`, `...military`, `...harness`, `...fannypack` | Duty belt, med pouch, chest rig candidates |
| armour: `garment_armortorsolaw`, `garment_armortorsoswat`, `garment_armorarmswat` | Plate carrier |

No ankle holster asset turned up; keep it as a mod-only mount or drop it on GTA VI.

## Medical (for dressings after clinic care)

| Asset | Use |
|---|---|
| `medicaldressing_mr1_000` to `_004` (one `large`), `medicaldressing_fr1_004` | The bandage pieces ("Jason's bandage"). Five male variants and one female: Lucia needs more, or reuse of the one she has. Map each to a body part in game |
| `slingsmedical_mr1_000` | Arm sling: show it for an arm fracture once a clinic has cast it |
| `prop_am_medical_gauze_box_01a`, `prop_am_cart_medical_*` | Clinic set dressing |
| `gameplay@interaction_prop@common@grip@custom@sml_bag_medical_01a` | Animation for handling a small medical bag |

## Consumables

| Item id | In game | Mod use |
|---|---|---|
| `consumable_pocket_bullshark_001` | Adrenaline | Masks wound pain while active; its syringe model and use animation are the base for the hemostatic syringe |
| `consumable_pocket_pills_001` | Zombix | Restores health only; leaves wounds alone |
| `consumable_drink_coffee_mug_001`, energy drinks, protein bars | Focus/stamina boosts | Unchanged |

## Weapons

Weapon presets are named `WEAPONPRESET_<FAMILY>_<TYPE>_<VARIANT>`. The standard types and the gear class each belongs to:

| Gear class | GTA VI types |
|---|---|
| compact | `REVOLVER_COMPACT`, `PISTOL_CIVILIAN` |
| sidearm | `PISTOL_MILITARY`, `PISTOL_POLYMER`, `PISTOL_SERVICE`, `PISTOL_TACTICAL`, `REVOLVER_CIVILIAN`, `REVOLVER_HEAVY`, `SPECIAL_STUNGUN` |
| pdw | `SMG_ASSAULT`, `SMG_COMPACT`, `SMG_MICRO`, `SMG_TACTICAL` |
| long | `AUTORIFLE_ASSAULT`, `AUTORIFLE_BULLPUP`, `AUTORIFLE_CARBINE`, `TACRIFLE_CARBINE`, `SHOTGUN_*`, `SNIPER_COUNTRY`, `HEAVY_COMBATMG`, `HEAVY_GPMG`, `LAUNCHED_*` |
| melee | `MELEE_BATON`, `MELEE_CLUB`, `MELEE_KNUCKLE`, `MELEE_MACHETE`, `MELEE_POOLCUE`, `MELEE_BAT_*`, `SPORTS_GOLF_PUTTER` |
| throwable | `THROWN_BOMB`, `THROWN_FLASHBANG` |
| (not carried) | `TOOL_FLASHLIGHT`, `TOOL_FUELCAN` |

`leonida_content/gear.lua` uses GTA V weapon names today; the GTA VI content should key on these types instead.

## Characters

Story characters are persistent characters (`PERSCHAR` namespace) with outfits (`_SET_PERSCHAR_OUTFIT`, `_GET_PERSCHAR_OUTFIT`). For the two-year jump, new outfits for Lucia and Jason should go through that system. Cutscene models are named `cs_<name>`.

## Map models

Cayo Hueso points at 584 of the game's own models by name, 92,341 times, and at the doors, lamps and other pieces that go with the buildings another 11,160 times. 122 more designs on it are ours. A map file only names a model and the game supplies it, so we don't need the models from anywhere. We do need six facts about each one. Since 31 December 2026 we have most of them, from the published lists described in [real-map.md](real-map.md):

| Fact | Where it comes from | What we have |
|---|---|---|
| Name | gta6-hash-database (MIT) | All of them |
| Size and zero point | The vi-interiors lists; for plants and props also `data/props.txt` in [IMZ Map Editor](https://github.com/TheImZguy/IMZMapEditor) (`c1763fd`, MIT) | All of them. A building made at an angle has a box that is too big, so `tools/leonida/measure.py` works out its true sides |
| The pieces that go with it | The same lists. A house is a shell with separate pieces for details, cloth and signs, and doors, lamps and pretend rooms fixed to it | `measure.py` lists them with their places, and our map files put them in with their building |
| Which way its front faces | How it stands on its street in the real map | `measure.py` takes the side toward the nearest street. Our map files use it, so a building faces its street here too |
| The file that defines it | The same lists. A map file names the definition files it needs; without the right one the model is probably not drawn | In the lists, not used yet |
| Collision | Plants and props bring their own. A building's is in a file of its own, tied to where it stands in the game, so a house placed somewhere else can be walked through ([Vice City Studio](https://github.com/DVS-code/Vice-City-Studio), `docs/09-map.md`, `acbf252`, GPL-3.0) | None. We have to make it |

The other 14 names are vehicles and chickens, which the game creates by name.

Chris asked for the lists on 31 December 2026. They are names, places and sizes, no models or textures, and they stay out of this repo. Only the numbers for what we use are kept.

### What the sizes changed

Names alone had made bad picks. Of 211 plants and props that could be compared with our stand-ins, 112 were more than 1.6 times wider, narrower, taller or shorter. On 31 December 2026 the whole of Cayo Hueso was picked again by size, and the stand-ins were redrawn to match:

- Coconut and sabal palms average 17 m in the game and the tallest is 32 m. The town uses the ones between 7 and 18 m.
- The runway edge lights had been masts of 10.7 m, the dumpster a bin 0.9 m tall, and the fallen palm fronds a scrap of 43 cm. Each has another model now, with the right shape.
- Some houses were no house at all: `ky_28_247_supermarket_01` is a sign, `vk_02_boatrack_01` is 70 m long and `ap_12c_fuel_tank_01` is a tank 35 m across.
- The Keys houses are about as wide as we had guessed, 12 m, but 17 m deep instead of 12. The lots were fitted again round them.
- None of the plants and props starts more than 10 cm above its zero point, so the heights in our map files hold: what reaches below is a root, a post or a hull.

Islas del Sol uses the same plants and props, at their real size. Its buildings still have assumed sizes, because most of them are ours to make.

### Seeing the real ones

The walkthrough shows the whole real map as plain blocks. How the buildings look is in the game's own files, and no PC version has been announced; reports point to early 2027. This project doesn't use the Xbox build that CyberLeek put out on 19 November 2026, which every tool we read takes its models from.

If one real house is ever needed before then, it can be scanned from a console copy: GTA VI's Photo Studio has a free camera, RealityScan turns the pictures into a model, and the walkthrough's models folder stands it on every lot that has our stand-in of that name. Steps: [HOW_TO_SCAN.txt](../../tools/engine/scan/HOW_TO_SCAN.txt). It's a lot of work for one house, untried on GTA VI, and not on the plan. Scans are for looking at, on one PC; they don't go into the mod or this repo.

Sources: [CyberLeek's release](https://en.gamegpu.com/news/igry/khakerskaya-gruppirovka-cyberleek-vylozhila-v-torrenty-sborku-gta-6-dlya-xbox), [Photo Studio's settings](https://allthings.how/gta-6-photo-mode-photo-studio-controls/).
