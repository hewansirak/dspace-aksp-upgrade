"""Cleans the fetched records, removes duplicates (within, across, against AKSP and the old AU records), checks links, writes the review files."""
import collections, csv, difflib, glob, hashlib, html, json, re, sys, time, urllib.error, urllib.parse as up, urllib.request as u, urllib.robotparser as rp
sys.path.insert(0, '/w/D:/AKSP/migration')
from mapping import plain, clean, places, subjects
from lists import COUNTRY, LANGS, TYPES
B = '/w/D:/AKSP/'; RAW = B + 'work/harvest-sample/raw/'; OUT = B + 'reports/harvest-sample/'; TODAY = time.strftime('%Y-%m-%d'); N = 20
L3 = {'eng': 'en', 'fre': 'fr', 'fra': 'fr', 'por': 'pt', 'ara': 'ar', 'dut': 'nl', 'nld': 'nl', 'swe': 'sv', 'ger': 'de', 'spa': 'es', 'english': 'en', 'french': 'fr', 'portuguese': 'pt', 'arabic': 'ar', 'spanish': 'es'}
txt = lambda s: clean(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html.unescape(re.sub(r'(?s)<(style|script).*?</\1>', ' ', s or '')))))
nt = lambda s: re.sub(r'\W', '', plain(s))
MONTH = 'january february march april may june july august september october november december'.split()
P, LEFT = collections.defaultdict(list), []
COLLS = {'World Bank': 45, 'NAI': 48, 'UNISA': 54, 'ASC Leiden': 52, 'ECOWAS': 40, 'IGAD': 41, 'ACSRT': 34}


def add(src, id, title, authors, date, typ, orig, lang, pub, keys, abstract, link, pdf='', num='', doi='', isbn=(), place='', journal='', study=True, africa=False):
    title = txt(title)
    if not title: return LEFT.append((src, id, '', 'no title'))
    cs, regs = places(re.sub(r'\b[A-Z][a-z]+ niger\b', ' ', title.replace('African Republique', 'African Republic')), keys if len(keys) < 25 else [], [], study)
    if not cs and not africa and regs == ['Continental'] and not re.search(r'\bafri(ca|que)', plain(title + ' ' + ' '.join(keys))): return LEFT.append((src, id, title, 'not clearly about Africa'))
    if src == 'IGAD' and not cs: regs = ['Eastern Africa']
    if src == 'ECOWAS' and not cs: regs = ['Western Africa']
    sub = subjects(title, keys, typ, f'aksp/{COLLS[src]}')
    if sub == ['African Union']: sub = []
    assert typ in TYPES, typ
    P[src].append(dict(source=src, collection=f'aksp/{COLLS[src]}', source_id=id, title=title, authors=list(dict.fromkeys(txt(a) for a in authors if a)), date=date or '', type=typ, type_original=orig, lang=lang,
        publisher=txt(pub), place=place, subjects=sub, keywords=list(dict.fromkeys(txt(k) for k in keys if k.strip())), abstract=txt(abstract), countries=cs, regions=regs, link=link, pdf=pdf, number=num, doi=doi.lower(), isbn=[re.sub(r'\W', '', i) for i in isbn], journal=journal))


def worldbank():
    for f in sorted(glob.glob(RAW + 'wb-*.json')):
        for k, d in json.load(open(f, encoding='utf8'))['documents'].items():
            if k == 'facets' or d.get('seccl') != 'Public' or not (d.get('display_title') or d.get('docna')): continue
            a = d.get('abstracts'); a = a.get('cdata!', '') if isinstance(a, dict) else a or ''
            ty = d.get('docty', '')
            add('World Bank', 'WDS ' + d['id'], d.get('display_title') or d['docna']['0']['docna'], [x['author'] for x in (d.get('authors') or {}).values()], d.get('docdt', '')[:10],
                'Working paper' if 'Working' in ty else 'Report', ty, L3.get(d.get('lang', '').lower(), ''), 'World Bank', [x['keywd'].strip() for x in (d.get('keywd') or {}).values()][:15] + [d.get('count', '')],
                a, d.get('url', '').replace('http:', 'https:'), d.get('pdfurl', ''), str(d.get('repnb') or ''), str(d.get('dois') or ''), place='Washington, DC')


