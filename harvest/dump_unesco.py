"""UNESCO records from the old AKB database dump, cleaned for AKSP (no website is contacted).
Input: work/dump-unesco/unesco.jsonl (exported from the local copy of the old database).
Keeps: records about Africa, in AU working languages (plus Swahili), with an AKSP subject; one record per document.
Duplicates are removed inside the dump (same UNESDOC link, or same title and year) and against AKSP and the old AU records.
Links are not checked: unesdoc.unesco.org closes itself to Anthropic's crawlers in robots.txt.
Writes import packages to migration/saf/dump-unesco and lists to reports/dump-unesco. Run with run_dump_unesco.sh in Docker."""
import collections, csv, json, os, random, re, sys
import build_sample as bs
import build_more as bm
from build_sample import P, LEFT, add, plain
from mapping import places

B = bs.B
SRC = 'UNESCO'
bs.COLLS[SRC] = 2761
RAW = B + 'work/dump-unesco/'
OUT = B + 'reports/dump-unesco/'
bm.SAF = B + 'migration/saf/dump-unesco/'
LANG = {'eng': 'en', 'fre': 'fr', 'spa': 'es', 'ara': 'ar', 'por': 'pt', 'swa': 'sw', 'mul': 'mul'}
TYPE = {'programme and meeting document': 'Conference document', 'conference_material': 'Conference document', 'article': 'Article',
        'book part': 'Book chapter', 'book': 'Book', 'mission_reports': 'Report', 'periodical issue': 'Journal or magazine',
        'thesis': 'Thesis', 'still image': 'Image or map', 'infographics_and_posters': 'Image or map',
        'cartographic_material_atlas_maps': 'Image or map', 'moving image': 'Audio or video', 'statistical_works': 'Report'}
OTHER_REGIONS = {'latin america', 'europe', 'asia', 'caribbean', 'asia and the pacific', 'pacific', 'north america',
                 'south asia', 'oceania', 'latin america and the caribbean', 'arab states', 'world', 'developing countries'}


def about_africa(cov, title):
    cs, _ = places(' '.join(cov), cov, [], False)
    if cs: return True
    afr = any('afri' in plain(c) for c in cov)
    others = sum(1 for c in cov if c.strip().lower() in OTHER_REGIONS)
    if cov: return afr and others <= 1
    return 'afri' in plain(title)


AU_SUBJECTS = {'African Union', 'Agenda 2063', 'AU treaties and legal instruments', 'AU decisions and declarations', 'Pan-African Parliament (PAP)'}
AU_TITLE = re.compile(r"\bAfrican Union\b|\bUnion africaine\b|\bUni[ãa]o Africana\b|\bUni[óo]n Africana\b|\bO\.?A\.?U\b|\bO\.?U\.?A\b|\bOrgani[sz]ation of African Unity\b|\bAgenda 2063\b|\bPan-African Parliament\b", re.I)
FROM_YEAR = '1990'


def same_doc(a, b):
    """Guards against look-alike titles that are different documents."""
    tc = lambda r: set(places(r['title'], [], [], False)[0])
    if tc(a) != tc(b): return False                                                       # e.g. "Malawi: ..." vs "Zimbabwe: ..."
    if len(a['_w']) <= 2:                                                                  # generic titles such as "Proceedings" or "Sudan"
        return a['date'] == b.get('date') and sorted(a.get('authors', [])) == sorted(b.get('authors', [])) and a['_t'] == b['_t']
    return True


