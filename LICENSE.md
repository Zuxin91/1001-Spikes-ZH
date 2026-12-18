# License / 许可说明

This repository is a fan-made Simplified Chinese localization for the Steam
version of **1001 Spikes**.  It is not affiliated with, sponsored by, or endorsed
by Nicalis, Inc. or any of its affiliates.

## 1. Original game and overlay assets

**1001 Spikes** and all of its original content — including the game executable,
`steam_api.dll`, text, graphics, music, levels, original fonts, and all related
assets — are copyright © Nicalis, Inc. and its licensors.  All rights are reserved
by their respective owners.

This repository does **not** include `1001 Spikes.exe` or `steam_api.dll`.  The
files under `overlay/` are modified game assets (fonts, `textlines.ctf` cutscene
text, and selected `.lvl` files) provided only so that owners of a legitimate copy
of the game can apply this localization locally.  They are not licensed for
redistribution or any other use, and they are excluded from the MIT license below.
The original game text in `source/translations/source/` is likewise excluded.

You must own a legitimate copy of 1001 Spikes to use these files.  If you do not
own the game, do not use this repository.

## 2. Chinese translation text

The Chinese translation text (for example the files named `*_zh.tsv` and the
runtime `translations.tsv`) is a derivative work based on the game's original
text.  It is provided for personal, non-commercial use together with a legitimately
owned copy of the game.  If you reuse or redistribute it, please credit this
project and respect the rights of the original game's authors.

## 3. Source code and build scripts (MIT License)

The original source code in `source/engine/` (including `zh_hook.c`,
`hook_stubs.h`, and `fix_export.py`) and the original build scripts in
`source/tools/` are released under the MIT License:

```text
MIT License

Copyright (c) 2026 1001 Spikes ZH contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

This MIT license does **not** apply to the game assets in `overlay/`, the Chinese
translation text, the game's original source text, the third-party font files in
`source/fonts/`, or the font licenses in `licenses/`.

## 4. Fonts

The extended bitmap fonts use glyphs from:

- **GNU Unifont 16.0.04** — SIL Open Font License 1.1 and GPLv2+ (with the GNU
  Font Embedding Exception).  License files: `licenses/unifont/`.
- **Fusion Pixel Font 8px** — SIL Open Font License 1.1, including third-party
  component licenses.  License files: `licenses/fusion-pixel/`.

The BDF source files in `source/fonts/` remain under their respective font
licenses.  The OFL/GPL terms apply to those font files, not to the MIT-licensed
engine code.

## 5. Documentation and screenshots

`README.md`, `screenshots/`, and the other documentation are provided for
information about this fan localization.  Game imagery in the screenshots remains
copyright Nicalis, Inc. and its licensors.

## 6. No warranty

This project is provided "as is" without warranty of any kind.  Use it at your own
risk.  The authors are not responsible for any loss of data, game files, or
account issues.
