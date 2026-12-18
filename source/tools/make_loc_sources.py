import json, csv, os
src = json.load(open('_tools/cutscene_source.json', encoding='utf-8'))

groups = {
    'a': lambda c: c.startswith('aban ') or c.startswith('antarctic '),
    'b': lambda c: (c.startswith('purchase ') or c.startswith('tower ') or c.startswith('golden vase ')
                    or c.startswith('curly ') or c.startswith('el testigo ') or c.startswith('nyx ')
                    or c.startswith('commander ')),
    'c': lambda c: (c.startswith('jim ') or c.startswith('sugimoto ') or c.startswith('thompson ')
                    or c.startswith('tina ') or c.startswith('zombie ') or c.startswith('credits roll')),
}
os.makedirs('_loc/source', exist_ok=True)
os.makedirs('_loc/out', exist_ok=True)
counts = {}
for g, fn in groups.items():
    rows = [r for r in src if fn(r['cutscene'])]
    counts[g] = len(rows)
    with open(f'_loc/source/cutscenes_{g}.tsv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['id', 'cutscene', 'english', 'chinese'])
        for r in rows:
            w.writerow([r['id'], r['cutscene'], r['text'], ''])
    with open(f'_loc/source/cutscenes_{g}.md', 'w', encoding='utf-8') as f:
        last = None
        for r in rows:
            if r['cutscene'] != last:
                f.write('\n## ' + r['cutscene'] + '\n\n')
                last = r['cutscene']
            f.write(f"{r['id']}: {r['text']}\n\n")
print(counts)
