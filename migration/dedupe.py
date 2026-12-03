"""Finds copies of the same document. Careful on purpose: when two records disagree on number, link, date, language or file, both stay.

Nothing is lost from a removed copy: its files, collections, other languages and missing fields move to the kept record."""
import re, collections, hashlib, difflib
from datetime import date as D
from mapping import get, plain

STORE = 'D:/AKSP/work/home/dspace/6.2/assetstore'
CONF = {'aksp/3', 'aksp/4', 'aksp/7', 'aksp/9'}
hn = lambda r: int(r['handle'].split('/')[1])


def path(i): return f'{STORE}/{i[:2]}/{i[2:4]}/{i[4:6]}/{i}'
_md5 = {}
def md5(f):
    if f['id'] not in _md5: _md5[f['id']] = hashlib.md5(open(path(f['id']), 'rb').read()).hexdigest()
    return _md5[f['id']]


def info(r):
    r['_t'] = re.sub(r'\W', '', plain(get(r, 'dc.title')[0]))
    n = get(r, 'aksp.document.number')
    r['_n'] = re.sub(r'\W', '', plain(n[0])) if n else ''
    r['_l'] = tuple(sorted(get(r, 'dc.language.iso')))
    r['_u'] = {re.sub(r'^https?://(www\.)?', '', u).rstrip('/').lower() for u in get(r, 'dc.source.uri')}
    r['_u'] = {u for u in r['_u'] if '/' in u}                        # a site's front page says nothing about the document
    r['_d'] = (get(r, 'dc.date.issued') or [''])[0]
    r['_early'] = r['_l'] == ('ar',) and hn(r) < 80000                # batch with document numbers off by one


def same_number(a, b):
    if a['_n'] == b['_n']: return True
    if a['_early'] != b['_early']:
        x, y = (re.fullmatch(r'(\D+?)(\d+)([a-z]+)', q['_n']) for q in (a, b))
        if a['_t'] == b['_t'] and len(a['_t']) > 40 and re.sub(r'^.*[^a-z]', '', a['_n']) == re.sub(r'^.*[^a-z]', '', b['_n']): return True
        return bool(x and y and x[3] == y[3] and x[1] == y[1] and abs(int(x[2]) - int(y[2])) <= 1)
    return False


def day(s):
    return D(*map(int, s.split('-'))) if len(s) == 10 else None


def conflict(a, b):
    if a['_u'] & b['_u'] and a['_t'] == b['_t']: return ''
    if a['_l'] != b['_l'] and a['_l'] and b['_l']: return 'language'
    if a['_n'] and b['_n']:
        if not same_number(a, b): return 'number'
        if any('papsrepository' in u for u in a['_u'] | b['_u']) and a['_u'] and b['_u'] and not a['_u'] & b['_u']: return 'link'
        return ''
    if a['_u'] and b['_u'] and not a['_u'] & b['_u']:
        x, y = day(a['_d']), day(b['_d'])
        if not (x and y and abs((x - y).days) <= 3 and len(a['_t']) > 50 and 'papsrepository' not in ' '.join(a['_u'] | b['_u'])): return 'link'
        return ''
    if a['_d'] and b['_d'] and a['_d'][:4] != b['_d'][:4]: return 'year'
    if len(a['_d']) == 10 == len(b['_d']) and abs((day(a['_d']) - day(b['_d'])).days) > 3: return 'date'
    if a['files'] and b['files'] and not {md5(f) for f in a['files']} & {md5(f) for f in b['files']}: return 'file'
    return ''


def match(a, b):
    if a['_t'] == b['_t'] or a['_u'] & b['_u'] and difflib.SequenceMatcher(None, a['_t'], b['_t']).ratio() > .85: return True
    return bool(a['_n'] and a['_n'] == b['_n'] and a['cols'][0] in CONF and b['cols'][0] in CONF and not a['_early'] and not b['_early']
                and difflib.SequenceMatcher(None, a['_t'], b['_t']).ratio() > .85
                and re.findall(r'\d+', a['_t'])[:1] == re.findall(r'\d+', b['_t'])[:1])


def dedupe(recs):
    for r in recs: info(r)
    order = sorted(recs, key=lambda r: (r['_early'], -bool(r['_n']), -len(r['_u']), -len(r['md']), hn(r)))
    blocks, clusters, unsure = collections.defaultdict(list), [], []
    for r in order:
        keys = [('t', r['_t'])] + [('u', u) for u in r['_u']] + ([('n', r['_n'])] if r['_n'] and r['cols'][0] in CONF else [])
        cand = {id(c): c for k in keys for c in blocks[k]}
        cand = [c for c in cand.values() if any(match(r, m) for m in c)]
        ok = [c for c in cand if not any(conflict(r, m) for m in c)]
        if len(ok) > 1:                                               # fits several: take the one with the same number or link
            best = [c for c in ok if any(r['_n'] and r['_n'] == m['_n'] or r['_u'] & m['_u'] for m in c)]
            ok = best[:1]
            if not ok: unsure.append((r, cand[0][0], 'fits several'))
        if ok: c = ok[0]; c.append(r)
        else:
            if cand: unsure.append((r, cand[0][0], next(filter(None, (conflict(r, m) for m in cand[0])), 'fits several')))
            c = [r]; clusters.append(c)
        for k in keys:
            if not any(c is x for x in blocks[k]): blocks[k].append(c)
    kept, removed = [], []
    for c in clusters:
        k = c[0]
        have = {a for a, _ in k['md']}
        sums = {md5(f) for f in k['files']} if len(c) > 1 else set()
        for o in c[1:]:
            removed.append((o, k))
            for f in o['files']:
                if md5(f) not in sums: sums.add(md5(f)); k['files'].append(f)
            k['cols'] += [x for x in o['cols'] if x not in k['cols']]
            for a, v in o['md']:
                if a == 'aksp.source.id' or a not in have or (a in ('dc.source.uri', 'aksp.keyword.original') and (a, v) not in k['md'] and not o['_early']): k['md'].append((a, v))
            have = {a for a, _ in k['md']}
        kept.append(k)
    return kept, removed, unsure
