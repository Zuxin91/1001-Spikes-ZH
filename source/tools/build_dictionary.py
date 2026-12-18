import csv, glob, os, sys, collections

OUT_FILES = ['_loc/out/ui_core_zh.tsv', '_loc/out/ui_content_zh.tsv', '_loc/out/ui_levels_zh.tsv']

pairs = {}
conflicts = []
sources = collections.defaultdict(list)

for fn in OUT_FILES:
    if not os.path.exists(fn):
        print('WARNING missing', fn)
        continue
    with open(fn, encoding='utf-8', newline='') as f:
        reader = csv.reader(f, delimiter='\t')
        header = next(reader)
        # locate columns
        low = [h.lower() for h in header]
        if 'english' in low and 'chinese' in low:
            ie, ic = low.index('english'), low.index('chinese')
        else:
            # cutscene files: id, cutscene, english, chinese
            ie, ic = 2, 3
        for row in reader:
            if len(row) <= max(ie, ic):
                continue
            en, zh = row[ie], row[ic]
            if not en.strip() or not zh.strip():
                continue
            sources[en].append((fn, zh))
            if en in pairs and pairs[en] != zh:
                conflicts.append((en, pairs[en], zh, fn))
            else:
                pairs[en] = zh

# Manual additions / overrides.
extra = {}
if os.path.exists('_loc/extra_translations.tsv'):
    for line in open('_loc/extra_translations.tsv', encoding='utf-8'):
        line = line.rstrip('\n').rstrip('\r')
        if not line or line.startswith('#'):
            continue
        parts = line.split('\t')
        if len(parts) != 2:
            print('BAD extra line', repr(line))
            continue
        en, zh = parts
        extra[en] = zh
for en, zh in extra.items():
    if en in pairs and pairs[en] != zh:
        print('OVERRIDE', repr(en), repr(pairs[en]), '->', repr(zh))
    pairs[en] = zh

# Normalize trailing whitespace variants for exact keys.
# Some engine strings carry trailing spaces (e.g. 'Rush Into The Ruin ').
exact = {}
for en, zh in pairs.items():
    if '%s' in en or '%d' in en:
        continue
    exact[en] = zh
    if en.strip() != en and en.strip() not in exact:
        exact[en.strip()] = zh

patterns = {}
for en, zh in pairs.items():
    if '%s' in en or '%d' in en:
        patterns[en] = zh

# Add key labels? Leave untranslated; engine falls back to English.
# Write file. Escape literal tabs/newlines just in case (should be none).
out = ['type\tenglish\tchinese']
for en, zh in sorted(exact.items()):
    out.append('E\t' + en + '\t' + zh)
for en, zh in sorted(patterns.items()):
    out.append('P\t' + en + '\t' + zh)
os.makedirs('_loc/assets', exist_ok=True)
open('_loc/assets/translations.tsv', 'w', encoding='utf-8', newline='').write('\n'.join(out) + '\n')
print('exact', len(exact), 'patterns', len(patterns), 'total outputs', len(pairs), 'conflicts', len(conflicts))
for c in conflicts[:20]:
    print('CONFLICT', repr(c[0]), '|', repr(c[1]), '|', repr(c[2]), '|', c[3])
print('patterns:')
for en in patterns:
    print('  ', repr(en))
# Validate that no field contains a real tab/newline
for en, zh in list(exact.items()) + list(patterns.items()):
    if '\t' in en or '\t' in zh or '\n' in en or '\n' in zh or '\r' in en or '\r' in zh:
        print('BAD FIELD', repr(en), repr(zh))
