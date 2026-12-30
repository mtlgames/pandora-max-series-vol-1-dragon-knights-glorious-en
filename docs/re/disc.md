# Disc

One Mode 2 data track, 26 files in the root, no folders. Boot file `SLPS_023.91` (`STACK = 801fff00` in SYSTEM.CNF).

- **verified** (`tests/test_build.py`): dumpsxiso + mkpsxiso 2.30 with no edits gives the dump back byte for byte
  (SHA-1 `9542d352a8b8bcc746e9d25afac61fa9ce6adc3e`), and an edited file reaches the image.
- **verified** (selfcheck shot): the title logo is in English ("Dragon Knights Glorious"), with small katakana
  ドラゴンナイツ グロリアス under it.

Sizes in bytes. Roles are **guesses from the names only**; phase 1 has to open each file.

| File | Size | Guess |
|---|---|---|
| SLPS_023.91 | 229376 | main executable |
| ROTENTRY.BIN | 63708 | table of entries into the .GRP archives (same timestamp as OVERLAY.GRP and SYSD.GRP) |
| OVERLAY.GRP | 401408 | code overlays |
| FONT.GRP | 221184 | font |
| DATA.GRP | 15984640 | scripts or maps |
| SYSDATA.GRP, SYSD.GRP, SYSG.GRP | 380928, 4847616, 20480 | system data and graphics |
| GRAPH.GRP | 31795200 | graphics |
| BTL_BG.GRP, BTL_EFC.GRP, BTL_EG.GRP, BTL_SND.GRP | 598016, 4515840, 1067008, 1155072 | battle |
| SOUND00.GRP, SISOUND.GRP | 15337472, 202752 | sound |
| DKGT.BIN, DKGG.BIN, DKGD.BIN, DKGM.BIN, DACT.BIN | 6174720, 5761024, 13950976, 1001472, 587776 | unknown |
| MINI3D.GRP, MMG.BIN | 1982464, 837632 | minigames |
| PANDORA.STR, MOVSMP.STR, RISUTORA.STR | 2578944, 1024000, 32461056 | movies; RISUTORA may be a trailer for another Pandora Max game |
| DUMMY.BIN | 31752000 | padding |
