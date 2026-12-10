"""Africa's Development Dynamics (AU Commission and OECD Development Centre), every edition 2018-2026.
One record per edition; the French and Portuguese editions are linked as other language versions.
Metadata from Crossref and OpenAlex (open APIs); links are the DOIs, which open the edition on oecd.org (robots.txt allows it).
Writes migration/saf/afdd (import into aksp/12, ETTIM). Metadata only, no files."""
import html, json, re, time, urllib.request as u
import build_sample as bs
import build_more as bm

bm.SAF = bs.B + 'migration/saf/afdd/'
UA = 'library-feed-check/1.0'
BASE = ['Agenda 2063', 'Economic development']
ED = [  # edition, English DOI, French DOI, Portuguese DOI, subjects
    ('2018', '10.1787/9789264302501-en', '10.1787/9789264302525-fr', '10.1787/9789264306301-pt', ['Employment and labour', 'Poverty and inequality']),
    ('2019', '10.1787/c1cd7de0-en', '10.1787/291046f7-fr', '10.1787/a9bd7ae4-pt', ['Industrialization', 'Private sector and entrepreneurship']),
    ('2020', '10.1787/0a5c9314-en', '10.1787/cd08eac8-fr', '10.1787/57b4223e-pt', ['Information and communication technology', 'Employment and labour']),
    ('2022', '10.1787/2e3b97fd-en', '10.1787/f92ecd72-fr', '10.1787/e43b7c06-pt', ['Regional integration', 'Trade', 'Industrialization']),
    ('2023', '10.1787/3269532b-en', '10.1787/b0920649-fr', '10.1787/e1d17595-pt', ['Investment']),
    ('2024', '10.1787/df06c7a4-en', '10.1787/b25ee3a9-fr', '10.1787/e323275f-pt', ['Skills and vocational training', 'Employment and labour']),
    ('2025', '10.1787/c2b40285-en', '10.1787/d9e3fcd9-fr', '10.1787/4bc50b52-pt', ['Transport', 'Energy', 'Investment']),
    ('2026', '10.1787/92938db2-en', '10.1787/431eb3d2-fr', '10.1787/a10d7055-pt', ['Debt', 'Public finance']),
]


def cr(doi):
    time.sleep(2)
    return json.load(u.urlopen(u.Request('https://api.crossref.org/works/' + doi, headers={'User-Agent': UA}), timeout=60))['message']


def oa_abstract(doi):
    time.sleep(2)
    w = json.load(u.urlopen(u.Request('https://api.openalex.org/works/doi:' + doi, headers={'User-Agent': UA}), timeout=60))
    ix = w.get('abstract_inverted_index') or {}
    return ' '.join(k for _, k in sorted((i, k) for k, v in ix.items() for i in v))


if __name__ == '__main__':
    rows = []
    for ed, en, fr, pt, subj in ED:
        m = cr(en)
        title = m['title'][0].replace('’', "'") + (': ' + m['subtitle'][0] if m.get('subtitle') else '')
        ab = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m.get('abstract', '')))).strip() or oa_abstract(en)
        if not ab: ab = (f"Annual report of the African Union Commission and the OECD Development Centre on Africa's development and progress "
                         f"towards Agenda 2063. The {ed} edition looks at {m['subtitle'][0][0].lower() + m['subtitle'][0][1:]}." if m.get('subtitle') else '')
        date = '-'.join(f'{x:02}' for x in (m.get('issued', {}).get('date-parts') or [[int(ed)]])[0])
        isbn = [i for i in m.get('ISBN', [])][:2]
        rows.append(dict(source='AfDD', collection='aksp/12', source_id=en, title=title,
                         authors=['African Union Commission', 'OECD Development Centre'], date=date, type='Report', type_original=m.get('type', ''),
                         lang='en', publisher=m.get('publisher', 'OECD Publishing'), place='Addis Ababa; Paris', subjects=BASE + subj,
                         keywords=["Africa's Development Dynamics"], abstract=ab, countries=[], regions=['Continental'],
                         link='https://doi.org/' + en, pdf='', number='', doi=en, isbn=isbn, journal="Africa's Development Dynamics",
                         _versions=[('French', 'https://doi.org/' + fr), ('Portuguese', 'https://doi.org/' + pt)]))
        print(ed, title[:90], '| abstract', len(ab), '| isbn', isbn, flush=True)
    # oecd.org answers scripts with a Cloudflare bot check (not bypassed), so the links are the registered DOIs, not opened by script
    bm.saf(rows); print('records', len(rows))
