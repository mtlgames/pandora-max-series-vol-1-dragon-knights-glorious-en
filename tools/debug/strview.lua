-- String viewer for Pandora Max Series Vol. 1: Dragon Knights Glorious (PS1, SLPS-02391).
-- Warps cold into a live ADV dialogue box, then feeds any sequence of strings from a TSV queue
-- through the game's real text renderer (0x8002313C / 0x80023DF4), paging through multi-page
-- strings, taking one shot per page, and logging "TEXT <id>" for textcover.py.
--
-- Queue file format (TSV, one string per line):
--   <id>\t<hex_bytes>
-- Example:
--   python -X utf8 tools/debug/strview.py --rom build/dkg_en.cue --script 01_00.DAT --start 20 --count 8 --out work/qa/strview
--
-- Also supports single-string mode: --var "STR_ID='test1'" --var "STR_HEX='835F8343834E'"

local mem = PCSX.getMemPtr()

local function peek(a) return mem[a % 0x200000] end
local function poke(a, v) mem[a % 0x200000] = v % 256 end
local function u16(a)
  local o = a % 0x200000
  return mem[o] + mem[o + 1] * 256
end
local function u32(a)
  local o = a % 0x200000
  return mem[o] + mem[o + 1] * 256 + mem[o + 2] * 65536 + mem[o + 3] * 16777216
end
local function w32(a, v)
  local o = a % 0x200000
  mem[o] = v % 256
  mem[o + 1] = math.floor(v / 256) % 256
  mem[o + 2] = math.floor(v / 65536) % 256
  mem[o + 3] = math.floor(v / 16777216) % 256
