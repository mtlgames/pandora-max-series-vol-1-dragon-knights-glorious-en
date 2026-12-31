-- Debug warp for Pandora Max Series Vol. 1: Dragon Knights Glorious (PS1, SLPS-02391).
-- Cold-boot warp to any chapter, menu, shop, dungeon, battle, minigame, ending, or credits.
--
--   python -X utf8 tools/skill.py emu.py build/dkg_en.cue --out work/qa/warp \
--     --script tools/debug/warp.lua --var "SCENE='title'" --debugger --frames 1500 --sheet
--   python -X utf8 tools/skill.py scene_states.py regen tools/debug/scenes.tsv \
--     --rom build/dkg_en.cue --warp tools/debug/warp.lua --out work/states --debugger --jobs 4
--
-- Options (--var NAME=1): GOD (pin party HP/TP), NOENC (clear encounter step flag), FAST (rich stats/gold).
-- When SCENE is nil/empty (scene_states.py --sav-cases), only cheats() and SCENE_FLAG/SCENE_VAL monitoring run.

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
local function w16(a, v)
  local o = a % 0x200000
  mem[o] = v % 256
  mem[o + 1] = math.floor(v / 256) % 256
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

-- Key verified engine addresses (SLPS_023.91):
local ADDR_MAIN_LOOP = 0x80017C40 -- top of main mode/overlay dispatcher
local ADDR_FONT0_PTR = 0x8006C0AC -- font slot 0 (DKGFONT.BIN); non-zero once boot init completes
local ADDR_SCRIPT_FN = 0x8007A3A4 -- target script path (32B) loaded when mode == 0
local ADDR_SCRIPT_LB = 0x8007A3C4 -- target label name (32B) loaded when mode == 0
local ADDR_M14_SUB   = 0x8007A5E4 -- var(-1, 0xE1, 0x80): Mode 14 sub-screen (1=Title,2=Omake,3=Gallery,4=Mini,5=Opt)
local ADDR_VARBUF    = 0x800859B0 -- pointer to 0xA21-byte save/VM variable block (0x80089EC8)

-- Offsets inside varbuf (0x80089EC8):
local OFF_GOLD    = 0x0026 -- s32 gold (0..9999999)
local OFF_PARTY   = 0x002A -- s8[4] active party IDs (-1 = empty; 0=Dyke, 2=Chico, 3=Pat, 4=Bobo, 5=Lilith, 7=Billy)
local OFF_ITEMS   = 0x002E -- u8[768] item quantities
local OFF_FLAGS   = 0x032E -- bit[1024] (128B) story / minigame / ending flags
local OFF_MODE    = 0x08DE -- u8 active mode/overlay (0=ADV,1=Wld,2=2D,3=BJ,4=PK,5=SL,6=Btl,8=3D,9=Act,10=Demo,13=Name,14=Title)
local CHAR_BASES  = { 0x0907, 0x094E, 0x0971, 0x0994, 0x09B7, 0x09FE } -- Dyke, Chico, Pat, Bobo, Lilith, Billy

local function set_bit(vb, bit_idx)
  local a = vb + OFF_FLAGS + math.floor(bit_idx / 8)
  local m = 2 ^ (bit_idx % 8)
  local cur = peek(a)
  if math.floor(cur / m) % 2 == 0 then poke(a, cur + m) end
end

local function setup_omake(vb)
  -- Unlock all 12 minigames (bits 0x29C..0x2A7) and all 25 endings (bits 0x2BC..0x2D4)
  for b = 0x29C, 0x2A7 do set_bit(vb, b) end
  for b = 0x2BC, 0x2D4 do set_bit(vb, b) end
end