def dc(files):
    seen = set()
    for f in files:
        for r in re.findall(r'<record\b.*?</record>', open(RAW + f, encoding='utf8').read(), re.S):
            if 'status="deleted"' in r: continue
            i = re.search('<identifier>(.*?)<', r)[1]
            if i in seen: continue
            seen.add(i)
            g = lambda k: [html.unescape(x).strip() for x in re.findall(rf'<dc:{k}\b[^>]*>(.*?)</dc:{k}>', r, re.S)]
            yield i, g


def nai():
    for i, g in dc(['nai-report.xml', 'nai-book.xml', 'nai-article.xml']):
        if 'info:eu-repo/semantics/openAccess' not in g('rights'): LEFT.append(('NAI', i, g('title')[0], 'not open access')); continue
        t = ' '.join(g('type')).lower(); ids = g('identifier'); rel = ' '.join(g('relation')); p = [x for x in g('publisher')]
        typ = 'Briefing note' if re.search('policy note|policy brief', rel, re.I) else 'Working paper' if re.search('working paper|discussion paper', rel, re.I) else 'Report' if 'report' in t else 'Article' if 'article' in t else 'Book'
        add('NAI', i, g('title')[0], g('creator'), (g('date') or [''])[0], typ, (g('type') or [''])[0], L3.get((g('language') or [''])[0], ''),
            re.sub('^(Nordiska Afrikainstitutet).*', 'Nordic Africa Institute', p[0]) if p else '', [k for k in g('subject') if not re.search('[åäö]|^Other |^(Political Science|Statsvetenskap|Law|Juridik|Social Sciences.*|Social Anthropology|Socialantropologi|Economics|Nationalekonomi|Economics and Business|Sociology|Sociologi|Social and Economic Geography|Human Geography|Kulturgeografi|Economic Geography|Ekonomisk geografi|Globalization Studies|Globaliseringsstudier|Peace and Conflict Studies|History|Historia|Humanities|Humaniora|Media and Communications|Educational Sciences|Utbildningsvetenskap|Agricultural Science.*|Development Studies|Gender Studies|Genusstudier)$', k)], (g('description') or [''])[0],
            next((x for x in ids if x.startswith('http')), '').replace('http:', 'https:'), doi=next((re.sub(r'.*?(10\.\d)', r'\1', x) for x in ids if re.search(r'doi|^10\.', x)), ''),
            isbn=[x.split(':')[-1] for x in ids if 'isbn' in x.lower()], place='Uppsala' if 'Uppsala' in p else '', journal=rel if typ != 'Article' else '')


def unisa():
    for i, g in dc(['unisa-col_10500_24991.xml', 'unisa-col_10500_14518.xml', 'unisa-col_10500_14522.xml']):
        t = ' '.join(g('type')).lower(); d = [x for x in g('date') if 'T' not in x]
        typ = 'Thesis' if re.search('thes|dissert', t) else 'Article' if 'article' in t else None
        if not typ: LEFT.append(('UNISA', i, g('title')[0], 'type unclear: ' + t)); continue
        ds = [x for x in g('description') if len(x) > 250]
        lk = [x for x in g('identifier') if 'hdl.handle.net' in x]
        add('UNISA', i, g('title')[0], g('creator'), min(d, default=''), typ, t, L3.get((g('language') or ['en'])[0], (g('language') or ['en'])[0][:2]), (g('publisher') or ['University of South Africa'])[0],
            [k for k in g('subject') if not re.match(r'[\d.]+$|UCTD|SDG', k)], max(ds, key=len, default=''), 'https://hdl.handle.net/' + lk[0].split('handle.net/')[1] if lk else '', place='Pretoria' if typ == 'Thesis' else '')


