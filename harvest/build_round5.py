"""Fifth round (library sheet "Feeds and Target Collection in AKB"): NAI full-text publications (OAI) and
AU Political Affairs, Peace and Security (RSS: PSC communiqués and statements; media advisories and press releases are skipped).
Subjects and places come automatically from the AKSP subject list. Writes import packages to migration/saf/harvest-r5."""
import collections, csv, html, itertools, json, os, re
import build_sample as bs
import build_more as bm
from build_sample import P, LEFT, add

B = bs.B
bs.RAW = RAW = B + 'work/harvest-r5/raw/'
OUT = B + 'reports/harvest-r5/'
bm.SAF = B + 'migration/saf/harvest-r5/'
bs.COLLS.update({'NAI': 48, 'PAPS': 8})
LIMIT = {'NAI': 30, 'PAPS': 25}
PAPS = 'African Union Commission, Political Affairs, Peace and Security'


def nai():
    files = sorted(f for f in os.listdir(RAW) if f.startswith('nai-full-'))
    orig = bs.dc
    bs.dc = lambda _: orig(files)
    try: bs.nai()
    finally: bs.dc = orig


def paps():
    s = open(RAW + 'psd-rss.xml', encoding='utf8').read()
    for it in re.findall(r'<item[ >].*?</item>', s, re.S):
        g = lambda k: html.unescape(re.sub(r'^<!\[CDATA\[|\]\]>$', '', (re.findall(rf'<{k}[^>]*>(.*?)</{k}>', it, re.S) or [''])[0].strip())).strip()
        title, link = g('title'), 'https://www.peaceau.org' + g('link') if g('link').startswith('/') else g('link')
        t = title.lower()
        if re.search(r'media advisory|press release|^remarks|field visit', t): LEFT.append(('PAPS', link, title, 'news item, not a document')); continue
        typ = 'Communiqué' if re.search(r'communiqu', t) else 'Report' if re.search(r'\breport\b', t) else 'Declaration' if 'declaration' in t else 'Speech or statement'
        body = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', g('description')))).strip()
        d = (re.search(r'\d{4}-\d\d-\d\d', g('pubDate')) or [''])[0]
        add('PAPS', link.rsplit('/', 1)[-1], title, [PAPS], d, typ, typ, 'fr' if re.search(r'communiqué de la|déclaration', t) else 'en', 'African Union Commission',
            [], body[:900], link, place='Addis Ababa', study=False, africa=True)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    nai(); paps()
    real = [x for x in json.load(open(B + 'work/harvest-iss/raw/aksp-items.txt', encoding='utf8')) if ['aksp.source.name', 'SAMPLE DATA'] not in x['md']]
    ref = [bs.oldcard(x['md'], x['handle'], 'AKSP record') for x in real]
    ref += [bs.oldcard(x['md'], x['handle'], 'old AU record') for x in map(json.loads, open(B + 'migration/au.jsonl', encoding='utf8'))]
    print('candidates', {k: len(P[k]) for k in LIMIT}, flush=True)
    kept, dups, bad = [], [], []
    for src in LIMIT:
        g = collections.defaultdict(list)
        for r in P[src]: g[r['type']].append(r)
        pool = [x for row in itertools.zip_longest(*g.values()) for x in row if x]
        n = 0
        for r in pool:
            if n >= LIMIT[src]: break
            c = bs.card(r)
            hit = next(((w[1:], o) for o in kept + ref for w in [bs.why(c, o)] if w[:1] == '='), None)
            if hit: dups.append((r, *hit)); continue
            if not r['subjects']: LEFT.append((src, r['source_id'], r['title'], 'no AKSP subject found')); continue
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
