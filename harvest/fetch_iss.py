"""ISS (issafrica.org): newest research items, metadata only. ISS gave AKSP permission; the site has no robots.txt.
Until ISS sends the RSS link, items are taken from ISS's own research listing pages (newest first), 10 s apart.
Run in Docker; pages are saved to /out (not in git)."""
import re, sys, time, urllib.request as u
UA, OUT, S = 'library-feed-check/1.0', '/out/', 'https://issafrica.org'
SERIES = ['policy-briefs', 'africa-report', 'west-africa-report', 'east-africa-report', 'southern-africa-report',
          'central-africa-report', 'north-africa-report', 'monographs']
PER = 6


def get(url):
    for i in range(3):
        try:
            with u.urlopen(u.Request(url, headers={'User-Agent': UA}), timeout=90) as r: return r.read().decode('utf8', 'replace')
        except Exception as e: err = e; time.sleep(15)
    print('FAILED', url, repr(err)[:120], flush=True); return ''


MORE = {'peace-and-security-council-report': 25, 'iss-today': 30, 'policy-briefs': 26, 'papers': 20, 'monographs': 8,
        'africa-report': 8, 'west-africa-report': 8, 'east-africa-report': 8, 'southern-africa-report': 8, 'central-africa-report': 8, 'north-africa-report': 8}


def more():
    """Second batch: ISS's sitemap lists every item, newest first within each series. Skips what the first batch took."""
    done = set(open(OUT + 'iss-links.txt').read().split())
    slugs = {d.rsplit('/', 1)[-1] for d in done}
    sm = get(S + '/sitemap.xml')
    links = []
    for series, n in MORE.items():
        pat = rf'https?://issafrica\.org(/(?:research/)?{series}/[a-z0-9-]+)</loc>'
        got = [p for p in dict.fromkeys(re.findall(pat, sm)) if p.rsplit('/', 1)[-1] not in slugs][:n - (6 if series in SERIES else 0)]
        print(series, len(got), flush=True); links += got
    open(OUT + 'iss-links-2.txt', 'w').write('\n'.join(links))
    for i, p in enumerate(links):
        open(OUT + f'iss-2{i:03}.html', 'w', encoding='utf8').write(f'<!-- {S}{p} -->\n' + get(S + p)); time.sleep(10)
    print('pages', len(links))


if __name__ == '__main__' and sys.argv[1:] == ['more']: more()
elif __name__ == '__main__':
    links = []
    for s in SERIES:
        h = get(f'{S}/research/{s}'); time.sleep(10)
        found = list(dict.fromkeys(re.findall(rf'href="(?:{S})?(/research/{s}/[a-z0-9-]+)"', h)))[:PER]
        print(s, len(found), flush=True); links += found
    open(OUT + 'iss-links.txt', 'w').write('\n'.join(links))
    for i, p in enumerate(links):
        open(OUT + f'iss-{i:03}.html', 'w', encoding='utf8').write(f'<!-- {S}{p} -->\n' + get(S + p)); time.sleep(10)
    print('pages', len(links))
