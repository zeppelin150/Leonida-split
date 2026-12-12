-- Fleeca branch on the Great Ocean Highway: the first bank job.
-- With the starter deck the vault crack alone nearly traces you, so the
-- player needs a better CPU, a crypto module and KILLSWITCH + DECRYPTOR.
return {
  id = "bank_goh",
  name = "FLEECA // GREAT OCEAN HWY // BRANCH 0411",
  pos = { x = -2962.6, y = 482.6, z = 15.7 },
  entry = "GATEWAY",
  nodes = {
    { id = "GATEWAY", kind = "router", security = 0, links = { "CCTV", "ALARM", "OPS" },
      files = { { id = "README.TXT", size = 1, contents = "branch net v3. report faults to IT ext 4410" } } },
    { id = "CCTV", kind = "cameras", security = 1, links = {},
      devices = {
        { id = "CAM_LOBBY", kind = "camera", zone = "LOBBY" },
        { id = "CAM_TELLER", kind = "camera", zone = "TELLER LINE" },
        { id = "CAM_VAULT", kind = "camera", zone = "VAULT CORRIDOR" },
      },
      files = { { id = "ROTA.TXT", size = 1, contents = "night guard rounds every 20 min, vault side first" } } },
    { id = "ALARM", kind = "alarm", security = 2, links = {},
      devices = {
        { id = "ALARM_MAIN", kind = "alarm", zone = "SECURITY OFFICE" },
        { id = "SENSOR_VAULT", kind = "sensor", zone = "VAULT" },
      } },
    { id = "OPS", kind = "server", security = 2, links = { "VAULT" },
      files = { { id = "TELLER_LOG.TXT", size = 2, contents = "manager override used 3x this week" } } },
    { id = "VAULT", kind = "vault", security = 3, links = {},
      devices = {
        { id = "TIMELOCK", kind = "timelock", zone = "VAULT" },
        { id = "DOOR_VAULT", kind = "door", zone = "VAULT",
          requires = { device = "TIMELOCK", state = "disabled" } },
      },
      files = { { id = "VAULT_LEDGER.ENC", size = 4, encryption = 1,
        contents = "deposit box 117: courier drop, Tuesdays. owner: L. Moreno" } } },
  },
  goals = {
    { label = "Loop every camera", device = "CAM_*", state = "looped" },
    { label = "Kill the main alarm", device = "ALARM_MAIN", state = "disabled" },
    { label = "Open the vault door", device = "DOOR_VAULT", state = "open" },
    { label = "Download the vault ledger", file = "VAULT_LEDGER.ENC", state = "downloaded" },
  },
  -- Mission vars set from what the player did, read by later stages.
  effects = {
    { var = "alarm_silenced", device = "ALARM_MAIN", state = "disabled" },
    { var = "cams_looped", device = "CAM_*", state = "looped" },
  },
}
