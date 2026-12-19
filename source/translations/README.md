# Translation data

| File | Description |
| --- | --- |
| `translations.tsv` | Runtime dictionary loaded by the game (`E` exact, `P` printf-style pattern). |
| `ui_core_zh.tsv` | Chinese UI core strings (menus, prompts, system text). |
| `ui_content_zh.tsv` | Chinese content strings (items, music, characters, descriptions). |
| `ui_levels_zh.tsv` | Chinese level names, endings and tutorial messages. |
| `cutscenes_a_zh.tsv`, `cutscenes_b_zh.tsv`, `cutscenes_c_zh.tsv` | Chinese cutscene text lines (610 entries). |
| `source/` | English source TSVs for comparison/reference. |
| `extra_translations.tsv` | Manual additions/overrides used when building the runtime dictionary. v1.2 adds UI strings found by scanning the executable (file-select/character-select prompts, results/ending labels, item pickup messages, cutscene-title aliases) and word-level character-name pieces. v1.3 adds line-level entries for strings that the engine splits on literal `\n`. v1.4 adds the `You Gatta Golden Flower!` pickup popup and the Cutscene Theatre `Credits` title. |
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

## Multi-line messages

The engine's notification / message boxes parse the literal two-character
sequence `\n` and split the text into separate lines before calling the hooked
text-draw and width functions.  The runtime dictionary therefore needs an
entry for each non-empty line in addition to the full multi-line string.
`extra_translations.tsv` contains those line-level entries (derived from the
53 newline-bearing entries in the dictionary).  If you add or change a
multi-line message, keep both the full entry for other callers and the
line-level entries for the text boxes.  The `You Gatta Lost Artifact!` /
`[The Key of ...]` popups, `Jim's Keepsake` pickup messages, confirm prompts
and the ending text all use this path.

## Dynamic cutscene text

Some ending messages never exist in a `.ctf` file.  The game formats them at
runtime (for example `Having failed to complete all the trials inside the
Ukampa temple, %s was never heard from again...`) and passes them to the
cutscene engine as a `Text=...;BoxWidth=...;` command.  The engine wraps the
payload before drawing it, so the runtime dictionary's full-sentence patterns
would otherwise be split before they can match.  The engine hook translates
the `Text=` payload at the cutscene-command parser, before wrapping; keep the
full English patterns in `translations.tsv` for those messages.
