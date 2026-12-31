"""Phase 8 QA tour runner for Dragon Knights Glorious (SLPS-02391).

Runs cold-boot emulator tours across all scenes, flow screens, graphics cards, trailers, and stress saves,
deduplicates frames, builds readable contact sheets (+ 2x dialogue/stress crops), and logs TEXT coverage.

    python -X utf8 tools/tour.py                              # full EN tour -> work/qa/tour + work/qa/cover
    python -X utf8 tools/tour.py --jp                         # JP reference tour -> work/qa/tour_jp
    python -X utf8 tools/tour.py shop_buy camp_equip          # re-tour specific scenes only
    python -X utf8 tools/tour.py --scripts                    # bulk strview coverage of all 10,414 script strings
"""
import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402
sys.path.append(str(Path(SKILL) / "scripts"))
import pool  # noqa: E402

EN_ROM = ROOT / "build/dkg_en.cue"
JP_ROM = ROOT / "rom/Pandora Max Series Vol. 1 - Dragon Knights Glorious (Japan).cue"
WARP = ROOT / "tools/debug/warp.lua"
STRVIEW = ROOT / "tools/debug/strview.lua"
EMU = Path(SKILL) / "scripts/emu.py"
SHEET = Path(SKILL) / "scripts/sheet.py"
PY = [sys.executable, "-X", "utf8"]

# Route to cold-boot load a memory card save from the Title screen into gameplay (verified in Phase 2)
LOAD_ROUTE = "1700 -;8 down;40 -;8 circle;240 -;8 circle;360 -;8 up;30 -;8 circle;120 -;8 circle;300 -"

