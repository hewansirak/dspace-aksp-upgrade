"""ISS (issafrica.org): newest research items, metadata only. ISS gave AKSP permission; the site has no robots.txt.
Until ISS sends the RSS link, items are taken from ISS's own research listing pages (newest first), 10 s apart.
Run in Docker; pages are saved to /out (not in git)."""
import re, time, urllib.request as u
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


if __name__ == '__main__':
    links = []
    for s in SERIES:
        h = get(f'{S}/research/{s}'); time.sleep(10)
        found = list(dict.fromkeys(re.findall(rf'href="(?:{S})?(/research/{s}/[a-z0-9-]+)"', h)))[:PER]
        print(s, len(found), flush=True); links += found
    open(OUT + 'iss-links.txt', 'w').write('\n'.join(links))
    for i, p in enumerate(links):
        open(OUT + f'iss-{i:03}.html', 'w', encoding='utf8').write(f'<!-- {S}{p} -->\n' + get(S + p)); time.sleep(10)
    print('pages', len(links))
