"""Pre-wrap Chinese cutscene text for the engine's ASCII-oriented word wrapper.

The engine wraps at BoxWidth using a 256-byte word buffer and can split a long
UTF-8 line by individual bytes.  Insert explicit literal "\\n" breaks at safe
character boundaries so its wrapper never has to hard-break our text.
"""
import re

# ASCII advance widths from the original Normal16 font (16x16, spacing 1).
def load_ascii_widths(path='_loc/backup/fonts/normal16.fnt'):
    d = open(path, 'rb').read()
    cw, ch, cols, rows, sp = d[:5]
    widths = {}
    for b in range(0x20, 0x80):
        i = b - 0x20
        left, right = d[5 + 2 * i], d[5 + 2 * i + 1]
        widths[b] = right - left + 1 + sp
    return widths

ASCII = load_ascii_widths()
CJK_W = 17

# Full-width closing/opening punctuation that should not be orphaned.
CLOSING = set('，。！？：；、）》】」』”’…—')
OPENING = set('（《【「『“‘')

TAG_RE = re.compile(r'<[^>]*>')
# Token kinds: 'tag', 'space', 'word', 'cjk', 'nl'
def tokenize(s):
    toks = []
    i = 0
    n = len(s)
    while i < n:
        if s.startswith('\\n', i):
            toks.append(('nl', '\\n', 0))
            i += 2
            continue
        c = s[i]
        if c == '<':
            m = TAG_RE.match(s, i)
            if m:
                tag = m.group(0)
                kind = 'open_tag' if (tag.startswith('<color') or tag in ('<color=-1>',)) and not tag.startswith('</') else 'close_tag'
                # any other tag treated as close-ish; width 0
                toks.append(('tag', tag, 0, kind))
                i = m.end()
                continue
        if c == ' ':
            toks.append(('space', ' ', ASCII[0x20]))
            i += 1
            continue
        if c == '\t':
            toks.append(('space', ' ', ASCII[0x20]))
            i += 1
            continue
        if ord(c) < 0x80:
            # ASCII run (letters/digits/punctuation) treated as one unbreakable word
            j = i
            while j < n and ord(s[j]) < 0x80 and s[j] not in ' \t' and not s.startswith('\\n', j):
                if s[j] == '<' and TAG_RE.match(s, j):
                    break
                j += 1
            word = s[i:j]
            w = sum(ASCII.get(ord(ch), ASCII[0x20]) for ch in word)
            toks.append(('word', word, w))
            i = j
            continue
        # non-ASCII character (CJK/full-width punctuation etc.)
        toks.append(('cjk', c, CJK_W))
        i += 1
    return toks