# Each tour case: name -> dict(group, scene|sav|queue, frames, shot_every, extra_keys, crop, zoom, cols, max_tiles, god)
# Shots start after boot (~450-600 frames); consecutive identical frames and all-black frames are dropped.
CASES = {
    # --- Group 1: Title, Menus, Options, Omake, Gallery, Sound Test, Achievement ---
    "title":            dict(group="ui_menus", scene="title", frames=1250, shot_every=120,
                             extra_keys="380 -;8 down;45 -;8 down;45 -;8 down;45 -"),
    "options":          dict(group="ui_menus", scene="options", frames=1500, shot_every=90,
                             extra_keys="380 -;8 right;50 -;8 down;40 -;8 right;50 -;8 down;40 -;8 down;40 -;8 down;40 -;8 right;50 -",
                             cols=1, zoom=2, max_tiles=4),
    "omake":            dict(group="ui_menus", scene="omake", frames=1650, shot_every=90,
                             extra_keys="380 -;8 right;50 -;8 right;50 -;8 right;50 -;8 down;50 -;8 left;50 -;8 left;50 -"),
    "omake_gallery":    dict(group="ui_menus", scene="omake_gallery", frames=2100, shot_every=120,
                             extra_keys="440 -;8 circle;120 -;8 circle;120 -;8 circle;120 -;8 circle"),
    "omake_minigames":  dict(group="ui_menus", scene="omake_minigames", frames=1350, shot_every=120,
                             extra_keys="380 -;8 down;50 -;8 down;50 -"),
    "sound_test":       dict(group="ui_menus", scene="sound_test", frames=1750, shot_every=150),
    "achievement":      dict(group="ui_menus", scene="achievement", frames=1550, shot_every=120,
                             extra_keys="400 -;8 circle;120 -;8 down;50 -;8 down;50 -"),
    "dev_menu":         dict(group="ui_menus", scene="dev_menu", frames=1200, shot_every=150),
    "dev_env":          dict(group="ui_menus", scene="dev_env", frames=1200, shot_every=150, cols=1, zoom=2, max_tiles=3),

    # --- Group 2: Name Entry, Save/Load, Shops ---
    "name_entry":       dict(group="system_shops", scene="name_entry", frames=1700, shot_every=90,
                             extra_keys="340 -;8 cross;50 -;8 circle;60 -;8 right;40 -;8 circle;60 -;8 start;90 -"),
    "save_menu":        dict(group="system_shops", scene="save_menu", frames=2100, shot_every=90,
                             sav="work/saves/test_ch2.mcd",
                             extra_keys="350 -;8 circle;150 -;8 circle;150 -;8 circle;150 -;8 up;40 -;8 circle;120 -",
                             cols=1, zoom=2, max_tiles=4),
    "load_menu":        dict(group="system_shops", scene="load_menu", frames=1700, shot_every=90,
                             sav="work/saves/stress_wide.mcd",
                             extra_keys="350 -;8 circle;120 -;8 up;40 -;8 circle;120 -"),
    "shop_buy":         dict(group="system_shops", scene="shop_buy", frames=2100, shot_every=90,
                             extra_keys="400 -;8 down;45 -;8 down;45 -;8 circle;90 -;8 right;45 -;8 circle;90 -;8 circle;90 -"),
    "shop_sell":        dict(group="system_shops", scene="shop_sell", frames=2100, shot_every=90,
                             extra_keys="400 -;8 down;45 -;8 circle;90 -;8 right;45 -;8 circle;90 -;8 circle;90 -"),

    # --- Group 3: Camp, Party, Status, Equip, Items, Skills & Stress Saves ---
    "camp_main":        dict(group="camp_stress", scene="dungeon_sahagin", frames=1450, shot_every=120,
                             extra_keys="360 -;8 triangle;120 -", cols=1, zoom=2, max_tiles=2),
    "camp_status":      dict(group="camp_stress", scene="camp_status", frames=1850, shot_every=90,
                             extra_keys="120 -;8 right;60 -;8 right;60 -",
                             cols=1, zoom=2, max_tiles=4),
    "camp_equip":       dict(group="camp_stress", scene="camp_equip", frames=2100, shot_every=90,
                             extra_keys="120 -;8 circle;80 -;8 down;50 -;8 circle;80 -;8 down;50 -",
                             cols=1, zoom=2, max_tiles=4),
    "camp_items":       dict(group="camp_stress", scene="camp_items", frames=2400, shot_every=90,
                             extra_keys="140 -;8 down;50 -;8 circle;100 -;8 circle;80 -;8 down;50 -",
                             cols=1, zoom=2, max_tiles=4),
    "camp_skills":      dict(group="camp_stress", scene="camp_skills", frames=2100, shot_every=120,
                             extra_keys="160 -;8 down;120 -;8 down;120 -;8 down;120 -",
                             cols=1, zoom=2, max_tiles=4),
    "camp_formation":   dict(group="camp_stress", scene="dungeon_sahagin", frames=1850, shot_every=100,
                             extra_keys="360 -;8 triangle;90 -;8 up;40 -;8 circle;90 -;8 down;50 -",
                             cols=1, zoom=2, max_tiles=4),
    # Stress saves: cold-booted via --sav with NO warp, proving real save load + widest/min values
    "stress_wide_load": dict(group="camp_stress", sav="work/saves/stress_wide.mcd", frames=3600, shot_every=120,
                             route=LOAD_ROUTE + ";120 -;8 circle;120 -;8 circle;120 -;8 circle;120 -",
                             cols=1, zoom=2, max_tiles=4, crop_extra=(0, 0, 320, 240, 2)),
    "stress_wide_camp": dict(group="camp_stress", scene="stress_wide_camp",
                             frames=2800, shot_every=90,
                             extra_keys="360 -;8 triangle;90 -;8 down;40 -;8 down;40 -;8 down;40 -;8 circle;80 -;8 down;50 -;8 circle;90 -;8 down;50 -;8 circle;80 -;8 down;50 -",
                             cols=1, zoom=2, max_tiles=4, crop_extra=(0, 0, 320, 240, 2)),
    "stress_min_camp":  dict(group="camp_stress", scene="stress_min_camp",
                             frames=2100, shot_every=90,
                             extra_keys="360 -;8 triangle;90 -;8 circle;60 -;8 circle;90 -;8 cross;60 -;8 down;40 -;8 down;40 -;8 circle;60 -;8 circle;90 -",
                             cols=1, zoom=2, max_tiles=4, crop_extra=(0, 0, 320, 240, 2)),
    "stress_min_load":  dict(group="camp_stress", sav="work/saves/stress_min.mcd", frames=3300, shot_every=120,
                             route=LOAD_ROUTE + ";120 -;8 circle;120 -;8 circle;120 -",
                             cols=1, zoom=2, max_tiles=4, crop_extra=(0, 0, 320, 240, 2)),
    "stress_ch4_load":  dict(group="camp_stress", sav="work/saves/stress_ch4.mcd", frames=3300, shot_every=120,
                             route=LOAD_ROUTE + ";120 -;8 circle;120 -;8 circle;120 -"),

    # --- Group 4: Battles, Battle Log, Victory, Level-Up ---
    "battle_normal":    dict(group="battle", scene="battle_normal", frames=2800, shot_every=90, god=True,
                             extra_keys="360 -;8 circle;70 -;8 down;50 -;8 cross;60 -;8 right;45 -;8 right;45 -;8 circle;60 -;8 circle;60 -;8 circle;60 -;8 circle;60 -;" + "8 circle;80 -;" * 10,
                             cols=1, zoom=2, max_tiles=4),
    "battle_levelup":   dict(group="battle", scene="battle_levelup", frames=3200, shot_every=75, god=True,
                             extra_keys="360 -;8 right;45 -;8 right;45 -;8 circle;60 -;8 circle;60 -;8 circle;60 -;8 circle;60 -;" + "8 circle;80 -;" * 16,
                             cols=1, zoom=2, max_tiles=4),
    "battle_boss":      dict(group="battle", scene="battle_boss", frames=2800, shot_every=90, god=True,
                             extra_keys="360 -;8 circle;70 -;8 cross;60 -;8 right;45 -;8 right;45 -;8 circle;60 -;8 circle;60 -;8 circle;60 -;8 circle;60 -;" + "8 circle;80 -;" * 10,
                             cols=1, zoom=2, max_tiles=4),
    "battle_ch4":       dict(group="battle", scene="battle_ch4", frames=2800, shot_every=90, god=True,
                             extra_keys="120 -;8 cross;60 -;8 right;45 -;8 circle;60 -;8 circle;60 -;8 circle;60 -;8 circle;60 -;" + "8 circle;80 -;" * 10,
                             cols=1, zoom=2, max_tiles=4),

    # --- Group 5: Chapters, Dialogue (+ 2x box crops), Choices, Bag, Exam, Cards, Endings, Credits ---
    "ch1_motto":        dict(group="dialogue_story", scene="ch1_motto", frames=2600, shot_every=90,
                             extra_keys="360 -;8 circle;150 -;8 circle;150 -;8 circle;150 -;8 circle;150 -;8 circle",
                             cols=1, zoom=2, max_tiles=4),
    "ch1_start":        dict(group="dialogue_story", scene="ch1_start", frames=2400, shot_every=90,
                             extra_keys="120 -;8 circle;90 -;8 circle;90 -;8 circle;90 -;8 circle;90 -;8 circle",
                             box_crop=True, cols=1, zoom=2, max_tiles=4),
    "ch1_town":         dict(group="dialogue_story", scene="ch1_town", frames=2400, shot_every=90,
                             extra_keys="360 -;8 circle;120 -;8 circle;120 -;8 circle;120 -;8 circle",
                             box_crop=True),
    "ch1_debug":        dict(group="dialogue_story", scene="ch1_debug", frames=1200, shot_every=150),
    "ch1_bag":          dict(group="dialogue_story", scene="ch1_bag", frames=1650, shot_every=90,
                             extra_keys="300 -;8 circle;90 -;8 down;45 -;8 down;45 -"),
    "ch1_prompt":       dict(group="dialogue_story", scene="ch1_prompt", frames=1500, shot_every=120),
    "ch1_decide":       dict(group="dialogue_story", scene="ch1_decide", frames=1500, shot_every=120),
    "choice_wide1":     dict(group="dialogue_story", scene="choice_wide1", frames=1900, shot_every=90,
                             extra_keys="360 -;8 circle;150 -;8 circle;240 -"),
    "choice_wide2":     dict(group="dialogue_story", scene="choice_wide2", frames=1650, shot_every=90,
                             extra_keys="360 -;8 circle;120 -;8 circle;120 -"),
    "ch1_end":          dict(group="dialogue_story", scene="ch1_end", frames=2100, shot_every=90,
                             extra_keys="360 -;8 circle;120 -;8 circle;120 -;8 circle"),
    "ch2_card":         dict(group="dialogue_story", scene="ch2_card", frames=2000, shot_every=90,
                             extra_keys="360 -;8 circle;120 -;8 circle;120 -"),
    "ch2_start":        dict(group="dialogue_story", scene="ch2_start", frames=2100, shot_every=60,
                             extra_keys="360 -;8 circle;120 -;8 circle;120 -;8 circle",
                             box_crop=True, cols=1, zoom=2, max_tiles=4),
    "ch2_worldmap":     dict(group="dialogue_story", scene="ch2_worldmap", frames=1600, shot_every=100),
    "ch2_end":          dict(group="dialogue_story", scene="ch2_end", frames=2100, shot_every=90,
                             extra_keys="360 -;8 circle;120 -;8 circle;120 -;8 circle"),
    "ch3_start":        dict(group="dialogue_story", scene="ch3_start", frames=2200, shot_every=90,
                             extra_keys="360 -;8 circle;120 -;8 circle;120 -;8 circle",
                             box_crop=True),
    "ch3_worldmap":     dict(group="dialogue_story", scene="ch3_worldmap", frames=1500, shot_every=120),
    "ch3_exam":         dict(group="dialogue_story", scene="ch3_exam", frames=1500, shot_every=120,
                             extra_keys="420 -;8 down;50 -;8 down;50 -"),
    "ch3_end":          dict(group="dialogue_story", scene="ch3_end", frames=2100, shot_every=90,
                             extra_keys="360 -;8 circle;120 -;8 circle;120 -;8 circle"),
    "ch4_start":        dict(group="dialogue_story", scene="ch4_start", frames=2200, shot_every=90,
                             extra_keys="360 -;8 circle;120 -;8 circle;120 -;8 circle",
                             box_crop=True),
    "ch4_worldmap":     dict(group="dialogue_story", scene="ch4_worldmap", frames=1600, shot_every=100),
    "ch4_end":          dict(group="dialogue_story", scene="ch4_end", frames=2400, shot_every=90,
                             extra_keys="360 -;8 circle;120 -;8 circle;120 -;8 circle;120 -;8 circle"),
    "gaiden_start":     dict(group="dialogue_story", scene="gaiden_start", frames=2200, shot_every=90,
                             extra_keys="360 -;8 circle;120 -;8 circle;120 -;8 circle",
                             box_crop=True),
    "gaiden_end":       dict(group="dialogue_story", scene="gaiden_end", frames=2100, shot_every=90,
                             extra_keys="360 -;8 circle;120 -;8 circle;120 -;8 circle"),
    "gochachiru":       dict(group="dialogue_story", scene="gochachiru", frames=3000, shot_every=90,
                             extra_keys="710 -;8 circle;300 -;8 circle;180 -;8 circle;180 -;8 circle",
                             box_crop=True),
    "dungeon_sahagin":  dict(group="dialogue_story", scene="dungeon_sahagin", frames=1350, shot_every=150),
    "dungeon_tower":    dict(group="dialogue_story", scene="dungeon_tower", frames=1350, shot_every=150),
    "dungeon_forest":   dict(group="dialogue_story", scene="dungeon_forest", frames=1350, shot_every=150),
    "dungeon_ruins":    dict(group="dialogue_story", scene="dungeon_ruins", frames=1350, shot_every=150),
    "dungeon_holy":     dict(group="dialogue_story", scene="dungeon_holy", frames=1350, shot_every=150),
    "gameover":         dict(group="dialogue_story", scene="gameover", frames=1800, shot_every=90,
                             extra_keys="400 -;8 circle;120 -;8 circle"),
    "ending_ch2":       dict(group="dialogue_story", scene="ending_ch2", frames=2200, shot_every=90,
                             extra_keys="360 -;8 circle;120 -;8 circle;120 -;8 circle",
                             box_crop=True),
    "ending_ch4":       dict(group="dialogue_story", scene="ending_ch4", frames=2200, shot_every=90,
                             extra_keys="360 -;8 circle;120 -;8 circle;120 -;8 circle",
                             box_crop=True),
    "credits":          dict(group="dialogue_story", scene="credits", frames=4800, shot_every=180,
                             cols=2, zoom=2, max_tiles=8),

    # --- Group 6: Minigames & Part-Time Jobs ---
    "mini_blackjack":   dict(group="minigames", scene="mini_blackjack", frames=2200, shot_every=90,
                             extra_keys="450 -;8 circle;120 -;8 circle;120 -;8 circle;120 -;8 down;45 -;8 circle",
                             cols=1, zoom=2, max_tiles=4),
    "mini_poker":       dict(group="minigames", scene="mini_poker", frames=2000, shot_every=100,
                             extra_keys="450 -;8 circle;120 -;8 circle;120 -"),
    "mini_slot":        dict(group="minigames", scene="mini_slot", frames=1800, shot_every=100,
                             extra_keys="450 -;8 circle;120 -;8 circle;120 -",
                             cols=1, zoom=2, max_tiles=3),
    "mini_maze3d":      dict(group="minigames", scene="mini_maze3d", frames=2500, shot_every=90,
                             extra_keys="850 -;12 square;120 -;12 square;90 -;12 triangle;90 -;8 select;90 -"),
    "mini_dact":        dict(group="minigames", scene="mini_dact", frames=2200, shot_every=90,
                             extra_keys="500 -;8 circle;120 -;8 circle;120 -",
                             cols=1, zoom=2, max_tiles=4),
    "mini_sakaba":      dict(group="minigames", scene="mini_sakaba", frames=1800, shot_every=100,
                             extra_keys="420 -;8 circle;120 -;8 circle"),
    "mini_polish":      dict(group="minigames", scene="mini_polish", frames=1800, shot_every=100,
                             extra_keys="420 -;8 circle;120 -;8 circle", cols=1, zoom=2, max_tiles=4),
    "mini_shopjob":     dict(group="minigames", scene="mini_shopjob", frames=1800, shot_every=100,
                             extra_keys="420 -;8 circle;120 -;8 circle", cols=1, zoom=2, max_tiles=4),
    "mini_ekaki":       dict(group="minigames", scene="mini_ekaki", frames=1600, shot_every=120),
    "mini_puzzle":      dict(group="minigames", scene="mini_puzzle", frames=1600, shot_every=120),
    "mini_takara":      dict(group="minigames", scene="mini_takara", frames=1800, shot_every=100,
                             extra_keys="420 -;8 circle;120 -;8 circle"),

    # --- Group 7: Intro Demo & Trailers ---
    "demo_opening":     dict(group="trailers_gfx", scene="demo_opening", frames=3800, shot_every=120),
    "trailer_menu":     dict(group="trailers_gfx", scene="trailer_menu", frames=1900, shot_every=90,
                             extra_keys="380 -;8 right;60 -;8 right;60 -;8 right;60 -;8 right;60 -"),
    "trailer_yakata":   dict(group="trailers_gfx", scene="trailer_yakata", frames=3200, shot_every=120),
    "trailer_rabi":     dict(group="trailers_gfx", scene="trailer_rabi", frames=3800, shot_every=120),
    "trailer_sanagi":   dict(group="trailers_gfx", scene="trailer_sanagi", frames=3400, shot_every=120),
    "trailer_catch":    dict(group="trailers_gfx", scene="trailer_catch", frames=3400, shot_every=120),
    "trailer_risutora": dict(group="trailers_gfx", scene="trailer_risutora", frames=3600, shot_every=120,
                             crop_extra=(0, 176, 320, 64, 2)),
}


