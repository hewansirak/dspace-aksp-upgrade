"""Fetches a small number of records (metadata only, no files) from official feeds. Run in Docker; output goes to /out (not in git)."""
import json, os, re, sys, time, urllib.parse as up, urllib.request as u
UA, OUT = 'library-feed-check/1.0', '/out/'


def get(url, t=120):
    for i in range(3):
        try:
            with u.urlopen(u.Request(url, headers={'User-Agent': UA}), timeout=t) as r: return r.read().decode('utf8', 'replace')
        except Exception as e: err = e; time.sleep(15)
    print('FAILED', url, repr(err)[:150], flush=True); return ''


def save(name, s): open(OUT + name, 'w', encoding='utf8').write(s); print(name, len(s), flush=True)


def worldbank():
    n = 0
    for c in ['Kenya', 'Nigeria', 'Ethiopia', 'Senegal', 'South Africa', 'Morocco', 'Africa']:
        for ty in ['Policy Research Working Paper', 'Working Paper', 'Report']:
            save(f'wb-{n:02}.json', get('https://search.worldbank.org/api/v3/wds?' + up.urlencode({'format': 'json', 'rows': 5, 'count_exact': c, 'docty_exact': ty,
                 'fl': 'docna,display_title,pdfurl,url,abstracts,guid,dois,count,docdt,repnb,keywd,lang,authors,seccl,docty,admreg'}))); n += 1; time.sleep(10)


def oai(name, base, sets, delay):
    for s in sets: save(f'{name}-{s}.xml', get(f'{base}?verb=ListRecords&metadataPrefix=oai_dc&set={s}')); time.sleep(delay)


def wp(name, base, calls):
    for i, c in enumerate(calls): save(f'{name}-{i:02}.json', get(f'{base}/wp-json/wp/v2/{c}')); time.sleep(10)


F = '_fields=id,date,link,title,content,excerpt,categories,source_url,mime_type,post,lang'
J = {
 'wb': worldbank,
 'nai': lambda: oai('nai', 'https://nai.diva-portal.org/dice/oai', ['book', 'report', 'article'], 10),
 'unisa': lambda: oai('unisa', 'https://ir.unisa.ac.za/oai/request', ['col_10500_24991', 'col_10500_14518', 'col_10500_14522', 'com_10500_21069'], 10),
 'leiden': lambda: (save('leiden-sets.xml', get('https://scholarlypublications.universiteitleiden.nl/oai2?verb=ListSets')),
                    oai('leiden', 'https://scholarlypublications.universiteitleiden.nl/oai2', ['hdl_1887_4539', 'hdl_1887_22737', 'hdl_1887_63609'], 10)),
 'ecowas': lambda: wp('ecowas', 'https://www.ecowas.int', ['media?media_type=application&per_page=100&' + F, 'posts?categories=35&per_page=40&' + F]),
 'igad': lambda: wp('igad', 'https://igad.int', ['posts?categories=52&per_page=20&' + F, 'posts?categories=92,224,280,281,256&per_page=40&' + F, 'media?media_type=application&per_page=60&' + F]),
 'acsrt': lambda: wp('acsrt', 'https://caert.org.dz', ['posts?per_page=60&' + F, 'media?media_type=application&per_page=60&' + F]),
}
if __name__ == "__main__":
    for k in sys.argv[1:] or J: J[k]()
