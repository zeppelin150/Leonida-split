-- Kill every ped in the named spawn groups.
-- { type = "eliminate", groups = { "guards" }, label = "..." }
local o = {}

function o.validate(obj)
  if type(obj.groups) ~= "table" or #obj.groups == 0 then
    return "eliminate needs groups"
  end
  return nil
end

function o.start()
end

function o.tick(run, obj)
  local alive = run.spawner:alive_in(obj.groups)
  run.hud = alive .. " hostile" .. (alive == 1 and "" or "s") .. " left"
  if alive == 0 then
    return "done"
  end
  return "running"
end

return o
