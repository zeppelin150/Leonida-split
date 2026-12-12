local session = require("leonida.terminal.session")
local net_cmds = require("leonida.terminal.cmd.net")
local bank = require("leonida_content.targets.bank_goh")

local T = {}

local function stats(over)
  local s = { power = 4, processes = 4, capacity = 16, range = 100, stealth = 0.5, session_seconds = 600, crypto = 2 }
  for k, v in pairs(over or {}) do
    s[k] = v
  end
  return s
end

local ALL = { "looper", "killswitch", "decryptor", "spoofer" }

local function run(s, line)
  s.input = line
  s:submit()
end

local function finish_procs(s)
  for _ = 1, 400 do
    s:tick(0.5)
    if s:running_count() == 0 then
      return
    end
  end
end

local function last_line(s)
  return s.lines[#s.lines]
end

function T.starts_on_entry_node(t)
  local s = session.new(bank, stats(), ALL)
  t.eq(s.current, "GATEWAY")
end

function T.unknown_command(t)
  local s = session.new(bank, stats(), ALL)
  run(s, "fly")
  t.ok(string.find(last_line(s), "unknown command"), last_line(s))
end

function T.program_gating(t)
  local s = session.new(bank, stats(), {})
  run(s, "LOOP CAM_*")
  t.ok(string.find(last_line(s), "needs the looper"), last_line(s))
end

function T.cannot_connect_to_locked_node(t)
  local s = session.new(bank, stats(), ALL)
  run(s, "CONNECT CCTV")
  t.ok(string.find(last_line(s), "locked"))
end

function T.vault_not_visible_until_ops_cracked(t)
  local s = session.new(bank, stats(), ALL)
  run(s, "CRACK VAULT")
  t.ok(string.find(last_line(s), "no route"))
end

function T.ram_limits_processes(t)
  local s = session.new(bank, stats({ processes = 1 }), ALL)
  run(s, "CRACK CCTV")
  run(s, "CRACK ALARM")
  t.ok(string.find(last_line(s), "no free process"))
end

function T.door_held_by_timelock(t)
  local s = session.new(bank, stats(), ALL)
  run(s, "CRACK OPS")
  finish_procs(s)
  run(s, "CRACK VAULT")
  finish_procs(s)
  run(s, "CONNECT VAULT")
  run(s, "OPEN DOOR_VAULT")
  t.ok(string.find(last_line(s), "held by TIMELOCK"), last_line(s))
  run(s, "DISABLE TIMELOCK")
  run(s, "OPEN DOOR_VAULT")
  t.eq(s.net.devices.DOOR_VAULT.state, "open")
end

local function full_run(s)
  for _, n in ipairs({ "CCTV", "ALARM", "OPS" }) do
    run(s, "CRACK " .. n)
    finish_procs(s)
  end
  run(s, "CONNECT CCTV")
  run(s, "LOOP CAM_*")
  run(s, "CONNECT ALARM")
  run(s, "DISABLE ALARM_MAIN")
  run(s, "CRACK VAULT")
  finish_procs(s)
  run(s, "CONNECT VAULT")
  run(s, "DISABLE TIMELOCK")
  run(s, "OPEN DOOR_VAULT")
  run(s, "DECRYPT VAULT_LEDGER.ENC")
  finish_procs(s)
  run(s, "DOWNLOAD VAULT_LEDGER.ENC")
  finish_procs(s)
end

function T.good_deck_clears_the_bank(t)
  local s = session.new(bank, stats(), ALL)
  full_run(s)
  local _, all = s:goals()
  t.ok(all, "all goals met")
  t.eq(s.state, "active")
  t.ok(s.trace < 100)
  run(s, "QUERY VAULT_LEDGER.ENC")
  t.ok(string.find(last_line(s), "deposit box"), last_line(s))
end

function T.starter_deck_gets_traced(t)
  local s = session.new(bank, stats({ power = 1, processes = 2, stealth = 0, crypto = 0 }), ALL)
  full_run(s)
  t.eq(s.state, "traced")
end

function T.crypto_level_gates_decrypt(t)
  local s = session.new(bank, stats({ crypto = 0 }), ALL)
  run(s, "CRACK OPS")
  finish_procs(s)
  run(s, "CRACK VAULT")
  finish_procs(s)
  run(s, "CONNECT VAULT")
  run(s, "DECRYPT VAULT_LEDGER.ENC")
  t.ok(string.find(last_line(s), "crypto module"))
end

function T.spoof_once(t)
  local s = session.new(bank, stats(), ALL)
  s.trace = 50
  run(s, "SPOOF")
  t.eq(s.trace, 25)
  run(s, "SPOOF")
  t.ok(string.find(last_line(s), "burned"))
end

function T.tab_completion_and_history(t)
  local s = session.new(bank, stats(), ALL)
  s.input = "CRA"
  s:complete()
  t.eq(s.input, "CRACK")
  s.input = "CRACK CC"
  s:complete()
  t.eq(s.input, "CRACK CCTV")
  s:submit()
  s:history_step(-1)
  t.eq(s.input, "CRACK CCTV")
end

function T.battery_drains(t)
  local s = session.new(bank, stats({ session_seconds = 2 }), ALL)
  s:tick(3)
  t.eq(s.state, "drained")
end

function T.crack_time_scales(t)
  t.eq(net_cmds.crack_seconds(1, 1), 5)
  t.eq(net_cmds.crack_seconds(3, 1), 45)
  t.near(net_cmds.crack_seconds(3, 3), 15)
end

return T
