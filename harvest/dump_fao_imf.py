"""FAO and IMF records from the old AKB database dump, cleaned for AKSP (no website is contacted, nothing is imported).
Input: work/dump-fao-imf/{fao,imf}.jsonl (exported from the local copy of the old database) and aksp-items.txt (AKSP export).
Same rules as dump_unesco.py: about Africa, AU working languages, 1990 onwards, an AKSP subject, AU subjects only when the
title is about the AU, duplicates removed inside the dump and against AKSP and the old AU records.
Writes import packages to migration/saf/dump-<src> and lists to reports/dump-<src>. Run with run_dump_fao_imf.sh in Docker."""
import collections, csv, json, os, random, re, sys
import build_sample as bs
import build_more as bm
import dump_unesco as du
from build_sample import P, LEFT, plain
from mapping import places

B = bs.B
RAW = B + 'work/dump-fao-imf/'
bs.COLLS['FAO'] = 2760
bs.COLLS['IMF'] = 0                      # AKSP has no IMF collection yet: the package is written but must not be imported before one exists
LANG = {'english': 'en', 'french': 'fr', 'spanish': 'es', 'arabic': 'ar', 'portuguese': 'pt', 'trilingual': 'mul', 'bilingual': 'mul', 'por': 'pt'}
FAO_TYPE = {'brochure, flyer, fact-sheet': 'Other', 'booklet': 'Other', 'journal, magazine, bulletin': 'Journal or magazine',
            'policy brief': 'Briefing note', 'article': 'Article'}
IMF_TYPE = {'IMF Working Papers': 'Working paper', 'IMF Staff Country Reports': 'Report', 'Regional Economic Outlook': 'Report',
            'Annual Report of the Executive Board': 'Report'}


def recs(name):
    for line in open(RAW + name + '.jsonl', encoding='utf8'):
        r = json.loads(line)
        yield r['handle'], (lambda k, md=r['md']: [v.strip() for a, v in md if a == k and v and v.strip()])


def year(vals):
    for v in vals:
        if re.fullmatch(r'(19|20)\d\d', v): return v
    m = re.search(r'\b(19|20)\d\d\b', ' '.join(v for v in vals if 'T' not in v))
    return m[0] if m else ''


def fao():
    seen_link, seen_title = set(), set()
    for h, g in recs('fao'):
        ts = list(dict.fromkeys(g('dc.title')))
        if not ts: LEFT.append(('FAO', h, '', 'no title')); continue
        title = ts[0] + (': ' + ts[1] if len(ts) > 1 and len(ts[0]) + len(ts[1]) < 250 and plain(ts[1]) not in plain(ts[0]) else '')
        if any('�' in v for v in ts + g('dc.description.abstract') + g('dc.description')):
            LEFT.append(('FAO', h, title, 'broken characters in the old record')); continue
        langs = [l.lower() for l in g('dc.language.iso')]; lang = next((LANG[l] for l in langs if l in LANG), None)
        if langs and lang is None: LEFT.append(('FAO', h, title, 'language not used by the AU: ' + ', '.join(langs))); continue
        cov = g('dc.coverage') + g('dc.coverage.spatial')
        if not du.about_africa(cov, title): LEFT.append(('FAO', h, title, 'not about Africa: ' + ', '.join(cov[:4]))); continue
        links = g('dc.source.uri') + g('dc.identifier.uri')
        link = next((v for v in links if 'openknowledge.fao.org' in v), next((v for v in links if 'fao.org' in v), next((v for v in links if v.startswith('http') and 'akb.au.int' not in v), '')))
        pdf = next((v for v in links if v.lower().endswith('.pdf') and 'fao.org' in v), '')
        date = year(g('dc.date.issued') + g('dc.date'))
        key_t = (plain(title), date)
        if (link and link in seen_link) or key_t in seen_title: LEFT.append(('FAO', h, title, 'copy inside the old FAO set')); continue
        seen_link.add(link); seen_title.add(key_t)
        if not date: LEFT.append(('FAO', h, title, 'no year')); continue
        if date < du.FROM_YEAR: LEFT.append(('FAO', h, title, 'before ' + du.FROM_YEAR + ' (kept in the old dump for later)')); continue
        orig = (g('dc.type') or [''])[0].replace('\xa0', '').strip()
        authors = [a for a in g('dc.creator') + g('dc.contributor.author') if a.lower() not in ('food and agriculture organization', 'fao')]
        abstract = ' '.join(g('dc.description.abstract') or g('dc.description'))
        bs.add('FAO', h, title, authors, date, 'Book' if orig.lower().startswith('book') else FAO_TYPE.get(orig.lower(), 'Other'), orig, lang or '',
               (g('dc.publisher') or ['FAO'])[0], cov + g('dc.subject')[:20], abstract if len(abstract) > 200 else '', link, pdf=pdf,
               isbn=g('dc.identifier.isbn')[:3], doi=(g('dc.identifier.doi') or [''])[0], num=(g('dc.relation.ispartofseries') or [''])[0], place='Rome', africa=True)


