# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| [english_font.py](../tools/english_font.py) | Original project pixel layouts, phase 5 | [MIT](../LICENSE) | Yes | ASCII 20–7E, including lowercase and punctuation | 3–7px variable widths or centred in 9/15px cells, 16px high with outline |

The remaining symbols and numeric glyphs come from the local disc at build time. No commercial font
files are distributed in the repository. Check the final delta with patchaudit before release.
