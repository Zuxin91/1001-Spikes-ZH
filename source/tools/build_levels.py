import csv, glob, os, re, shutil

msg_map = {}
with open('_loc/source/ui_levels.tsv', encoding='utf-8', newline='') as f:
    src_rows = list(csv.reader(f, delimiter='\t'))
with open('_loc/out/ui_levels_zh.tsv', encoding='utf-8', newline='') as f:
    out_rows = list(csv.reader(f, delimiter='\t'))
for srow, orow in zip(src_rows, out_rows):
    if len(srow) >= 5 and srow[1] == 'tutorial':
        msg_map[srow[2].encode('utf-8')] = orow[3].encode('utf-8')
print('tutorial message translations:', len(msg_map))

os.makedirs('_loc/backup/levels', exist_ok=True)
patched = 0
missing = []

def repl_q(qm):
    global patched
    en = qm.group(1)
    zh = msg_map.get(en)
    if zh is None:
        missing.append(en)
        return qm.group(0)
    patched += 1
    return b'"' + zh + b'"'

def repl_block(m):
    return m.group(1) + re.sub(rb'"((?:[^"\\]|\\.)*)"', repl_q, m.group(2), flags=re.S) + m.group(3)

for fn in sorted(glob.glob('Resources/levels/*.lvl')):
    raw = open(fn, 'rb').read()
    new = re.sub(rb'(Message\s*=\s*\{)(.*?)(\};)', repl_block, raw, flags=re.S)
    if new != raw:
        bak = os.path.join('_loc', 'backup', 'levels', os.path.basename(fn))
        if not os.path.exists(bak):
            shutil.copy2(fn, bak)
        open(fn, 'wb').write(new)
print('patched level messages:', patched, 'missing:', missing[:5], 'count', len(missing))
