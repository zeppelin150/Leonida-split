-- Validates mission definitions and holds the objective registry.
local definition = {}

definition.objectives = {
  ["goto"] = require("leonida.mission.objectives.goto"),
  eliminate = require("leonida.mission.objectives.eliminate"),
  survive = require("leonida.mission.objectives.survive"),
  terminal = require("leonida.mission.objectives.terminal"),
  lose_wanted = require("leonida.mission.objectives.lose_wanted"),
  wait = require("leonida.mission.objectives.wait"),
}

-- Adds an objective type, e.g. from a future content pack.
function definition.register(name, module)
  definition.objectives[name] = module
end

local function check_stage(errors, mission_id, i, stage)
  local where = mission_id .. " stage " .. i
  local obj = stage.objective
  if type(obj) ~= "table" then
    errors[#errors + 1] = where .. ": missing objective"
    return
  end
  local kind = definition.objectives[obj.type]
  if not kind then
    errors[#errors + 1] = where .. ": unknown objective type " .. tostring(obj.type)
    return
  end
  local err = kind.validate(obj)
  if err then
    errors[#errors + 1] = where .. ": " .. err
  end
end

local function check_header(errors, m)
  local id = tostring(m.id)
  if type(m.id) ~= "string" then
    errors[#errors + 1] = "mission without id"
  end
  if type(m.title) ~= "string" then
    errors[#errors + 1] = id .. ": missing title"
  end
  if type(m.start) ~= "table" or not m.start.pos then
    errors[#errors + 1] = id .. ": missing start.pos"
  end
  if type(m.stages) ~= "table" or #m.stages == 0 then
    errors[#errors + 1] = id .. ": no stages"
  end
end

function definition.validate(m)
  local errors = {}
  check_header(errors, m)
  for i, stage in ipairs(m.stages or {}) do
    check_stage(errors, tostring(m.id), i, stage)
  end
  return errors
end

-- Returns the valid missions keyed by id plus a list of all errors.
function definition.load_all(list)
  local valid, errors = {}, {}
  for _, m in ipairs(list) do
    local errs = definition.validate(m)
    for _, e in ipairs(errs) do
      errors[#errors + 1] = e
    end
    if #errs == 0 then
      valid[m.id] = m
    end
  end
  return valid, errors
end

return definition
