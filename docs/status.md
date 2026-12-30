# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon: not started. Last build: unpatched, equal to the dump (2026-12-31).
- **Done:** phase 0: repo wired (hooks, `rom.sha1`, build, check), tools fetched, emulator selfcheck passes on the
  original disc (boot, scripted input, Lua), guard hook blocks the canary in-session. Disc unpack + repack is already
  byte-identical (`tools/build.py --identity`, `tests/test_build.py`).
- **Next:** phase 1. Start from `docs/re/disc.md`: decode `ROTENTRY.BIN` against the .GRP archives, then find the text
  encoding and `FONT.GRP` layout. Look for earlier English patches properly: one web search found none
  (release facts: psxdatacenter.com SLPS-02391, Pandora Box, 1999-11-18).
- **Open bugs:** none.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run; the test needs the desktop's focus; scripted
  input works); the dump's hash against Redump (.bin: 196349664 bytes, CRC-32 75871740,
  MD5 3fca8d945da7e1455f55699a2704026c).
- **Waiting on the user:** nothing blocking. When convenient: open `tools/pcsx/pcsx-redux.exe`, load the disc and check the
  keyboard moves the menus.
