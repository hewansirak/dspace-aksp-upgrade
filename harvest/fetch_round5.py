"""Fifth round, from the library's sheet "Feeds and Target Collection in AKB" (metadata only, no files):
- NAI: its OAI feed, set NAIFulltextPublications (full-text publications), newest first pages.
- AU Department of Political Affairs, Peace and Security: its RSS feed (www.peaceau.org/en/rss).
robots.txt allows both for all agents checked. Run in Docker; output to /out (not in git)."""
import re, time, urllib.request as u
UA, OUT = 'library-feed-check/1.0', '/out/'


def get(url):
    for i in range(3):
        try:
            with u.urlopen(u.Request(url, headers={'User-Agent': UA}), timeout=180) as r: return r.read()
        except Exception as e: err = e; time.sleep(15)
    print('FAILED', url, repr(err)[:150], flush=True); return b''


def save(name, b): open(OUT + name, 'wb').write(b); print(name, len(b), flush=True)


if __name__ == '__main__':
    url = 'https://nai.diva-portal.org/dice/oai?verb=ListRecords&metadataPrefix=oai_dc&set=NAIFulltextPublications'
    for p in range(3):                                            # 3 pages of 100
        b = get(url); save(f'nai-full-{p}.xml', b); time.sleep(10)
        tok = re.search(rb'<resumptionToken[^>]*>([^<]+)<', b)
        if not tok: break
        url = 'https://nai.diva-portal.org/dice/oai?verb=ListRecords&resumptionToken=' + tok[1].decode()
    save('psd-rss.xml', get('https://www.peaceau.org/en/rss'))
