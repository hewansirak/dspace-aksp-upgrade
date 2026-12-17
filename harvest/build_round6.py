"""Sixth round: more NAI (OAI full-text set) and World Bank (documents API) records.
Duplicates are checked against every real AKSP record (fresh export, work/harvest-r6/raw/aksp-items.txt) and the old AU records.
Writes import packages (metadata and links only) to migration/saf/harvest-r6. Run with run_round6.sh in Docker."""
import collections, csv, itertools, json, os
import build_sample as bs
import build_more as bm
from build_sample import P, LEFT

B = bs.B
bs.RAW = RAW = B + 'work/harvest-r6/raw/'
OUT = B + 'reports/harvest-r6/'
bm.SAF = B + 'migration/saf/harvest-r6/'
LIMIT = {'NAI': 70, 'World Bank': 70}


def nai():
    files = sorted(f for f in os.listdir(RAW) if f.startswith('nai-full-'))
    orig = bs.dc
    bs.dc = lambda _: orig(files)
    try: bs.nai()
    finally: bs.dc = orig


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    nai(); bs.worldbank()
    real = [x for x in json.load(open(RAW + 'aksp-items.txt', encoding='utf8')) if ['aksp.source.name', 'SAMPLE DATA'] not in x['md']]
    ref = [bs.oldcard(x['md'], x['handle'], 'AKSP record') for x in real]
    ref += [bs.oldcard(x['md'], x['handle'], 'old AU record') for x in map(json.loads, open(B + 'migration/au.jsonl', encoding='utf8'))]
    print('candidates', {k: len(P[k]) for k in LIMIT}, 'compared with', len(ref), flush=True)
    kept, dups, bad = [], [], []
    for src in LIMIT:
        g = collections.defaultdict(list)
        for r in P[src]: g[(r['type'], (r['countries'] or [''])[0])].append(r)
        pool = [x for row in itertools.zip_longest(*g.values()) for x in row if x]      # spread over types and countries
        n = 0
        for r in pool:
            if n >= LIMIT[src]: break
            c = bs.card(r)
            hit = next(((w[1:], o) for o in kept + ref for w in [bs.why(c, o)] if w[:1] == '='), None)
            if hit: dups.append((r, *hit)); continue
            if not r['subjects']: LEFT.append((src, r['source_id'], r['title'], 'no AKSP subject found')); continue
            if not r['link']: LEFT.append((src, r['source_id'], r['title'], 'no link')); continue
            if not bs.check(c): bad.append(c); continue
            for k in ('link', 'pdf'): r[k] = c[k]
            kept.append(c); n += 1
        print(src, 'kept', n, flush=True)
    bm.saf(kept)
    J = lambda v: ' | '.join(v) if isinstance(v, list) else v
    cols = ['source', 'title', 'type', 'date', 'lang', 'subjects', 'countries', 'regions', 'authors', 'link', 'pdf']
    with open(OUT + 'kept.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(cols); w.writerows([[J(r[k]) for k in cols] for r in kept])
    with open(OUT + 'left-out.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['source', 'id', 'title', 'reason'])
        w.writerows(LEFT + [(r['source'], r['source_id'], r['title'], 'copy of ' + o['source'] + ' ' + str(o['source_id'])) for r, _, o in dups]
                    + [(r['source'], r['source_id'], r['title'], f"link failed: {r.get('_bad')} {r.get('_s')}") for r in bad])
    print('kept', len(kept), 'duplicates', len(dups), 'bad links', len(bad), 'left out', len(LEFT))
