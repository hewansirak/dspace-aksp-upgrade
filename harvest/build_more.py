"""Second round: AfCFTA, AfDB (OpenAlex), University of Ghana, University of Cape Town, AERC.
Reuses build_sample.py (cleaning, Africa check, subjects, duplicates, robots-aware link check) and writes
DSpace import packages (metadata and links only, no files) to migration/saf/harvest-more. Run with run_more.sh in Docker."""
import collections, csv, html, itertools, json, os, re, shutil, time
from xml.sax.saxutils import escape
import build_sample as bs
from build_sample import P, LEFT, add, txt, plain
from lists import LANGS

B = bs.B
bs.RAW = RAW = B + 'work/harvest-more/raw/'
OUT = B + 'reports/harvest-more/'
SAF = B + 'migration/saf/harvest-more/'
bs.COLLS.update({'AfCFTA': 2596, 'AfDB': 46, 'University of Ghana': 2597, 'University of Cape Town': 2598, 'AERC': 2599})
NEW = ['AfCFTA', 'AfDB', 'University of Cape Town', 'AERC']   # University of Ghana: its OAI feed is empty and its sections hold untitled papers
LIMIT = {'AfCFTA': 90}                                          # the rest: 20 each, spread over types and countries
TODAY = time.strftime('%Y-%m-%d')
AFCFTA = 'AfCFTA Secretariat'


def lang2(v):
    v = plain(v or '')[:3]
    return {'eng': 'en', 'fre': 'fr', 'fra': 'fr', 'por': 'pt', 'ara': 'ar', 'spa': 'es', 'swa': 'sw'}.get(v, v[:2] if v[:2] in LANGS else '')


def jload(f):
    p = RAW + f
    return json.load(open(p, encoding='utf8')) if os.path.exists(p) and os.path.getsize(p) else []


# ---- AfCFTA ---------------------------------------------------------------------------------------
LANGWORD = {'english': 'en', 'en': 'en', 'eng': 'en', 'french': 'fr', 'français': 'fr', 'francais': 'fr', 'fr': 'fr', 'portuguese': 'pt', 'português': 'pt', 'portugues': 'pt',
            'pt': 'pt', 'spanish': 'es', 'español': 'es', 'espanol': 'es', 'es': 'es', 'arabic': 'ar', 'ar': 'ar', 'swahili': 'sw', 'kiswahili': 'sw', 'sw': 'sw'}
NOTDOC = re.compile(r'\b(rfp|request for (proposal|quotation|expression)|expression of interest|eoi|tender|bid(ding)?|clarification|terms of reference|tor\b|vacanc|recruit|'
                    r'job|application form|registration form|procurement|consultan(cy|t)|invitation to|addendum|minutes of (the )?bid|shortlist|award|notice|annex to rfp|avis|appel d|'
                    r'\b(r?eoi|roei|eoi)\b|agenda|deadline|services rfp|hosting services|travel management|media advisory|pool of experts|specialist|experts?\b|'
                    r'concept note for|flyer|banner|logo|programme of the event|invitation)', re.I)


PREFIX = {'en': 'en', 'eng': 'en', 'english': 'en', 'fr': 'fr', 'french': 'fr', 'pt': 'pt', 'por': 'pt', 'sp': 'es', 'es': 'es', 'spanish': 'es', 'ar': 'ar', 'arabic': 'ar', 'sw': 'sw', 'swa': 'sw', 'swahili': 'sw'}


def afc_lang(t):
    """language of a file from its title ('EN_…', 'FR – …', '(Español)', '- FR'); English when nothing says otherwise"""
    t = re.sub(r'(\s*\(\d+\)|\s*[–-]\s*clean|\s+clean|\s+reviewed v\d+|\.\s*reviewed v\d+)+\s*$', '', t, flags=re.I).strip()
    m = re.match(r'(english|french|spanish|arabic|swahili|eng|por|swa|en|fr|pt|sp|es|ar|sw)\s*[_–:-]+\s*', t, re.I) or re.match(r'(ENG|EN|FR|PT|SP|ES|AR|SWA|SW)\s+', t)
    if m: return PREFIX[m[1].lower()], re.sub(r'\s*[–-]\s*final\s*$', '', t[m.end():], flags=re.I).strip()
    m = re.search(r'[\(\[\s_–-]\s*(english|french|fran[cç]ais|portuguese|portugu[eê]s|spanish|espa[nñ]ol|arabic|swahili|kiswahili|en|fr|pt|es|ar|sw)\s*[\)\]]?\s*$', t, re.I)
    if m: return LANGWORD[plain(m[1])], t[:m.start()].strip(' -–_(')
    if re.search(r'[؀-ۿ]', t): return 'ar', t
    if re.search(r'\b(le|la|les|des|du|sur|accord|règlement|protocole)\b', plain(t)) and not re.search(r'\b(the|of|and)\b', plain(t)): return 'fr', t
    if re.search(r'\b(kanuni|mkataba|biashara huria|wanawake)\b', plain(t)): return 'sw', t
    if re.search(r'\b(reglamento|acuerdo|protocolo|mujeres)\b', plain(t)): return 'es', t
    if re.search(r'\b(regulamento|acordo|mulheres)\b', plain(t)): return 'pt', t
    return 'en', t


