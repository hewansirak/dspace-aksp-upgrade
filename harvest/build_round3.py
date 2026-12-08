"""Third round: Pan-African Parliament (PAP) and SAIIA.
Reuses build_sample.py (cleaning, Africa check, subjects, duplicates, robots-aware link check) and build_more.py (language of a title,
import packages). Writes DSpace import packages (metadata and links only, no files) to migration/saf/harvest-r3. Run with run_round3.sh in Docker."""
import collections, csv, html, itertools, json, os, re, time
import build_sample as bs
import build_more as bm
from build_sample import P, LEFT, add, txt, plain
from lists import LANGS

B = bs.B
bs.RAW = RAW = B + 'work/harvest-r3/raw/'
OUT = B + 'reports/harvest-r3/'
bm.SAF = B + 'migration/saf/harvest-r3/'
bs.COLLS.update({'PAP': 2734, 'SAIIA': 49})
NEW = ['PAP', 'SAIIA']
LIMIT = {'PAP': 40, 'SAIIA': 24}                                # PAP: everything it publishes (about 17); SAIIA: 8 of each research type
PAPN = 'Pan-African Parliament'
PAPKEY = 'Pan-African Parliament (PAP)'


def jload(f):
    p = RAW + f
    return json.load(open(p, encoding='utf8')) if os.path.exists(p) and os.path.getsize(p) else []


# ---- PAP ----------------------------------------------------------------------------------------
def pap_lang(s, title, pdf):
    f = pdf.rsplit('/', 1)[-1].lower()
    if re.search(r'[_-](fr|fre|french)[_.-]', f) or re.search(r'\b(r[ée]solution|recommandations|deuxi[eè]me|parlement|session ordinaire)\b', plain(title)): return 'fr'
    if re.search(r'[_-](ar|arabic)[_.-]', f) or re.search(r'[؀-ۿ]', title) or s.split('/')[-1].startswith('alqrarat'): return 'ar'
    if re.search(r'[_-](pt|por)[_.-]', f): return 'pt'
    return 'en'


def pap_type(t, tag):
    t = plain(t)
    for k, p in (('Communiqué', 'communiqu'), ('Declaration', 'declaration'), ('Resolution', r'resolution|recommendation|qrarat'), ('Policy or strategy', r'strategic plan|framework|strategy|plan of action'),
                 ('Book', 'handbook'), ('Agreement or treaty', r'protocol|treaty|charter'), ('Report', r'report|financial statement|observation|summary')):
        if re.search(p, t): return k
    return {'resolutions': 'Resolution', 'reports': 'Report', 'treaties': 'Agreement or treaty', 'decisions': 'Decision'}.get(tag, 'Report')


def pap():
    lst = jload('pap-list.json') or {}
    rows = []
    for path, tag in lst.items():
        f = RAW + 'pap-' + path.rsplit('/', 1)[-1][:80] + '.html'
        if not os.path.exists(f): continue
        s = re.sub(r'(?s)<(svg|script|style)\b.*?</\1>', ' ', open(f, encoding='utf8').read())
        m = re.search(r'<h1>(.*?)</h1>', s, re.S)
        if not m: LEFT.append(('PAP', path, '', 'page without a title')); continue
        title = txt(m[1]); date = path.split('/')[3]
        pdf = next(iter(re.findall(r'href="(/sites/default/files/[^"]+\.pdf)"\s+download', s)), '')
        pdf = 'https://pap.au.int' + pdf if pdf else ''
        body = s[s.find('share-buttons-alt'):]
        abstract = txt(next(iter(re.findall(r'field--name-body[^>]*>(.*?)</div>', body, re.S)), ''))
        if len(abstract) < 40 or plain(abstract) in ('preface', 'foreword'): abstract = ''
        rows.append(dict(path=path, tag=tag, title=title, date=date, pdf=pdf, abstract=abstract, lang=pap_lang(path, title, pdf)))
    # one record per text: language versions published the same day under the same tag become one record (English first)
    groups = collections.OrderedDict()
    for r in sorted(rows, key=lambda r: (r['date'], r['lang'] != 'en')):
        k = (r['date'], r['tag'], pap_type(r['title'], r['tag']))
        same = next((g for g in groups.get(k, []) if r['lang'] not in {x['lang'] for x in g}), None) if r['lang'] != 'en' else None
        if same is not None: same.append(r)
        else: groups.setdefault(k, []).append([r])
    for gs in groups.values():
        for g in gs:
            r = g[0]; typ = pap_type(r['title'], r['tag'])
            if not r['pdf']: LEFT.append(('PAP', r['path'], r['title'], 'no PDF on the page')); continue
            add('PAP', r['path'].rsplit('/', 1)[-1], r['title'], [PAPN], r['date'], typ, r['tag'], r['lang'], PAPN, [PAPKEY], r['abstract'],
                'https://pap.au.int' + r['path'], r['pdf'], place='Midrand', study=False, africa=True)
            if P['PAP'] and P['PAP'][-1]['source_id'] == r['path'].rsplit('/', 1)[-1]:
                P['PAP'][-1]['_versions'] = [(LANGS.get(x['lang'], x['lang']), x['pdf']) for x in g[1:]]
    for r in P['PAP']:                                          # every PAP record carries the PAP subject first
        r['subjects'] = list(dict.fromkeys(['Pan-African Parliament (PAP)'] + [s for s in r['subjects'] if s != 'African Union'] + ['Governance']))[:6]
        if not r['countries'] and not r['regions']: r['regions'] = ['Continental']


