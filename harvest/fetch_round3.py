"""Third round of sources: Pan-African Parliament (PAP) and South African Institute of International Affairs (SAIIA).
Metadata only, no files. Run in Docker; output goes to /out (not in git). Both robots.txt files were checked first:
PAP allows all (Content-Signal search=yes, ai-train=no: this is a catalogue with links back, not AI training); SAIIA allows all.
PAP: its typed document lists, then each document page. Its general list is mostly job adverts, which are left out.
SAIIA: its WordPress API, research types only (reports, policy briefings, occasional papers); author names and the PDF
come from each page later, in the build step, and only for the records kept."""
import json, re, sys, time, urllib.request as u
UA, OUT = 'library-feed-check/1.0', '/out/'


def get(url, t=120):
    for i in range(3):
        try:
            with u.urlopen(u.Request(url, headers={'User-Agent': UA}), timeout=t) as r: return r.read().decode('utf8', 'replace')
        except Exception as e: err = e; time.sleep(15)
    print('FAILED', url, repr(err)[:150], flush=True); return ''


def save(name, s): open(OUT + name, 'w', encoding='utf8').write(s); print(name, len(s), flush=True)


def pap():
    P = 'https://pap.au.int'
    docs = {}
    for t in ('publications', 'reports', 'resolutions', 'treaties', 'decisions'):
        s = get(f'{P}/en/documents/{t}'); time.sleep(10)
        for d in re.findall(r'href="(/en/documents/\d{4}-\d\d-\d\d/[^"#?]+)"', s): docs.setdefault(d, t)
    save('pap-list.json', json.dumps(docs, indent=1))
    for d in docs:
        save('pap-' + d.rsplit('/', 1)[-1][:80] + '.html', get(P + d)); time.sleep(10)


def saiia():
    W = 'https://saiia.org.za/wp-json/wp/v2/'
    types = {x['slug']: x['id'] for x in json.loads(get(W + 'publication-type?per_page=100'))}; time.sleep(10)
    for slug in ('reports', 'policy-briefings', 'occasional-papers'):
        tid = types.get(slug)
        if tid is None: print('no type', slug, sorted(types)); continue
        rows = []
        for page in (1, 2, 3):                                  # small pages: large ones time out on their side
            rows += json.loads(get(f'{W}publication?publication-type={tid}&per_page=20&page={page}&_embed=wp:term') or '[]'); time.sleep(10)
        save(f'saiia-{slug}.json', json.dumps(rows))


J = {'pap': pap, 'saiia': saiia}
if __name__ == '__main__':
    for k in sys.argv[1:] or J: J[k]()