def is_blank_or_tiny(png: Path) -> bool:
    """Drop 1x1 display-off shots and solid-black boot/fade frames."""
    if png.stat().st_size < 450:
        return True
    from PIL import Image
    with Image.open(png) as im:
        if im.width < 16 or im.height < 16:
            return True
        extrema = im.convert("RGB").getextrema()
        return all(hi < 12 for _, hi in extrema)


def select_frames(run_dir: Path, max_tiles: int = 12) -> list[Path]:
    """Deduplicate consecutive identical shots and drop black/boot frames; sample evenly if > max_tiles."""
    raw = sorted(run_dir.glob("f*.png"))
    kept = []
    last_hash = None
    for p in raw:
        # Skip PS1 BIOS boot frames (f000000..f000450) unless very few frames exist
        try:
            frame_no = int(p.stem[1:])
        except ValueError:
            frame_no = 9999
        if frame_no < 450 and len(raw) > 4:
            continue
        if is_blank_or_tiny(p):
            continue
        h = hashlib.sha1(p.read_bytes()).hexdigest()
        if h != last_hash:
            kept.append(p)
            last_hash = h
    if not kept:
        kept = [p for p in raw if not is_blank_or_tiny(p)][-4:]
    if not kept:
        kept = raw[-2:]
    if len(kept) > max_tiles:
        step = (len(kept) - 1) / (max_tiles - 1)
        kept = [kept[round(i * step)] for i in range(max_tiles)]
    return kept