end
local function wstr(a, s)
  local o = a % 0x200000
  for i = 1, #s do mem[o + i - 1] = s:byte(i) end
  mem[o + #s] = 0
end

local function hex_to_bytes(hx)
  local out = {}
  for b in hx:gmatch("%x%x") do out[#out + 1] = string.char(tonumber(b, 16)) end
  return table.concat(out)
end

-- Load queue of { id = string, data = raw_bytes }
local items = {}
if QUEUE and QUEUE ~= "" then
  local path = (QUEUE:match("^%a:") or QUEUE:match("^/")) and QUEUE or (ROOT .. QUEUE)
  local f = assert(io.open(path, "rb"), "strview.lua: cannot open QUEUE " .. path)
  for line in f:lines() do
    line = line:gsub("\r$", "")
    if line ~= "" and line:sub(1, 1) ~= "#" then
      local id, hx = line:match("^([^\t]+)\t(%x+)")
      if id and hx then items[#items + 1] = { id = id, data = hex_to_bytes(hx) } end
    end
  end
  f:close()
elseif STR_HEX and STR_HEX ~= "" then
  items[1] = { id = STR_ID or "0", data = hex_to_bytes(STR_HEX) }
else
  error("strview.lua: set QUEUE='<tsv>' or STR_HEX='<hex>'")
end
if #items == 0 then error("strview.lua: empty queue") end

local ADDR_MAIN_LOOP = 0x80017C40
local ADDR_TEXT_SET  = 0x8002313C
local ADDR_FONT0_PTR = 0x8006C0AC
local ADDR_SCRIPT_FN = 0x8007A3A4
local ADDR_SCRIPT_LB = 0x8007A3C4
local ADDR_VARBUF    = 0x800859B0
local OFF_MODE       = 0x08DE

-- Scratch RAM between largest overlay end (0x801E08EC) and stack bottom (0x801F7FF0):
local SCRATCH_STR    = 0x801EC000 -- 16 KB string buffer
local SCRATCH_ARGS   = 0x801F0000 -- varargs buffer (safe dummy numeric/string args)
local SCRATCH_DUMMY  = 0x801F0200 -- fallback string for %s (01 1F) varargs

local function init_dummy_args(body)
  wstr(SCRATCH_DUMMY, "Test")
  -- Inspect opcodes in body so numeric varargs (02 17/18/22/23) get 12 instead of pointer 0x801F0200 (negative int!)
  local arg_i = 0
  local p = 1
  local n = #body
  while p <= n and arg_i < 16 do
    local b = body:byte(p)
    if b >= 1 and b <= 0x1F then
      local op = (p < n) and body:byte(p + 1) or 0
      if op == 0x1F then
        w32(SCRATCH_ARGS + arg_i * 4, SCRATCH_DUMMY)
        arg_i = arg_i + 1
      elseif op == 0x17 or op == 0x18 or op == 0x22 or op == 0x23 or op == 0x1C or op == 0x1E then
        w32(SCRATCH_ARGS + arg_i * 4, (op == 0x1C or op == 0x1E) and 0 or 5)
        arg_i = arg_i + 1
      end
      p = p + b + 1
    elseif b >= 0x80 then
      p = p + 2
    else
      p = p + 1
    end
  end
  for i = arg_i, 15 do w32(SCRATCH_ARGS + i * 4, 5) end
end

local payload_end = 0
local function write_payload(body)
  assert(#body <= 16300, "viewer string exceeds scratch space")
  -- Prepend 01 08 (clear box), default color/font, instant speed; end with 01 06 (hold box open) + NUL
  local payload = "\x01\x08\x02\x0C\x7F\x02\x0D\x7F\x02\x0E\x00" .. body .. "\x01\x06"
  payload_end = SCRATCH_STR + #payload
  wstr(SCRATCH_STR, payload .. "\x00")
end

local warped = false
local win_ptr = 0
local idx = 0
local page = 0
local settle = 0
local page_guard = 0

-- Optional phase 5/8 pen trace or missing-glyph check.
if PROBE_WIDTHS or NOSHOT then
  L.on_exec(0x800231ec, function()
    L.log(string.format("MISSING %04x", PCSX.getRegisters().GPR.n.a1))
  end)
end
if PROBE_WIDTHS then
  L.on_exec(0x80024170, function()
    local r = PCSX.getRegisters().GPR.n
    if r.s0 == win_ptr and idx > 0 and items[idx] then
      L.log(string.format("INK %s %d %d %d", items[idx].id, page, r.s4, r.s5 + peek(r.s2+2)))
    end
  end)
end

local function load_item(i)
  local it = items[i]
  if PROBE_WIDTHS then
    local width = tonumber(it.id:match("^edge(%d+)$")) or
                  ({location=208, partner=208, stats=96})[it.id] or 289
    assert(width > 0 and width <= 289)
    poke(win_ptr + 0x74, width)
    poke(win_ptr + 0x75, math.floor(width / 256))
  end
  write_payload(it.data)
  init_dummy_args(it.data)
  w32(win_ptr + 0x0C, SCRATCH_STR)
  w32(win_ptr + 0x10, SCRATCH_STR)
  w32(win_ptr + 0x14, SCRATCH_ARGS)
  w32(win_ptr + 0x18, SCRATCH_ARGS)
  poke(win_ptr + 0x55, 0) -- no pending vertical scroll
  poke(win_ptr + 0x56, 0) -- zero frame delay
  poke(win_ptr + 0x5B, 0) -- instant draw flag
  poke(win_ptr + 0x54, 0xA1) -- active + instant-draw bit 0x20
  page = 1
  settle = NOSHOT and 1 or 4
  page_guard = 0
  L.log("TEXT " .. it.id)
end

-- Step 1: Cold-boot warp straight into 04_00.DAT １１１２戦闘 (opens framed bottom dialogue box immediately)
L.on_exec(ADDR_MAIN_LOOP, function()
  if warped then return end
  local font0 = u32(ADDR_FONT0_PTR)
  local vb = u32(ADDR_VARBUF)
  if font0 == 0 or vb == 0 then return end
  warped = true
  wstr(ADDR_SCRIPT_FN, "\\SYSD.GRP\\04_00.DAT")
  wstr(ADDR_SCRIPT_LB, "\x82\x50\x82\x50\x82\x50\x82\x51\x90\xED\x93\xAC") -- １１１２戦闘
  poke(vb + OFF_MODE, 0)
  L.log("STRVIEW_WARP frame " .. L.frame)
end)

-- Step 2: Capture the main bottom dialogue box (w >= 200, h >= 40, y >= 100) opened via 0x8002313C
L.on_exec(ADDR_TEXT_SET, function()
  if not warped then return end
  local r = PCSX.getRegisters().GPR.n
  if win_ptr == 0 then
    local w = u16(r.a0 + 0x74)
    local h = u16(r.a0 + 0x76)
    local y = u16(r.a0 + 0x6A)
    if w >= 200 and h >= 40 and y >= 100 then
      win_ptr = r.a0
      idx = 1
      local it = items[1]
      write_payload(it.data)
      init_dummy_args(it.data)
      r.a1 = SCRATCH_STR
      r.a2 = SCRATCH_ARGS
      page = 1
      settle = 8
      page_guard = 0
      L.log(string.format("STRVIEW_WIN %08X (%dx%d @y=%d) frame %d items %d", win_ptr, w, h, y, L.frame, #items))
      L.log("TEXT " .. it.id)
    end
  elseif r.a0 == win_ptr then
    r.a1 = SCRATCH_STR
    r.a2 = SCRATCH_ARGS
  end
end)

-- Step 3: Drive instant render, wait for box slide-in (y < 200), shoot every page, advance multi-page strings
L.on_frame(function(n)
  if win_ptr == 0 then return end
  -- Wait until DSP_WIN finishes sliding the box onto the screen (y < 200)
  if u16(win_ptr + 0x6A) >= 200 then return end
  local st = peek(win_ptr + 0x54)
  local sc = peek(win_ptr + 0x55)
  if sc ~= 0 then return end
  if st == 0x81 then
    poke(win_ptr + 0x56, 0)
    poke(win_ptr + 0x5B, 0)
    poke(win_ptr + 0x54, 0xA1)
    return
  end
  if st == 0xA1 then return end

  if settle > 0 then
    settle = settle - 1
    return
  end

  local it = items[idx]
  if not NOSHOT then
    local safe_id = it.id:gsub("[^%w_%-]", "_")
    L.shot(string.format("sv_%04d_%s_p%d.png", idx, safe_id, page))
  end

  local cur_ptr = u32(win_ptr + 0x10)
  -- Check if genuine text remains before the trailing 01 06 00 sentinel
  local rem_len = 0
  if cur_ptr >= SCRATCH_STR and cur_ptr < payload_end then
    -- Commands such as 02 1B 00 contain NULs. The queue gives us the exact length.
    rem_len = payload_end - cur_ptr
  end
  local is_trailing_wait = (rem_len == 2 and peek(cur_ptr) == 1 and peek(cur_ptr + 1) == 6)
  if (st == 0x83 or st == 0x82 or st == 0x84) and rem_len > 0 and not is_trailing_wait and page_guard < 16 then
    page = page + 1
    page_guard = page_guard + 1
    if st == 0x83 or st == 0x84 then
      local rem = {}
      for k = 0, rem_len - 1 do rem[#rem + 1] = string.char(peek(cur_ptr + k)) end
      wstr(SCRATCH_STR, "\x01\x08\x02\x0E\x00" .. table.concat(rem) .. "\x00")
      payload_end = SCRATCH_STR + 5 + rem_len
      w32(win_ptr + 0x0C, SCRATCH_STR)
      w32(win_ptr + 0x10, SCRATCH_STR)
    end
    poke(win_ptr + 0x56, 0)
    poke(win_ptr + 0x5B, 0)
    poke(win_ptr + 0x54, 0xA1)
    settle = NOSHOT and 1 or 4
    return
  end

  idx = idx + 1
  if idx > #items then
    L.log("STRVIEW_DONE count " .. #items .. " frame " .. n)
    L.stop()
    return
  end
  load_item(idx)
end)
