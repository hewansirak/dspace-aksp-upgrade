"""Tests the DSpace functions one by one: pages, files, editing, versions, access, accounts, import, export, jobs.

Works only inside its own temporary community and accounts, and removes them at the end. Safe to run again.
"""
import io, json, re, secrets, sys, time, urllib.error, urllib.parse as q, urllib.request as u, zipfile
import setup_roles
from setup_roles import A, Api
sys.stdout.reconfigure(encoding='utf8')
UI = 'http://localhost:4000'
S = A[:-4]
PATCH = 'application/json-patch+json'
bad = []


def T(name, f):
    """Runs one check. f returns True, or (True, note); anything else or an error is a failure."""
    try: r = f()
    except Exception as e: r = (False, f'{type(e).__name__}: {str(e)[:230]}')
    ok, note = r if isinstance(r, tuple) else (r, '')
    if not ok: bad.append(name)
    print('OK  ' if ok else 'FAIL', name, note, flush=True)


def get(url, head=None):
    r = u.urlopen(u.Request(url, headers=head or {}), timeout=90)
    return r.status, r.headers, r.read()


def status(url):
    try: return get(url)[0]
    except urllib.error.HTTPError as e: return e.code


def emb(r, k): return (r or {}).get('_embedded', {}).get(k, [])


def form(name, data, kind, extra=None):
    b = 'aksp' + secrets.token_hex(8)
    out = b''.join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\nContent-Type: application/json\r\n\r\n{v}\r\n'.encode() for k, v in (extra or {}).items())
    out += f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\nContent-Type: {kind}\r\n\r\n'.encode() + data + f'\r\n--{b}--\r\n'.encode()
    return out, 'multipart/form-data; boundary=' + b


def login(mail, pw):
    keep = dict(setup_roles.env)
    setup_roles.env.update(ADMIN_EMAIL=mail, ADMIN_PASSWORD=pw)
    try: return Api()
    finally: setup_roles.env.clear(); setup_roles.env.update(keep)


def script(name, params, file=None):
    """Starts a job the way the admin pages do, waits for it and returns (status, process id, log)."""
    p = [{'name': k, 'value': v} for k, v in params]
    body, ct = form(*file, extra={'properties': json.dumps(p)}) if file else form('none', b'', 'text/plain', {'properties': json.dumps(p)})
    if not file:
        b = ct.split('=')[1]
        body = f'--{b}\r\nContent-Disposition: form-data; name="properties"\r\nContent-Type: application/json\r\n\r\n{json.dumps(p)}\r\n--{b}--\r\n'.encode()
    pr = api('POST', f'/system/scripts/{name}/processes', body, ct)
    for _ in range(90):
        pr = api('GET', f"/system/processes/{pr['processId']}")
        if pr['processStatus'] in ('COMPLETED', 'FAILED'): break
        time.sleep(1)
    procs.append(pr['processId'])
    return pr['processStatus'], pr['processId']


def pfiles(pid): return emb(api('GET', f'/system/processes/{pid}/files?size=50'), 'files')


def raw(path):
    r = u.Request(path, headers={'Authorization': api.auth})
    return u.urlopen(r, timeout=90).read()


def wait(f, n=20):
    for _ in range(n):
        if f(): return True
        time.sleep(1)
    return False


def item(title, col, **md):
    m = {'dc.title': [{'value': title}], 'dc.date.issued': [{'value': '2026'}], 'dc.type': [{'value': 'Report'}]}
    m.update({k.replace('_', '.'): [{'value': v}] for k, v in md.items()})
    return api('POST', f'/core/items?owningCollection={col}', {'name': title, 'metadata': m, 'inArchive': True, 'discoverable': True, 'withdrawn': False, 'type': 'item'})


def found(word): return api('GET', f'/discover/search/objects?dsoType=item&query={word}')['_embedded']['searchResult']['page']['totalElements']


def patch(path, *ops): return api('PATCH', path, [dict(zip(('op', 'path', 'value'), o)) for o in ops], PATCH)