def build_sheet(frames: list[Path], out_png: Path, cols: int = 2, crop: str | None = None, zoom: int = 1) -> None:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    cmd = [*PY, str(SHEET), *[str(p) for p in frames], "--out", str(out_png), "--cols", str(cols), "--div", "1"]
    if crop:
        cmd += ["--crop", crop]
    if zoom > 1:
        cmd += ["--zoom", str(zoom)]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"sheet.py failed for {out_png}: {r.stderr}")


def run_case(name: str, rom: Path, out_root: Path, cover_root: Path | None, is_jp: bool) -> int:
    cfg = CASES[name]
    group = cfg["group"]
    run_dir = (cover_root / name) if cover_root else (out_root / "_run" / name)
    if run_dir.exists():
        shutil.rmtree(run_dir, ignore_errors=True)
    run_dir.mkdir(parents=True, exist_ok=True)

    cmd = [*PY, str(EMU), str(rom), "--out", str(run_dir),
           "--frames", str(cfg["frames"]), "--shot-every", str(cfg["shot_every"])]
    if cfg.get("sav"):
        cmd += ["--sav", str(ROOT / cfg["sav"])]
    if cfg.get("scene"):
        cmd += ["--script", str(WARP), "--var", f"SCENE={cfg['scene']!r}", "--debugger"]
        if cfg.get("extra_keys"):
            cmd += ["--var", f"EXTRA_KEYS={cfg['extra_keys']!r}"]
        if cfg.get("god"):
            cmd += ["--var", "GOD=1"]
        if not is_jp:
            cmd += ["--var", "COVER=1"]
    elif cfg.get("route"):
        cmd += ["--route-str", cfg["route"]]
        if not is_jp:
            cmd += ["--script", str(WARP), "--var", "COVER=1", "--debugger"]

    rc = pool.run_cmd(cmd, run_dir / "pool.log", timeout=600)
    if rc != 0:
        print(f"  [FAIL] {name}: emu exit {rc}", flush=True)
        return rc

    frames = select_frames(run_dir, max_tiles=cfg.get("max_tiles", 12))
    if not frames:
        print(f"  [FAIL] {name}: no frames captured", flush=True)
        return 2

    sheet_path = out_root / group / f"{name}.png"
    build_sheet(frames, sheet_path, cols=cfg.get("cols", 2), zoom=cfg.get("zoom", 1))

    # Dialogue scenes: also emit 2x zoomed dialogue text-box crop sheet (SKILL.md Phase 8 requirement)
    if cfg.get("box_crop"):
        box_path = out_root / group / f"{name}_box.png"
        build_sheet(frames[:8], box_path, cols=2, crop="0,152,320,88", zoom=2)

    # Stress saves: also emit 2x zoomed crops for name/number inspection
    if cfg.get("crop_extra"):
        x, y, w, h, z = cfg["crop_extra"]
        crop_path = out_root / group / f"{name}_zoom.png"
        build_sheet(frames[:4], crop_path, cols=1, crop=f"{x},{y},{w},{h}", zoom=z)

    print(f"  [OK] {name}: {len(frames)} tiles -> {sheet_path.relative_to(ROOT).as_posix()}", flush=True)
    return 0