def load():
    seen_link, seen_title = set(), set()
    for line in open(RAW + 'unesco.jsonl', encoding='utf8'):
        r = json.loads(line); h = r['handle']
        g = lambda k: [v.strip() for a, v in r['md'] if a == k and v and v.strip()]
        title = (g('dc.title') or [''])[0]
        if not title: LEFT.append((SRC, h, '', 'no title')); continue
        langs = g('dc.language.iso'); lang = next((LANG[l] for l in langs if l in LANG), None)
        if langs and lang is None: LEFT.append((SRC, h, title, 'language not used by the AU: ' + ', '.join(langs))); continue
        cov = g('dc.coverage.spatial')
        if not about_africa(cov, title): LEFT.append((SRC, h, title, 'not about Africa: ' + ', '.join(cov[:4]))); continue
        link = next((v for v in g('dc.source.uri') + g('dc.identifier') if 'unesdoc.unesco.org' in v), (g('dc.source.uri') or [''])[0])
        date = (re.search(r'(1[89]|20)\d\d', ' '.join(g('dc.date.issued'))) or [''])[0]
        key_t = (plain(title), date)
        if link in seen_link or key_t in seen_title: LEFT.append((SRC, h, title, 'copy inside the old UNESCO set')); continue
        seen_link.add(link); seen_title.add(key_t)
        if date < FROM_YEAR: LEFT.append((SRC, h, title, 'before ' + FROM_YEAR + ' (kept in the old dump for later)')); continue
        orig = (g('dc.type') or [''])[0]
        notes = ' '.join(g('dc.description'))
        add(SRC, h, title, g('dc.contributor.creator'), date, TYPE.get(orig, 'Other'), orig, lang or '',
            (g('dc.publisher') or ['UNESCO'])[0], cov + g('dc.subject')[:20], notes if len(notes) > 200 else '', link, place='Paris', africa=True)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    load()
    print('candidates', len(P[SRC]), 'left out so far', len(LEFT), flush=True)
    real = [x for x in json.load(open(RAW + 'aksp-items.txt', encoding='utf8')) if ['aksp.source.name', 'SAMPLE DATA'] not in x['md']]
    ref = [bs.oldcard(x['md'], x['handle'], 'AKSP record') for x in real]
    ref += [bs.oldcard(x['md'], x['handle'], 'old AU record') for x in map(json.loads, open(B + 'migration/au.jsonl', encoding='utf8'))]
    # every record is compared with every earlier record that shares its link or at least two of its rarer title words
    for r in P[SRC]:                                   # partner records: AU subjects only when the title is about the AU
        if not AU_TITLE.search(r['title']): r['subjects'] = [s for s in r['subjects'] if s not in AU_SUBJECTS]
    cards = [bs.card(r) for r in P[SRC] if r['subjects'] or LEFT.append((SRC, r['source_id'], r['title'], 'no AKSP subject found'))]
    df = collections.Counter(w for c in cards + ref for w in c['_w'])
    rare = lambda c: [w for w in c['_w'] if df[w] <= 300] or sorted(c['_w'], key=lambda w: df[w])[:2]
    idx, by_url, same_auth = collections.defaultdict(list), collections.defaultdict(list), {}
    def put(c):
        for w in rare(c): idx[w].append(c)
        for x in c['_u']: by_url[x].append(c)
    for o in ref: put(o)
    kept, dups = [], []
    for c in cards:
        k = (c['_t'], tuple(sorted(c['authors'])))
        if c['authors'] and k in same_auth and same_doc(c, same_auth[k]): dups.append((c, 'same title and authors, other year', same_auth[k])); continue
        hits = collections.Counter(id(o) for w in rare(c) for o in idx[w])
        objs = {id(o): o for w in rare(c) for o in idx[w]}
        need = min(2, len(rare(c)))
        near = [objs[i] for i, n in hits.items() if n >= need] + [o for x in c['_u'] for o in by_url[x]]
        hit = next(((w[1:], o) for o in near for w in [bs.why(c, o)] if w[:1] == '=' and same_doc(c, o)), None)
        if hit: dups.append((c, *hit)); continue
        c['_s'] = 'not checked (unesdoc robots.txt)'
        kept.append(c); put(c); same_auth[k] = c
    print('kept', len(kept), 'duplicates', len(dups), 'left out', len(LEFT), flush=True)
    bm.saf(kept)
    J = lambda v: ' | '.join(v) if isinstance(v, list) else v
    cols = ['source_id', 'title', 'type', 'type_original', 'date', 'lang', 'subjects', 'countries', 'regions', 'authors', 'publisher', 'link']
    def out(name, head_, rows):
        with open(OUT + name, 'w', encoding='utf-8-sig', newline='') as f: w = csv.writer(f); w.writerow(head_); w.writerows(rows)
    out('kept.csv', cols, [[J(r[k]) for k in cols] for r in kept])
    random.seed(1)
    out('sample-for-review.csv', cols, [[J(r[k]) for k in cols] for r in random.sample(kept, min(40, len(kept)))])
    out('duplicates-removed.csv', ['old AKB record', 'title', 'reason', 'copy of (source)', 'copy of (id)', 'copy of (title)'],
        [(r['source_id'], r['title'], w, o['source'], o['source_id'], o['title']) for r, w, o in dups])
    out('left-out.csv', ['source', 'old AKB record', 'title', 'reason'], LEFT)
    s = collections.Counter
    print('types', s(r['type'] for r in kept).most_common(), '\nlanguages', s(r['lang'] for r in kept).most_common(),
          '\ndecades', sorted(s((r['date'] or '????')[:3] + '0s' for r in kept).items()),
          '\nreasons left out', s(x[3].split(':')[0] for x in LEFT).most_common())