local function setup_party(vb, full_party)
  w32(vb + OFF_GOLD, 99999)
  poke(vb + OFF_PARTY + 0, 0) -- Dyke
  if full_party then
    poke(vb + OFF_PARTY + 1, 2) -- Chico
    poke(vb + OFF_PARTY + 2, 3) -- Pat
    poke(vb + OFF_PARTY + 3, 5) -- Lilith
  else
    poke(vb + OFF_PARTY + 1, 0xFF)
    poke(vb + OFF_PARTY + 2, 0xFF)
    poke(vb + OFF_PARTY + 3, 0xFF)
  end
  for _, cb in ipairs(CHAR_BASES) do
    poke(vb + cb + 0x00, 25)     -- Level
    w32(vb + cb + 0x01, 50000)   -- EXP
    w16(vb + cb + 0x05, 350)     -- HP
    w16(vb + cb + 0x07, 350)     -- Max HP
    w16(vb + cb + 0x09, 150)     -- TP
    w16(vb + cb + 0x0B, 150)     -- Max TP
    poke(vb + cb + 0x0D, 45)     -- STR
    poke(vb + cb + 0x0E, 40)     -- DEF
    poke(vb + cb + 0x0F, 35)     -- AGI
    poke(vb + cb + 0x10, 35)     -- INT/MND
    for s = 0, 7 do poke(vb + cb + 0x11 + s, 5) end -- Skill levels
    w16(vb + cb + 0x1F, 0)       -- Clear status ailments (var 0x1D bit 2 = confused)
    poke(vb + cb + 0x21, 0)
    poke(vb + cb + 0x22, 0)
  end
  -- Stock all 139 real item IDs from SLPS_023.91 @ 0x800769EC (Weapons 1..37, Armor 100..113, Shields 200..206,
  -- Recovery 300..305, Battle 400..607, Other 700..802, Key Items 900..939) in OFF_ITEMS (256 slots x 3B).
  local ranges = { {1,37}, {100,113}, {200,206}, {300,305}, {400,403}, {500,512}, {600,607}, {700,706}, {800,802}, {900,939} }
  local slot = 0
  for _, r in ipairs(ranges) do
    for iid = r[1], r[2] do
      local p = vb + OFF_ITEMS + slot * 3
      w16(p, iid)
      poke(p + 2, 5)
      slot = slot + 1
    end
  end
end