def run_pause_wrap(rom: Path, out_root: Path, is_jp: bool) -> None:
    """Dedicated 2x strview shot of 01_00.DAT_00C9DC (pause line break) + widest dialogue strings."""
    run_dir = out_root / "_run" / "pause_wrap"
    run_dir.mkdir(parents=True, exist_ok=True)
    # Find 01_00.DAT_00C9DC and a few multi-page / pause strings from build/script_queue.tsv
    wanted = ["01_00.DAT_00C9DC", "01_00.DAT_008F03", "01_00.DAT_00902C", "01_00.DAT_008A8F"]
    q_lines = []
    if not is_jp:
        qmap = {}
        for line in (ROOT / "build/script_queue.tsv").read_text(encoding="utf-8").splitlines():
            hxid, hx, sid = line.split("\t")
            qmap[sid] = f"{hxid}\t{hx}\t{sid}\n"
        q_lines = [qmap[w] for w in wanted if w in qmap]
    else:
        from extract import original
        from dkg_text import script_records
        from pandora import members
        buf = dict(members(original("SYSD.GRP")))["01_00.DAT"]
        rmap = {f"01_00.DAT_{r.offset:06X}": r.raw.hex() for r in script_records(buf) if r.kind == "render"}
        q_lines = [f"{w}\t{rmap[w]}\n" for w in wanted if w in rmap]
    q_path = (run_dir / "queue.tsv").resolve()
    q_path.write_text("".join(q_lines), encoding="utf-8")
    cmd = [*PY, str(EMU), str(rom), "--out", str(run_dir),
           "--script", str(STRVIEW), "--var", f"QUEUE={q_path.as_posix()!r}",
           "--debugger", "--frames", "4000"]
    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode != 0:
        raise RuntimeError(f"pause_wrap failed: exit {r.returncode}")
    shots = sorted(run_dir.glob("sv_*.png"))
    build_sheet(shots, out_root / "dialogue_story" / "pause_wrap_box.png", cols=2, crop="0,152,320,88", zoom=2)
    print(f"pause_wrap: {len(shots)} pages -> {(out_root / 'dialogue_story/pause_wrap_box.png').relative_to(ROOT).as_posix()}")


