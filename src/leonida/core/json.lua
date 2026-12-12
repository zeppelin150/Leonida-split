-- Small JSON encoder/decoder for save files. Supports objects, arrays,
-- strings, numbers, booleans and null (decoded as nil).
local json = {}

local escapes = {
  ['"'] = '\\"', ["\\"] = "\\\\", ["\b"] = "\\b", ["\f"] = "\\f",
  ["\n"] = "\\n", ["\r"] = "\\r", ["\t"] = "\\t",
}

local function encode_string(s)
  return '"' .. string.gsub(s, '[%c"\\]', function(c)
    return escapes[c] or string.format("\\u%04x", string.byte(c))
  end) .. '"'
end

local function is_array(t)
  local n = #t
  local count = 0
  for _ in pairs(t) do
    count = count + 1
  end
  return count == n
end

local encode_value

local function encode_table(t, depth)
  if depth > 64 then
    error("json: nesting too deep")
  end
  local parts = {}
  if is_array(t) and #t > 0 then
    for i = 1, #t do
      parts[i] = encode_value(t[i], depth + 1)
    end
    return "[" .. table.concat(parts, ",") .. "]"
  end
  local keys = {}
  for k in pairs(t) do
    keys[#keys + 1] = tostring(k)
  end
  table.sort(keys)
  for i = 1, #keys do
    local k = keys[i]
    local v = t[k]
    if v == nil then
      v = t[tonumber(k)]
    end
    parts[i] = encode_string(k) .. ":" .. encode_value(v, depth + 1)
  end
  return "{" .. table.concat(parts, ",") .. "}"
end

local function encode_number(v)
  if v ~= v or v == math.huge or v == -math.huge then
    error("json: cannot encode non-finite number")
  end
  return string.format("%.14g", v)
end

local encoders = {
  table = encode_table,
  string = encode_string,
  number = encode_number,
  boolean = function(v) return v and "true" or "false" end,
  ["nil"] = function() return "null" end,
}

function encode_value(v, depth)
  local fn = encoders[type(v)]
  if not fn then
    error("json: cannot encode type " .. type(v))
  end
  return fn(v, depth)
end

function json.encode(v)
  return encode_value(v, 0)
end

-- Decoder ------------------------------------------------------------

local decode_value

local function skip_ws(s, i)
  local _, e = string.find(s, "^[ \n\r\t]*", i)
  return e + 1
end

local function fail(s, i, msg)
  error(string.format("json: %s at position %d", msg, i))
end

local unescapes = { b = "\b", f = "\f", n = "\n", r = "\r", t = "\t" }

local function decode_escape(s, j)
  local c = string.sub(s, j, j)
  if c == "u" then
    local hex = string.sub(s, j + 1, j + 4)
    local code = tonumber(hex, 16) or 63
    if code < 128 then
      return string.char(code), j + 5
    end
    return "?", j + 5
  end
  return unescapes[c] or c, j + 1
end

local function decode_string(s, i)
  local out = {}
  local j = i + 1
  while j <= #s do
    local c = string.sub(s, j, j)
    if c == '"' then
      return table.concat(out), j + 1
    elseif c == "\\" then
      local piece
      piece, j = decode_escape(s, j + 1)
      out[#out + 1] = piece
    else
      out[#out + 1] = c
      j = j + 1
    end
  end
  fail(s, i, "unterminated string")
end

local function decode_number(s, i)
  local num = string.match(s, "^-?%d+%.?%d*[eE]?[-+]?%d*", i)
  if not num or num == "" then
    fail(s, i, "bad number")
  end
  return tonumber(num), i + #num
end

local function decode_array(s, i)
  local out = {}
  i = skip_ws(s, i + 1)
  if string.sub(s, i, i) == "]" then
    return out, i + 1
  end
  while true do
    local v
    v, i = decode_value(s, i)
    out[#out + 1] = v
    i = skip_ws(s, i)
    local c = string.sub(s, i, i)
    if c == "]" then
      return out, i + 1
    elseif c ~= "," then
      fail(s, i, "expected ',' or ']'")
    end
    i = skip_ws(s, i + 1)
  end
end

local function decode_pair(s, i, out)
  if string.sub(s, i, i) ~= '"' then
    fail(s, i, "expected string key")
  end
  local key
  key, i = decode_string(s, i)
  i = skip_ws(s, i)
  if string.sub(s, i, i) ~= ":" then
    fail(s, i, "expected ':'")
  end
  local v
  v, i = decode_value(s, skip_ws(s, i + 1))
  out[key] = v
  return skip_ws(s, i)
end

local function decode_object(s, i)
  local out = {}
  i = skip_ws(s, i + 1)
  if string.sub(s, i, i) == "}" then
    return out, i + 1
  end
  while true do
    i = decode_pair(s, i, out)
    local c = string.sub(s, i, i)
    if c == "}" then
      return out, i + 1
    elseif c ~= "," then
      fail(s, i, "expected ',' or '}'")
    end
    i = skip_ws(s, i + 1)
  end
end

local literals = { ["true"] = true, ["false"] = false }

local function decode_literal(s, i)
  for word, value in pairs(literals) do
    if string.sub(s, i, i + #word - 1) == word then
      return value, i + #word
    end
  end
  if string.sub(s, i, i + 3) == "null" then
    return nil, i + 4
  end
  fail(s, i, "unexpected character")
end

local starters = { ['"'] = decode_string, ["["] = decode_array, ["{"] = decode_object }

function decode_value(s, i)
  i = skip_ws(s, i)
  local c = string.sub(s, i, i)
  local fn = starters[c]
  if fn then
    return fn(s, i)
  end
  if string.find(c, "^[-%d]") then
    return decode_number(s, i)
  end
  return decode_literal(s, i)
end

function json.decode(s)
  local v, i = decode_value(s, 1)
  i = skip_ws(s, i)
  if i <= #s then
    fail(s, i, "trailing characters")
  end
  return v
end

return json
