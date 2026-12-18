# Build and extraction tools

These scripts are the tools used to build the localization assets.  The compiled
overlay in [`../../overlay/`](../../overlay/) is ready to use; this directory is for
maintenance and for anyone who wants to update the translation or rebuild fonts.

## Dependencies

- Python 3
- Python packages: see [`requirements.txt`](requirements.txt) (`Pillow`, `keystone-engine`, `pefile`, `capstone`).
- 32-bit TCC for rebuilding `dinput8.dll` (see [`../engine/README.md`](../engine/README.md)).
- The original game files (fonts, cutscenes, levels) are required if you rebuild
  the generated assets.  They are not included in this repository.

## Original development layout

The scripts were written for the development workspace layout:

```text
_loc/
  out/                  Chinese translation TSVs
  source/               English source TSVs / notes
  backup/               original game fonts, cutscenes, levels
  assets/fonts/         generated extended fonts
  assets/zh_map.bin     generated glyph map
  assets/translations.tsv
_tools/
  fonts/unifont16.bdf
  fonts/fusion8/fusion-pixel-8px-monospaced-zh_hans.bdf
Resources/               the original game resources
```

The repository keeps the translation data in `source/translations/` and the font
sources in `source/fonts/`.  To rebuild, recreate the `_loc`/`_tools` layout (or
adjust the paths at the top of the scripts) and point the scripts at your own copy
of the original game.

## Scripts

| Script | Purpose |
| --- | --- |
| `build_dictionary.py` | Build the runtime `translations.tsv` from the UI translation TSVs. |
| `build_fonts.py` | Build the five extended `.fnt`/`.png` fonts and `zh_map.bin` from the original fonts and the BDF sources. |
| `rebuild_cutscenes.py` | Rebuild the translated `textlines.ctf` files, with BoxWidth pre-wrapping. |
| `build_levels.py` | Patch the tutorial/NPC `Message` strings in the selected `.lvl` files (array and scalar forms; binary-safe). |
| `wrap_text.py` | Pre-wrapping helper used by `rebuild_cutscenes.py`; includes a `UTF-8`/`BoxWidth` safety check. |
| `bdf.py` | Minimal BDF glyph parser used by `build_fonts.py`. |
| `gen_hook_header.py` | Generate `../engine/hook_stubs.h` from the assembly stubs. |
| `gen_hooks.py`, `gen_glyph_stubs.py` | Earlier helper scripts for stub generation. |
| `make_ui_sources.py` | Extract/assemble UI strings from the game's executable and known UI tables, including array- and scalar-form level `Message` strings. |
| `make_loc_sources.py` | Extract cutscene text lines into source TSVs. |
| `extract_messages.py`, `inspect_levels.py` | Level-message analysis helpers. |

Some analysis scripts expect an unpacked copy of the game executable and were used
during development; they are included for reference and are not required to apply
the patch.  No unpacked game executable is distributed in this repository.
