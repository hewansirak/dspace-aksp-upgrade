"""Creates the submitter and reviewer groups and turns on approval for every collection. Safe to run again.

New records wait until a reviewer (or an administrator) checks, corrects and approves them.
"""
import json, os, urllib.request as u, urllib.error, urllib.parse as q, http.cookiejar as cj
A = 'http://127.0.0.1:8080/server/api'
H = os.path.dirname(os.path.abspath(__file__))
env = dict(l.strip().split('=', 1) for l in open(H + '/.env', encoding='utf8') if '=' in l)


class Api:
    """Small signed-in client for this PC's DSpace."""
    def __init__(self):
        self.o = u.build_opener(u.HTTPCookieProcessor(cj.CookieJar(policy=cj.DefaultCookiePolicy(secure_protocols=('http', 'https')))))
        self.csrf = self.auth = ''
        self('GET', '/security/csrf')
        self('POST', '/authn/login', q.urlencode({'user': env['ADMIN_EMAIL'], 'password': env['ADMIN_PASSWORD']}).encode(), 'application/x-www-form-urlencoded')

    def __call__(self, m, path, data=None, ct='application/json'):
        r = u.Request(path if path.startswith('http') else A + path, method=m, data=data if isinstance(data, (bytes, type(None))) else json.dumps(data).encode())
        if data is not None: r.add_header('Content-Type', ct)
        if self.csrf: r.add_header('X-XSRF-TOKEN', self.csrf); r.add_header('Cookie', 'DSPACE-XSRF-COOKIE=' + self.csrf)
        if self.auth: r.add_header('Authorization', self.auth)
        try: res = self.o.open(r, timeout=60)
        except urllib.error.HTTPError as e:
            self.csrf = e.headers.get('DSPACE-XSRF-TOKEN') or self.csrf
            raise RuntimeError(f'{m} {path.split("?")[0]}: {e.code} {e.read()[:300]}') from None
        self.csrf = res.headers.get('DSPACE-XSRF-TOKEN') or self.csrf
        self.auth = res.headers.get('Authorization') or self.auth
        b = res.read()
        return json.loads(b) if b[:1] in (b'{', b'[') else None


def group(api, name, about):
    r = api('GET', '/eperson/groups/search/byMetadata?size=50&query=' + q.quote(name))
    for g in r.get('_embedded', {}).get('groups', []):
        if g['name'] == name: return g
    return api('POST', '/eperson/groups', {'name': name, 'metadata': {'dc.description': [{'value': about}]}})


if __name__ == '__main__':
    api = Api()
    sub = group(api, 'AKSP Submitters', 'People who may add records')
    rev = group(api, 'AKSP Reviewers', 'People who check, correct and approve new records')
    # DSpace publishes without approval when the reviewer group is empty, so the administrator is always in it
    me = api('GET', '/authn/status')['_links']['eperson']['href']
    who = api('GET', f"/eperson/groups/{rev['uuid']}/epersons?size=100").get('_embedded', {}).get('epersons', [])
    if me.rsplit('/', 1)[1] not in [x['uuid'] for x in who]:
        api('POST', f"/eperson/groups/{rev['uuid']}/epersons", me.encode(), 'text/uri-list')
    n = 0
    for c in api('GET', '/core/collections?size=200')['_embedded']['collections']:
        for path, g in ((f"/core/collections/{c['uuid']}/submittersGroup", sub), (f"/core/collections/{c['uuid']}/workflowGroups/editor", rev)):
            role = api('GET', path) or api('POST', path, {'metadata': {}})
            have = api('GET', f"/eperson/groups/{role['uuid']}/subgroups?size=50").get('_embedded', {}).get('subgroups', [])
            if g['uuid'] not in [x['uuid'] for x in have]:
                api('POST', f"/eperson/groups/{role['uuid']}/subgroups", f"{A}/eperson/groups/{g['uuid']}".encode(), 'text/uri-list')
        n += 1
    print('collections with approval:', n)