-- PROJECT 2: Scene table.
-- Each entry has either { script = "...", label = "..." } or { mode14 = N }, plus optional:
--   omake = true, party = true/false, press = { {frames, key}, ... }, sound_test = true
local MAIN = "\\SYSD.GRP\\MAIN.DAT"
local SCENES = {
  -- Title & Top-Level Menus (DKGT_O.BIN / SNDTEST.BIN / DKGD_O.BIN)
  title           = { mode14 = 1, omake = true },
  omake           = { mode14 = 2, omake = true },
  omake_gallery   = { mode14 = 3, omake = true },
  omake_minigames = { mode14 = 4, omake = true },
  options         = { mode14 = 5, omake = true },
  sound_test      = { mode14 = 2, omake = true, sound_test = true,
                      press = { { 360, "-" }, { 8, "circle" }, { 60, "-" }, { 8, "cross" } } },
  achievement     = { script = MAIN, label = "\x92\x42\x90\xAC\x93\x78", omake = true }, -- 達成度
  demo_opening    = { script = MAIN, label = "\x83\x66\x83\x82\x82\xC1\x82\xB7" }, -- デモっす
  trailer_menu    = { script = MAIN, label = "\x97\x5C\x8D\x90\x95\xD2", omake = true }, -- 予告編
  trailer_yakata  = { script = MAIN, label = "\x8A\xD9\x97\x5C\x8D\x90" }, -- 館予告
  trailer_rabi    = { script = MAIN, label = "\x83\x89\x83\x72\x97\x5C\x8D\x90" }, -- ラビ予告
  trailer_sanagi  = { script = MAIN, label = "\x97\x5C\x8D\x90\x95\xD2", omake = true,
                      press = { { 450, "-" }, { 8, "left" }, { 50, "-" }, { 8, "circle" } } },
  trailer_risutora = { script = MAIN, label = "\x97\x5C\x8D\x90\x95\xD2", omake = true,
                       press = { { 450, "-" }, { 8, "right" }, { 50, "-" }, { 8, "right" }, { 50, "-" }, { 8, "circle" } } },
  trailer_catch   = { script = MAIN, label = "\x97\x5C\x8D\x90\x95\xD2", omake = true,
                      press = { { 450, "-" }, { 8, "right" }, { 50, "-" }, { 8, "right" }, { 50, "-" }, { 8, "right" }, { 50, "-" }, { 8, "circle" } } },

  -- System, Shops & Developer Menus
  dev_menu        = { script = MAIN, label = "\x83\x81\x83\x43\x83\x93\x83\x81\x83\x6A\x83\x85\x81\x5B" }, -- メインメニュー
  dev_env         = { script = "\\SYSD.GRP\\06_00.DAT", label = "\x8A\xC2\x8B\xAB\x90\xE6\x93\xAA" }, -- 環境先頭
  name_entry      = { script = "\\SYSD.GRP\\06_00.DAT", label = "\x83\x5F\x83\x43\x83\x4E\x82\xCC\x96\xBC\x91\x4F" }, -- ダイクの名前
  save_menu       = { script = MAIN, label = "SAVE", party = true },
  load_menu       = { script = MAIN, label = "\x83\x8D\x81\x5B\x83\x68" }, -- ロード
  shop_buy        = { script = MAIN, label = "\x8D\x77\x93\xFC", party = true }, -- 購入
  shop_sell       = { script = MAIN, label = "\x94\x84\x8B\x70", party = true }, -- 売却

  -- Main Chapters, Side Story & Bonus Episode
  ch1_start       = { script = "\\SYSD.GRP\\01_00.DAT", label = "\x83\x56\x81\x5B\x83\x93\x82\x50", -- シーン１
                      press = { { 240, "-" }, { 8, "circle" }, { 120, "-" }, { 8, "circle" } } },
  ch1_debug       = { script = "\\SYSD.GRP\\01_00.DAT", label = "\x83\x66\x83\x6F\x83\x62\x83\x4F\x95\xAA\x8A\xF2" }, -- デバッグ分岐
  ch1_town        = { script = "\\SYSD.GRP\\01_01.DAT", label = "\x83\x56\x81\x5B\x83\x93\x82\x51", party = true }, -- シーン２
  ch1_bag         = { script = "\\SYSD.GRP\\01_01.DAT", label = "LABEL0027", party = true },
  ch1_prompt      = { script = "\\SYSD.GRP\\01_01.DAT", label = "SAVEPOINT", party = true },
  ch1_decide      = { script = "\\SYSD.GRP\\01_01.DAT", label = "\x82\xb7\x82\xae\x8f\x6f\x82\xe9\x82\xa9\x82\xe0", party = true },
  ch1_motto       = { script = "\\SYSD.GRP\\01_01.DAT", label = "\x89\xF1\x91\x7A\x91\x4F", party = true }, -- 回想前 (N810..N812)
  ch1_end         = { script = "\\SYSD.GRP\\01_02.DAT", label = "END_DK01", party = true }, -- N801
  choice_wide1    = { script = "\\SYSD.GRP\\01_00.DAT", label = "\x82\x50\x82\x51\x96\xE2\x96\xDA" }, -- １２問目
  choice_wide2    = { script = "\\SYSD.GRP\\01_00.DAT", label = "\x82\x53\x82\x4F\x96\xE2\x96\xDA" }, -- ４０問目
  ch2_card        = { script = "\\SYSD.GRP\\02_00.DAT", label = "LABEL0131", party = true }, -- N816
  ch2_start       = { script = "\\SYSD.GRP\\02_00.DAT", label = "LABEL0136", party = true },
  ch2_end         = { script = "\\SYSD.GRP\\02_03.DAT", label = "LABEL0508", party = true }, -- N802
  ch2_worldmap    = { script = MAIN, label = "\x83\x8F\x81\x5B\x83\x8B\x83\x68\x83\x7D\x83\x62\x83\x76\x82\x51\x8F\xCD", party = true }, -- ワールドマップ２章
  ch3_start       = { script = "\\SYSD.GRP\\03_00.DAT", label = "LABEL0509", party = true },
  ch3_end         = { script = "\\SYSD.GRP\\03_08.DAT", label = "LABEL0689", party = true }, -- N803
  ch3_worldmap    = { script = MAIN, label = "\x83\x8F\x81\x5B\x83\x8B\x83\x68\x83\x7D\x83\x62\x83\x76\x82\x52\x8F\xCD", party = true }, -- ワールドマップ３章
  ch3_exam        = { script = "\\SYSD.GRP\\SHIKEN00.DAT", label = "\x82\x50\x96\xE2\x96\xDA" }, -- １問目
  ch4_start       = { script = "\\SYSD.GRP\\04_00.DAT", label = "LABEL1098", party = true },
  ch4_end         = { script = "\\SYSD.GRP\\04_03.DAT", label = "DK04_END", party = true }, -- N804 + N813
  ch4_worldmap    = { script = MAIN, label = "\x82\x76\x83\x68\x83\x89\x83\x53\x83\x93\x82\xCC\x90\xB9\x92\x6E", party = true }, -- Ｗドラゴンの聖地
  gaiden_start    = { script = "\\SYSD.GRP\\05_00.DAT", label = "\x83\x68\x83\x89\x83\x53\x83\x93\x83\x69\x83\x43\x83\x63\x8A\x4F\x93\x60\x82\xCC\x90\xE6\x93\xAA" }, -- ドラゴンナイツ外伝の先頭
  gaiden_end      = { script = "\\SYSD.GRP\\05_00.DAT", label = "LABEL0003" }, -- N814
  gochachiru      = { script = MAIN, label = "\x82\xB2\x82\xBF\x82\xE1\x82\xBF\x82\xE9" }, -- ごちゃちる
  gochachiru_fish = { script = MAIN, label = "\x82\xB2\x82\xBF\x82\xE1\x82\xBF\x82\xE9\x92\xDE\x82\xE8" }, -- ごちゃちる釣り

  -- 2D Dungeons & Camp Menus (MOVE2D.BIN)
  dungeon_sahagin = { script = MAIN, label = "\x83\x54\x83\x6E\x83\x4D\x83\x93\x82\xCC\x93\xB4\x8C\x41", party = true }, -- サハギンの洞窟
  dungeon_tower   = { script = MAIN, label = "\x93\x83", party = true }, -- 塔
  dungeon_forest  = { script = MAIN, label = "\x90\x58\x82\x50", party = true }, -- 森１
  dungeon_ruins   = { script = MAIN, label = "\x83\x8F\x81\x5B\x83\x76\x88\xE2\x90\xD5", party = true }, -- ワープ遺跡
  dungeon_holy    = { script = MAIN, label = "\x83\x68\x83\x89\x83\x53\x83\x93\x82\xCC\x90\xB9\x88\xE6\x82\xD6\x82\xCC\x93\xB4\x8C\x41", party = true }, -- ドラゴンの聖域への洞窟
  camp_status     = { script = MAIN, label = "\x83\x54\x83\x6E\x83\x4D\x83\x93\x82\xCC\x93\xB4\x8C\x41", party = true,
                      press = { { 360, "-" }, { 8, "triangle" }, { 90, "-" }, { 8, "circle" }, { 45, "-" }, { 8, "circle" } } },
  camp_items      = { script = MAIN, label = "\x83\x54\x83\x6E\x83\x4D\x83\x93\x82\xCC\x93\xB4\x8C\x41", party = true,
                      press = { { 360, "-" }, { 8, "triangle" }, { 90, "-" }, { 8, "down" }, { 30, "-" }, { 8, "down" }, { 30, "-" }, { 8, "down" }, { 30, "-" }, { 8, "circle" }, { 45, "-" }, { 8, "circle" }, { 45, "-" }, { 8, "circle" } } },
  camp_skills     = { script = MAIN, label = "\x83\x54\x83\x6E\x83\x4D\x83\x93\x82\xCC\x93\xB4\x8C\x41", party = true,
                      press = { { 360, "-" }, { 8, "triangle" }, { 90, "-" }, { 8, "down" }, { 30, "-" }, { 8, "circle" }, { 45, "-" }, { 8, "circle" } } },
  camp_equip      = { script = MAIN, label = "\x83\x54\x83\x6E\x83\x4D\x83\x93\x82\xCC\x93\xB4\x8C\x41", party = true,
                      press = { { 360, "-" }, { 8, "triangle" }, { 90, "-" }, { 8, "down" }, { 30, "-" }, { 8, "down" }, { 30, "-" }, { 8, "circle" }, { 45, "-" }, { 8, "circle" } } },
  stress_wide_camp = { script = MAIN, label = "\x83\x54\x83\x6E\x83\x4D\x83\x93\x82\xCC\x93\xB4\x8C\x41", stress = "wide" },
  stress_min_camp  = { script = MAIN, label = "\x83\x54\x83\x6E\x83\x4D\x83\x93\x82\xCC\x93\xB4\x8C\x41", stress = "min" },

  -- Battles (BATTLE.BIN) — direct Mode 6 launch using verified (bg, bgm, flags) tuples from scripts
  battle_normal   = { battle = { a0 = 6, a1 = 0, a2 = 0 }, party = true },
  battle_levelup  = { battle = { a0 = 6, a1 = 0, a2 = 0 }, party = true, levelup = true },
  battle_boss     = { battle = { a0 = 8, a1 = 2, a2 = 1 }, party = true },
  battle_ch4      = { battle = { a0 = 13, a1 = 2, a2 = 1 }, party = true,
                      press = { { 360, "-" }, { 8, "right" }, { 30, "-" }, { 8, "circle" } } },

  -- Minigames & Part-Time Jobs (BJ / POKER / SLOT / MINI3D / DACT_O / SAKABA / ARBEIT / EKAKI / PUZZLE / TAKARA)
  mini_blackjack  = { script = MAIN, label = "\x83\x75\x83\x89\x83\x62\x83\x4E\x83\x57\x83\x83\x83\x62\x83\x4E", party = true }, -- ブラックジャック
  mini_poker      = { script = MAIN, label = "\x83\x7C\x81\x5B\x83\x4A\x81\x5B", party = true }, -- ポーカー
  mini_slot       = { script = MAIN, label = "\x83\x58\x83\x8D\x83\x62\x83\x67", party = true }, -- スロット
  mini_maze3d     = { script = MAIN, label = "\x82\x52\x82\x63\x96\xC0\x98\x48", party = true }, -- ３Ｄ迷路
  mini_dact       = { script = MAIN, label = "\x8E\x61\x82\x50\x82\x4F\x82\x4F", party = true }, -- 斬１００
  mini_sakaba     = { script = MAIN, label = "\x92\x8D\x95\xB6", party = true }, -- 注文
  mini_polish     = { script = MAIN, label = "\x96\x81\x82\xAB\x83\x41\x83\x8B\x83\x6F\x83\x43\x83\x67", party = true }, -- 磨きアルバイト
  mini_shopjob    = { script = MAIN, label = "\x95\x90\x8A\xED\x89\xAE\x82\xC5\x83\x6F\x83\x43\x83\x67", party = true }, -- 武器屋でバイト
  mini_ekaki      = { script = "\\SYSD.GRP\\EKAKI.DAT", label = "\x94\x77\x8C\x69\x91\x49\x91\xF0", party = true }, -- 背景選択
  mini_puzzle     = { script = "\\SYSD.GRP\\PUZZLE.DAT", label = "PUZZLE" },
  mini_takara     = { script = "\\SYSD.GRP\\TAKARA.DAT", label = "\x95\xF3\x94\xA0\x90\xE6\x93\xAA", party = true }, -- 宝箱先頭

  -- Game Over, Endings & Credits
  gameover        = { script = "\\SYSD.GRP\\03_00.DAT", label = "\x83\x51\x81\x5B\x83\x80\x83\x49\x81\x5B\x83\x6F\x81\x5B\x82\x52\x8F\xCD" }, -- ゲームオーバー３章
  ending_ch2      = { script = "\\SYSD.GRP\\02_04.DAT", label = "\x83\x4F\x81\x5B\x83\x8A\x83\x52\x83\x47\x83\x93\x83\x66\x83\x42\x83\x93\x83\x4F" }, -- グーリコエンディング
  ending_ch4      = { script = "\\SYSD.GRP\\04_03.DAT", label = "LABEL1224", party = true },
  credits         = { script = MAIN, label = "\x83\x58\x83\x5E\x83\x62\x83\x74" }, -- スタッフ
}

