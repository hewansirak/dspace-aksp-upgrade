"""Second round of sources: AfCFTA, AfDB (via OpenAlex), University of Ghana, University of Cape Town, AERC.
Metadata only, no files. Run in Docker; output goes to /out (not in git). Each site was checked first: its robots.txt allows this."""
import json, sys, time, urllib.parse as up, urllib.request as u
UA, OUT = 'library-feed-check/1.0', '/out/'


def get(url, t=120):
    for i in range(3):
        try:
            with u.urlopen(u.Request(url, headers={'User-Agent': UA}), timeout=t) as r: return r.read().decode('utf8', 'replace')
        except Exception as e: err = e; time.sleep(15)
    print('FAILED', url, repr(err)[:150], flush=True); return ''


def save(name, s): open(OUT + name, 'w', encoding='utf8').write(s); print(name, len(s), flush=True)


def afcfta():
    W = 'https://au-afcfta.org/wp-json/wp/v2/'
    calls = {'studies': 'studies?per_page=100', 'study-areas': 'study-areas?per_page=100', 'press': 'press-release?per_page=100',
             'countries-report': 'countries-report?per_page=100', 'audit-reports': 'audit-reports?per_page=100', 'countries': 'countries?per_page=100'}
    calls |= {f'media-{p}': f'media?media_type=application&per_page=100&page={p}&_fields=id,date,title,source_url,mime_type,post,link' for p in range(1, 6)}
    for k, c in calls.items(): save(f'afcfta-{k}.json', get(W + c)); time.sleep(10)


def afdb():  # OpenAlex (open CC0 catalogue): works with an African Development Bank Group author that are open access
    f = 'authorships.institutions.lineage:I1330402449,open_access.is_oa:true,type:article|report|book|preprint|book-chapter'
    for p in (1, 2):
        save(f'afdb-{p}.json', get('https://api.openalex.org/works?' + up.urlencode({'filter': f, 'per-page': 100, 'page': p, 'sort': 'publication_date:desc'})))
        time.sleep(10)


def oai(name, base, pages=2):
    tok = ''
    for p in range(pages):
        x = get(base + ('?verb=ListRecords&resumptionToken=' + up.quote(tok) if tok else '?verb=ListRecords&metadataPrefix=oai_dc'))
        save(f'{name}-{p}.xml', x); time.sleep(10)
        import re
        m = re.search(r'<resumptionToken[^>]*>([^<]+)<', x)
        if not m: break
        tok = m[1]


J = {
    'afcfta': afcfta,
    'afdb': afdb,
    'ug': lambda: oai('ug', 'https://ugspace.ug.edu.gh/server/oai/request', 3),
    'uct': lambda: oai('uct', 'https://open.uct.ac.za/server/oai/request', 3),
    'aerc': lambda: oai('aerc', 'https://publication.aercafricalibrary.org/server/oai/request', 3),
}
if __name__ == '__main__':
    for k in sys.argv[1:] or J: J[k]()
