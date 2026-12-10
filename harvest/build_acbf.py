"""ACBF, full run: every record in the ACBF eLibrary feed (fetched by fetch_round4.py acbf), including work by the African
think tanks of the ACBF network that ACBF publishes in its eLibrary (their own publisher is kept). Records already in AKSP
are skipped. Subjects come automatically from the AKSP subject list. Writes migration/saf/harvest-acbf. Run with run_acbf.sh."""
import csv, json, os, re
import build_sample as bs
import build_more as bm
import build_round4 as r4
from build_sample import P, LEFT

B = bs.B
bs.RAW = r4.RAW = B + 'work/harvest-r4/raw/'
OUT = B + 'reports/harvest-acbf/'
bm.SAF = B + 'migration/saf/harvest-acbf/'
r4.OWN = re.compile(r'.')                                         # keep network publications too

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    r4.acbf()
    real = [x for x in json.load(open(B + 'work/harvest-iss/raw/aksp-items.txt', encoding='utf8')) if ['aksp.source.name', 'SAMPLE DATA'] not in x['md']]
    ref = [bs.oldcard(x['md'], x['handle'], 'AKSP record') for x in real]
    ref += [bs.oldcard(x['md'], x['handle'], 'old AU record') for x in map(json.loads, open(B + 'migration/au.jsonl', encoding='utf8'))]
    print('candidates', len(P['ACBF']), flush=True)
    kept, dups, bad = [], [], []
    for i, r in enumerate(P['ACBF']):
        c = bs.card(r)
        hit = next(((w[1:], o) for o in kept + ref for w in [bs.why(c, o)] if w[:1] == '='), None)
        if hit: dups.append((r, *hit)); continue
        if not r['subjects']: LEFT.append(('ACBF', r['source_id'], r['title'], 'no AKSP subject found')); continue
        if not bs.check(c): bad.append(c); continue
        for k in ('link', 'pdf'): r[k] = c[k]
        kept.append(c)
        if i % 50 == 0: print(i, 'kept', len(kept), flush=True)
    bm.saf(kept)
    J = lambda v: ' | '.join(v) if isinstance(v, list) else v
    cols = ['title', 'type', 'date', 'lang', 'publisher', 'subjects', 'countries', 'regions', 'authors', 'link', 'pdf']
    with open(OUT + 'kept.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(cols); w.writerows([[J(r[k]) for k in cols] for r in kept])
    with open(OUT + 'left-out.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['source', 'id', 'title', 'reason'])
        w.writerows(LEFT + [('ACBF', r['source_id'], r['title'], 'copy of ' + o['source'] + ' ' + str(o['source_id'])) for r, _, o in dups]
                    + [('ACBF', r['source_id'], r['title'], f"link failed: {r.get('_bad')} {r.get('_s')}") for r in bad])
    print('kept', len(kept), 'duplicates', len(dups), 'bad links', len(bad), 'left out', len(LEFT))
