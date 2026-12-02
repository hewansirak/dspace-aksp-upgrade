"""Writes 50 varied records as an import package. DSpace reads it from /saf/sample50."""
import json, os, random, re, shutil, sys
from xml.sax.saxutils import escape, quoteattr
from mapping import *
sys.stdout.reconfigure(encoding='utf8')
STORE = 'D:/AKSP/work/home/dspace/6.2/assetstore'


def xml(path, schema, rows):
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(f'<?xml version="1.0" encoding="utf-8" standalone="no"?>\n<dublin_core schema="{schema}">\n')
        for k, v in rows:
            p = k.split('.')[1:]
            f.write(f'  <dcvalue element="{p[0]}" qualifier="{p[1] if len(p) > 1 else "none"}">{escape(v)}</dcvalue>\n')
        f.write('</dublin_core>\n')


def write(rec, d):
    os.makedirs(d)
    xml(d + '/dublin_core.xml', 'dc', [x for x in rec['md'] if x[0].startswith('dc.')])
    xml(d + '/metadata_aksp.xml', 'aksp', [x for x in rec['md'] if x[0].startswith('aksp.')])
    open(d + '/collections', 'w', newline='\n').write('\n'.join(rec['cols']) + '\n')
    used = set()
    with open(d + '/contents', 'w', encoding='utf8', newline='\n') as f:
        for o in rec['files']:
            i = o['id']
            src = f'{STORE}/{i[:2]}/{i[2:4]}/{i[4:6]}/{i}'
            assert os.path.getsize(src) == o['size'], (rec['handle'], src)
            base, ext = os.path.splitext(re.sub(r'[\/:*?"<>|\t\r\n]+', ' ', o['name']).strip())
            n = base[:100].strip() + ext
            while n.lower() in used: n = base[:95].strip() + f' {len(used) + 1}' + ext
            used.add(n.lower())
            os.link(src, f'{d}/{n}')                                  # no second copy on disk
            f.write(f'{n}\tbundle:ORIGINAL\n')


if __name__ == '__main__':
    recs = [convert(json.loads(l), '2026-12-02') for l in open('au.jsonl', encoding='utf8')]
    share_between_languages(recs)
    random.seed(50)
    random.shuffle(recs)
    pick, seen = [], set()
    def take(n, cond):
        for r in recs:
            if n == 0: break
            t = (plain(get(r, 'dc.title')[0]), tuple(get(r, 'dc.language.iso')))
            size = sum(f['size'] for f in r['files'])
            if t in seen or size > 15e6 or not cond(r): continue
            seen.add(t); pick.append(r); n -= 1
    hn = lambda r: int(r['handle'].split('/')[1])
    L = lambda r, l: get(r, 'dc.language.iso') == [l]
    for l in ('en', 'fr', 'ar', 'pt'): take(3, lambda r: r['cols'][0] == 'AKSP/9' and L(r, l) and hn(r) > 89000)
    take(8, lambda r: r['cols'][0] == 'AKSP/8')
    take(5, lambda r: r['cols'][0] == 'AKSP/10' and r['files'])
    take(1, lambda r: r['cols'][0] == 'AKSP/10' and L(r, 'fr'))
    take(1, lambda r: r['cols'][0] == 'AKSP/10' and L(r, 'ar'))
    for c in (3, 4, 6, 7, 7, 11, 12, 13, 14, 16, 17, 19, 22, 24, 27, 29, 30, 33, 38, 46, 49): take(1, lambda r: r['cols'][0] == f'AKSP/{c}' and r['files'])
    take(50 - len(pick), lambda r: r['cols'][0] == 'AKSP/55')
    while len(pick) < 50: take(1, lambda r: bool(r['files']))
    out = 'saf/sample50'
    if os.path.exists(out): shutil.rmtree(out)
    for i, r in enumerate(pick[:50], 1): write(r, f'{out}/item_{i:02}')
    print(len(pick), 'records,', sum(bool(r['files']) for r in pick), 'with files,', sum(len(r['files']) for r in pick), 'files,',
          round(sum(f['size'] for r in pick for f in r['files']) / 1e6), 'MB,', len({r['cols'][0] for r in pick}), 'collections')
    json.dump([r['handle'] for r in pick], open('saf/sample50-handles.json', 'w'))
