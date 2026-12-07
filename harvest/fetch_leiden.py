"""Leiden's feed has no African Studies set, so this walks a limited number of pages and keeps only Africa-related records."""
import re, sys, time
sys.path.insert(0, '/s'); sys.path.insert(0, '/m')
from fetch_sample import get, save
from lists import COUNTRY
B = 'https://scholarlypublications.universiteitleiden.nl/oai2?verb=ListRecords'
W = re.compile(r'\bAfri(?:ca|que)|\b(?:' + '|'.join(c for c in COUNTRY if c not in ('Guinea', 'Niger', 'Chad', 'Congo')) + r')\b')
keep, url = [], B + '&metadataPrefix=oai_dc&set=hdl_1887_4539'
for p in range(45):
    s = get(url)
    for r in re.findall(r'<record\b.*?</record>', s, re.S):
        if W.search(' '.join(re.findall(r'<dc:(?:title|subject)[^>]*>(.*?)</dc', r, re.S))): keep.append(r)
    m = re.search(r'<resumptionToken[^>]*>([^<]+)<', s)
    if not m or len(keep) >= 60: break
    url = B + '&resumptionToken=' + m[1]; time.sleep(10)
print('pages', p + 1, 'kept', len(keep)); save('leiden.xml', '\n'.join(keep))
