-- Hypothetical GTA VI harness mapping: which game garment, draw animation
-- and carry position each gear mount uses. Built from research notes
-- (docs/gta6/harness.md); nothing here has run in the game yet.
--
-- garment      model stem of the holster piece per character
-- attach_point the game's weapon attach point for this carry position;
--              nil until probed on a PC build (harness:probe())
-- bone, offset, rot  fallback: attach a weapon prop to this bone
-- draw_anim    the player's positional equip clip for this mount
-- npc_clip     the matching NPC holster clip, for reference
-- native       the game already shows this carry itself (long guns on
--              the back); the harness leaves it alone
local EQ = "gameplay@inventory@gen@weapons@equip@normal@stand@neutral@"

return {
  mounts = {
    hip = {
      garment = { jason = "holsterswaistpolice_mr1_000", lucia = "holsterswaistpolice_fr1_000" },
      draw_anim = EQ .. "1h_mid_btm_hrzntl@rh",
      npc_clip = "gameplay@ai_combat@cop_m@shortarm@base@standing@holstering@belt_right",
      bone = "SKEL_Pelvis", offset = { 0.02, 0.0, 0.20 }, rot = { -90, 0, 90 },
    },
    shoulder = {
      garment = { jason = "holstersshoulderpolice_mr1_000", lucia = "holstersshoulderpolice_fr1_000" },
      draw_anim = EQ .. "1h_shldr_hi@rh",
      bone = "SKEL_Spine3", offset = { -0.05, 0.15, -0.12 }, rot = { 0, 90, 0 },
    },
    thigh = {
      garment = { jason = "holsterslegtactical_mr1_000", lucia = "holsterslegtactical_fr1_000" },
      draw_anim = EQ .. "1h_mid_btm_angl_dwn@rh",
      npc_clip = "gameplay@ai_combat@cop_m@shortarm@base@standing@holstering@belt_thigh",
      bone = "SKEL_R_Thigh", offset = { 0.0, 0.08, -0.12 }, rot = { 0, 90, 90 },
    },
    appendix = {
      -- Inside-the-waistband: no garment, shows only as a grip at the belt.
      draw_anim = EQ .. "conceal@1h_handgun@rh",
      npc_clip = "gameplay@ai_combat@amb_m@shortarm@aggro@standing@holstered@belt_front",
      bone = "SKEL_Pelvis", offset = { 0.12, 0.10, 0.02 }, rot = { -90, 0, 0 },
    },
    chest = {
      garment = { jason = "beltattachmentharness_mr1_000" },
      draw_anim = EQ .. "1h_front_top_hrzntl@rh",
      bone = "SKEL_Spine3", offset = { 0.05, 0.18, 0.08 }, rot = { 0, 0, 180 },
    },
    ankle = {
      -- No ankle holster asset in GTA VI; prop only.
      draw_anim = EQ .. "conceal@1h_handgun@rh",
      bone = "SKEL_R_Calf", offset = { 0.10, 0.05, 0.0 }, rot = { 0, 90, 90 },
    },
    belt_left = {
      draw_anim = EQ .. "1h_melee@rh",
      bone = "SKEL_Pelvis", offset = { -0.05, 0.0, -0.20 }, rot = { -90, 0, -90 },
    },
    back = { native = true, draw_anim = EQ .. "2h_carry_hi@rh" },
  },
  default_draw_anim = EQ .. "1h_handgun@rh",
  -- Attach point ids to probe; RDR2 used small integers for hand, pistol
  -- left/right, knife, rifle and back slots.
  probe_range = { 0, 15 },
}
