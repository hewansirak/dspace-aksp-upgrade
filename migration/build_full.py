"""Writes the import package for all AU records (DSpace reads it from /saf/au) and three reports in D:/AKSP/reports."""
import csv, json, os, shutil, sys
from mapping import *
from dedupe import dedupe
from make_sample import write
sys.stdout.reconfigure(encoding='utf8')
recs = [convert(json.loads(l), '2026-12-02') for l in open('au.jsonl', encoding='utf8')]
out = [r for r in recs if get(r, 'dc.title')[0].strip() == '1' or re.search(r'\(template\)', get(r, 'dc.title')[0], re.I)]
recs = [r for r in recs if r not in out]
kept, removed, unsure = dedupe(recs)
share_between_languages(kept)
kept.sort(key=lambda r: int(r['handle'].split('/')[1]))
U = 'https://akb.au.int/handle/'
T = lambda r: get(r, 'dc.title')[0]
L = lambda r: ', '.join(get(r, 'dc.language'))
N = lambda r: (get(r, 'aksp.document.number') or [''])[0]
os.makedirs('../reports', exist_ok=True)


def report(name, head, rows):
    with open(f'../reports/{name}', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(head); w.writerows(rows)


report('1-duplicates-removed.csv', ['removed', 'kept instead', 'title', 'language', 'number removed', 'number kept'], [(U + a['handle'], U + b['handle'], T(a), L(a), N(a), N(b)) for a, b in removed])
report('2-look-alikes-both-kept.csv', ['record', 'looks like', 'differs in', 'title', 'other title'], [(U + a['handle'], U + b['handle'], c, T(a), T(b)) for a, b, c in unsure])
report('3-left-out.csv', ['record', 'title', 'reason'], [(U + r['handle'], T(r), 'template or empty record') for r in out])
d = 'saf/au'
if os.path.exists(d): shutil.rmtree(d)
for i, r in enumerate(kept, 1): write(r, f'{d}/item_{i:04}')
json.dump({'records': len(kept), 'files': sum(len(r['files']) for r in kept), 'removed': len(removed), 'left_out': len(out)}, open('saf/au-expected.json', 'w'))
print(open('saf/au-expected.json').read(), round(sum(f['size'] for r in kept for f in r['files']) / 1e6), 'MB')
assert len(kept) + len(removed) + len(out) == 9119
