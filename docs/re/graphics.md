# Graphics text survey

**Verified** by decoding all 1,402 `.TIM`, `.FUS`, 4bpp/8bpp `.DIV`, and `MMG.BIN` LZ-TIM images across every archive
on disc (`SYSG.GRP`, `GRAPH.GRP`, `DATA.GRP/*.PCK`, `DKGT.BIN`, `DKGD.BIN`, `DKGM.BIN`, `DKGG.BIN`, `DACT.BIN`,
`MMG.BIN`, `MINI3D.GRP`, `BTL_BG.GRP`, `BTL_EG.GRP`), running `ocr_jp.py` across all 1,402 PNGs, visually inspecting
every flagged family via contact sheets, and checking the intro/title tour (`work/qa/recon_tour/sheet.png`).

Per `docs/decisions.md` **D5**: all titles, menus, banners, and cards are in scope; the original title logo stays
only where there is no official English version (note: the game's title logo is already English "Dragon Knights
Glorious" with small katakana `ドラゴンナイツ グロリアス` on the sword).

> **Duplication warning**: many `.DIV` graphics live in BOTH `GRAPH.GRP` and `DATA.GRP/*.PCK` (e.g. `N-827.DIV`,
> `N-828.DIV`, `WINDOW04/05/07.DIV`, `Ymoji24.div`), and Omake icons live in both `DKGT.BIN/OMAKEICO.FUS` and
> `DKGT.BIN/AP05..AP20.TIM`. Phase 6/7 redraws must check and update every copy on disc.

## 1. Main game UI, menus, title, and credits

| Group | Archive / File(s) | Format | Japanese text / role | Scope |
|---|---|---|---|---|
| Title logo | `GRAPH.GRP/TITLE.DIV`, `DKGT.BIN/DKG640.TIM`, `AP00X.TIM` | 16bpp MDEC `.DIV` / 16bpp `.TIM` | `PANDORA MAX SERIES Vol.1 Dragon Knights Glorious` + small `ドラゴンナイツ グロリアス` on sword | Already English (check D5 on tiny katakana subtitle) |
| Title menu buttons | `DKGT.BIN/AP0234.TIM` | 8bpp `.TIM` | `はじめから` / `データロード` / `おまけ` / `オプション` | Redraw in English |
| Options menu | `DKGT.BIN/AP_0.TIM`, `AP_1.TIM`, `AP_4.TIM` | 4bpp `.TIM` | `AP_0`: `サウンド`, `振動設定`, `音量`, `メッセージ速度`, `ウィンドウ`, `終了`; `AP_1`: `モノラル`/`ステレオ`; `AP_4`: `通常`/`半透明` (`AP_2` ON/OFF & `AP_6` FAST/SLOW/MAX/MIN already English) | Redraw in English |
| Shop UI windows | `GRAPH.GRP/WINDOW04.DIV`, `WINDOW05.DIV`, `WINDOW07.DIV` (check `DATA.GRP/SHOP.PCK` too) | 8bpp `.DIV` | `WINDOW04`: `いくつ買いますか？ / × / 所持数 合計 所持金`; `WINDOW05`: `これでいいですか？ / はい / いいえ`; `WINDOW07`: `いくつ売りますか？ / × / 所持数 合計 所持金` | Redraw in English |
| Chapter title & end cards | `GRAPH.GRP/N801..N804.DIV`, `N813..N818.DIV` (10 files) | 4bpp/8bpp LZ `.DIV` | `第１章 完`..`最終章 完`, `ドラゴンナイツ グロリアス 完`, `ビリーの青春 完`, `第１章`..`最終章` | Redraw in English |
| Opening motto cards | `GRAPH.GRP/N810..N812.DIV`, `DKGT.BIN/CLIP_8.TIM`, `DKGD.BIN/0007..0009.TIM` | LZ `.DIV` / `.TIM` | `竜を駆り、` / `男は初めて` / `己の中に漢を宿す` | Redraw in English |
| World map area banners | `GRAPH.GRP/N-827.DIV`, `N-828.DIV` (+ copies in `DATA.GRP/{HARUKI_2,HARUKI_3,D_HOLY,D_HOLY2,D_HOLY3}.PCK`) | 8bpp LZ `.DIV` | `N-827`: `ハルキリアス`; `N-828`: `ドラゴンの聖地` | Redraw in English (all copies) |
| Credits copyright card | `DKGT.BIN/LAST.TIM` | `.TIM` | `製作著作 株式会社パンドラボックス` (per D3: credits in English) | Redraw in English |
| System missing-asset warning | `SYSG.GRP/WARNING.TIM` | 4bpp `.TIM` | `Warning!! 画像欠落 原因・画像が無い。・メモリが無い。` (error fallback only) | Redraw or verify unused |

## 2. Minigames

| Group | Archive / File(s) | Format | Japanese text / role | Scope |
|---|---|---|---|---|
| 100-Defeat action instructions | `DACT.BIN/EXPLAIN.TIM`, `EXPLAIN2.TIM` | 16bpp `.TIM` | `操作説明`, `方向キーの左右で移動`, `□ボタンで攻撃だ！`, `９９人倒したら俺が相手をしてやろう。` (`ACTSET.FUS`/`NEWPACK.FUS` already English) | Redraw in English |
| Casino Blackjack banners | `MMG.BIN/BJ.BIN` entries `[10]` & `[11]` | LZ `.TIM` | `[10]`: `ブラックジャック`; `[11]`: `ファイブダウン` (`[12]` BUSTED, Poker `PK.BIN`, and Slots `SL.BIN` are already English) | Redraw in English |
| Omake Minigame menu | `DKGT.BIN/MINIG.FUS_01` | `.TIM` | Already English (`CASINO`, `ORDER GAME`, `100DEFEAT`, `3D LABYRINTH`, `ARBEIT`, `EXIT`, etc.) | Keep (optional typo polish `ARBEIT`/`PROTECTIVE SHOP`) |
| 3D Labyrinth (`MINI3D.GRP`) | `WINDOW.DIV` (blank frame), `ETC.MAG` (local font) | `.DIV` / `.MAG` | Help, exit confirmation and HUD use `MINI3D.BIN` strings. See [marker proof](marker.md) | Translate as text, keep maze font hook |

## 3. Omake menu & Pandora Max Series bonus episodes / trailers

| Group | Archive / File(s) | Format | Japanese text / role | Scope |
|---|---|---|---|---|
| Omake icons & cinema BG | `DKGT.BIN/OMAKEICO.FUS_00,01,02,05`, `AP06..AP10.TIM`, `AP16..AP20.TIM`, `POSTER.TIM`, `YOKOKUP.FUS_00..09`, `B165.TIM` | `.TIM` / `.FUS` | `外伝 ビリーの青春`, `ごちゃちる チルちゃん、ツリーを飾るの巻`, `予告`, `達成率`, `EXIT/上映中`, 5 upcoming-title posters (`死者の呼ぶ館`, `闇の蛹`, `ラビッシュブレイズン`, `リストラの朝`, `Catch!`) | Redraw in English (check logos per D5) |
| *Gocha Chiru* bonus title cards | `GRAPH.GRP/M001_0..M005_0.DIV`, `M011_0..M015_0.DIV` (10 files) | LZ `.DIV` | `チル / ちゃん、 / 釣りに / 行く / の巻` and `チル / ちゃん、 / ツリーを / 飾る / の巻` | Redraw in English |
| Attract / intro demo slides | `DKGD.BIN/S009..S109.TIM` (12), `F000..F004.TIM` (4), `Y001.TIM`, `Y003.TIM`, `YFONT.TIM`, `D011.TIM` | `.TIM` | Character/world intro captions (`本物の男！`, party bios, `1999年11月18日発売`, `あの全米を震撼させた「ＤＫＧ」ついに日本上陸！`) | Redraw in English |
| *Shisha no Yobu Yakata* trailer | `DATA.GRP/SISYA00..02.PCK` (`Ymoji00..24.div` — 24 files; `Ymoji24.div` also in `GRAPH.GRP`), `sishalg.div` | LZ `.DIV` | Horror trailer text overlays (`『迷いの森』`, `人喰い屋敷`, `死体`, `みどり`, `2000年1月20日発売予定`, `予価1,980円`, etc.) | Redraw in English |
| *Rubbish Blazon* trailer | `GRAPH.GRP/LL00..LL40.DIV`, `LL13改.DIV`, `LL_41..LL_45_00.DIV` (47 files) | LZ `.DIV` | Comedy trailer job-ad cards & shout captions (`急募：勇者若干名`, `経験：不問`, `業務：勧善懲悪`, `条件：美形！`, `就業：年中無休`, `待遇：モテます`, `鋭意制作中！`, `村長ー！`, `アルー！`, `肉体美じゃあ！`, etc.) | Redraw in English |
| *Catch! Kimochi Sensation* trailer | `DKGD.BIN/CATCH.TIM`, `CYOKOKU0/1.TIM`, `CYOKOKUA..H.TIM`, `CYOKOKUX.TIM`, `LO000.TIM` (12 files) | `.TIM` | School-exam board (`紫明院学園入学試験合格者`) and trailer caption slides (`近日発売`, `ラ…ラッキ～～～～！！`, `なんなんだこの学校は？`, `ギクッ！！`, etc.) | Redraw in English |
| *Yami no Sanagi* trailer | `DKGD.BIN/Y0000..Y0012.TIM`, `MS.FUS_00..03`, `YAM.FUS` | `.TIM` / `.FUS` | Psychological-horror trailer text slides (`完全な密室`, `五感を直撃する圧倒的恐怖`, etc.) | Redraw in English |
| *Risutora no Asa* trailer | `DKGD.BIN/LI001..LI019.TIM`, `LIFONT.FUS` (19), `LIFONTA.FUS` (9), `LIFONTB.FUS` (10), `LAFONT.FUS` (7), `TITL.TIM`, `WINL.TIM` + `RISUTORA.STR` | `.TIM` / `.FUS` / `.STR` | Trailer text cards (`平成不況、大ニッポン`, `会社が悪い`, `政治が悪い`, etc.); see [fmv.md](fmv.md) for `RISUTORA.STR` subtitle/carry-limit options | Redraw `.TIM`/`.FUS`; `.STR`: English cues in `tbl/risutora_subs.tsv`, runtime overlay in phase 7 (D11) |

## 4. Marker tour follow-up

The cold-boot marker tour confirmed the known chapter cards, world map banners, title, Options,
Omake labels, action instructions and bonus title remain graphic text. Battle commands showed IDs
from BATTLE.BIN. The Sound Test shot shows English headers. No additional Japanese signs were visible
in the sampled map and dungeon backgrounds. The tour does not prove every animation frame or background.

The offline scan omitted 154 MDEC backgrounds in `GRAPH.GRP`, five in `DATA.GRP/*.PCK`, 277 animation
files in `GRAPH.GRP` and raw texture blocks in `MINI3D.GRP/*.MAG`. Check for painted signs in these
families again during translated playthroughs. The maze HUD, help and exit overlays all drew English
markers once the engine stopped loading the local font.
