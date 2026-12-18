# Translation data

| File | Description |
| --- | --- |
| `translations.tsv` | Runtime dictionary loaded by the game (`E` exact, `P` printf-style pattern). |
| `ui_core_zh.tsv` | Chinese UI core strings (menus, prompts, system text). |
| `ui_content_zh.tsv` | Chinese content strings (items, music, characters, descriptions). |
| `ui_levels_zh.tsv` | Chinese level names, endings and tutorial messages. |
| `cutscenes_a_zh.tsv`, `cutscenes_b_zh.tsv`, `cutscenes_c_zh.tsv` | Chinese cutscene text lines (610 entries). |
| `source/` | English source TSVs for comparison/reference. |
| `extra_translations.tsv` | Manual additions/overrides used when building the runtime dictionary. |
| `GLOSSARY.md` | Terminology and proper-noun choices. |

The runtime dictionary is the file actually read by the game at
`Resources/zh/translations.tsv`.  To adjust existing text without adding new
characters, edit that file directly:

```text
E<TAB>English source<TAB>中文
P<TAB>English format string with %s/%d<TAB>中文 format string
```

Pattern entries (`P`) are used for strings formatted by the game (for example
`Press new button for %s...` and `Purchase '%s' for %d?...`).  The Chinese template
may reorder `%s`/`%d`; the runtime substitutes placeholders by type.

If a changed or new string introduces characters that are not in the current
extended fonts, rebuild the fonts with `../tools/build_fonts.py` (requires the
original game fonts and the BDFs in `../fonts/`).  The current 1,436 non-ASCII glyph
range covers all text in this version.