COAR = {'c_6501': 'Article', 'c_8042': 'Working paper', 'c_2f33': 'Book', 'c_3248': 'Book chapter', 'c_93fc': 'Report', 'c_db06': 'Thesis', 'c_8544': 'Speech or statement'}
def leiden():
    for i, g in dc(['leiden.xml']):
        ty = (g('type') or [''])[0].split('/')[-1]; t = g('title')[0]; pub = ' '.join(g('publisher'))
        if ty not in COAR: LEFT.append(('ASC Leiden', i, t, 'review or other minor type')); continue
        if re.search(r'postal|egypt|aegypt|species|guineafowl|infection|wolf|suffix|ceramic|tax treat|senescence|pots for|Cura.ao|T\.A\.A|odesia', t, re.I): LEFT.append(('ASC Leiden', i, t, 'off-topic for AKSP (ancient history, biology, stamps)')); continue
        ids = g('identifier'); so = g('source')
        add('ASC Leiden', i, t, g('creator'), g('date')[0], COAR[ty], ty, L3.get((g('language') or [''])[0], ''), pub or 'Leiden University', g('subject'), (g('description') or [''])[0],
            next((x for x in ids if 'hdl.handle.net/1887' in x), ''), doi=next((re.sub(r'.*?(10\.\d{4})', r'\1', x) for x in ids + so + g('relation') if re.search(r'10\.\d{4,}/', x)), ''),
            isbn=[x for x in ids if 'isbn' in x.lower()], journal=next((x for x in so if not x.startswith(('http', '10.'))), ''))
        P['ASC Leiden'] and P['ASC Leiden'][-1].__setitem__('_asc', 'African Studies' in pub)


def wdate(t):                                                   # the date printed in a title, if there is one
    if m := re.search(r'(\d{1,2})(?:st|nd|rd|th)?[ -](' + '|'.join(MONTH) + r'),? ((?:19|20)\d\d)', plain(t)): return f'{m[3]}-{MONTH.index(m[2]) + 1:02}-{int(m[1]):02}'
    return None


def wtype(t):
    t = plain(t)
    for k, p in (('Communiqué', 'communique|session.*(authority|heads of state)|summit of the ecowas'), ('Declaration', r'^(?!.*\bsign).*declaration'), ('Annual report', 'annual report'), ('Newsletter or bulletin', 'newsletter|bulletin'),
                 ('Journal or magazine', 'journal on terr'), ('Policy or strategy', 'strategy|policy framework|education policy|counter terrorism framework|plan of action'), ('Press release or statement', 'statement|release')):
        if re.search(p, t): return k


def wp(src, files, pick):
    seen = set()
    for f in files:
        for x in json.load(open(RAW + f, encoding='utf8')):
            t = txt(x['title']['rendered'])
            if x['id'] in seen: continue
            seen.add(x['id']); body = x['content']['rendered']
            typ = pick(x, t)
            if not typ: LEFT.append((src, x['id'], t, 'news, notice or tender, or unclear: not a document')); continue
            pdfs = [p for p in re.findall(r'https?://[^"\s<>]*\.pdf', body + ' ' + x['link']) if re.search(r'ecowas\.int|igad\.int|caert', p)]
            lang = 'fr' if re.search(r'\b(des|du|et|sur)\b', plain(t)) else 'en'
            org = {'ECOWAS': 'Economic Community of West African States (ECOWAS)', 'IGAD': 'Intergovernmental Authority on Development (IGAD)', 'ACSRT': 'African Centre for the Study and Research on Terrorism (ACSRT)'}[src]
            y = re.search(r'\b(20[012]\d)\b(?!\s*[-–])', t)
            date = wdate(t) or (x['date'][:10] if src != 'ACSRT' else (y[1] if y else ''))
            add(src, f"{src.lower()}-post-{x['id']}", t.title() if t.isupper() and 0 else t, [org], date, typ, 'website post', lang, org, [], txt(body)[:1200], x['link'], pdfs[0] if pdfs else '', study=False, africa=True)