def imf():
    seen_title = set()
    for h, g in recs('imf'):
        title = (g('dc.title') or [''])[0]
        if not title: LEFT.append(('IMF', h, '', 'no title')); continue
        langs = [l.lower() for l in g('dc.language.iso')]; lang = next((LANG[l] for l in langs if l in LANG), None)
        if langs and lang is None: LEFT.append(('IMF', h, title, 'language not used by the AU: ' + ', '.join(langs))); continue
        if not du.about_africa([], title) and not places(title, [], [], False)[0]:
            LEFT.append(('IMF', h, title, 'not about Africa (title names no African country)')); continue
        date = year(g('dc.date.issued'))
        num = (g('dc.relation.ispartofseries') or [''])[0]
        key_t = (plain(title), date, plain(num))
        if key_t in seen_title: LEFT.append(('IMF', h, title, 'copy inside the old IMF set')); continue
        seen_title.add(key_t)
        if date < du.FROM_YEAR: LEFT.append(('IMF', h, title, 'before ' + du.FROM_YEAR)); continue
        orig = (g('dc.type') or [''])[0]
        authors = [a for a in g('dc.contributor.author') if a.lower() != 'international monetary fund']
        abstract = ' '.join(g('dc.description.abstract'))
        bs.add('IMF', h, title, authors, date, IMF_TYPE.get(orig, 'Report'), orig, lang or '', 'International Monetary Fund',
               g('dc.subject')[:20], abstract if len(abstract) > 200 else '', (g('dc.source.uri') or [''])[0],
               num=num, isbn=g('dc.identifier.isbn')[:3], place='Washington, DC', africa=True)