def afc_type(t):
    t = plain(t)
    for k, p in (('Agreement or treaty', r'\bagreement\b|\bprotocol\b|\bannex\b|accord|protocole|mkataba|acuerdo|acordo'), ('Rules and procedures', r'regulation|rules of|guideline|règlement|reglamento|regulamento|kanuni|procedure'),
                 ('Briefing note', 'policy brief|brief'), ('Annual report', 'annual report'), ('Newsletter or bulletin', 'newsletter|magazine|bulletin'),
                 ('Policy or strategy', 'strategy|framework|plan of action|policy'), ('Presentation', 'presentation'), ('Speech or statement', 'speech|remarks|statement'),
                 ('Communiqué', 'communiqu'), ('Declaration', 'declaration'), ('Report', 'report|study|assessment|review|outlook')):
        if re.search(p, t): return k
    return 'Report'


AREA = {'Customs and Trade Facilitation': ['Trade facilitation', 'Customs'], 'Investment': ['Investment']}


def afcfta():
    cn = {c['id']: html.unescape(c['name']) for c in jload('afcfta-countries.json')}
    areas = {a['id']: html.unescape(a['name']) for a in jload('afcfta-study-areas.json')}
    media = [m for p in range(1, 6) for m in jload(f'afcfta-media-{p}.json')]
    byparent = collections.defaultdict(list)
    for m in media: byparent[m.get('post')].append(m)
    studies = jload('afcfta-studies.json')
    sid = {s['id'] for s in studies}
    # studies: the PDF is attached to the study
    for s in studies:
        t = txt(s['title']['rendered']); pdf = next((m['source_url'] for m in byparent.get(s['id'], []) if m['source_url'].lower().endswith('.pdf')), '')
        ks = [k for a in s.get('study-areas', []) for k in AREA.get(areas.get(a, ''), [])]
        typ = afc_type(t) if afc_type(t) != 'Agreement or treaty' else 'Report'
        add('AfCFTA', f"afcfta-study-{s['id']}", t, [AFCFTA], s['date'][:10], typ, 'study: ' + ', '.join(areas.get(a, '') for a in s.get('study-areas', [])),
            afc_lang(t)[0], AFCFTA, ks + [areas.get(a, '') for a in s.get('study-areas', []) if areas.get(a) not in ('Publications', 'Presentations', 'Reports &amp; Articles')],
            '', s['link'], pdf, place='Accra', study=True, africa=True)
    # press releases
    for x in jload('afcfta-press.json'):
        t = txt(x['title']['rendered'])
        add('AfCFTA', f"afcfta-press-{x['id']}", t, [AFCFTA], x['date'][:10], 'Press release or statement', 'press release', afc_lang(t)[0], AFCFTA, [], '', x['link'], place='Accra', study=False, africa=True)
    # country tariff audit reports (spreadsheets on the page)
    for x in jload('afcfta-countries-report.json'):
        c = txt(x['title']['rendered'])
        add('AfCFTA', f"afcfta-country-{x['id']}", f'AfCFTA tariff schedule audit: {c}', [AFCFTA], x['date'][:10], 'Dataset', 'country report (tariff schedule audit)', 'en', AFCFTA,
            ['Tariffs', c], f'Audit of the tariff schedule of {c} under the AfCFTA: status of coverage, summary report and annexes (spreadsheets).', x['link'], place='Accra', study=True, africa=True)
    # other PDFs: legal texts, regulations, guides. Language versions of one text become one record.
    groups = collections.OrderedDict()
    for m in media:
        if m.get('post') in sid or not m['source_url'].lower().endswith('.pdf'): continue
        t = txt(m['title']['rendered'])
        if re.fullmatch(r'(fr|en|pt|ar|sp|es)?\W*(communiqu[ée] de presse|press release)\W*\d*', plain(t)): LEFT.append(('AfCFTA', m['id'], t, 'no title beyond "press release"')); continue
        if NOTDOC.search(t) or NOTDOC.search(m['source_url'].rsplit('/', 1)[-1].replace('-', ' ').replace('_', ' ')): LEFT.append(('AfCFTA', m['id'], t, 'procurement, job or form: not a document')); continue
        l, base = afc_lang(t)
        key = re.sub(r'\W', '', plain(re.sub(r'\b(english|french|portuguese|spanish|arabic|swahili|version)\b', '', base)))
        groups.setdefault(key, []).append((l, base, m))
    for key, vs in groups.items():
        vs.sort(key=lambda v: (v[0] != 'en', v[0]))
        l, t, m = vs[0]
        add('AfCFTA', f"afcfta-file-{m['id']}", re.sub(r'\s*\((english|en)\)\s*$|^AfCFTA_|_', lambda x: ' ' if x[0] == '_' else '', t, flags=re.I).strip(), [AFCFTA], m['date'][:10], afc_type(t), 'file on website',
            l, AFCFTA, [], '', m['source_url'], m['source_url'], place='Accra', study=True, africa=True)
        P['AfCFTA'][-1]['_versions'] = [(LANGS.get(x[0], x[0]), x[2]['source_url']) for x in vs[1:]] if P['AfCFTA'] and P['AfCFTA'][-1]['source_id'] == f"afcfta-file-{m['id']}" else []
    for r in P['AfCFTA']:                                       # every AfCFTA record carries the AfCFTA subject first
        r['subjects'] = list(dict.fromkeys(['African Continental Free Trade Area (AfCFTA)'] + [s for s in r['subjects'] if s != 'African Union'] + ['Trade']))[:6]
        if not r['countries'] and not r['regions']: r['regions'] = ['Continental']