def run_queue_coverage(queue_src: Path, cover_base: Path, n_blocks: int, jobs: int = 4) -> int:
    """Run all strings in queue_src through strview.lua (NOSHOT=1) for 100% coverage + MISSING check."""
    lines = [l for l in queue_src.read_text(encoding="utf-8").splitlines() if l.strip()]
    cover_base.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "build/strings.tsv", ROOT / "work/qa/cover/strings.tsv")

    size = (len(lines) + n_blocks - 1) // n_blocks
    blocks = []
    for i in range(n_blocks):
        chunk = lines[i * size:(i + 1) * size]
        if not chunk:
            continue
        bdir = cover_base / f"blk_{i:02d}"
        bdir.mkdir(parents=True, exist_ok=True)
        q = (bdir / "queue.tsv").resolve()
        q.write_text("\n".join(chunk) + "\n", encoding="utf-8")
        blocks.append((f"blk_{i:02d}", bdir, q, len(chunk)))

    def work(bname):
        bdir, q, count = by_name[bname]
        logp = bdir / "log.txt"
        if logp.exists():
            old = logp.read_text(encoding="utf-8", errors="replace")
            if f"STRVIEW_DONE count {count} " in old and "MISSING " not in old:
                print(f"  [SKIP] {bname}: already done ({count} strings)", flush=True)
                return 0
        frames = count * 35 + 3000
        cmd = [*PY, str(EMU), str(EN_ROM), "--out", str(bdir),
               "--script", str(STRVIEW), "--var", f"QUEUE={q.as_posix()!r}",
               "--var", "NOSHOT=1", "--debugger", "--frames", str(frames)]
        rc = pool.run_cmd(cmd, bdir / "pool.log", timeout=600)
        if rc != 0:
            print(f"  [FAIL] {bname}: emu exit {rc}", flush=True)
            return rc
        log = (bdir / "log.txt").read_text(encoding="utf-8", errors="replace")
        if f"STRVIEW_DONE count {count} " not in log:
            print(f"  [FAIL] {bname}: did not finish all {count} strings", flush=True)
            return 2
        if "MISSING " in log:
            miss = [l for l in log.splitlines() if l.startswith("MISSING ")]
            print(f"  [FAIL] {bname}: missing glyphs: {miss[:5]}", flush=True)
            return 3
        print(f"  [OK] {bname}: {count} strings rendered cleanly", flush=True)
        return 0

    by_name = {b[0]: b[1:] for b in blocks}
    res = pool.run_pool(list(by_name), work, workers=jobs)
    bad = [k for k, v in res.items() if v != "ok"]
    if bad:
        print(f"FAILED coverage blocks: {bad}", file=sys.stderr)
        return 1
    print(f"Coverage complete ({queue_src.name}): {len(lines)} strings across {len(blocks)} blocks, 0 MISSING")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenes", nargs="*", help="specific scene names to run (default: all)")
    ap.add_argument("--jp", action="store_true", help="run JP reference tour into work/qa/tour_jp")
    ap.add_argument("--rom", help="override ROM .cue path")
    ap.add_argument("--out", help="override output sheet dir")
    ap.add_argument("--jobs", type=int, default=4, help="parallel emulators (max 4 to respect 8-slot machine cap)")
    ap.add_argument("--scripts", action="store_true", help="run bulk strview coverage over all 10,414 script strings")
    ap.add_argument("--static", action="store_true", help="run bulk strview coverage over all EXE/overlay/TITLE.TXT strings")
    ap.add_argument("--group", help="run only scenes in one group")
    ap.add_argument("--resume", action="store_true", help="skip scenes whose sheet is already newer than the ROM")
    a = ap.parse_args(argv)

    if a.scripts:
        return run_queue_coverage(ROOT / "build/script_queue.tsv", ROOT / "work/qa/cover/scripts", 16, jobs=a.jobs)
    if a.static:
        return run_queue_coverage(ROOT / "build/static_queue.tsv", ROOT / "work/qa/cover/static", 2, jobs=a.jobs)

    rom = Path(a.rom) if a.rom else (JP_ROM if a.jp else EN_ROM)
    out_root = Path(a.out) if a.out else (ROOT / ("work/qa/tour_jp" if a.jp else "work/qa/tour"))
    cover_root = None if a.jp else (ROOT / "work/qa/cover/tour")
    if cover_root:
        cover_root.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "build/strings.tsv", ROOT / "work/qa/cover/strings.tsv")

    if a.scenes:
        names = [n for n in a.scenes if n != "pause_wrap"]
        do_pause = "pause_wrap" in a.scenes
        bad = [n for n in names if n not in CASES]
        if bad:
            sys.exit(f"Unknown scene(s): {', '.join(bad)}")
    elif a.group:
        names = [k for k, v in CASES.items() if v["group"] == a.group]
        do_pause = a.group == "dialogue_story"
    else:
        names = list(CASES)
        do_pause = True

    rom_bin = rom.with_suffix(".bin") if rom.with_suffix(".bin").exists() else rom
    rom_mtime = rom_bin.stat().st_mtime
    if a.resume:
        before = len(names)
        names = [n for n in names if not (out_root / CASES[n]["group"] / f"{n}.png").exists()
                 or (out_root / CASES[n]["group"] / f"{n}.png").stat().st_mtime < rom_mtime]
        print(f"Resume: {len(names)}/{before} scenes remaining", flush=True)

    print(f"Touring {len(names)} scenes on {rom.name} -> {out_root.relative_to(ROOT).as_posix()} (jobs={a.jobs})", flush=True)
    res = pool.run_pool(names, lambda n: run_case(n, rom, out_root, cover_root, a.jp),
                        workers=a.jobs, cost=lambda n: CASES[n]["frames"])
    failed = [k for k, v in res.items() if v != "ok"]
    if do_pause:
        run_pause_wrap(rom, out_root, a.jp)
    if failed:
        print(f"FAILED {len(failed)}/{len(names)} scenes: {', '.join(failed)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
