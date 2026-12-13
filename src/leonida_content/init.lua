-- Content index. Add new missions and targets here.
return {
  missions = {
    require("leonida_content.missions.jason_dock_work"),
    (require("leonida_content.missions.lucia_night_deposit")),
  },
  targets = {
    bank_goh = require("leonida_content.targets.bank_goh"),
  },
  properties = require("leonida_content.properties"),
  deck = require("leonida_content.deck"),
  gear = require("leonida_content.gear"),
  medical = require("leonida_content.medical"),
  stores = require("leonida_content.stores"),
  clinics = require("leonida_content.clinics"),
  -- Homes each character gets when the story splits.
  homes = { lucia = "eclipse_towers", jason = "del_perro_heights" },
}
