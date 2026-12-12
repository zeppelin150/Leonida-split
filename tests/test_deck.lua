local build = require("leonida.deck.build")
local content = require("leonida_content.init")

local T = {}

local function new_deck()
  return build.new({}, content.deck.parts, content.deck.programs)
end

local function starter(d)
  for _, id in ipairs(content.deck.starter.parts) do
    d:add_part(id)
    d:install(id)
  end
end

function T.empty_deck_is_not_operational(t)
  local d = new_deck()
  t.ok(not d:is_operational())
  t.eq(#d:missing_slots(), #build.REQUIRED_SLOTS)
end

function T.starter_parts_make_it_operational(t)
  local d = new_deck()
  starter(d)
  t.ok(d:is_operational())
  local s = d:stats()
  t.eq(s.power, 1)
  t.eq(s.processes, 2)
  t.eq(s.crypto, 0)
  t.eq(s.range, 25)
end

function T.cannot_install_unowned_part(t)
  local d = new_deck()
  local ok = d:install("quantra_x9")
  t.ok(not ok)
end

function T.upgrade_returns_old_part(t)
  local d = new_deck()
  starter(d)
  d:add_part("hexcore_r5")
  t.ok(d:install("hexcore_r5"))
  t.eq(d:stats().power, 2)
  t.ok(d:owns_part("pentagram_2c"), "old cpu back in inventory")
end

function T.programs_respect_capacity(t)
  local d = new_deck()
  starter(d) -- 4GB
  for _, id in ipairs({ "looper", "killswitch", "decryptor" }) do
    d:add_program(id)
  end
  t.ok(d:load_program("looper"))
  t.ok(d:load_program("killswitch"))
  local ok, reason = d:load_program("decryptor")
  t.ok(not ok)
  t.eq(reason, "not enough storage")
  d:add_part("nvme_8")
  d:install("nvme_8")
  t.ok(d:load_program("decryptor"))
end

function T.downgrading_storage_unloads_overflow(t)
  local d = new_deck()
  starter(d)
  d:add_part("nvme_8")
  d:install("nvme_8")
  for _, id in ipairs({ "looper", "killswitch", "decryptor" }) do
    d:add_program(id)
    d:load_program(id)
  end
  t.eq(d:used_capacity(), 5)
  d:install("flash_4")
  t.ok(d:used_capacity() <= 4, "fits after downgrade")
end

return T
