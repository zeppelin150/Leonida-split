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
