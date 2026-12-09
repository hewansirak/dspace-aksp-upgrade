"""Fourth round: ACBF, World Bank, ECA, AUDA-NEPAD, FAO and UNESCO.
Reuses build_sample.py (cleaning, Africa check, subjects, duplicates, robots-aware link check) and build_more.py (import packages).
Duplicates are checked against real AKSP records and the old AU records, not against the demo records (they leave before go-live).
Writes DSpace import packages (metadata and links only, no files) to migration/saf/harvest-r4. Run with run_round4.sh in Docker."""
import collections, csv, html, itertools, json, os, re, urllib.parse as up
import build_sample as bs
import build_more as bm
from build_sample import P, LEFT, add, txt, plain

B = bs.B
bs.RAW = RAW = B + 'work/harvest-r4/raw/'
OUT = B + 'reports/harvest-r4/'
bm.SAF = B + 'migration/saf/harvest-r4/'
bs.COLLS.update({'ACBF': 33, 'World Bank': 45, 'ECA': 2759, 'AUDA-NEPAD': 29, 'FAO': 2760, 'UNESCO': 2761})
NEW = ['ACBF', 'World Bank', 'ECA', 'AUDA-NEPAD', 'FAO', 'UNESCO']
LIMIT = {'ACBF': 30, 'World Bank': 30}                         # the rest: 20 each


def jload(f):
    p = RAW + f
    try: return json.load(open(p, encoding='utf8')) if os.path.exists(p) and os.path.getsize(p) else {}
    except ValueError: print('cut short, skipped:', f, flush=True); return {}      # a page that arrived incomplete


# ---- ACBF (Greenstone OAI, its own "acbf" format) -------------------------------------------------
ACBF_TYPE = [('Annual report', r'annual report'), ('Briefing note', r'policy brief|note d.orientation|brief'), ('Presentation', r'presentation|seminar'),
             ('Article', r'journal article|article'), ('Book', r'\bbooks?\b|livre'), ('Working paper', r'occasional|working paper|research (series|paper)|hors.s[ée]rie|paper'),
             ('Report', r'report|rapport')]
OWN = re.compile(r'\bACBF\b|African Capacity Building', re.I)


def acbf():
    p = RAW + 'acbf.xml'
    if not os.path.exists(p): return
    for r in re.findall(r'<record>.*?</record>', open(p, encoding='utf8').read(), re.S):
        hid = re.search(r'<identifier>acbf:(HASH\w+)</identifier>', r)
        if not hid: continue
        hid = hid[1]
        g = lambda k: [html.unescape(x).strip() for x in re.findall(rf'<acbf:{k}>(.*?)</acbf:{k}>', r, re.S)]
        if not g('title'): continue
        if not any(OWN.search(x) for x in g('copyrightHolder') + g('publisher') + g('author')):
            LEFT.append(('ACBF', hid, g('title')[0], 'hosted by ACBF but published by someone else')); continue
        rt = ' '.join(g('resourceType')) or ' '.join(g('series'))
        typ = next((t for t, pat in ACBF_TYPE if re.search(pat, plain(rt))), 'Report')
        lang = 'fr' if re.search(r'fran|french', plain(' '.join(g('language')))) else 'en'
        d = next((re.search(r'(19|20)\d\d', x)[0] for x in g('date') if re.search(r'(19|20)\d\d', x)), '')
        f = (g('filename') or [''])[0]
        pdf = (f'https://elibrary.acbfpact.org/acbf/collect/acbf/index/assoc/{hid[:8]}/{hid[8:16]}/{hid[16:24]}/{hid[24:]}.dir/{up.quote(f)}'
               if f.lower().endswith('.pdf') else '')
        add('ACBF', hid, g('title')[0], g('author'), d, typ, rt, lang, (g('publisher') or ['African Capacity Building Foundation'])[0],
            g('keywords') + g('subject') + g('coverage'), (g('abstract') or [''])[0], f'https://elibrary.acbfpact.org/cgi-bin/acbf?a=d&d={hid}', pdf,
            isbn=g('isbnIssn')[:1], place='Harare')


