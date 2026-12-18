# Font sources

The extended game fonts in `overlay/Resources/images/fonts/` are derived from the
original 1001 Spikes bitmap fonts (for ASCII glyph shapes and metrics) plus the
following open fonts:

- **GNU Unifont 16.0.04** — `unifont16.bdf`
  - Source: <https://unifoundry.com/unifont/>
  - License: SIL Open Font License 1.1 and GPLv2+ with the GNU font embedding exception.
  - License text and notice: [`../../licenses/unifont/`](../../licenses/unifont/).
  - Used for the 16×16 CJK glyphs in `normal16`.
- **Fusion Pixel Font 8px** (Simplified Chinese, monospaced) — `fusion-pixel-8px-monospaced-zh_hans.bdf`
  - Source: <https://github.com/TakWolf/fusion-pixel-font>
  - License: SIL Open Font License 1.1.  The package's own OFL text and the
    third-party component licenses (Boutique Bitmap 7x7, Galmuri, Misaki,
    Miseki Bitmap) are in [`../../licenses/fusion-pixel/`](../../licenses/fusion-pixel/).
  - Used for the 8px CJK glyphs in `normal8`, `skinny8`, `skinny7`, and `normal6`.

The generated `.fnt`/`.png` files are in `overlay/Resources/images/fonts/`.  The
original game's ASCII glyphs were preserved; only the small fonts' cell height was
increased to 8×8 to fit the CJK glyphs.

These BDF files are third-party font software and are **not** covered by the MIT
license that applies to the engine source.  See the respective license files.
