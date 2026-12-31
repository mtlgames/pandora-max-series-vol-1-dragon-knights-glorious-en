# Pandora Max Series Vol. 1: Dragon Knights Glorious — English Translation (v{VERSION})

Unofficial English fan translation of **Pandora Max Series Vol. 1: Dragon Knights Glorious**
(PlayStation, Pandora Box, 1999, SLPS-02391).

**No pre-patched ROMs or disc images are included.** You must supply your own clean dump of the Japanese disc.

## Supported Base Disc Image

- **Redump title:** `Pandora Max Series Vol. 1 - Dragon Knights Glorious (Japan)` (SLPS-02391)
- **Base `.bin`:** {BASE} (MD5 `3fca8d945da7e1455f55699a2704026c`)
- **Patched `.bin`:** {PATCHED}

## How to Apply the Patch

1. Use [Delta Patcher](https://www.romhacking.net/utilities/704/) or `xdelta3` to apply
   `DragonKnightsGlorious_EN_v{VERSION}.xdelta` to your clean `.bin` image:
   ```sh
   xdelta3 -d -s "Pandora Max Series Vol. 1 - Dragon Knights Glorious (Japan).bin" DragonKnightsGlorious_EN_v{VERSION}.xdelta dkg_en.bin
   ```
2. Pair `dkg_en.bin` with a matching `.cue` sheet (same track layout as the original `.cue`, pointing `FILE "dkg_en.bin" BINARY`).
3. **Cold boot the patched disc.** Do not load savestates created on the Japanese disc or on an older patch version:
   savestates hold stale code, VRAM, and string pointers.

## Translation Status

| Part | Status |
|---|---|
| Main story & dialogue (Chapters 1–4, all 25 endings, Side Story: *Billy's Youth*, bonus episode *Gocha Chill*) | Translated (100%) |
| Menus, items, skills, equipment, shops, battles, minigames, save/load, system messages | Translated (100%) |
| Name entry screen | Translated (full A–Z, a–z, 0–9, punctuation) |
| Text drawn as graphics (title menu buttons, chapter cards, banners, shop prompts, Extras icons, game trailers) | Translated (238 redrawn images; original English art such as the title logo kept as-is) |
| Credits | Translated |
| *Layoff Morning* (`RISUTORA.STR`) preview movie | English runtime subtitles overlaid at the bottom of the original video |

## Tested Emulator

- Verified in **PCSX-Redux** (with SCPH-5500 Japanese BIOS) across cold boots, full visual QA tours, stress saves,
  and chapter-by-chapter playtesting.

## Known Issues & Notes

- **Existing Japanese saves:** Custom Japanese names saved on the original Japanese version will not render properly
  because the 9 px compact menu font replaces unused kanji cells with ASCII. Start a new game or enter an English name.
- **Original English art:** A few original English graphics (`1980yen`, `Catch'`, `Information`, `Mini Games`, `ARBEIT`,
  `PROTECTIVE SHOP`, `BUSTED`, and the main title logo) are kept as-is.
- **Honorifics & naming:** Japanese honorifics (`-san`, `-chan`, `-sama`, `-kun`) are kept in Western name order
  (given name first), e.g., `Daik Thompson`.
- **Shortened save titles & composer credits:** A few save titles and classical music credits are trimmed slightly to
  fit fixed-width boxes (`Cute Food Thief`, `Off with Porche`, `FREDERIC CHOPIN`, `ERIK SATIE`).
- **`RISUTORA.STR` trailer:** Displays runtime English subtitles over the original video rather than re-encoding the
  movie stream, keeping the patch compact and free of original video data.

## Credits & Disclosure

- **Original game:** Pandora Box (1999). Dragon Knights Glorious is (c) Pandora Box; this project is unofficial and
  not affiliated with them. Do not share patched disc images.
- **Translation & engineering:** Made with extensive AI assistance (Claude by Anthropic, Codex by OpenAI, Gemini by Google).
- **Fonts:** Custom MIT pixel font (`tools/english_font.py`) and open-licence fonts listed in `docs/fonts.md`
  (Liberation Fonts, Google Fonts OFL/Apache).
- **Source & bug reports:** https://github.com/mtlgames/pandora-max-series-vol-1-dragon-knights-glorious-en
