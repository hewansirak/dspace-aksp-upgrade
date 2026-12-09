"""ISS: turn the fetched pages into DSpace import packages (metadata and links only) in migration/saf/harvest-iss.
Subjects and places are given automatically by build_sample.add() from ISS's topic tags, the title and the summary,
using the fixed AKSP subject list. Run with run_iss.sh in Docker."""
import csv, glob, html, json, os, re, sys
import build_sample as bs
import build_more as bm
from build_sample import P, LEFT, add

B = bs.B
bs.RAW = RAW = B + 'work/harvest-iss/raw/'
OUT = B + f'reports/harvest-iss{sys.argv[1] if sys.argv[1:] else ""}/'
BATCH = sys.argv[1] if sys.argv[1:] else ''                       # '' = first batch, '2' = second
bm.SAF = B + f'migration/saf/harvest-iss{BATCH}/'
bs.COLLS['ISS'] = 2762
MON = {m: i + 1 for i, m in enumerate('january february march april may june july august september october november december'.split())}
MON.update({m: i + 1 for i, m in enumerate('janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split())})
TYPE = {'policy-briefs': 'Briefing note', 'policy-brief': 'Briefing note', 'monographs': 'Book', 'iss-today': 'Article', 'papers': 'Working paper'}       # the regional and Africa reports: Report


def page(f):
    s = open(f, encoding='utf8').read()
    url = re.search(r'<!-- (\S+) -->', s)[1]
    meta = lambda k: html.unescape((re.search(rf'<meta (?:name|property)="{k}" content="([^"]*)"', s) or [None, ''])[1]).strip()
    title = re.sub(r'\s*\|\s*ISS Africa\s*$', '', meta('og:title'))
    d = re.search(r'(?:Published on|Publié le) (\d{1,2}) (\w+) (\d{4})', s)
    date = f'{d[3]}-{MON[d[2].lower()]:02}-{int(d[1]):02}' if d and d[2].lower() in MON else (d[3] if d else '')
    lang = 'fr' if re.search(r'<html[^>]*lang="fr|Publié le', s) else 'en'
    box = s[s.find('author-list'):s.find('Share this')] if 'author-list' in s else ''
    authors = [html.unescape(a).strip() for a in re.findall(r'href="/author/[^"]+"[^>]*>\s*([^<]+?)\s*</a>', box)]
    topics = [html.unescape(t).strip() for t in re.findall(r'href="/topics/[^"]+"[^>]*>\s*([^<]+?)\s*</a>', s)]
    pdf = next(iter(re.findall(r'href="(https://issafrica\.s3\.amazonaws\.com/[^"]+\.pdf)"', s)), '')
    series = url.split('/')[-2]
    num = re.search(r'(\d+)\.pdf$', pdf)
    add('ISS', url.rsplit('/', 1)[-1], title, authors, date, TYPE.get(series, 'Report'), series.replace('-', ' '), lang,
        'Institute for Security Studies', topics, meta('description'), url, pdf, num=num[1] if num else '', place='Pretoria', africa=True)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for f in sorted(glob.glob(RAW + f'iss-{BATCH}[0-9][0-9][0-9].html')): page(f)
    real = [x for x in json.load(open(RAW + 'aksp-items.txt', encoding='utf8')) if ['aksp.source.name', 'SAMPLE DATA'] not in x['md']]
    ref = [bs.oldcard(x['md'], x['handle'], 'AKSP record') for x in real]
    ref += [bs.oldcard(x['md'], x['handle'], 'old AU record') for x in map(json.loads, open(B + 'migration/au.jsonl', encoding='utf8'))]
    print('candidates', len(P['ISS']), flush=True)
    kept, dups, bad = [], [], []
    for r in P['ISS']:
        c = bs.card(r)
        hit = next(((w[1:], o) for o in kept + ref for w in [bs.why(c, o)] if w[:1] == '='), None)
        if hit: dups.append((r, *hit)); continue
        if not r['subjects']: LEFT.append(('ISS', r['source_id'], r['title'], 'no AKSP subject found')); continue
        pdf, c['pdf'] = c['pdf'], ''                   # the PDFs are on ISS's file storage, which gives no robots.txt: check the ISS page only
        if not bs.check(c): bad.append(c); continue
        c['pdf'] = r['pdf'] = pdf; r['link'] = c['link']
        kept.append(c)
    bm.saf(kept)
    J = lambda v: ' | '.join(v) if isinstance(v, list) else v
    cols = ['title', 'type', 'date', 'subjects', 'countries', 'regions', 'authors', 'link', 'pdf']
    with open(OUT + 'kept.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(cols); w.writerows([[J(r[k]) for k in cols] for r in kept])
    with open(OUT + 'left-out.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['source', 'id', 'title', 'reason'])
        w.writerows(LEFT + [('ISS', r['source_id'], r['title'], 'copy of ' + o['source'] + ' ' + str(o['source_id'])) for r, _, o in dups]
                    + [('ISS', r['source_id'], r['title'], f"link failed: {r.get('_bad')} {r.get('_s')}") for r in bad])
    print('kept', len(kept), 'duplicates', len(dups), 'bad links', len(bad), 'left out', len(LEFT))
