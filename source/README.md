# Source overview

The compiled overlay is in [`../overlay/`](../overlay/); this directory contains the
matching source and translation data for review and maintenance:

- [`engine/`](engine/) — C source for the `dinput8.dll` proxy/hook engine and build instructions.
- [`tools/`](tools/) — Python scripts used to build fonts, the runtime dictionary, cutscenes and level messages.
- [`translations/`](translations/) — runtime translation table, Chinese TSVs, English source TSVs, and glossary.
- [`fonts/`](fonts/) — GNU Unifont and Fusion Pixel BDF sources for the CJK glyphs.

## Rebuilding the patch

The final DLL and assets were built in the development workspace.  A full rebuild
requires:

1. The original Steam game files (the original five fonts, all `textlines.ctf`
   cutscenes, and the selected `.lvl` files) for the asset-generation scripts.
   They are not redistributed here.
2. Python 3 with the packages in [`tools/requirements.txt`](tools/requirements.txt).
3. 32-bit TCC for `dinput8.dll`.

The compiled overlay is the authoritative deliverable; the scripts are provided so
the localization can be maintained and improved.

## Licensing

- Engine source and build scripts: MIT, see [`../LICENSE.md`](../LICENSE.md).
- Fonts: their own OFL/GPL licenses, see [`../licenses/`](../licenses/).
- Game text, levels, graphics and the modified overlay game assets: copyright
  Nicalis, Inc. and its licensors; provided for use with a legitimately owned copy
  of 1001 Spikes.