def wrap_text(text, box_width, max_bytes=240, margin=4):
    """Return text with literal \\n breaks inserted so each line fits."""
    limit = max(8, box_width - margin)
    toks = tokenize(text)
    lines = []
    cur = []       # list of tokens (kind, text, width[, tagkind])
    cur_w = 0
    cur_bytes = 0
    last_was_nl = False

    def finalize(force_empty=False):
        nonlocal cur, cur_w, cur_bytes
        # Drop trailing spaces from the line, then move trailing opening tags
        # to the next line so color tags stay attached to the text they
        # introduce.  Repeat because a space may be exposed by moving tags.
        moved = []
        while True:
            while cur and cur[-1][0] == 'space':
                cur.pop()
            if cur and cur[-1][0] == 'tag' and len(cur[-1]) > 3 and cur[-1][3] == 'open_tag':
                moved.insert(0, cur.pop())
            else:
                break
        line = ''.join(t[1] for t in cur)
        if line or force_empty:
            lines.append(line)
        cur = moved
        cur_w = 0
        cur_bytes = 0

    for tok in toks:
        kind = tok[0]
        if kind == 'nl':
            finalize(force_empty=True)
            last_was_nl = True
            continue
        if kind == 'tag':
            cur.append(tok)
            cur_bytes += len(tok[1].encode('utf-8'))
            last_was_nl = False
            continue
        if kind == 'space':
            last_was_nl = False
            if not cur:
                continue
            if cur_w + tok[2] > limit or cur_bytes + 1 > max_bytes:
                finalize()
                continue
            cur.append(tok)
            cur_w += tok[2]
            cur_bytes += 1
            continue
        # word or cjk
        last_was_nl = False
        w = tok[2]
        tbytes = len(tok[1].encode('utf-8'))
        if cur_w + w > limit or cur_bytes + tbytes > max_bytes:
            if not cur:
                # Single token too wide: split an ASCII word into characters.
                # A CJK character is only 17px and always fits.
                if kind == 'word' and len(tok[1]) > 1:
                    for ch in tok[1]:
                        cw = ASCII.get(ord(ch), ASCII[0x20])
                        cb = len(ch.encode('utf-8'))
                        if cur_w + cw > limit or cur_bytes + cb > max_bytes:
                            finalize()
                        cur.append(('word', ch, cw))
                        cur_w += cw
                        cur_bytes += cb
                    continue
            else:
                finalize()
        cur.append(tok)
        cur_w += w
        cur_bytes += tbytes
    # Assemble the last line.  Preserve a trailing explicit line break.
    moved = []
    while True:
        while cur and cur[-1][0] == 'space':
            cur.pop()
        if cur and cur[-1][0] == 'tag' and len(cur[-1]) > 3 and cur[-1][3] == 'open_tag':
            moved.insert(0, cur.pop())
        else:
            break
    line = ''.join(t[1] for t in cur)
    if line:
        lines.append(line)
    if moved:
        lines.append(''.join(t[1] for t in moved))
    elif last_was_nl:
        # The text ended with an explicit newline: represent the empty line
        # after it.
        lines.append('')
    return '\\n'.join(lines)

def line_widths(wrapped):
    """Return maximum pixel width of each pre-wrapped line (ignoring tags)."""
    out = []
    for part in wrapped.split('\\n'):
        # strip tags, sum visible glyph widths
        plain = TAG_RE.sub('', part)
        w = 0
        for c in plain:
            if ord(c) < 0x80:
                w += ASCII.get(ord(c), ASCII[0x20])
            else:
                w += CJK_W
        out.append(w)
    return out

if __name__ == '__main__':
    import csv, glob, re
    # Test with all translations and BoxWidths read from backups.
    # Build id -> boxwidth by reading backups in the same order as source json.
    import json
    src = json.load(open('_tools/cutscene_source.json', encoding='utf-8'))
    # parse backup files to get BoxWidths by order
    bw = {}
    by_file = {}
    for item in src:
        by_file.setdefault(item['file'], []).append(item)
    for rel, items in by_file.items():
        raw = open('_loc/backup/cutscenes/' + rel, 'rb').read().decode('utf-8')
        idx = 0
        for line in raw.splitlines():
            if line.startswith('Text='):
                m = re.search(r';BoxWidth=(\d+);', line)
                bw[items[idx]['id']] = int(m.group(1))
                idx += 1
    zh = {}
    for fn in glob.glob('_loc/out/cutscenes_*_zh.tsv'):
        for row in csv.reader(open(fn, encoding='utf-8'), delimiter='\t'):
            if len(row) >= 4 and row[0] != 'id':
                zh[int(row[0])] = row[3]
    worst = []
    bad = 0
    for i, text in zh.items():
        w = wrap_text(text, bw[i])
        ws = line_widths(w)
        if ws and max(ws) > bw[i] - 2:
            bad += 1
        worst.append((max(ws) - bw[i], i, bw[i], max(ws), len(w.encode('utf-8')), len(w.split('\\n'))))
    worst.sort(reverse=True)
    print('lines over limit:', bad, 'max lines:', max(x[5] for x in worst))
    for x in worst[:10]:
        print(x)
