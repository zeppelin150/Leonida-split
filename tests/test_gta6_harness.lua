-- The hypothetical GTA VI harness against a recording runtime adapter.
package.path = "src/hosts/?.lua;" .. package.path
local harness_mod = require("gta6.harness")
local map = require("leonida_content.gta6_harness")

local T = {}

local function fake_rt()
  local rt = { garments = {}, visible = {}, props = {}, next_prop = 1, at_points = {}, calls = 0 }
  function rt.equip_garment(n) rt.garments[n] = true end
  function rt.remove_garment(n) rt.garments[n] = nil end
  function rt.set_attach_point_visible(p, v) rt.visible[p] = v or nil end
  function rt.weapon_at_attach_point(p) return rt.at_points[p] == true end
  function rt.spawn_weapon_prop(w)
    local h = rt.next_prop
    rt.next_prop = h + 1
    rt.props[h] = { weapon = w }
    return h
  end
  function rt.attach_prop(h, bone) rt.props[h].bone = bone end
  function rt.delete_prop(h) rt.props[h] = nil end
  return rt
end

local function count(t)
  local n = 0
  for _ in pairs(t) do n = n + 1 end
  return n
end

local function copy_map()
  local m = { mounts = {}, default_draw_anim = map.default_draw_anim, probe_range = map.probe_range }
  for k, v in pairs(map.mounts) do
    local c = {}
    for kk, vv in pairs(v) do c[kk] = vv end
    m.mounts[k] = c
  end
  return m
end

local pistol_hip = { id = "PISTOL", visual = "hip", hidden = false }

function T.wears_the_right_garment_per_character(t)
  local rt = fake_rt()
  local h = harness_mod.new(rt, copy_map())
  h:show({ pistol_hip }, nil, "jason")
  t.ok(rt.garments.holsterswaistpolice_mr1_000)
  h:show({ pistol_hip }, nil, "lucia")
  t.ok(rt.garments.holsterswaistpolice_fr1_000)
  t.ok(not rt.garments.holsterswaistpolice_mr1_000, "jason's piece removed")
end

function T.prop_route_until_attach_point_is_known(t)
  local rt = fake_rt()
  local h = harness_mod.new(rt, copy_map())
  h:show({ pistol_hip }, nil, "jason")
  t.eq(count(rt.props), 1)
  t.eq(rt.props[1].bone, "SKEL_Pelvis")
  t.eq(count(rt.visible), 0)
end

function T.attach_point_route_when_probed(t)
  local rt = fake_rt()
  local m = copy_map()
  m.mounts.hip.attach_point = 2
  local h = harness_mod.new(rt, m)
  h:show({ pistol_hip }, nil, "jason")
  t.ok(rt.visible[2])
  t.eq(count(rt.props), 0, "no prop needed")
  h:show({}, nil, "jason")
  t.ok(not rt.visible[2], "hidden again when the holster is empty")
end

function T.weapon_in_hand_or_under_jacket_is_not_shown(t)
  local rt = fake_rt()
  local h = harness_mod.new(rt, copy_map())
  h:show({ pistol_hip }, nil, "jason")
  t.eq(count(rt.props), 1)
  h:show({ pistol_hip }, "PISTOL", "jason")
  t.eq(count(rt.props), 0, "drawn: holster is empty")
  h:show({ { id = "PISTOL", visual = "shoulder", hidden = true } }, nil, "jason")
  t.eq(count(rt.props), 0, "under a jacket")
  t.ok(rt.garments.holstersshoulderpolice_mr1_000, "holster still worn")
end

function T.long_guns_on_the_back_are_left_to_the_game(t)
  local rt = fake_rt()
  local h = harness_mod.new(rt, copy_map())
  h:show({ { id = "RIFLE", visual = "back" } }, nil, "lucia")
  t.eq(count(rt.props), 0)
  t.eq(count(rt.garments), 0)
end

function T.positional_draw_animations(t)
  local h = harness_mod.new(fake_rt(), copy_map())
  t.ok(string.find(h:draw_anim("shoulder"), "1h_shldr_hi", 1, true))
  t.ok(string.find(h:draw_anim("hip"), "1h_mid_btm_hrzntl", 1, true))
  t.eq(h:draw_anim("nowhere"), map.default_draw_anim)
end

function T.probe_reports_occupied_points(t)
  local rt = fake_rt()
  rt.at_points[2], rt.at_points[3] = true, true
  local logged
  local h = harness_mod.new(rt, copy_map(), function(s) logged = s end)
  local found = h:probe()
  t.eq(#found, 2)
  t.ok(string.find(logged, "2, 3", 1, true))
end

function T.cleanup_removes_everything(t)
  local rt = fake_rt()
  local h = harness_mod.new(rt, copy_map())
  h:show({ pistol_hip, { id = "KNIFE", visual = "belt_left" } }, nil, "jason")
  h:cleanup()
  t.eq(count(rt.props), 0)
  t.eq(count(rt.garments), 0)
end

return T
