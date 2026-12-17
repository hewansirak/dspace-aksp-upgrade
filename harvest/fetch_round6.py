"""Sixth round, "harvest more NAI and WB" (metadata only, no files). Run in Docker; output to /out (not in git).
- NAI: OAI set NAIFulltextPublications, up to 10 pages of 100 (robots.txt allows all agents).
- World Bank: documents API (search.worldbank.org, robots.txt allows all), 10 newest per country and type.
  The sheet's OAI address (openknowledge.worldbank.org/oai/request) redirects to the website, so it is not used."""
import re, time, urllib.parse as up, urllib.request as u
UA, OUT = 'library-feed-check/1.0', '/out/'


def get(url):
    for i in range(3):
        try:
            with u.urlopen(u.Request(url, headers={'User-Agent': UA}), timeout=180) as r: return r.read()
        except Exception as e: err = e; time.sleep(15)
    print('FAILED', url, repr(err)[:150], flush=True); return b''


def save(name, b): open(OUT + name, 'wb').write(b); print(name, len(b), flush=True)


def nai():
    url = 'https://nai.diva-portal.org/dice/oai?verb=ListRecords&metadataPrefix=oai_dc&set=NAIFulltextPublications'
    for p in range(10):
        b = get(url); save(f'nai-full-{p}.xml', b); time.sleep(8)
        tok = re.search(rb'<resumptionToken[^>]*>([^<]+)<', b)
        if not tok: break
        url = 'https://nai.diva-portal.org/dice/oai?verb=ListRecords&resumptionToken=' + tok[1].decode()


WB = ['Africa', 'Kenya', 'Nigeria', 'Ethiopia', 'Ghana', 'Tanzania', 'Rwanda', 'Senegal', "Cote d'Ivoire", 'Mozambique', 'Egypt, Arab Republic of', 'Morocco',
      'South Africa', 'Uganda', 'Zambia', 'Malawi', 'Cameroon', 'Madagascar', 'Mali', 'Niger', 'Burkina Faso', 'Sierra Leone', 'Liberia', 'Somalia',
      'Sudan', 'South Sudan', 'Democratic Republic of Congo', 'Tunisia', 'Zimbabwe', 'Benin']


def worldbank():
    n = 0
    for c in WB:
        for ty in ['Policy Research Working Paper', 'Report']:
            save(f'wb-{n:02}.json', get('https://search.worldbank.org/api/v3/wds?' + up.urlencode({'format': 'json', 'rows': 10, 'count_exact': c, 'docty_exact': ty, 'sort': 'docdt', 'order': 'desc',
                 'fl': 'docna,display_title,pdfurl,url,abstracts,guid,dois,count,docdt,repnb,keywd,lang,authors,seccl,docty,admreg'}))); n += 1; time.sleep(5)


if __name__ == '__main__':
    nai(); worldbank()
