"""Tests the AKSP set-up on this PC: filters, search, browse, feeds, duplicate warning and approval. Removes its own test record."""
import json, sys, urllib.request as u, urllib.parse as q, urllib.error
from setup_roles import Api, A
sys.stdout.reconfigure(encoding='utf8')
bad = 0
def T(name, ok, note=''):
    global bad; bad += not ok; print('OK  ' if ok else 'FAIL', name, note)
g = lambda p: json.load(u.urlopen(u.Request(A + p if p.startswith('/') else p), timeout=60))
raw = lambda p: u.urlopen(p, timeout=60).read().decode('utf8', 'replace')
def count(**f): return g('/discover/search/objects?dsoType=item&size=1&' + q.urlencode(f))['_embedded']['searchResult']['page']['totalElements']

total = count()
T('records searchable', total > 0, total)
for f in ('country', 'region', 'subject', 'doctype', 'language'):
    v = g(f'/discover/facets/{f}?size=100&dsoType=item')['_embedded']['values']
    wrong = [x['label'] for x in v[:12] if count(**{f'f.{f}': x['label'] + ',equals'}) != x['count']]
    T('filter ' + f, v and not wrong, f'{len(v)} values {wrong}')
T('filter year', 0 < count(**{'f.dateIssued': '[2015 TO 2019],equals'}) < total, count(**{'f.dateIssued': '[2015 TO 2019],equals'}))
T('filters combined', 0 < count(**{'f.language': 'French,equals', 'f.region': 'Continental,equals'}) < total)
T('search in title', count(query='peace') > 0, count(query='peace'))
T('full-text search', count(query='fulltext:africa*') > 0, count(query='fulltext:africa*'))
T('search in Arabic', count(query='مقرر') > 0, count(query='مقرر'))
for b in ('subject', 'country', 'doctype'): T('browse by ' + b, g(f'/discover/browses/{b}/entries?size=5')['page']['totalElements'] > 0)
x = raw('http://127.0.0.1:8080/server/oai/request?verb=ListRecords&metadataPrefix=oai_dc'); T('feed for other repositories (OAI)', '<dc:title>' in x)
x = raw('http://127.0.0.1:8080/server/opensearch/search?query=africa&format=rss'); T('RSS feed', '<item>' in x)

api = Api()
voc = api('GET', '/submission/vocabularies/aksp-subjects/entries?filter=peace&exact=false&size=20')
T('subject list in the form', any(e['display'].lower().startswith('peace') for e in voc['_embedded']['entries']), voc['page']['totalElements'])
col = next(c for c in api('GET', '/core/collections?size=200')['_embedded']['collections'] if c['handle'] == 'AKSP/16')
title = g('/discover/search/objects?dsoType=item&size=1&sort=dc.title,ASC')['_embedded']['searchResult']['_embedded']['objects'][0]['_embedded']['indexableObject']['metadata']['dc.title'][0]['value']
w = api('POST', f"/submission/workspaceitems?owningCollection={col['uuid']}", b'')
w = w['_embedded']['workspaceitems'][0] if '_embedded' in w and 'workspaceitems' in w['_embedded'] else w
wid = w['id']; live = f'/submission/workspaceitems/{wid}'
try:
    def add(sec, k, v): api('PATCH', f'/submission/workspaceitems/{wid}', [{'op': 'add', 'path': f'/sections/{sec}/{k}', 'value': [{'value': x} for x in v]}], 'application/json-patch+json')
    add('traditionalpageone', 'dc.title', [title]); add('traditionalpageone', 'dc.date.issued', ['2026']); add('traditionalpageone', 'dc.type', ['Report'])
    w = api('GET', live)
    T('duplicate warning', len(w['sections'].get('duplicates', {}).get('potentialDuplicates', [])) > 0, title[:50])
    need = [e['message'] for e in w.get('errors', [])]
    if any('upload' in e for e in need): T('a file is required to submit', True)
    lic = next((s for s in w['sections'] if s == 'license'), None)
    if lic: api('PATCH', f'/submission/workspaceitems/{wid}', [{'op': 'add', 'path': '/sections/license/granted', 'value': 'true'}], 'application/json-patch+json')
    bd = 'akspboundary'
    body = (f'--{bd}\r\nContent-Disposition: form-data; name="file"; filename="test.txt"\r\nContent-Type: text/plain\r\n\r\nTest file\r\n--{bd}--\r\n').encode()
    api('POST', f'/submission/workspaceitems/{wid}', body, f'multipart/form-data; boundary={bd}')
    uuid = api('GET', live + '/item')['uuid']
    api('POST', '/workflow/workflowitems', f'{A}/submission/workspaceitems/{wid}'.encode(), 'text/uri-list')
    live = f'/core/items/{uuid}'
    waiting = api('GET', f'/workflow/workflowitems/search/item?uuid={uuid}')
    if waiting: live = f"/workflow/workflowitems/{waiting['id']}"
    T('new record waits for approval', bool(waiting) and count() == total)
    if waiting:
        me = api('GET', '/authn/status')['_links']['eperson']['href'].rsplit('/', 1)[1]
        p = api('GET', f'/workflow/pooltasks/search/findByUser?uuid={me}&size=50')['_embedded']['pooltasks']
        c = api('POST', '/workflow/claimedtasks', f"{A}/workflow/pooltasks/{p[0]['id']}".encode(), 'text/uri-list')
        api('POST', f"/workflow/claimedtasks/{c['id']}", b'submit_approve=true', 'application/x-www-form-urlencoded')
        live = f'/core/items/{uuid}'
        T('published after approval', api('GET', live)['inArchive'])
finally:
    api('DELETE', live + ('?expunge=true' if 'workflow' in live else ''))
import time; time.sleep(3)
T('test record removed', count() == total)
print('problems:', bad)
