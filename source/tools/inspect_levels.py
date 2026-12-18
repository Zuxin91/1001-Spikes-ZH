import glob, re, collections, os

keys = collections.Counter()
examples = {}
for f in glob.glob('Resources/levels/*.lvl'):
    s = open(f, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'([A-Za-z_][A-Za-z0-9_]*)\s*=\s*"', s):
        k = m.group(1)
        keys[k] += 1
        if k not in examples:
            rest = s[m.end():m.end()+80].split('"')[0]
            examples[k] = rest
print(keys)
for k, v in examples.items():
    print(k, '=>', v)