def clean(src, ref):
    out_dir = B + 'reports/dump-' + src.lower() + '/'; os.makedirs(out_dir, exist_ok=True)
    bm.SAF = B + 'migration/saf/dump-' + src.lower() + '/'
    left = [x for x in LEFT if x[0] == src]
    for r in P[src]:
        if not du.AU_TITLE.search(r['title']): r['subjects'] = [s for s in r['subjects'] if s not in du.AU_SUBJECTS]
        if not re.search(r'democra(?!tic republic)', plain(r['title'])): r['subjects'] = [s for s in r['subjects'] if s != 'Democracy']   # "Democratic Republic of the Congo" is not about democracy
    cards = [bs.card(r) for r in P[src] if r['subjects'] or left.append((src, r['source_id'], r['title'], 'no AKSP subject found'))]
    pool = cards + ref
    df = collections.Counter(w for c in pool for w in c['_w'])
    rare = lambda c: [w for w in c['_w'] if df[w] <= 300] or sorted(c['_w'], key=lambda w: df[w])[:2]
    idx, by_url, same_auth = collections.defaultdict(list), collections.defaultdict(list), {}
    def put(c):
        for w in rare(c): idx[w].append(c)
        for x in c['_u']: by_url[x].append(c)
    for o in ref: put(o)
    kept, dups = [], []
    for c in cards:
        k = (c['_t'], tuple(sorted(c['authors'])))
        if c['authors'] and k in same_auth and du.same_doc(c, same_auth[k]): dups.append((c, 'same title and authors, other year', same_auth[k])); continue
        hits = collections.Counter(id(o) for w in rare(c) for o in idx[w])
        objs = {id(o): o for w in rare(c) for o in idx[w]}
        need = min(2, len(rare(c)))
        near = [objs[i] for i, n in hits.items() if n >= need] + [o for x in c['_u'] for o in by_url[x]]
        # IMF country reports share titles every year ("Kenya: Selected Issues"): a different report number is a different document
        hit = next(((w[1:], o) for o in near for w in [bs.why(c, o)] if w[:1] == '=' and du.same_doc(c, o)
                    and not (c.get('number') and o.get('number') and plain(c['number']) != plain(o['number']))), None)
        if hit: dups.append((c, *hit)); continue
        c['_s'] = 'not checked (link check not run on old-dump records)'
        kept.append(c); put(c); same_auth[k] = c
    if bs.COLLS[src]: bm.saf(kept)
    J = lambda v: ' | '.join(v) if isinstance(v, list) else v
    cols = ['source_id', 'title', 'type', 'type_original', 'date', 'lang', 'subjects', 'countries', 'regions', 'authors', 'publisher', 'number', 'link']
    def out(name, head_, rows):
        with open(out_dir + name, 'w', encoding='utf-8-sig', newline='') as f: w = csv.writer(f); w.writerow(head_); w.writerows(rows)
    out('kept.csv', cols, [[J(r[k]) for k in cols] for r in kept])
    random.seed(1)
    out('sample-for-review.csv', cols, [[J(r[k]) for k in cols] for r in random.sample(kept, min(40, len(kept)))])
    out('duplicates-removed.csv', ['old AKB record', 'title', 'reason', 'copy of (source)', 'copy of (id)', 'copy of (title)'],
        [(r['source_id'], r['title'], w, o['source'], o['source_id'], o['title']) for r, w, o in dups])
    out('left-out.csv', ['source', 'old AKB record', 'title', 'reason'], left)
    s = collections.Counter
    print(f'\n== {src}: kept {len(kept)}, duplicates {len(dups)}, left out {len(left)}', '(no SAF: no AKSP collection)' if not bs.COLLS[src] else '',
          '\ntypes', s(r['type'] for r in kept).most_common(), '\nlanguages', s(r['lang'] for r in kept).most_common(),
          '\ndecades', sorted(s((r['date'] or '????')[:3] + '0s' for r in kept).items()),
          '\nduplicates by reason', s(w for _, w, _ in dups).most_common(5),
          '\nreasons left out', s(x[3].split(':')[0].split(' (')[0] for x in left).most_common(), flush=True)
    return kept


if __name__ == '__main__':
    fao(); imf()
    print('candidates FAO', len(P['FAO']), 'IMF', len(P['IMF']), flush=True)
    real = [x for x in json.load(open(RAW + 'aksp-items.txt', encoding='utf8')) if ['aksp.source.name', 'SAMPLE DATA'] not in x['md']]
    ref = [bs.oldcard(x['md'], x['handle'], 'AKSP record') for x in real]
    ref += [bs.oldcard(x['md'], x['handle'], 'old AU record') for x in map(json.loads, open(B + 'migration/au.jsonl', encoding='utf8'))]
    ref += [bs.card(dict(r, source='UNESCO (cleaned dump)')) for r in csv.DictReader(open(B + 'reports/dump-unesco/kept.csv', encoding='utf-8-sig'))
            for r in [dict(r, authors=r['authors'].split(' | ') if r['authors'] else [], pdf='', number='', doi='', isbn=[])]]
    for src in ('FAO', 'IMF'): ref += clean(src, ref)