# ---- SAIIA --------------------------------------------------------------------------------------
STYPE = {'reports': 'Report', 'policy-briefings': 'Briefing note', 'occasional-papers': 'Working paper'}


def saiia():
    for slug, typ in STYPE.items():
        for x in jload(f'saiia-{slug}.json'):
            terms = [(t['taxonomy'], html.unescape(t['name'])) for g in x.get('_embedded', {}).get('wp:term', []) for t in g]
            keys = [n for k, n in terms if k in ('post_tag', 'thematic-area', 'country', 'region')]
            add('SAIIA', str(x['id']), x['title']['rendered'], [], x['date'][:10], typ, dict(terms).get('publication-type', slug), 'en',
                'South African Institute of International Affairs', keys, x.get('excerpt', {}).get('rendered', ''), x['link'], place='Johannesburg')
            if P['SAIIA'] and P['SAIIA'][-1]['source_id'] == str(x['id']):
                P['SAIIA'][-1]['keywords'] = list(dict.fromkeys(P['SAIIA'][-1]['keywords'] + [n for k, n in terms if k == 'programme']))


_enrich = bs.enrich


def enrich(r):                                                  # SAIIA: author names and the PDF are on the page itself
    if r['source'] == 'SAIIA':
        s = bs.fetch(r['link'])[2].decode('utf8', 'replace')
        r['authors'] = list(dict.fromkeys(txt(a) for a in re.findall(r'href="https://saiia\.org\.za/people/[^"]+"[^>]*>\s*([^<]{3,80}?)\s*<', s)))[:12]
        pdf = [p for p in re.findall(r'href="(https://saiia\.org\.za/wp-content/uploads/[^"]+\.pdf)"', s)]
        if pdf: r['pdf'] = pdf[0]
        if not r['authors']: r['authors'] = ['South African Institute of International Affairs']
    else: _enrich(r)
bs.enrich = enrich


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    pap(); saiia()
    ref = [bs.oldcard(x['md'], x['handle'], 'AKSP record') for x in json.load(open(RAW + 'aksp-items.txt', encoding='utf8'))]
    ref += [bs.oldcard(x['md'], x['handle'], 'old AU record') for x in map(json.loads, open(B + 'migration/au.jsonl', encoding='utf8'))]
    print('candidates', {k: len(P[k]) for k in NEW}, 'compared with', len(ref), flush=True)
    kept, dups, look, bad = [], [], [], []
    for src in NEW:
        g = collections.defaultdict(list)
        for r in P[src]: g[r['type']].append(r)
        pool = [x for row in itertools.zip_longest(*g.values()) for x in row if x]      # spread over types
        n = 0
        for r in pool:
            if n >= LIMIT[src]: break
            c = bs.card(r); hit = None; la = []
            for o in kept + ref:
                w = bs.why(c, o)
                if w[:1] == '=': hit = (w[1:], o); break
                if w: la.append((w[1:], o))
            if hit: dups.append((r, *hit)); continue
            if src == 'SAIIA' and not r['subjects']: LEFT.append((src, r['source_id'], r['title'], 'outside the AKSP subject list')); continue
            if not bs.check(c): bad.append(c); continue
            for k in ('link', 'pdf', 'authors'): r[k] = c[k]
            kept.append(c); look += [(r, *x) for x in la]; n += 1
        print(src, 'kept', n, flush=True)
    bm.saf(kept)
    def out(name, head, rows):
        with open(OUT + name, 'w', encoding='utf-8-sig', newline='') as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
    J = lambda v: ' | '.join(v) if isinstance(v, list) else v
    cols = ['source', 'collection', 'title', 'type', 'date', 'lang', 'subjects', 'countries', 'regions', 'authors', 'publisher', 'link', 'pdf']
    out('kept.csv', cols + ['link check'], [[J(r[k]) for k in cols] + [r['_s']] for r in kept])
    out('duplicates-removed.csv', ['source', 'id', 'title', 'reason', 'copy of (source)', 'copy of (id)', 'copy of (title)'], [(r['source'], r['source_id'], r['title'], w, o['source'], o['source_id'], o['title']) for r, w, o in dups])
    out('look-alikes-kept.csv', ['source', 'title', 'date', 'reason', 'similar to (source)', 'id', 'title', 'date'], [(r['source'], r['title'], r['date'], w, o['source'], o['source_id'], o['title'], o['date']) for r, w, o in look])
    out('left-out.csv', ['source', 'id', 'title', 'reason'], LEFT + [(r['source'], r['source_id'], r['title'], f"link failed: {r.get('_bad')} {r.get('_s')}") for r in bad])
    print('kept', len(kept), 'duplicates', len(dups), 'look-alikes', len(look), 'bad links', len(bad), 'left out', len(LEFT))