# ---- AfDB through OpenAlex ------------------------------------------------------------------------
OAT = {'article': 'Article', 'preprint': 'Working paper', 'report': 'Report', 'book': 'Book', 'book-chapter': 'Book chapter'}


def afdb():
    for p in (1, 2):
        for w in (jload(f'afdb-{p}.json') or {}).get('results', []):
            locs = [l for l in [w.get('best_oa_location')] + (w.get('locations') or []) if l and l.get('is_oa')]
            locs.sort(key=lambda l: 'afdb.org' in (l.get('landing_page_url') or '') + (l.get('pdf_url') or ''))   # afdb.org refuses automated checks
            if not locs: continue
            lo = locs[0]; src = (lo.get('source') or {})
            ab = w.get('abstract_inverted_index') or {}
            abstract = ' '.join(x for _, x in sorted((i, k) for k, v in ab.items() for i in v))
            ks = [k['display_name'] for k in (w.get('keywords') or [])] + [t['display_name'] for t in (w.get('topics') or [])[:2]]
            journal = (w.get('primary_location') or {}).get('source') or {}
            add('AfDB', w['id'].rsplit('/', 1)[-1], w.get('title') or w.get('display_name') or '', [a['author']['display_name'] for a in w.get('authorships', [])],
                w.get('publication_date') or '', OAT.get(w.get('type'), 'Article'), w.get('type', ''), w.get('language') or 'en',
                src.get('host_organization_name') or journal.get('host_organization_name') or 'African Development Bank Group', ks, abstract,
                lo.get('landing_page_url') or (w.get('doi') or ''), lo.get('pdf_url') or '', doi=re.sub(r'^https?://doi.org/', '', w.get('doi') or ''),
                journal=journal.get('display_name', '') if w.get('type') in ('article', 'book-chapter') else '')
            if P['AfDB']: P['AfDB'][-1]['keywords'] = list(dict.fromkeys(P['AfDB'][-1]['keywords'] + ['African Development Bank']))


# ---- University repositories (DSpace OAI) ---------------------------------------------------------
def dctype(t, src):
    t = plain(t)
    if re.search('thes|dissert', t): return 'Thesis'
    if 'working paper' in t or 'research paper' in t or (src == 'AERC' and 'paper' in t): return 'Working paper'
    if 'policy brief' in t: return 'Briefing note'
    if 'article' in t: return 'Article'
    if 'chapter' in t: return 'Book chapter'
    if 'book' in t: return 'Book'
    if 'report' in t: return 'Report'
    if 'conference' in t or 'presentation' in t: return 'Conference document'
    return 'Working paper' if src == 'AERC' else None


