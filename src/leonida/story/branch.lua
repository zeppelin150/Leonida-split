-- The chapter-four branch. States: vanilla -> offered -> split.
--
-- On GTA V the offer is raised from the dev menu. On GTA VI the host will
-- raise it when it detects the end of the last chapter-four mission and
-- will suppress the vanilla story flow (see hosts/gta6/README.md).
local branch = {}
branch.__index = branch

branch.YEARS_SKIPPED = 2

-- Flags set when the player takes the split.
branch.SPLIT_FLAGS = { "story.split", "story.timeskip_2y", "deck.unlocked" }

function branch.new(section, flags, ledger, events, homes)
  section.state = section.state or "vanilla"
  return setmetatable({
    data = section, flags = flags, ledger = ledger, events = events,
    homes = homes,
  }, branch)
end

function branch:state()
  return self.data.state
end

function branch:offer()
  if self.data.state ~= "vanilla" then
    return false
  end
  self.data.state = "offered"
  self.events:emit("story:branch_offered", {})
  return true
end

function branch:decline()
  if self.data.state ~= "offered" then
    return false
  end
  self.data.state = "vanilla"
  self.events:emit("story:branch_declined", {})
  return true
end

function branch:grant_homes()
  for character, property_id in pairs(self.homes) do
    self.ledger:grant(property_id, character)
  end
end

function branch:take_split()
  if self.data.state ~= "offered" then
    return false
  end
  self.data.state = "split"
  for i = 1, #branch.SPLIT_FLAGS do
    self.flags:set(branch.SPLIT_FLAGS[i])
  end
  self:grant_homes()
  self.events:emit("story:split", { years = branch.YEARS_SKIPPED })
  return true
end

return branch
