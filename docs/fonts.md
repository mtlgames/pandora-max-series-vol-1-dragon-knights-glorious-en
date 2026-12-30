# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| [english_font.py](../tools/english_font.py) | Original project pixel layouts, phase 5 | [MIT](../LICENSE) | Yes | ASCII 20–7E, including lowercase and punctuation | 3–7px variable widths or centred in 9/15px cells, 16px high with outline |
| `fonts/LiberationSerif-Bold.ttf`, `LiberationSans-Bold.ttf` | github.com/liberationfonts/liberation-fonts 2.1.5 | SIL OFL 1.1, `fonts/LICENSE-Liberation.txt` | Yes, as drawn pixels | Graphics: cards (serif), menus and captions (sans) | condensed to fit |
| `fonts/LiberationSansNarrow-Bold.ttf` | github.com/liberationfonts/liberation-sans-narrow 1.07.5 | GPL v2 with the font exception, `fonts/LICENSE-LiberationNarrow.txt` | Yes, as drawn pixels | Graphics: narrow labels | condensed to fit |
| `fonts/KaushanScript-Regular.ttf` | Google Fonts | SIL OFL 1.1, `fonts/kaushanscript-OFL.txt` | Yes, as drawn pixels | Graphics: brush script | condensed to fit |
| `fonts/Knewave-Regular.ttf` | Google Fonts | SIL OFL 1.1, `fonts/knewave-OFL.txt` | Yes, as drawn pixels | Graphics: heavy brush shouts | condensed to fit |
| `fonts/PermanentMarker-Regular.ttf` | github.com/google/fonts apache/permanentmarker | Apache 2.0, `fonts/PermanentMarker-LICENSE.txt` | Yes, as drawn pixels | Graphics: rough brush | condensed to fit |
| `fonts/LilitaOne-Regular.ttf` | Google Fonts | SIL OFL 1.1, `fonts/OFL-lilitaone.txt` | Yes, as drawn pixels | Graphics: rounded comic titles | condensed to fit |
| `fonts/PatrickHand-Regular.ttf` | github.com/google/fonts ofl/patrickhand | SIL OFL 1.1, `fonts/OFL-PatrickHand.txt` | Yes, as drawn pixels | Graphics: handwriting | condensed to fit |
| `fonts/Anton-Regular.ttf` | github.com/google/fonts ofl/anton | SIL OFL 1.1, `fonts/Anton-OFL.txt` | Yes, as drawn pixels | Graphics: poster headlines | condensed to fit |

The remaining symbols and numeric glyphs come from the local disc at build time. No commercial font
files are distributed in the repository. Check the final delta with patchaudit before release.