def repo(src, prefix, pub, place):
    files = sorted(f for f in os.listdir(RAW) if f.startswith(prefix + '-') and f.endswith('.xml'))
    for i, g in bs.dc(files):
        tt = ' '.join(g('type')); typ = dctype(tt, src)
        if not typ: LEFT.append((src, i, (g('title') or [''])[0], 'type unclear: ' + tt)); continue
        if not g('title'): continue
        d = sorted(x for x in g('date') if re.match(r'(19|20)\d\d', x))
        ds = [x for x in g('description') if len(x) > 200]
        lk = [x for x in g('identifier') if re.search(r'handle|/items/|hdl\.', x)]
        add(src, i, g('title')[0], g('creator') or g('contributor')[:1], d[0][:10] if d else '', typ, tt, lang2((g('language') or ['en'])[0]) or 'en', (g('publisher') or [pub])[0],
            [k for k in g('subject') if not re.match(r'[\d.\s]+$', k)], max(ds, key=len, default=''), lk[0].replace('http:', 'https:') if lk else '',
            doi=next((re.sub(r'.*?(10\.\d)', r'\1', x) for x in g('identifier') if re.search(r'doi\.org|^10\.\d', x)), ''), place=place if typ == 'Thesis' else '')


def ugspace():                                                  # its OAI feed is empty, so its own search service (allowed by robots.txt)
    for f in sorted(x for x in os.listdir(RAW) if x.startswith('ug-') and x.endswith('.json')):
        for o in jload(f)['_embedded']['searchResult']['_embedded']['objects']:
            it = o['_embedded']['indexableObject']; m = lambda k: [v['value'] for v in it['metadata'].get(k, [])]
            tt = ' '.join(m('dc.type')); typ = dctype(tt, 'University of Ghana')
            if not typ or not m('dc.title'): LEFT.append(('University of Ghana', it['handle'], (m('dc.title') or [''])[0], 'type unclear: ' + tt)); continue
            add('University of Ghana', it['handle'], m('dc.title')[0], m('dc.contributor.author') or m('dc.creator'), (m('dc.date.issued') or [''])[0][:10], typ, tt,
                lang2((m('dc.language.iso') or m('dc.language') or ['en'])[0]) or 'en', (m('dc.publisher') or ['University of Ghana'])[0], m('dc.subject'),
                (m('dc.description.abstract') or [''])[0], (m('dc.identifier.uri') or ['https://ugspace.ug.edu.gh/handle/' + it['handle']])[0].replace('http:', 'https:'),
                place='Legon' if typ == 'Thesis' else '')


XOAI = {'University of Cape Town': 'https://open.uct.ac.za/server/oai/request', 'AERC': 'https://publication.aercafricalibrary.org/server/oai/request'}
_enrich = bs.enrich


def enrich(r):                                                  # the PDF link comes from the same repository's richer record
    if r['source'] in XOAI:
        x = bs.fetch(XOAI[r['source']] + '?verb=GetRecord&metadataPrefix=xoai&identifier=' + r['source_id'])[2].decode('utf8', 'replace')
        f = [html.unescape(y) for y in re.findall(r'https?://[^<"]*/bitstreams?/[^<"]*?(?:\.pdf|/download)(?=<)', x, re.I)]
        if f: r['pdf'] = f[0]
    else: _enrich(r)
bs.enrich = enrich


