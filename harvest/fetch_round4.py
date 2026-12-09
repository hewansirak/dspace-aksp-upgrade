"""Fourth round: ACBF, World Bank, ECA, AUDA-NEPAD, FAO and UNESCO. Metadata only, no files.
Run in Docker; output goes to /out (not in git). robots.txt was checked first for every site:
- ACBF eLibrary (Greenstone): allows all; its OAI feed gives every record at once in its own "acbf" format.
- World Bank documents API (search.worldbank.org): allows all.
- ECA, AUDA-NEPAD, FAO, UNESCO: through OpenAlex (open CC0 catalogue). Their own sites are not used: ECA's has a broken
  certificate, nepad.org refuses robots.txt (403), FAO's robots.txt closes its feeds and API, UNESCO's closes unesdoc to ClaudeBot.
- APRM (aprm.au.int) is not harvested: its robots.txt disallows ClaudeBot and anthropic-ai."""
import sys, time, urllib.parse as up, urllib.request as u
UA, OUT = 'library-feed-check/1.0', '/out/'


def get(url, t=180):
    for i in range(3):
        try:
            with u.urlopen(u.Request(url, headers={'User-Agent': UA}), timeout=t) as r: return r.read()
        except Exception as e: err = e; time.sleep(15)
    print('FAILED', url, repr(err)[:150], flush=True); return b''


def save(name, b): open(OUT + name, 'wb').write(b); print(name, len(b), flush=True)


def acbf():
    save('acbf.xml', get('https://elibrary.acbfpact.org/cgi-bin/oaiserver.cgi?verb=ListRecords&metadataPrefix=acbf'))


def worldbank():
    n = 0
    for c in ['Africa', 'Kenya', 'Nigeria', 'Ethiopia', 'Ghana', 'Tanzania', 'Rwanda', 'Senegal', "Cote d'Ivoire", 'Mozambique', 'Egypt, Arab Republic of', 'Morocco']:
        for ty in ['Policy Research Working Paper', 'Report']:
            save(f'wb-{n:02}.json', get('https://search.worldbank.org/api/v3/wds?' + up.urlencode({'format': 'json', 'rows': 4, 'count_exact': c, 'docty_exact': ty, 'sort': 'docdt', 'order': 'desc',
                 'fl': 'docna,display_title,pdfurl,url,abstracts,guid,dois,count,docdt,repnb,keywd,lang,authors,seccl,docty,admreg'}))); n += 1; time.sleep(10)


OA = {  # OpenAlex institution ids; FAO and UNESCO limited to work about Africa
    'eca': 'authorships.institutions.lineage:I164466728',
    'nepad': 'authorships.institutions.lineage:I4391767983',
    'fao': 'authorships.institutions.lineage:I1320745970,title_and_abstract.search:africa',
    'unesco': 'authorships.institutions.lineage:I1293226324,title_and_abstract.search:africa',
}


def openalex(k):
    f = OA[k] + ',open_access.is_oa:true,type:article|report|book|preprint|book-chapter'
    for p in (1, 2):
        save(f'{k}-{p}.json', get('https://api.openalex.org/works?' + up.urlencode({'filter': f, 'per-page': 100, 'page': p, 'sort': 'publication_date:desc'})))
        time.sleep(10)


J = {'acbf': acbf, 'wb': worldbank, **{k: (lambda k=k: openalex(k)) for k in OA}}
if __name__ == '__main__':
    for k in sys.argv[1:] or J: J[k]()
