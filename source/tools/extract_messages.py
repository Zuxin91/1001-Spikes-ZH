import glob, re, os

msgs = []
for f in sorted(glob.glob('Resources/levels/*.lvl')):
    s = open(f, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'Message\s*=\s*\{(.*?)\};', s, re.S):
        block = m.group(1)
        for q in re.findall(r'"((?:[^"\\]|\\.)*)"', block, re.S):
            msgs.append((os.path.basename(f), q))
    # other likely player-facing quoted text fields
    for key in ('Text', 'Dialog', 'DialogText', 'SignText', 'Hint'):
        for m in re.finditer(rf'\b{key}\s*=\s*"((?:[^"\\]|\\.)*)"', s, re.S):
            msgs.append((os.path.basename(f), key + ': ' + m.group(1)))
print('total messages', len(msgs))
for f, q in msgs:
    print(f, '|', q)
