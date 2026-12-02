"""Checks the full AU import: every record, collection, metadata value and file checksum, plus 20 files opened over the web."""
import collections, hashlib, json, os, random, subprocess, sys, urllib.request
import xml.etree.ElementTree as E
sys.stdout.reconfigure(encoding='utf8')
P = 'saf/au'


def sql(q):
    r = subprocess.run(['docker', 'exec', 'aksp-db-1', 'psql', '-U', 'dspace', '-d', 'dspace', '-Atc', f'select row_to_json(x) from ({q}) x'],
                       capture_output=True, text=True, encoding='utf8', check=True)
    return [json.loads(l) for l in r.stdout.splitlines()]


exp = json.load(open('saf/au-expected.json'))
m = dict(l.split() for l in open('saf/au.map'))
hid = {r['handle']: r['resource_id'] for r in sql('select handle, resource_id from handle where resource_type_id=2 and resource_id is not null')}
items = {r['uuid']: r for r in sql('select uuid, in_archive, withdrawn, discoverable from item')}
meta = collections.defaultdict(list)
for r in sql("select dspace_object_id o, s.short_id||'.'||f.element||coalesce('.'||f.qualifier,'') k, text_value v from metadatavalue m join metadatafieldregistry f using(metadata_field_id) join metadataschemaregistry s using(metadata_schema_id) join item i on i.uuid=m.dspace_object_id"):
    meta[r['o']].append((r['k'], r['v']))
cols = collections.defaultdict(set)
for r in sql('select ci.item_id i, h.handle h from collection2item ci join handle h on h.resource_id=ci.collection_id'): cols[r['i']].add(r['h'])
files = collections.defaultdict(list)
for r in sql("select ib.item_id i, b.checksum c, b.uuid u, b.size_bytes s from item2bundle ib join metadatavalue m on m.dspace_object_id=ib.bundle_id and m.text_value='ORIGINAL' join bundle2bitstream bb on bb.bundle_id=ib.bundle_id join bitstream b on b.uuid=bb.bitstream_id where not b.deleted"):
    files[r['i']].append(r)

bad = collections.Counter()
dirs = os.listdir(P)
for d in dirs:
    h = m.get(d)
    if not h or h not in hid: bad['missing record'] += 1; continue
    u = hid[h]
    if not (items[u]['in_archive'] and items[u]['discoverable'] and not items[u]['withdrawn']): bad['not public'] += 1
    want = []
    for f, s in (('dublin_core.xml', 'dc'), ('metadata_aksp.xml', 'aksp')):
        for e in E.parse(f'{P}/{d}/{f}').getroot():
            q = e.get('qualifier')
            want.append((s + '.' + e.get('element') + ('' if q == 'none' else '.' + q), e.text))
    if collections.Counter(want) - collections.Counter(meta[u]):
        bad['metadata differs'] += 1
        if bad['metadata differs'] < 4: print(h, list((collections.Counter(want) - collections.Counter(meta[u])).items())[:2])
    if cols[u] != set(open(f'{P}/{d}/collections').read().split()): bad['collection differs'] += 1
    names = [l.split('\t')[0] for l in open(f'{P}/{d}/contents', encoding='utf8').read().splitlines()]
    if sorted(hashlib.md5(open(f'{P}/{d}/{n}', 'rb').read()).hexdigest() for n in names) != sorted(f['c'] for f in files[u]): bad['file differs'] += 1
print('expected', exp)
print('records in DSpace', len(items), '| files', sum(map(len, files.values())), '| problems', dict(bad) or 'none')
random.seed(20)
allf = [f for v in files.values() for f in v]
ok = 0
for f in random.sample(allf, min(20, len(allf))):
    b = urllib.request.urlopen(f"http://127.0.0.1:8080/server/api/core/bitstreams/{f['u']}/content", timeout=120).read()
    ok += hashlib.md5(b).hexdigest() == f['c'] and len(b) == f['s']
print('files opened over the web:', ok, 'of 20')