-- PROJECT 4: opt-in cheats, applied every frame
local function cheats()
  local vb = u32(ADDR_VARBUF)
  if vb < 0x80080000 or vb >= 0x801F0000 then return end
  if GOD then
    for _, cb in ipairs(CHAR_BASES) do
      local mhp = u16(vb + cb + 0x07)
      local mtp = u16(vb + cb + 0x0B)
      if mhp > 0 then w16(vb + cb + 0x05, mhp) end
      if mtp > 0 then w16(vb + cb + 0x09, mtp) end
    end
  end
  if FAST then
    w32(vb + OFF_GOLD, 999999)
  end
end

local warped = SCENE == nil or SCENE == ""
local cfg = not warped and SCENES[SCENE] or nil
if not warped and not cfg then error("warp.lua: no scene " .. tostring(SCENE)) end

-- Register exec hooks at script load (PS1 PCSX-Redux requires exec hooks before L.on_frame runs)
if not warped then
  L.on_exec(ADDR_MAIN_LOOP, function()
    if warped then return end
    local font0 = u32(ADDR_FONT0_PTR)
    local vb = u32(ADDR_VARBUF)
    if font0 == 0 or vb == 0 then return end
    warped = true
    if cfg.omake then setup_omake(vb) end
    if cfg.stress == "wide" then
      setup_party(vb, true)
      w32(vb + OFF_GOLD, 9999999)
      -- Widest names (8 W's in 2-byte 0x80+ASCII pairs) for Daik & Prill, plus 4-byte-aligned RAM name pointers
      wstr(vb + 0x08E3, "\x80W\x80W\x80W\x80W\x80W\x80W\x80W\x80W")
      wstr(vb + 0x092A, "\x80W\x80W\x80W\x80W\x80W\x80W\x80W\x80W")
      wstr(0x801F0100, "\x80W\x80W\x80W\x80W\x80W\x80W\x80W\x80W")
      wstr(0x801F0120, "\x80W\x80W\x80W\x80W\x80W\x80W\x80W\x80W")
      w32(0x80078FD8, 0x801F0100)
      w32(0x80078FE0, 0x801F0120)
      for _, cb in ipairs(CHAR_BASES) do
        poke(vb + cb + 0x00, 99)
        w32(vb + cb + 0x01, 9999999)
        w16(vb + cb + 0x05, 999)
        w16(vb + cb + 0x07, 999)
        w16(vb + cb + 0x09, 999)
        w16(vb + cb + 0x0B, 999)
        for k = 0, 3 do poke(vb + cb + 0x0D + k, 99) end
        for s = 0, 7 do poke(vb + cb + 0x11 + s, 9) end
        w16(vb + cb + 0x19, 28) -- Sword of Madness
        w16(vb + cb + 0x1B, 42) -- Great Tree Armor
        w16(vb + cb + 0x1D, 57) -- Heater Shield
      end
      -- Stock all 139 real items at max qty 99 (including widest Recovery, Battle, Other, Equipment, Key Items)
      local ranges = { {1,37}, {100,113}, {200,206}, {300,305}, {400,403}, {500,512}, {600,607}, {700,706}, {800,802}, {900,939} }
      local slot = 0
      for _, r in ipairs(ranges) do
        for iid = r[1], r[2] do
          local p = vb + OFF_ITEMS + slot * 3
          w16(p, iid)
          poke(p + 2, 99)
          slot = slot + 1
        end
      end
    elseif cfg.stress == "min" then
      setup_party(vb, false)
      w32(vb + OFF_GOLD, 0)
      wstr(vb + 0x08E3, "\x80A")
      wstr(vb + 0x092A, "\x80B")
      wstr(0x801F0100, "\x80A")
      wstr(0x801F0120, "\x80B")
      w32(0x80078FD8, 0x801F0100)
      w32(0x80078FE0, 0x801F0120)
      for _, cb in ipairs(CHAR_BASES) do
        poke(vb + cb + 0x00, 1)
        w32(vb + cb + 0x01, 0)
        w16(vb + cb + 0x05, 1)
        w16(vb + cb + 0x07, 10)
        w16(vb + cb + 0x09, 0)
        w16(vb + cb + 0x0B, 10)
        for k = 0, 3 do poke(vb + cb + 0x0D + k, 1) end
        w16(vb + cb + 0x19, 1)
        w16(vb + cb + 0x1B, 38)
        w16(vb + cb + 0x1D, 52)
      end
      for slot = 0, 139 do
        local p = vb + OFF_ITEMS + slot * 3
        w16(p, 0); poke(p + 2, 0)
      end
      w16(vb + OFF_ITEMS, 1); poke(vb + OFF_ITEMS + 2, 1)
      w16(vb + OFF_ITEMS + 3, 300); poke(vb + OFF_ITEMS + 5, 1)
    elseif cfg.party then
      setup_party(vb, true)
      -- Equip widest weapon (28 Sword of Madness), armor (42 -> 104 Great Tree Armor), shield (57 -> 205 Heater Shield)
      for _, cb in ipairs(CHAR_BASES) do
        w16(vb + cb + 0x19, cfg.battle and 1 or 28)
        w16(vb + cb + 0x1B, cfg.battle and 100 or 42)
        w16(vb + cb + 0x1D, cfg.battle and 200 or 57)
      end
      if cfg.levelup then
        for _, cb in ipairs(CHAR_BASES) do
          poke(vb + cb + 0x00, 1)
          w32(vb + cb + 0x01, 999999)
          poke(vb + cb + 0x0D, 99)
        end
      end
    end
    if cfg.mode14 then
      w32(ADDR_M14_SUB, cfg.mode14)
      poke(vb + OFF_MODE, 14)
    elseif cfg.battle then
      w32(0x800839F0, cfg.battle.a0)
      w32(0x800839EC, cfg.battle.a1)
      w32(0x800839F4, cfg.battle.a2)
      poke(vb + OFF_MODE, 6)
    else
      wstr(ADDR_SCRIPT_FN, cfg.script)
      wstr(ADDR_SCRIPT_LB, cfg.label or "")
      poke(vb + OFF_MODE, 0)
    end
    if cfg.press then
      for _, step in ipairs(cfg.press) do L.press(step[2], step[1]) end
    end
    if EXTRA_KEYS then
      for duration, key in EXTRA_KEYS:gmatch("(%d+) ([%w+%-]+)") do L.press(key, tonumber(duration)) end
    end
    L.log("WARP " .. SCENE .. " frame " .. L.frame)
  end)

  if cfg.sound_test then
    -- Inside Mode 14 case 2 (0x80016C68: move $s2, $v0 after Omake menu returns on Cross), return 6 -> SNDTEST.BIN
    local st_done = false
    L.on_exec(0x80016C68, function()
      if warped and not st_done then
        st_done = true
        PCSX.getRegisters().GPR.n.v0 = 6
        L.log("WARP_SOUNDTEST frame " .. L.frame)
      end
    end)
  end
end

if COVER then
  local seen_cov = {}
  local function log_ptr(a)
    if a >= 0x80010000 and a < 0x800A0000 then
      local k = string.format("%08X", a)
      if not seen_cov[k] then seen_cov[k] = true; L.log("TEXT " .. k) end
    elseif a >= 0x801C9EB8 and a < 0x801F0000 then
      local ovl = peek(0x801C9EB8)
      local k = string.format("%02X%06X", ovl, a % 0x1000000)
      if not seen_cov[k] then seen_cov[k] = true; L.log("TEXT " .. k) end
    end
  end
  L.on_exec(0x8002313C, function() log_ptr(PCSX.getRegisters().GPR.n.a1) end)
  L.on_exec(0x80023984, function() log_ptr(PCSX.getRegisters().GPR.n.s1) end)
  L.on_exec(0x8002399C, function() log_ptr(PCSX.getRegisters().GPR.n.s1) end)
  L.on_exec(0x800231EC, function()
    local r = PCSX.getRegisters().GPR.n
    local k = string.format("MISS_%04X", r.a1)
    if not seen_cov[k] then seen_cov[k] = true; L.log(string.format("MISSING %04x font=%08x", r.a1, r.a2)) end
  end)
end

if BOX_TRACE then
  local seen = {}
  local battle_shot
  L.on_frame(function(n)
    if n == battle_shot then L.shot("message.png") end
  end)
  L.on_exec(0x80024170, function()
    local r = PCSX.getRegisters().GPR.n
    local w = r.s0
    if not battle_shot and u16(w+0x74) == 288 and u16(w+0x76) == 16 and u16(w+0x6A) == 16 then
      battle_shot = L.frame + 7
    end
    local key = string.format("%dx%d @%d,%d gap=%d,%d font=%02x", u16(w+0x74), u16(w+0x76),
        u16(w+0x68), u16(w+0x6A), peek(w+0x63), peek(w+0x64), peek(w+0x61))
    if not seen[key] then
      seen[key] = true
      L.log(string.format("DRAW %d %s at %d,%d", L.frame, key, r.s5, r.s4))
    end
  end)
  L.on_exec(0x800231ec, function()
    local r = PCSX.getRegisters().GPR.n
    local key = string.format("MISSING %04x font=%08x", r.a1, r.a2)
    if not seen[key] then seen[key] = true; L.log(key) end
  end)
  L.on_exec(0x8002313C, function()
    local r = PCSX.getRegisters().GPR.n
    local w = r.a0
    local bytes = {}
    for i = 0, 31 do bytes[#bytes+1] = string.format("%02x", peek(r.a1+i)) end
    local key = string.format("%dx%d @%d,%d pc=%08x src=%08x %s", u16(w+0x74), u16(w+0x76),
        u16(w+0x68), u16(w+0x6A), r.ra, r.a1, table.concat(bytes))
    if not seen[key] then
      seen[key] = true
      L.log("BOX " .. L.frame .. " " .. key)
    end
  end)
end

local last
L.on_frame(function(n)
  cheats()
  if SCENE_FLAG then
    local ok = warped and peek(SCENE_FLAG) == SCENE_VAL
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last = ok
    end
  end
end)
