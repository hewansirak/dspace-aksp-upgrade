"""Writes every AKSP record (handle and metadata) to a JSON list, for the duplicate check of a new harvest round.
Usage: python harvest/export_items.py <output file>. Reads only; uses the admin sign-in from dspace10/.env."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dspace10'))
from setup_roles import Api

api, out, p = Api(), [], 0
while True:
    r = api('GET', f'/discover/search/objects?dsoType=ITEM&size=100&page={p}')['_embedded']['searchResult']
    for o in r['_embedded']['objects']:
        it = o['_embedded']['indexableObject']
        out.append({'handle': it['handle'], 'md': [[k, v['value']] for k, vs in sorted(it['metadata'].items()) for v in vs]})
    p += 1
    if p >= r['page']['totalPages']: break
json.dump(out, open(sys.argv[1], 'w', encoding='utf8'), ensure_ascii=False)
print(len(out), 'records')