def run():
    worldbank(); nai(); unisa(); leiden()
    wp('ECOWAS', ['ecowas2-00.json', 'ecowas2-01.json', 'ecowas3-00.json', 'ecowas-01.json'], lambda x, t: wtype(t) if re.search(r'communiqu|declaration|statement|heads of state|report$|summit of', plain(t)) and wtype(t) and not re.search(r'\bsign|holds summit|attends|opens|publishes', plain(t)) and (len(txt(x['content']['rendered'])) > 200 or '.pdf' in x['content']['rendered']) else None)
    wp('IGAD', ['igad-00.json', 'igad-01.json'], lambda x, t: ({52: wtype(t) if re.search(r'communiqu|statement|call to action', plain(t)) else None}.get(52 if 52 in x['categories'] else 0)) or ('Press release or statement' if 'Call to Action' in t else None) if 52 in x['categories'] else
       'Working paper' if 280 in x['categories'] else 'Briefing note' if 281 in x['categories'] else None if 256 in x['categories'] else wtype(t) or ('Briefing note' if 'Policy-Brief' in x['content']['rendered'] else 'Report') if 92 in x['categories'] or 224 in x['categories'] else None)
    wp('ACSRT', ['acsrt-00.json'], lambda x, t: None if re.search(r'decision on|ex[ .-]cl|expression of interest|request for|call for|flyer|^about|german embassy|international c|courses|^first regional|horn of africa is|with the support', plain(t)) or {72, 75, 6} & set(x['categories']) and not re.search('Declaration', t) else
       wtype(t) or ('Article' if {49, 10, 57} & set(x['categories']) and x['link'].endswith('.pdf') else 'Dataset' if 'Numerical' in t else 'Image or map' if 'Maps' in t else 'Report' if {9, 47} & set(x['categories']) else 'Press release or statement' if 77 in x['categories'] else None))


# ---- duplicates ---------------------------------------------------------------------------------
STOP = set('the of and a an in on for to at by from with le la les de des du et en sur the its their as is'.split())
words = lambda s: frozenset(w for w in re.findall(r'\w+', plain(s)) if w not in STOP and len(w) > 1)
nu = lambda s: re.sub(r'^https?://(www\.|dx\.)?', '', s or '').rstrip('/').lower()
ORD = {w: str(i) for i, w in enumerate('zero first second third fourth fifth sixth seventh eighth ninth tenth'.split())}
for i, t in enumerate('twenty thirty forty fifty sixty seventy'.split(), 2): ORD.update({f'{t}-{o}': str(i * 10 + j) for j, o in enumerate('x first second third fourth fifth sixth seventh eighth ninth'.split())}); ORD[t[:-1] + 'ieth'] = str(i * 10)
def nums(t):                                                    # session numbers and years that tell a series apart
    t = plain(t)
    return frozenset([v for k, v in ORD.items() if re.search(r'(?<![\w-])' + k + r'(?![\w-])', t)] + [re.sub('^0+', '', x) for x in re.findall(r'\d+', t)] + re.findall(r'\b(q[1-4])\b', t))


def card(r): return dict(r, _t=nt(r['title']), _h=nt(re.split(r'[:–]| - ', r['title'])[0]), _w=words(r['title']), _n=nums(r['title']), _u={nu(x) for x in (r['link'], r['pdf']) if '/' in nu(x)}, _no=nt(r['number']))


def why(a, b):
    """'' = different, '=...' = duplicate, '~...' = look-alike that stays but is listed"""
    if a['_t'] == b['_t']: return '=same title'
    if a['_u'] & b['_u']: return '=same link'
    if a['doi'] and a['doi'] == b['doi']: return '=same DOI'
    if set(a['isbn']) & set(b['isbn']): return '=same ISBN'
    if len(a['_no']) > 4 and a['_no'] == b['_no']: return '=same document number'
    j = len(a['_w'] & b['_w']) / max(1, len(a['_w'] | b['_w']))
    inside = min(len(a['_w']), len(b['_w'])) >= 4 and (a['_w'] <= b['_w'] or b['_w'] <= a['_w'])
    if j < .55 and not inside: return ''
    s = difflib.SequenceMatcher(None, a['_t'], b['_t']).ratio()
    same = a['_n'] == b['_n'] and (not a['date'] or not b['date'] or a['date'][:4] == b['date'][:4])
    if same and (s > .9 or inside and j > .5 or j > .85): return '=nearly the same title'
    return '~similar title' if s > .8 or inside or j > .7 else ''


