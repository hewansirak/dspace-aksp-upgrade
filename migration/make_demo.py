"""Picks about 100 varied, already cleaned records from saf/au as removable sample data in saf/demo."""
import os, random, re, shutil, collections
import xml.etree.ElementTree as E
random.seed(7)
P, O = 'saf/au', 'saf/demo'
R = []
for d in sorted(os.listdir(P)):
    v = collections.defaultdict(list)
    for f in ('dublin_core.xml', 'metadata_aksp.xml'):
        for e in E.parse(f'{P}/{d}/{f}').getroot(): v[f"{e.get('element')}.{e.get('qualifier')}"].append(e.text)
    n = [l.split('\t')[0] for l in open(f'{P}/{d}/contents', encoding='utf8').read().splitlines()]
    R.append({'d': d, 'c': open(f'{P}/{d}/collections').read().split()[0], 'v': v, 'f': n, 's': sum(os.path.getsize(f'{P}/{d}/{x}') for x in n)})
random.shuffle(R)
R.sort(key=lambda r: not r['f'])                     # records with files first
pick, seen = [], collections.Counter()
def take(r):
    if r not in pick and r['s'] < 12e6: pick.append(r); return True
# every collection (up to 2), then every country, type and language at least once
for r in R:
    if seen[r['c']] < 2 and take(r): seen[r['c']] += 1
for key in ('coverage.spatial', 'type.none', 'language.none', 'subject.none'):
    for r in R:
        new = [x for x in r['v'][key] if not any(x in p['v'][key] for p in pick)]
        if new and len(r['v'][key]) < 6 and len(pick) < 125: take(r)
if os.path.exists(O): shutil.rmtree(O)
for i, r in enumerate(pick, 1):
    t = f'{O}/item_{i:03}'; os.makedirs(t)
    for f in os.listdir(f"{P}/{r['d']}"): os.link(f"{P}/{r['d']}/{f}", f'{t}/{f}')
    # own copy of this file, so the marker does not end up in saf/au
    x = open(f'{t}/metadata_aksp.xml', encoding='utf8').read(); os.unlink(f'{t}/metadata_aksp.xml')
    open(f'{t}/metadata_aksp.xml', 'w', encoding='utf8', newline='\n').write(re.sub(r'(element="source" qualifier="name">)[^<]*', r'\1SAMPLE DATA', x))
for k in ('coverage.spatial', 'type.none', 'language.none', 'subject.none'): print(k, len({x for p in pick for x in p['v'][k]}))
print(len(pick), 'records', sum(bool(p['f']) for p in pick), 'with files', round(sum(p['s'] for p in pick) / 1e6), 'MB', len({p['c'] for p in pick}), 'collections')