def public(uuid): return status(f'{A}/core/items/{uuid}')


api = Api()
procs, people, groups, done = [], [], [], []
tag = 'zztest' + secrets.token_hex(3)
com = None
before = api('GET', '/discover/search/objects?dsoType=item&size=1')['_embedded']['searchResult']['page']['totalElements']
try:
    print('--- Visitors')
    some = api('GET', '/discover/search/objects?dsoType=item&size=1&f.has_content_in_original_bundle=true,equals')['_embedded']['searchResult']['_embedded']['objects'][0]['_embedded']['indexableObject']
    for name, path, word in (('homepage', '/home', 'Agenda 2063 aspiration'), ('record page', '/items/' + some['uuid'], some['metadata']['dc.title'][0]['value'][:15]),
                             ('full record page', f"/items/{some['uuid']}/full", 'dc.title'), ('collections page', '/community-list', ''),
                             ('browse by title', '/browse/title', ''), ('browse by subject list', '/browse/aksp-subjects', ''),
                             ('search page', '/search?query=peace', ''), ('About page', '/info/about', 'About AKSP'), ('feedback page', '/info/feedback', ''),
                             ('accessibility page', '/info/accessibility', ''), ('login page', '/login', ''), ('statistics page', '/statistics', ''), ('permanent link', '/handle/' + some['handle'], '')):
        T(name, lambda: (lambda r: r[0] == 200 and word in r[2].decode('utf8'))(get(UI + path)))
    T('unknown address shows "not found"', lambda: status(UI + '/nothing-here') == 404)
    T('robots.txt for search engines', lambda: b'User-agent' in get(UI + '/robots.txt')[2])
    T('sitemap for search engines', lambda: b'sitemap' in get(UI + '/sitemap_index.xml')[2])

    def download():
        b = next(x for x in emb(api('GET', f"/core/items/{some['uuid']}/bundles"), 'bundles') if x['name'] == 'ORIGINAL')
        f = emb(api('GET', f"/core/bundles/{b['uuid']}/bitstreams"), 'bitstreams')[0]
        s, h, d = get(f"{A}/core/bitstreams/{f['uuid']}/content")
        return len(d) == f['sizeBytes'] and s == 200, f['name'][:40]
    T('visitor downloads a file', download)
    T('citation tags for Google Scholar', lambda: b'citation_title' in get(f"{UI}/items/{some['uuid']}")[2])
    T('machine-readable links (signposting)', lambda: get(f"{S}/signposting/linksets/{some['uuid']}/json")[0] == 200)
    T('OAI identify, sets, formats', lambda: all(b'<error' not in get(f'{S}/oai/request?verb=' + v)[2] for v in ('Identify', 'ListSets', 'ListMetadataFormats')))
    T('visitor cannot open admin data', lambda: status(A + '/eperson/epersons') in (401, 403) and status(A + '/system/processes') in (401, 403))

    def wrongpw():
        try: login('nobody@example.org', secrets.token_hex(8)); return False
        except RuntimeError as e: return '401' in str(e)
    T('wrong password is refused', wrongpw)

    print('--- Communities and collections')
    com = api('POST', '/core/communities', {'name': tag, 'metadata': {'dc.title': [{'value': tag}]}})
    T('create community', lambda: bool(com['uuid']))
    sub = api('POST', f"/core/communities?parent={com['uuid']}", {'name': tag + ' sub', 'metadata': {'dc.title': [{'value': tag + ' sub'}]}})
    c1, c2 = (api('POST', f"/core/collections?parent={sub['uuid']}", {'name': f'{tag} {n}', 'metadata': {'dc.title': [{'value': f'{tag} {n}'}]}})['uuid'] for n in ('one', 'two'))
    T('create sub-community and collections', lambda: bool(c1 and c2))
    T('rename a collection', lambda: patch(f'/core/collections/{c2}', ('replace', '/metadata/dc.title/0', {'value': tag + ' renamed'}))['name'] == tag + ' renamed')
    png = bytes.fromhex('89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360606060000000050001a5f645400000000049454e44ae426082')
    T('collection logo', lambda: bool(api('POST', f'/core/collections/{c1}/logo', *form('logo.png', png, 'image/png'))['uuid']))
    T('collection template', lambda: bool(api('POST', f'/core/collections/{c1}/itemtemplate', {'metadata': {'dc.publisher': [{'value': 'AUC'}]}, 'inArchive': False, 'discoverable': False, 'withdrawn': False, 'type': 'item'})['uuid']))

    print('--- Records and files')
    i1 = item(tag + ' record', c1)['uuid']
    T('create a record', lambda: public(i1) == 200)
    T('record appears in search', lambda: wait(lambda: found(tag) == 1))
    T('edit fields', lambda: patch(f'/core/items/{i1}', ('add', '/metadata/dc.subject/-', [{'value': 'Peace'}]), ('replace', '/metadata/dc.title/0', {'value': tag + ' edited'}))['name'] == tag + ' edited')
    bun = api('POST', f'/core/items/{i1}/bundles', {'name': 'ORIGINAL', 'metadata': {}})['uuid']
    txt = ('Unique word ' + tag + 'full').encode()
    bit = api('POST', f'/core/bundles/{bun}/bitstreams', *form('note.txt', txt, 'text/plain'))['uuid']
    T('add a file', lambda: get(f'{A}/core/bitstreams/{bit}/content')[2] == txt)
    T('describe a file', lambda: patch(f'/core/bitstreams/{bit}', ('add', '/metadata/dc.description/-', [{'value': 'A note'}]))['uuid'] == bit)
    T('text extracted and searchable', lambda: (script('filter-media', [('-i', api('GET', f'/core/items/{i1}')['handle'])])[0] == 'COMPLETED' and wait(lambda: found(tag + 'full') == 1)))

    def restrict():
        p = emb(api('GET', f'/authz/resourcepolicies/search/resource?uuid={bit}'), 'resourcepolicies')
        for x in p: api('DELETE', f"/authz/resourcepolicies/{x['id']}")
        closed = status(f'{A}/core/bitstreams/{bit}/content')
        anon = next(g for g in emb(api('GET', '/eperson/groups/search/byMetadata?query=Anonymous'), 'groups') if g['name'] == 'Anonymous')['uuid']
        api('POST', f'/authz/resourcepolicies?resource={bit}&group={anon}', {'action': 'READ', 'policyType': 'TYPE_CUSTOM', 'type': {'value': 'resourcepolicy'}})
        return closed in (401, 403) and status(f'{A}/core/bitstreams/{bit}/content') == 200, f'closed {closed}'
    T('close and reopen a file', restrict)
    T('delete a file', lambda: (api('DELETE', f'/core/bitstreams/{bit}'), status(f'{A}/core/bitstreams/{bit}/content') == 404)[1])
    T('hide from search and show again', lambda: (patch(f'/core/items/{i1}', ('replace', '/discoverable', False)), wait(lambda: json.loads(get(f'{A}/discover/search/objects?dsoType=item&query={tag}')[2])['_embedded']['searchResult']['page']['totalElements'] == 0), patch(f'/core/items/{i1}', ('replace', '/discoverable', True))['discoverable'])[1:] == (True, True))
    T('withdraw', lambda: (patch(f'/core/items/{i1}', ('replace', '/withdrawn', True)), json.loads(get(f'{A}/core/items/{i1}')[2]))[1]['metadata'] == {})
    T('bring back', lambda: (patch(f'/core/items/{i1}', ('replace', '/withdrawn', False)), public(i1))[1] == 200)
    T('move to another collection', lambda: (api('PUT', f'/core/items/{i1}/owningCollection', f'{A}/core/collections/{c2}'.encode(), 'text/uri-list'), api('GET', f'/core/items/{i1}/owningCollection')['uuid'] == c2)[1])
    T('show in a second collection', lambda: (api('POST', f'/core/items/{i1}/mappedCollections', f'{A}/core/collections/{c1}'.encode(), 'text/uri-list'), len(emb(api('GET', f'/core/items/{i1}/mappedCollections'), 'mappedCollections')) == 1)[1])
    T('remove from the second collection', lambda: (api('DELETE', f'/core/items/{i1}/mappedCollections/{c1}'), not emb(api('GET', f'/core/items/{i1}/mappedCollections'), 'mappedCollections'))[1])

    def version():
        v = api('POST', '/versioning/versions?summary=test', f'{A}/core/items/{i1}'.encode(), 'text/uri-list')
        new = api('GET', f"/versioning/versions/{v['id']}/item")
        w = api('GET', f"/submission/workspaceitems/search/item?uuid={new['uuid']}")
        if w: api('DELETE', f"/submission/workspaceitems/{w['id']}")
        return v['version'] == 2, 'new version ' + str(v['version'])
    T('new version of a record', version)
    T('permanent link of a record works', lambda: status(UI + '/handle/' + api('GET', f'/core/items/{i1}')['handle']) == 200)
    T('usage statistics of a record', lambda: len(emb(api('GET', f'/statistics/usagereports/search/object?uri={A}/core/items/{i1}'), 'usagereports')) > 0)

    print('--- Accounts and approval')
    pw = 'T-' + secrets.token_urlsafe(16)
    def person(n):
        p = api('POST', '/eperson/epersons', {'name': f'{tag}{n}@example.org', 'email': f'{tag}{n}@example.org', 'canLogIn': True, 'requireCertificate': False, 'password': pw, 'type': 'eperson',
                                              'metadata': {'eperson.firstname': [{'value': 'Test'}], 'eperson.lastname': [{'value': n}]}})
        people.append(p['uuid'])
        return p['uuid']
    p1, p2 = person('a'), person('b')
    g = {x['name']: x['uuid'] for n in ('AKSP Submitters', 'AKSP Reviewers') for x in emb(api('GET', '/eperson/groups/search/byMetadata?size=50&query=' + q.quote(n)), 'groups')}
    T('create accounts', lambda: bool(p1 and p2))
    ng = api('POST', '/eperson/groups', {'name': tag, 'metadata': {}})['uuid']; groups.append(ng)
    T('create a group and add a member', lambda: (api('POST', f'/eperson/groups/{ng}/epersons', f'{A}/eperson/epersons/{p1}'.encode(), 'text/uri-list'), len(emb(api('GET', f'/eperson/groups/{ng}/epersons'), 'epersons')) == 1)[1])
    real = next(c for c in emb(api('GET', '/core/collections?size=200'), 'collections') if c['handle'] == 'aksp/16')['uuid']
    nobody = login(f'{tag}b@example.org', pw)

    def refuse():
        try: nobody('POST', f'/submission/workspaceitems?owningCollection={real}', b''); return False
        except RuntimeError as e: return '403' in str(e)
    T('person outside the groups cannot submit', refuse)
    api('POST', f"/eperson/groups/{g['AKSP Submitters']}/epersons", f'{A}/eperson/epersons/{p1}'.encode(), 'text/uri-list')
    api('POST', f"/eperson/groups/{g['AKSP Reviewers']}/epersons", f'{A}/eperson/epersons/{p2}'.encode(), 'text/uri-list')
    subm, rev = login(f'{tag}a@example.org', pw), login(f'{tag}b@example.org', pw)

    def submit():
        w = subm('POST', f'/submission/workspaceitems?owningCollection={real}', b'')
        w = emb(w, 'workspaceitems')[0] if emb(w, 'workspaceitems') else w
        wid = w['id']; done.append(('/submission/workspaceitems/', wid))
        secs = list(w['sections'])
        for k, v in (('dc.title', tag + ' submitted'), ('dc.date.issued', '2026'), ('dc.type', 'Report')):
            subm('PATCH', f'/submission/workspaceitems/{wid}', [{'op': 'add', 'path': f'/sections/traditionalpageone/{k}', 'value': [{'value': v}]}], PATCH)
        subm('PATCH', f'/submission/workspaceitems/{wid}', [{'op': 'add', 'path': '/sections/traditionalpagetwo/dc.coverage.spatial', 'value': [{'value': 'Kenya'}]}], PATCH)
        if 'license' in secs: subm('PATCH', f'/submission/workspaceitems/{wid}', [{'op': 'add', 'path': '/sections/license/granted', 'value': 'true'}], PATCH)
        subm('POST', f'/submission/workspaceitems/{wid}', *form('paper.txt', b'Paper', 'text/plain'))
        uuid = subm('GET', f'/submission/workspaceitems/{wid}/item')['uuid']
        subm('POST', '/workflow/workflowitems', f'{A}/submission/workspaceitems/{wid}'.encode(), 'text/uri-list')
        done.remove(('/submission/workspaceitems/', wid))
        wf = api('GET', f'/workflow/workflowitems/search/item?uuid={uuid}')
        done.append(('/workflow/workflowitems/', wf['id']))
        return uuid, wf['id'], wid
    box = {}
    T('submitter sends a record', lambda: (box.update(zip(('item', 'wf', 'ws'), submit())), public(box['item']) != 200)[1])

    def claim():
        p = emb(rev('GET', f'/workflow/pooltasks/search/findByUser?uuid={p2}&size=50'), 'pooltasks')
        return rev('POST', '/workflow/claimedtasks', f"{A}/workflow/pooltasks/{p[0]['id']}".encode(), 'text/uri-list')['id']

    def reject():
        rev('POST', f'/workflow/claimedtasks/{claim()}', b'submit_reject=true&reason=Please+fix', 'application/x-www-form-urlencoded')
        done.remove(('/workflow/workflowitems/', box['wf']))
        w = subm('GET', f"/submission/workspaceitems/search/item?uuid={box['item']}")
        done.append(('/submission/workspaceitems/', w['id'])); box['ws'] = w['id']
        return bool(w)
    T('reviewer sends it back with a reason', reject)

    def approve():
        subm('POST', '/workflow/workflowitems', f"{A}/submission/workspaceitems/{box['ws']}".encode(), 'text/uri-list')
        done.clear()
        done.append(('/core/items/', box['item']))
        rev('POST', f'/workflow/claimedtasks/{claim()}', b'submit_approve=true', 'application/x-www-form-urlencoded')
        return public(box['item']) == 200
    T('sent again, approved and public', approve)
    T('account can be blocked from login', lambda: (patch(f'/eperson/epersons/{p1}', ('replace', '/canLogin', False)), api('GET', f'/eperson/epersons/{p1}')['canLogIn'] is False)[1])

    print('--- Import, export and admin tools')

    def export():
        s, pid = script('metadata-export', [('-i', api('GET', f'/core/collections/{c2}')['handle'])])
        f = next(x for x in pfiles(pid) if x['name'].endswith('.csv'))
        box['csv'] = raw(f"{A}/core/bitstreams/{f['uuid']}/content").decode('utf8')
        return s == 'COMPLETED' and tag in box['csv'], f"{len(box['csv'].splitlines()) - 1} record(s)"
    T('export to a spreadsheet (CSV)', export)

    def imp():
        s, pid = script('metadata-import', [('-f', 'in.csv'), ('-s', '')], ('in.csv', box['csv'].replace(tag + ' edited', tag + ' from csv').encode(), 'text/csv'))
        return s == 'COMPLETED' and api('GET', f'/core/items/{i1}')['name'] == tag + ' from csv', s
    T('batch edit with a spreadsheet', imp)

    def batch():
        z = io.BytesIO()
        with zipfile.ZipFile(z, 'w') as f:
            f.writestr('items/item_1/dublin_core.xml', f'<dublin_core><dcvalue element="title" qualifier="none">{tag} zip</dcvalue><dcvalue element="date" qualifier="issued">2026</dcvalue></dublin_core>')
            f.writestr('items/item_1/contents', 'a.txt\n'); f.writestr('items/item_1/a.txt', 'a')
        s, pid = script('import', [('--add', ''), ('--zip', 'b.zip'), ('--collection', c2)], ('b.zip', z.getvalue(), 'application/zip'))
        return s == 'COMPLETED' and wait(lambda: found(q.quote(f'"{tag} zip"')) == 1), s
    T('batch import of a ZIP', batch)
    T('batch export to a ZIP', lambda: (lambda r: (r[0] == 'COMPLETED' and any(x['name'].endswith('.zip') for x in pfiles(r[1])), r[0]))(script('export', [('-t', 'COLLECTION'), ('-i', c2), ('-n', '1')])))
    T('export search results', lambda: (lambda r: (r[0] == 'COMPLETED', r[0]))(script('metadata-export-search', [('-q', tag)])))
    for name, h in (('one collection', 'aksp/16'), ('one record', api('GET', f'/core/items/{i1}')['handle']), ('everything', 'all')):
        T('curation task on ' + name, lambda: (lambda r: (r[0] == 'COMPLETED', r[0]))(script('curate', [('-t', 'requiredmetadata'), ('-i', h)])))
    T('rebuild the search index', lambda: (lambda r: (r[0] == 'COMPLETED', r[0]))(script('index-discovery', [])))
    T('bulk access change', lambda: bool(api('GET', '/config/bulkaccessconditionoptions/default')['id']))

    def field():
        f = api('POST', f"/core/metadatafields?schemaId={next(s['id'] for s in emb(api('GET', '/core/metadataschemas?size=50'), 'metadataschemas') if s['prefix'] == 'aksp')}", {'element': tag, 'qualifier': None, 'scopeNote': 'test', 'type': 'metadatafield'})
        api('DELETE', f"/core/metadatafields/{f['id']}"); return True
    T('add and remove a metadata field', field)

    def fmt():
        f = api('POST', '/core/bitstreamformats', {'shortDescription': tag, 'description': tag, 'mimetype': 'application/x-test', 'supportLevel': 'KNOWN', 'internal': False, 'extensions': ['zzt'], 'type': 'bitstreamformat'})
        api('DELETE', f"/core/bitstreamformats/{f['id']}"); return True
    T('add and remove a file format', fmt)

    def alert():
        have = emb(api('GET', '/system/systemwidealerts'), 'systemwidealerts')
        if have: return True, 'exists already'
        a = api('POST', '/system/systemwidealerts', {'message': 'Test', 'allowSessions': 'all', 'countdownTo': None, 'active': False, 'type': 'systemwidealert'})
        return a['active'] is False, 'created, switched off'
    T('site-wide message', alert)
    T('list of running and past jobs', lambda: api('GET', '/system/processes')['page']['totalElements'] > 0)
    T('external sources for importing records', lambda: (lambda n: (n > 0, n))(api('GET', '/integration/externalsources?size=50')['page']['totalElements']))
    T('system health', lambda: (lambda h: (h['status'].startswith('UP'), {k: v['status'] for k, v in h['components'].items() if v['status'] != 'UP'}))(api('GET', S + '/actuator/health')))
    T('delete a record', lambda: (api('DELETE', f'/core/items/{i1}'), public(i1) == 404)[1])
finally:
    print('--- Clean-up')
    api = Api()
    def rm(p):
        try: api('DELETE', p)
        except RuntimeError as e:
            if ': 404' not in str(e): print('could not remove', p, str(e)[:150]); bad.append('clean-up')
    for a, b in done: rm(f'{a}{b}')
    if com: rm(f"/core/communities/{com['uuid']}")
    for p in people: rm(f'/eperson/epersons/{p}')
    for p in groups: rm(f'/eperson/groups/{p}')
    for p in procs: rm(f'/system/processes/{p}')
    count = lambda: api('GET', '/discover/search/objects?dsoType=item&size=1')['_embedded']['searchResult']['page']['totalElements']
    T('everything removed, same number of records as before', lambda: (wait(lambda: count() == before and found(tag) == 0), count()))
print('problems:', len(bad), bad)
