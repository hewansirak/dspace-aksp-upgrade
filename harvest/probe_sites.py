"""Asks each organization's own site what it allows and which feeds it offers. Downloads no records."""
import concurrent.futures as F, re, ssl, sys, time, json, urllib.request as u, urllib.error, urllib.robotparser as rp
sys.stdout.reconfigure(encoding='utf8')
UA = 'library-feed-check/1.0'
S = {
 'AU portal (Commission departments, Assembly, Executive Council)': 'https://au.int',
 'PAPS': 'https://www.peaceau.org', 'PAPS repository': 'https://papsrepository.africa-union.org',
 'ACBF': 'https://www.acbfpact.org', 'ACBF e-library': 'https://elibrary.acbfpact.org',
 'ACSRT': 'https://caert.org.dz', 'APRM': 'https://aprm.au.int', 'AU Foundation': 'https://aufoundation.africa',
 'AUDA-NEPAD': 'https://www.nepad.org', 'ECOSOCC': 'https://ecosocc.au.int', 'AU-IBAR': 'https://www.au-ibar.org',
 'AU-IBAR repository': 'https://repository.au-ibar.org', 'Advisory Board on Corruption': 'https://anticorruption.au.int',
 'ACERWC': 'https://www.acerwc.africa', 'African Court': 'https://www.african-court.org', 'PAP': 'https://pap.au.int',
 'ACCORD': 'https://www.accord.org.za', 'ASC Leiden': 'https://www.ascleiden.nl', 'Leiden scholarly publications': 'https://scholarlypublications.universiteitleiden.nl',
 'ADEA': 'https://www.adeanet.org', 'ECDPM': 'https://ecdpm.org', 'NAI': 'http://nai.diva-portal.org', 'SAIIA': 'https://saiia.org.za',
 'UNISA': 'https://uir.unisa.ac.za', 'UNISA new': 'https://ir.unisa.ac.za', 'AAU theses': 'https://etd.aau.edu.et', 'AfDB': 'https://www.afdb.org',
 'World Bank': 'https://openknowledge.worldbank.org', 'AMU': 'https://maghrebarabe.org', 'COMESA': 'https://www.comesa.int',
 'EAC': 'https://www.eac.int', 'EAC repository': 'http://repository.eac.int', 'ECOWAS': 'https://www.ecowas.int', 'IGAD': 'https://igad.int', 'SADC': 'https://www.sadc.int',
}


def get(url, n=200000):
    try:
        with u.urlopen(u.Request(url, headers={'User-Agent': UA}), timeout=25) as r: return r.status, r.read(n).decode('utf8', 'replace'), r.headers
    except urllib.error.HTTPError as e: return e.code, e.read(3000).decode('utf8', 'replace'), e.headers
    except Exception as e: return 0, type(e).__name__ + ' ' + str(getattr(e, 'reason', e))[:60], {}


def probe(item):
    name, base = item
    o = {'name': name, 'site': base}
    st, robots, _ = get(base + '/robots.txt')
    if st and st != 200 and st not in (404, 410): o['robots'] = f'HTTP {st}'
    o['ai'] = False
    p = rp.RobotFileParser()
    if st == 200 and not robots.lstrip().startswith('<'):
        p.parse(robots.splitlines())
        o['ai'] = any(not p.can_fetch(b, base + '/') for b in ('ClaudeBot', 'anthropic-ai', 'Claude-Web', 'Claude-User')) 
        o['all_blocked'] = not p.can_fetch(UA, base + '/')
        o['delay'] = p.crawl_delay(UA) or ''
        m = re.search(r'(?im)^content-signal:.*$', robots); o['signal'] = m[0][:90] if m else ''
    if st == 0: o['robots'] = robots
    if o['ai'] or o.get('all_blocked'): return o
    time.sleep(1); h, body, hd = get(base + '/')
    o['home'] = h if h else body
    if h != 200: o['challenge'] = 'cloudflare' in str(hd).lower(); return o
    o['kind'] = ', '.join(k for k, t in (('WordPress', 'wp-content'), ('Drupal', 'drupal'), ('DSpace', 'dspace'), ('Joomla', 'joomla')) if t in body.lower())
    for path in ('/server/oai/request', '/oai/request', '/dice/oai', '/oai'):
        if p.mtime() and not p.can_fetch(UA, base + path): o.setdefault('oai_denied', path); continue
        time.sleep(1); s, b, _ = get(base + path + '?verb=Identify')
        if s == 200 and '<repositoryName>' in b: o['oai'] = base + path; break
    for k, path in (('wp', '/wp-json/wp/v2/posts?per_page=1'), ('feed', '/feed/'), ('rss', '/rss.xml'), ('sitemap', '/sitemap.xml')):
        if p.mtime() and not p.can_fetch(UA, base + path): continue
        time.sleep(1); s, b, hd = get(base + path)
        if k == 'wp' and s == 200 and b.lstrip().startswith('['): o['wp'] = hd.get('X-WP-Total')
        elif k != 'wp' and s == 200 and re.search(r'<(rss|feed|urlset|sitemapindex)', b[:3000]): o[k] = len(re.findall(r'<(?:item|entry|url|sitemap)>', b))
    return o


with F.ThreadPoolExecutor(8) as x: R = list(x.map(probe, S.items()))
json.dump(R, open('probe.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for r in R: print({k: v for k, v in r.items() if v not in ('', False, None)})