# ---- ECA, AUDA-NEPAD, FAO, UNESCO through OpenAlex --------------------------------------------------
OAX = {'ECA': ('eca', 'United Nations Economic Commission for Africa'), 'AUDA-NEPAD': ('nepad', 'African Union Development Agency (AUDA-NEPAD)'),
       'FAO': ('fao', 'Food and Agriculture Organization of the United Nations'), 'UNESCO': ('unesco', 'UNESCO')}


def openalex(src):
    prefix, org = OAX[src]
    for p in (1, 2):
        for w in jload(f'{prefix}-{p}.json').get('results', []):
            locs = [l for l in [w.get('best_oa_location')] + (w.get('locations') or []) if l and l.get('is_oa')]
            if not locs: continue
            lo = locs[0]; src_ = lo.get('source') or {}
            ab = w.get('abstract_inverted_index') or {}
            abstract = ' '.join(x for _, x in sorted((i, k) for k, v in ab.items() for i in v))
            ks = [k['display_name'] for k in (w.get('keywords') or [])] + [t['display_name'] for t in (w.get('topics') or [])[:2]]
            journal = (w.get('primary_location') or {}).get('source') or {}
            add(src, w['id'].rsplit('/', 1)[-1], w.get('title') or w.get('display_name') or '', [a['author']['display_name'] for a in w.get('authorships', [])],
                w.get('publication_date') or '', bm.OAT.get(w.get('type'), 'Article'), w.get('type', ''), w.get('language') or 'en',
                src_.get('host_organization_name') or journal.get('host_organization_name') or org, ks, abstract,
                lo.get('landing_page_url') or (w.get('doi') or ''), lo.get('pdf_url') or '', doi=re.sub(r'^https?://doi.org/', '', w.get('doi') or ''),
                journal=journal.get('display_name', '') if w.get('type') in ('article', 'book-chapter') else '')
            if P[src] and P[src][-1]['source_id'] == w['id'].rsplit('/', 1)[-1]:
                P[src][-1]['keywords'] = list(dict.fromkeys(P[src][-1]['keywords'] + [org]))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    acbf(); bs.worldbank()
    for s in OAX: openalex(s)
    real = [x for x in json.load(open(RAW + 'aksp-items.txt', encoding='utf8')) if ['aksp.source.name', 'SAMPLE DATA'] not in x['md']]
    ref = [bs.oldcard(x['md'], x['handle'], 'AKSP record') for x in real]
    ref += [bs.oldcard(x['md'], x['handle'], 'old AU record') for x in map(json.loads, open(B + 'migration/au.jsonl', encoding='utf8'))]
    print('candidates', {k: len(P[k]) for k in NEW}, 'compared with', len(ref), flush=True)
    kept, dups, look, bad = [], [], [], []
    for src in NEW:
        g = collections.defaultdict(list)
        for r in P[src]: g[(r['type'], (r['countries'] or [''])[0])].append(r)
        pool = [x for row in itertools.zip_longest(*g.values()) for x in row if x]      # spread over types and countries
        n = 0
        for r in pool:
            if n >= LIMIT.get(src, 20): break
            c = bs.card(r); hit = None; la = []
            for o in kept + ref:
                w = bs.why(c, o)
                if w[:1] == '=': hit = (w[1:], o); break
                if w: la.append((w[1:], o))
            if hit: dups.append((r, *hit)); continue
            if not r['subjects']: LEFT.append((src, r['source_id'], r['title'], 'outside the AKSP subject list (e.g. pure science)')); continue
            if not r['link']: LEFT.append((src, r['source_id'], r['title'], 'no link')); continue
            if not bs.check(c): bad.append(c); continue
            for k in ('link', 'pdf'): r[k] = c[k]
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
