import csv, glob, json, os, re, sys
sys.path.insert(0, '_tools')
import wrap_text

src = json.load(open('_tools/cutscene_source.json', encoding='utf-8'))
by_file = {}
for item in src:
    by_file.setdefault(item['file'], []).append(item)

zh = {}
for fn in glob.glob('_loc/out/cutscenes_*_zh.tsv'):
    for row in csv.reader(open(fn, encoding='utf-8'), delimiter='\t'):
        if len(row) >= 4 and row[0] != 'id':
            zh[int(row[0])] = row[3]

missing = []
patched = 0
for rel, items in by_file.items():
    orig_path = os.path.join('_loc', 'backup', 'cutscenes', rel)
    raw = open(orig_path, 'rb').read().decode('utf-8')
    lines = raw.splitlines(keepends=True)
    idx = 0
    out = []
    for line in lines:
        if line.startswith('Text='):
            item = items[idx]
            idx += 1
            body = line.rstrip('\r\n')
            ending = line[len(body):]
            m = re.match(r'^(Text=)(.*?)(;BoxWidth=(\d+);.*)$', body)
            if not m:
                raise RuntimeError('bad Text line in ' + rel + ': ' + line[:80])
            box_width = int(m.group(4))
            zh_text = zh.get(item['id'])
            if zh_text is None:
                missing.append((item['id'], rel))
                out.append(line)
                continue
            wrapped = wrap_text.wrap_text(zh_text, box_width, max_bytes=240, margin=4)
            out.append(m.group(1) + wrapped + m.group(3) + ending)
            patched += 1
        else:
            out.append(line)
    if idx != len(items):
        raise RuntimeError(f'{rel}: {idx} Text lines, {len(items)} source items')
    open(os.path.join('Resources', 'cutscenes', rel), 'wb').write(''.join(out).encode('utf-8'))
print('patched', patched, 'missing', missing[:5], len(missing))