def oldcard(md, id, src):
    g = lambda *k: next((v for a, v in md if a in k and v), '')
    return card(dict(source=src, source_id=id, title=clean(g('dc.title')) or id, date=(re.search(r'(19|20)\d\d', g('dc.date.issued', 'dc.date')) or [''])[0], link=g('dc.source.uri'), pdf='', number=g('aksp.document.number', 'akb.documentrefernce'),
                     doi=g('dc.identifier.doi').lower(), isbn=[re.sub(r'\W', '', g('dc.identifier.isbn'))] if g('dc.identifier.isbn') else []))


AGENT, HOSTS, LAST = 'library-feed-check/1.0', {}, {}
def allowed(url):                                               # every address, redirects included, must be allowed by its own site
    h = up.urlsplit(url).netloc
    if h not in HOSTS:
        p = rp.RobotFileParser()
        try:
            with u.urlopen(u.Request(f'https://{h}/robots.txt', headers={'User-Agent': AGENT}), timeout=40) as x: t = x.read().decode('utf8', 'replace')
            p.parse([] if t.lstrip().startswith('<') else [l.replace('Allow:*', 'Allow: /') for l in t.splitlines()])
        except urllib.error.HTTPError as e: p.parse([] if e.code in (404, 410) else ['User-agent: *', 'Disallow: /'])
        except Exception: p.parse(['User-agent: *', 'Disallow: /'])
        HOSTS[h] = p; LAST[h] = time.time()
    return all(HOSTS[h].can_fetch(a, url) for a in (AGENT, 'ClaudeBot', 'anthropic-ai', 'Claude-User'))


def wait(url):
    h = up.urlsplit(url).netloc; time.sleep(max(0, LAST.get(h, 0) + 10 - time.time())); LAST[h] = time.time()


class Redirect(u.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, hd, new):
        if not allowed(new): raise PermissionError('robots.txt of ' + up.urlsplit(new).netloc + ' does not allow the redirect')
        wait(new); return super().redirect_request(req, fp, code, msg, hd, new)
OPEN = u.build_opener(Redirect())


def fetch(url, n=None):
    url = up.quote(url, safe=":/?&=%#+,;()@!$*'~")
    if not allowed(url): raise PermissionError('robots.txt does not allow ' + up.urlsplit(url).netloc)
    wait(url); hd = {'User-Agent': AGENT}
    if n: hd['Range'] = f'bytes=0-{n}'
    with OPEN.open(u.Request(url, headers=hd), timeout=90) as h: return h.status, h.headers, h.read(n) if n else h.read(), h.url


def enrich(r):                                                  # NAI and UNISA: the file link comes from a richer record in the same official feed
    if r['source'] == 'NAI':
        x = fetch('https://nai.diva-portal.org/dice/oai?verb=GetRecord&metadataPrefix=swepub_mods&identifier=' + r['source_id'])[2].decode('utf8', 'replace')
        if m := re.search(r'https?://[^<"]*smash/get/(diva2:\d+)/FULLTEXT\d+[^<"]*', x): r['pdf'] = m[0].replace('http:', 'https:'); r['link'] = 'https://nai.diva-portal.org/smash/record.jsf?pid=' + m[1]
    if r['source'] == 'UNISA':
        x = fetch('https://ir.unisa.ac.za/oai/request?verb=GetRecord&metadataPrefix=xoai&identifier=' + r['source_id'])[2].decode('utf8', 'replace')
        f = [html.unescape(y) for y in re.findall(r'https?://[^<"]*/bitstream/[^<"]*?\.pdf(?=<)', x, re.I)]
        if f: r['pdf'] = f[0]


