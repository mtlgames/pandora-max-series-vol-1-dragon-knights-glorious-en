-- Proof that list rows expand the {given:00} code: opens a 06_00.DAT list by label with the hero renamed to ＡＢＣＤ,
-- and swaps the literal ダイク of each row for the code (02 1B 00) as the renderer (8002313C) is handed the string.
--   python -X utf8 tools/skill.py emu.py build/dkg_en.cue --out work/qa/listname --debugger --frames 1100 --shots 1090 \
--     --script tools/debug/listname.lua --var "LABEL='96bc914f95cf8d58'"      (hex of the cp932 label: 名前変更)
local mem = PCSX.getMemPtr()
local function u32(a)
  local o = a % 0x200000
  return mem[o] + mem[o + 1] * 256 + mem[o + 2] * 65536 + mem[o + 3] * 16777216
end
local function wstr(a, s)
  local o = a % 0x200000
  for i = 1, #s do mem[o + i - 1] = s:byte(i) end
  mem[o + #s] = 0
end
local function rstr(a)
  local out, o = {}, a % 0x200000
  for i = 0, 60 do
    if mem[o + i] == 0 then break end
    out[#out + 1] = string.char(mem[o + i])
  end
  return table.concat(out)
end

local HERO = "\x83\x5F\x83\x43\x83\x4E" -- ダイク
local label = LABEL:gsub("%x%x", function(h) return string.char(tonumber(h, 16)) end)
local warped = false

L.on_exec(0x80017C40, function()
  local vb = u32(0x800859B0)
  if warped or u32(0x8006C0AC) == 0 or vb == 0 then return end
  warped = true
  wstr(u32(0x80078FD8), "\x82\x60\x82\x61\x82\x62\x82\x63")
  wstr(0x8007A3A4, "\\SYSD.GRP\\06_00.DAT")
  wstr(0x8007A3C4, label)
  mem[(vb + 0x08DE) % 0x200000] = 0
  L.log("WARP frame " .. L.frame)
end)

L.on_exec(0x8002313C, function()
  local src = PCSX.getRegisters().GPR.n.a1
  local s = rstr(src)
  if warped and s:sub(1, #HERO) == HERO then
    local o, rest = src % 0x200000, s:sub(#HERO + 1)
    mem[o], mem[o + 1], mem[o + 2] = 2, 0x1B, 0
    wstr(src + 3, rest)
    L.log("SWAPPED frame " .. L.frame .. " with " .. #rest .. " bytes after the name")
  end
end)
