"""Minimal BDF bitmap font parser."""
import re


class Glyph:
    __slots__ = ('cp', 'w', 'h', 'xoff', 'yoff', 'rows')

    def __init__(self, cp, w, h, xoff, yoff, rows):
        self.cp = cp
        self.w = w
        self.h = h
        self.xoff = xoff
        self.yoff = yoff
        self.rows = rows  # list of ints, top row first, width bits in low bits


def parse_bdf(path):
    text = open(path, encoding='utf-8', errors='replace').read()
    meta = {}
    for key in ('FONTBOUNDINGBOX', 'FONT_ASCENT', 'FONT_DESCENT', 'FONT '):
        m = re.search(r'^' + re.escape(key) + r'(.+)$', text, re.M)
        if m:
            meta[key.strip()] = m.group(1).strip()
    glyphs = {}
    for m in re.finditer(r'STARTCHAR[^\n]*\n(.*?)ENDCHAR', text, re.S):
        body = m.group(1)
        enc = re.search(r'^ENCODING\s+(-?\d+)', body, re.M)
        bbx = re.search(r'^BBX\s+(\d+)\s+(\d+)\s+(-?\d+)\s+(-?\d+)', body, re.M)
        bm = re.search(r'^BITMAP\s*\n(.*)', body, re.S | re.M)
        if not enc or not bbx or not bm:
            continue
        cp = int(enc.group(1))
        if cp < 0:
            continue
        w, h, xoff, yoff = map(int, bbx.groups())
        data = []
        for line in bm.group(1).splitlines():
            line = line.strip()
            if not line or line == 'ENDCHAR':
                break
            try:
                data.append(int(line, 16))
            except ValueError:
                break
        if len(data) < h:
            data += [0] * (h - len(data))
        glyphs[cp] = Glyph(cp, w, h, xoff, yoff, data[:h])
    meta['glyphs'] = glyphs
    return meta


def glyph_to_rows(glyph, cell_w, cell_h, baseline_from_top):
    """Place a BDF glyph into a cell. baseline_from_top is number of rows below the
    baseline within the cell. Returns list of row bitmasks for the cell (top first)."""
    out = [0] * cell_h
    # BDF bitmap row 0 is top. Glyph's BDF baseline-relative top = yoff + h - 1.
    # In cell coordinates (row 0 top), baseline row = baseline_from_top.
    # A BDF y coordinate maps to cell row = baseline_from_top - y.
    for i in range(glyph.h):
        y = glyph.yoff + glyph.h - 1 - i
        row = baseline_from_top - y
        if 0 <= row < cell_h:
            out[row] |= glyph.rows[i] << glyph.xoff
    return out