def check(r):
    """The PDF when there is one (it is the document itself), otherwise the record page."""
    try:
        enrich(r)
        if r['source'] in ('NAI', 'UNISA') and not r['pdf']: r['_bad'] = 'no public PDF'; r['_s'] = ''; return False
        k = 'pdf' if r['pdf'] else 'link'; st, hd, body, _ = fetch(r[k], 2000)
        r['_s'] = f"{k} {st} {hd.get('Content-Type', '')[:30]}"; r['_len'] = hd.get('Content-Range', '').split('/')[-1]; r['_hash'] = hashlib.md5(body).hexdigest()
        if k == 'pdf' and not body.lstrip().startswith(b'%PDF'): r['_bad'] = 'not a PDF'; return False
        return True
    except Exception as e: r['_bad'] = 'link'; r['_s'] = repr(e)[:120]; return False


if __name__ == '__main__':
    import os; os.makedirs(OUT, exist_ok=True); run()
    ref = [oldcard(x['md'], x['handle'], 'AKSP test record') for x in json.load(open(RAW + 'aksp-items.txt', encoding='utf8'))]
    ref += [oldcard(x['md'], x['handle'], 'old AU record') for x in map(json.loads, open(B + 'migration/au.jsonl', encoding='utf8'))]
    print('candidates', {k: len(v) for k, v in P.items()}, 'compared with', len(ref), flush=True)
    kept, dups, look, bad = [], [], [], []
    for src in COLLS:
        pool = P[src]
        if src == 'ASC Leiden': pool.sort(key=lambda r: not r.get('_asc'))
        if src in ('World Bank', 'NAI', 'UNISA'):                # spread over types and countries instead of the first 20
            g = collections.defaultdict(list)
            for r in pool: g[(r['type'], (r['countries'] or [''])[0])].append(r)
            pool = [x for row in __import__('itertools').zip_longest(*g.values()) for x in row if x]
        n = 0
        for r in pool:
            if n >= N: break
            c = card(r); hit = None; la = []
            for o in kept + ref:
                w = why(c, o)
                if w[:1] == '=': hit = (w[1:], o); break
                if w: la.append((w[1:], o))
            if hit: dups.append((r, *hit)); continue
            if not r['link'] or not r['date'] and src != 'ACSRT': LEFT.append((src, r['source_id'], r['title'], 'no link or date')); continue
            if not check(c): bad.append(c); continue
            twin = next((o for o in kept if c['pdf'] and o['pdf'] and (o['_len'], o['_hash']) == (c['_len'], c['_hash'])), None)
            if twin: dups.append((r, 'same file size, same file', twin)); continue
            for k in ('link', 'pdf'): r[k] = c[k]
            kept.append(c); look += [(r, *x) for x in la]; n += 1
        print(src, 'kept', n, flush=True)
    J = lambda v: ' | '.join(v) if isinstance(v, list) else v
    cols = [k for k in kept[0] if not k.startswith('_')]
    with open(OUT + 'sample.json', 'w', encoding='utf8') as f: json.dump([{k: r[k] for k in cols} | {'link_check': r['_s'], 'source_date': TODAY} for r in kept], f, ensure_ascii=False, indent=1)
    def out(name, head, rows):
        with open(OUT + name, 'w', encoding='utf-8-sig', newline='') as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
    out('duplicates-removed.csv', ['source', 'id', 'title', 'reason', 'copy of (source)', 'copy of (id)', 'copy of (title)'], [(r['source'], r['source_id'], r['title'], w, o['source'], o['source_id'], o['title']) for r, w, o in dups])
    out('look-alikes-kept.csv', ['source', 'title', 'date', 'reason', 'similar to (source)', 'id', 'title', 'date'], [(r['source'], r['title'], r['date'], w, o['source'], o['source_id'], o['title'], o['date']) for r, w, o in look])
    out('left-out.csv', ['source', 'id', 'title', 'reason'], LEFT + [(r['source'], r['source_id'], r['title'], f"link failed: {r['_bad']} {r['_s']}") for r in bad])
    print('kept', len(kept), 'duplicates', len(dups), 'look-alikes', len(look), 'bad links', len(bad), 'left out', len(LEFT))
