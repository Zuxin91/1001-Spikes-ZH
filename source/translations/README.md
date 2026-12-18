# Translation data

| File | Description |
| --- | --- |
| `translations.tsv` | Runtime dictionary loaded by the game (`E` exact, `P` printf-style pattern). |
| `ui_core_zh.tsv` | Chinese UI core strings (menus, prompts, system text). |
| `ui_content_zh.tsv` | Chinese content strings (items, music, characters, descriptions). |
| `ui_levels_zh.tsv` | Chinese level names, endings and tutorial messages. |
| `cutscenes_a_zh.tsv`, `cutscenes_b_zh.tsv`, `cutscenes_c_zh.tsv` | Chinese cutscene text lines (610 entries). |
| `source/` | English source TSVs for comparison/reference. |
| `extra_translations.tsv` | Manual additions/overrides used when building the runtime dictionary. v1.2 adds UI strings found by scanning the executable (file-select/character-select prompts, results/ending labels, item pickup messages, cutscene-title aliases) and word-level character-name pieces. |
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
original game fonts and the BDFs in `../fonts/`).  The current 1,440 non-ASCII glyph
range covers all text in this version.

## Character card names

The file-select / character-select card splits a character name at spaces and
draws each word separately (for example `Aban Hawkins` becomes `Aban` and
`Hawkins`).  The full-name entries are still used by other screens, but the
runtime dictionary must also contain each word; those extra entries live in
`extra_translations.tsv`.  The all-caps look of the card comes from the game's
small-caps button font, not from the source string.  If you add or change a
character name, add both its full form and every space-separated word.
