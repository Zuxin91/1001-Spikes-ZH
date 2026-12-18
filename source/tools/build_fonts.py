"""Build CJK-extended bitmap fonts for 1001 Spikes.

Usage: python build_fonts.py [--out DIR]
Reads all `_loc/out/*.tsv` translations to determine the needed character set.
"""
import sys, os, glob, csv, struct, json
sys.path.insert(0, '_tools')
sys.path.insert(0, '_tools/pylibs')
from PIL import Image
import bdf

OUT = '_loc/assets/fonts'
os.makedirs(OUT, exist_ok=True)

# ---- collect characters ----
chars = set()
for fn in glob.glob('_loc/out/*.tsv'):
    with open(fn, encoding='utf-8') as f:
        for row in csv.reader(f, delimiter='\t'):
            if len(row) >= 4:
                chars.update(row[3])
# Also include all characters from any raw Chinese source files / dictionary that may not be in out yet.
for fn in glob.glob('_loc/out/*.md'):
    chars.update(open(fn, encoding='utf-8').read())
for fn in ['_loc/extra_translations.tsv']:
    if os.path.exists(fn):
        for line in open(fn, encoding='utf-8'):
            parts = line.rstrip('\n').split('\t')
            if len(parts) == 2:
                chars.update(parts[1])
# Common punctuation that may appear in future edits.
chars.update('，。！？：；、“”‘’（）《》【】—…·～￥×＋－％')
non_ascii = sorted(cp for cp in chars if ord(cp) >= 0x80)
print('unique non-ASCII chars:', len(non_ascii))
print('sample:', ''.join(non_ascii[:80]))

# ---- BDF fonts ----
unifont = bdf.parse_bdf('_tools/fonts/unifont16.bdf')
fusion8 = bdf.parse_bdf('_tools/fonts/fusion8/fusion-pixel-8px-monospaced-zh_hans.bdf')
print('unifont glyphs', len(unifont['glyphs']), 'fusion8 glyphs', len(fusion8['glyphs']))

missing = []
for ch in non_ascii:
    cp = ord(ch)
    if cp not in unifont['glyphs'] and cp not in fusion8['glyphs']:
        missing.append((hex(cp), ch))
print('missing in both:', missing)

# glyph ids: 0..95 are ASCII; CJK starts at 96
CJK_START = 96
cp_to_gid = {ord(ch): CJK_START + i for i, ch in enumerate(non_ascii)}
K = len(non_ascii)

# write map
for gid, cp in [(cp, gid) for cp, gid in sorted(cp_to_gid.items())]:
    pass
with open('_loc/assets/zh_map.bin', 'wb') as f:
    f.write(b'ZHM1')
    f.write(struct.pack('<I', K))
    for cp in sorted(cp_to_gid):
        f.write(struct.pack('<IH', cp, cp_to_gid[cp]))
with open('_loc/assets/zh_chars.txt', 'w', encoding='utf-8') as f:
    f.write(''.join(non_ascii))
print('map written, K=', K)

# ---- base font loader ----
def load_old_font(base):
    fnt = open(f'_loc/backup/fonts/{base}.fnt', 'rb').read()
    cell_w, cell_h, cols, rows, spacing = fnt[:5]
    assert cols * rows == 96, (base, cols, rows)
    metrics = [(fnt[5 + 2*i], fnt[5 + 2*i + 1]) for i in range(96)]
    png = Image.open(f'_loc/backup/fonts/{base}.png').convert('RGBA')
    assert png.size == (cell_w * cols, cell_h * rows), (base, png.size, cell_w, cols, cell_h, rows)
    cells = []
    for idx in range(96):
        r, c = divmod(idx, cols)
        cells.append(png.crop((c * cell_w, r * cell_h, (c + 1) * cell_w, (r + 1) * cell_h)))
    return cell_w, cell_h, cols, rows, spacing, metrics, cells

def render_bdf_glyph(glyph, cell_w, cell_h, baseline):
    rows = bdf.glyph_to_rows(glyph, cell_w, cell_h, baseline)
    im = Image.new('RGBA', (cell_w, cell_h), (0, 0, 0, 0))
    px = im.load()
    for y, bits in enumerate(rows):
        for x in range(cell_w):
            if bits & (1 << (cell_w - 1 - x)):
                px[x, y] = (255, 255, 255, 255)
    return im

# Baseline positions within the target cells.
# Fusion 8: FONTBOUNDINGBOX 8 8 0 -1  -> top row is y=6, baseline y=0 is 6 rows below top.
# Unifont 16: FONTBOUNDINGBOX 16 16 0 -2 -> top row is y=13, baseline y=0 is 13 rows below top.
FUSION8_BASELINE = 6
UNIFONT16_BASELINE = 13

def build_font(base, target_cell_w, target_cell_h, target_cols=32):
    old_w, old_h, old_cols, old_rows, spacing, old_metrics, old_cells = load_old_font(base)
    target_rows = (96 + K + target_cols - 1) // target_cols
    assert target_rows <= 255, (base, target_rows)
    glyph_count = target_cols * target_rows
    png = Image.new('RGBA', (target_cols * target_cell_w, target_rows * target_cell_h), (0, 0, 0, 0))
    metrics = []

    # ASCII glyphs 0..95
    for idx in range(96):
        r, c = divmod(idx, target_cols)
        cell = old_cells[idx]
        # preserve pixels, placed at top-left of the target cell
        png.paste(cell, (c * target_cell_w, r * target_cell_h))
        left, right = old_metrics[idx]
        # Old metrics are relative to old cell width. For enlarged cells the left/right
        # positions still refer to the top-left-aligned glyph, so keep them.
        metrics.append((left, right))
    # CJK glyphs
    is_large = target_cell_w == 16
    font_bdf = unifont if is_large else fusion8
    baseline = UNIFONT16_BASELINE if is_large else FUSION8_BASELINE
    for i, ch in enumerate(non_ascii):
        gid = CJK_START + i
        r, c = divmod(gid, target_cols)
        glyph = font_bdf['glyphs'].get(ord(ch))
        if glyph is not None:
            cell = render_bdf_glyph(glyph, target_cell_w, target_cell_h, baseline)
        else:
            # missing glyph: draw a boxed question mark using ASCII '?' cell later? Use blank.
            cell = Image.new('RGBA', (target_cell_w, target_cell_h), (0, 0, 0, 0))
        png.paste(cell, (c * target_cell_w, r * target_cell_h))
        metrics.append((0, target_cell_w - 1))
    # pad metrics to glyph_count
    while len(metrics) < glyph_count:
        metrics.append((0, 0))

    # write fnt
    fnt = bytearray()
    fnt += bytes([target_cell_w, target_cell_h, target_cols, target_rows, spacing])
    for left, right in metrics[:glyph_count]:
        fnt += bytes([left & 0xff, right & 0xff])
    with open(os.path.join(OUT, f'{base}.fnt'), 'wb') as f:
        f.write(fnt)
    png.save(os.path.join(OUT, f'{base}.png'))
    print(f'built {base}: cell {target_cell_w}x{target_cell_h}, cols {target_cols}, rows {target_rows}, image {png.size}, glyphs {glyph_count}')

build_font('normal16', 16, 16)
build_font('normal8', 8, 8)
build_font('skinny8', 8, 8)
build_font('skinny7', 8, 8)
build_font('normal6', 8, 8)