# ---- import packages ------------------------------------------------------------------------------
def saf(rows):
    if os.path.exists(SAF): shutil.rmtree(SAF)
    for n, r in enumerate(rows, 1):
        d = f'{SAF}item_{n:03}/'; os.makedirs(d)
        dc, ak = [], []
        A = lambda lst, el, q, v: v and lst.append(f'  <dcvalue element="{el}" qualifier="{q}">{escape(str(v))}</dcvalue>')
        A(dc, 'title', 'none', re.sub(r'\s*[–-]\s*(EN|FR|PT|SP|ES|AR|SW)\s*$', '', r['title']))
        for a in r['authors'][:20]: A(dc, 'contributor', 'author', a)
        A(dc, 'date', 'issued', r['date']); A(dc, 'type', 'none', r['type'])
        if r['lang'] in LANGS: A(dc, 'language', 'iso', r['lang']); A(dc, 'language', 'none', LANGS[r['lang']])
        for s in r['subjects']: A(dc, 'subject', 'none', s)
        A(dc, 'publisher', 'none', r['publisher']); A(dc, 'description', 'abstract', r['abstract'])
        for c in r['countries']: A(dc, 'coverage', 'spatial', c)
        A(dc, 'source', 'uri', r['link']); A(dc, 'relation', 'uri', r['pdf'] if r['pdf'] != r['link'] else '')
        for l, url in r.get('_versions', []): A(dc, 'relation', 'hasversion', url)   # shown as a link; the file name carries the language
        A(dc, 'identifier', 'doi', r['doi']); [A(dc, 'identifier', 'isbn', i) for i in r['isbn']]; A(dc, 'relation', 'ispartof', r['journal'])
        A(ak, 'type', 'original', r['type_original']); [A(ak, 'region', 'none', x) for x in r['regions']]
        for k in r['keywords'][:15]: A(ak, 'keyword', 'original', k)
        A(ak, 'publication', 'place', r['place']); A(ak, 'document', 'number', r['number'])
        A(ak, 'source', 'name', r['source']); A(ak, 'source', 'id', r['source_id']); A(ak, 'source', 'date', TODAY)
        for f, schema, lines in (('dublin_core.xml', 'dc', dc), ('metadata_aksp.xml', 'aksp', ak)):
            open(d + f, 'w', encoding='utf8', newline='\n').write(f'<?xml version="1.0" encoding="utf-8" standalone="no"?>\n<dublin_core schema="{schema}">\n' + '\n'.join(lines) + '\n</dublin_core>\n')
        open(d + 'contents', 'w').write(''); open(d + 'collections', 'w').write(r['collection'] + '\n')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    afcfta(); afdb()
    repo('University of Cape Town', 'uct', 'University of Cape Town', 'Cape Town')
    repo('AERC', 'aerc', 'African Economic Research Consortium', 'Nairobi')
    ref = [bs.oldcard(x['md'], x['handle'], 'AKSP record') for x in json.load(open(RAW + 'aksp-items.txt', encoding='utf8'))]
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
            if src == 'AfCFTA' and r['type'] == 'Dataset' and sum(k['source'] == 'AfCFTA' and k['type'] == 'Dataset' for k in kept) >= 10: continue   # 10 country audits are enough
            if src != 'AfCFTA' and not r['subjects']: LEFT.append((src, r['source_id'], r['title'], 'outside the AKSP subject list (e.g. pure science)')); continue
            if not r['link']: LEFT.append((src, r['source_id'], r['title'], 'no link')); continue
            if not bs.check(c): bad.append(c); continue
            for k in ('link', 'pdf'): r[k] = c[k]
            kept.append(c); look += [(r, *x) for x in la]; n += 1
        print(src, 'kept', n, flush=True)
    saf(kept)
    def out(name, head, rows):
        with open(OUT + name, 'w', encoding='utf-8-sig', newline='') as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
    J = lambda v: ' | '.join(v) if isinstance(v, list) else v
    cols = ['source', 'collection', 'title', 'type', 'date', 'lang', 'subjects', 'countries', 'regions', 'authors', 'publisher', 'link', 'pdf']
    out('kept.csv', cols + ['link check'], [[J(r[k]) for k in cols] + [r['_s']] for r in kept])
    out('duplicates-removed.csv', ['source', 'id', 'title', 'reason', 'copy of (source)', 'copy of (id)', 'copy of (title)'], [(r['source'], r['source_id'], r['title'], w, o['source'], o['source_id'], o['title']) for r, w, o in dups])
    out('look-alikes-kept.csv', ['source', 'title', 'date', 'reason', 'similar to (source)', 'id', 'title', 'date'], [(r['source'], r['title'], r['date'], w, o['source'], o['source_id'], o['title'], o['date']) for r, w, o in look])
    out('left-out.csv', ['source', 'id', 'title', 'reason'], LEFT + [(r['source'], r['source_id'], r['title'], f"link failed: {r.get('_bad')} {r.get('_s')}") for r in bad])
    print('kept', len(kept), 'duplicates', len(dups), 'look-alikes', len(look), 'bad links', len(bad), 'left out', len(LEFT))
