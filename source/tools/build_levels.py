import csv, glob, os, re, shutil, sys

# Build the English -> Chinese map for tutorial/NPC messages.
with open('_loc/source/ui_levels.tsv', encoding='utf-8', newline='') as f:
    src_rows = list(csv.reader(f, delimiter='\t'))
with open('_loc/out/ui_levels_zh.tsv', encoding='utf-8', newline='') as f:
    out_rows = list(csv.reader(f, delimiter='\t'))
msg_map = {}
for srow, orow in zip(src_rows, out_rows):
    if len(srow) >= 5 and srow[1] == 'tutorial' and len(orow) >= 4:
        msg_map[srow[2].encode('utf-8')] = orow[3].encode('utf-8')
print('tutorial message translations:', len(msg_map))

os.makedirs('_loc/backup/levels', exist_ok=True)
patched = 0
missing = []
changed_files = []

def has_cjk(raw):
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError:
        return False
    return any('\u4e00' <= c <= '\u9fff' for c in text)

def repl_q(qm):
    global patched
    en = qm.group(1)
    zh = msg_map.get(en)
    if zh is None:
        if not has_cjk(en) and re.search(rb'[A-Za-z]', en):
            missing.append(en.decode('utf-8', 'replace'))
        return qm.group(0)
    patched += 1
    return b'"' + zh + b'"'

def repl_array(m):
    return m.group(1) + re.sub(rb'"((?:[^"\\]|\\.)*)"', repl_q, m.group(2), flags=re.S) + m.group(3)

def repl_scalar(m):
    global patched
    en = m.group(2)
    zh = msg_map.get(en)
    if zh is None:
        if not has_cjk(en) and re.search(rb'[A-Za-z]', en):
            missing.append(en.decode('utf-8', 'replace'))
        return m.group(0)
    patched += 1
    return m.group(1) + zh + m.group(3)

for fn in sorted(glob.glob('Resources/levels/*.lvl')):
    raw = open(fn, 'rb').read()
    new = re.sub(rb'(Message\s*=\s*\{)(.*?)(\};)', repl_array, raw, flags=re.S)
    new = re.sub(rb'(Message\s*=\s*")((?:[^"\\]|\\.)*)("\s*;)', repl_scalar, new, flags=re.S)
    if new != raw:
        bak = os.path.join('_loc', 'backup', 'levels', os.path.basename(fn))
        if not os.path.exists(bak):
            shutil.copy2(fn, bak)
        open(fn, 'wb').write(new)
        changed_files.append(fn)

print('patched messages:', patched, 'changed files:', len(changed_files))
for fn in changed_files:
    print('  changed:', fn)
unique_missing = sorted(set(missing))
print('missing English messages:', len(unique_missing))
for m in unique_missing:
    print('  MISSING:', repr(m))
if unique_missing:
    sys.exit(1)
