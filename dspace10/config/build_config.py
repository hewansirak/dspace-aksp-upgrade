"""Builds the DSpace config files from our own lists. Run again after changing a list."""
import csv, re, os, sys
import xml.dom.minidom as M
from xml.sax.saxutils import escape, quoteattr
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, 'D:/AKSP/migration')
from lists import TYPES, LANGS, COUNTRY, REGIONS


def W(n, s): open(f'{H}/{n}', 'w', encoding='utf8', newline='\n').write(s)
def R(n): return open(f'{H}/orig/{n}', encoding='utf8').read()
def sub(p, r, s):
    s, k = re.subn(p, lambda m: r, s, count=1, flags=re.S)
    assert k == 1, p
    return s


# 1. subject vocabulary
g = {}
for r in csv.DictReader(open('D:/AKSP/metadata-test/subject-list.csv', encoding='utf-8-sig')):
    g.setdefault(r['group'], []).append(r['subject'])
x = '<?xml version="1.0" encoding="UTF-8"?>\n<node id="aksp" label="AKSP Subjects">\n<isComposedBy>\n'
# keep the ids already given (records and forms may hold them); a new subject gets the next free number
ID = {}
if os.path.exists(f'{H}/aksp-subjects.xml'):
    for e in M.parse(f'{H}/aksp-subjects.xml').getElementsByTagName('node'):
        if re.fullmatch(r's\d+', e.getAttribute('id')): ID[e.getAttribute('label')] = e.getAttribute('id')
n = max([int(v[1:]) for v in ID.values()] or [0])
for i, (k, v) in enumerate(g.items(), 1):
    x += f'<node id="g{i}" label={quoteattr(k)}>\n<isComposedBy>\n'
    for s in v:
        if s not in ID: n += 1; ID[s] = f's{n}'
        x += f'<node id="{ID[s]}" label={quoteattr(s)}/>\n'
    x += '</isComposedBy>\n</node>\n'
W('aksp-subjects.xml', x + '</isComposedBy>\n</node>\n')

# 2. extra metadata fields
F = [('region', '', 'AU region, derived from the country'),
     ('keyword', 'original', 'Keywords as written by the source'),
     ('type', 'original', 'Document type as written by the source'),
     ('conference', 'name', 'Meeting or conference name'),
     ('conference', 'place', 'Meeting or conference place'),
     ('source', 'name', 'Repository the record came from'),
     ('source', 'id', 'Identifier of the record in that repository'),
     ('source', 'date', 'Date the record was copied or harvested'),
     ('publication', 'place', 'Place of publication'),
     ('document', 'number', 'AU document number')]
x = ('<?xml version="1.0" encoding="UTF-8"?>\n<dspace-dc-types>\n<dc-schema><name>aksp</name>'
     '<namespace>http://akb.au.int/namespace/aksp/</namespace></dc-schema>\n')
for e, q, s in F:
    x += f'<dc-type><schema>aksp</schema><element>{e}</element>' + (f'<qualifier>{q}</qualifier>' if q else '') + f'<scope_note>{s}</scope_note></dc-type>\n'
W('aksp-types.xml', x + '</dspace-dc-types>\n')

# 3. submission form
s = R('submission-forms.xml')


def pairs(name, term, rows):
    return f'<value-pairs value-pairs-name="{name}" dc-term="{term}">\n' + ''.join(
        f'<pair><displayed-value>{escape(a)}</displayed-value><stored-value>{escape(b)}</stored-value></pair>\n'
        for a, b in rows) + '</value-pairs>'


def fld(sc, e, q, label, hint, it):
    return (f'<row><field><dc-schema>{sc}</dc-schema><dc-element>{e}</dc-element><dc-qualifier>{q}</dc-qualifier>'
            f'<repeatable>true</repeatable><label>{label}</label>{it}<hint>{hint}</hint><required></required></field></row>\n')


s = sub(r'<value-pairs value-pairs-name="common_types".*?</value-pairs>', pairs('common_types', 'type', [(t, t) for t in TYPES]), s)
s = sub(r'<value-pairs value-pairs-name="common_iso_languages".*?</value-pairs>',
        pairs('common_iso_languages', 'language_iso', [(b, a) for a, b in LANGS.items()]) + '\n'
        + pairs('aksp_language_names', 'language', [(b, b) for b in LANGS.values()]) + '\n'
        + pairs('aksp_countries', 'coverage_spatial', [(c, c) for c in sorted(COUNTRY)]) + '\n'
        + pairs('aksp_regions', 'region', [(c, c) for c in REGIONS]), s)
extra = (fld('dc', 'coverage', 'spatial', 'Country', 'African country the item is about.', '<input-type value-pairs-name="aksp_countries">dropdown</input-type>')
         + fld('aksp', 'region', '', 'Region', 'AU region the item is about.', '<input-type value-pairs-name="aksp_regions">dropdown</input-type>')
         + fld('aksp', 'document', 'number', 'AU document number', 'For example EX.CL/Dec.1120(XXXVIII).', '<input-type>onebox</input-type>'))
a, b = s.split('<form name="traditionalpagetwo">', 1)
i = a.index('<form name="traditionalpageone">')
p1 = a[i:]
# one language field, stored by name: this is what the language filter reads
k = p1.index('<dc-element>language</dc-element>')
p1 = p1[:k] + (p1[k:].replace('<dc-qualifier>iso</dc-qualifier>', '<dc-qualifier></dc-qualifier>', 1)
               .replace('<repeatable>false', '<repeatable>true', 1)
               .replace('common_iso_languages', 'aksp_language_names', 1))
b = (b.replace('<vocabulary>srsc</vocabulary>', '<vocabulary closed="true">aksp-subjects</vocabulary>', 1)
     .replace('<input-type>tag</input-type>', '<input-type>onebox</input-type>', 1)
     .replace('Subject Keywords', 'Subjects', 1)
     .replace('Enter appropriate subject keywords or phrases.', 'Choose from the AKSP subject list.', 1)
     .replace('</form>', extra + '</form>', 1))
# where the document lives: the source page and the full text (PDF), shown as links on the record page
links = (fld('dc', 'source', 'uri', 'Source URL', 'Web page where the document is published, starting with https://', '<input-type>onebox</input-type>')
         + fld('dc', 'relation', 'uri', 'Full text URL (PDF)', 'Direct link to the PDF or full text, starting with https://', '<input-type>onebox</input-type>'))
p1 = p1[::-1].replace('>mrof/<', (links + '</form>')[::-1], 1)[::-1]
W('submission-forms.xml', a[:i] + p1 + '<form name="traditionalpagetwo">' + b)

# 4. search filters
d = R('discovery.xml')


def bean(i, f, m, n=5):
    return (f'<bean id="{i}" class="org.dspace.discovery.configuration.DiscoverySearchFilterFacet">\n'
            f'<property name="indexFieldName" value="{f}"/><property name="metadataFields"><list><value>{m}</value></list></property>\n'
            f'<property name="facetLimit" value="{n}"/><property name="sortOrderSidebar" value="COUNT"/><property name="sortOrderFilterPage" value="COUNT"/>\n'
            '<property name="isOpenByDefault" value="false"/><property name="pageSize" value="10"/></bean>\n')


new = bean('akspCountry', 'country', 'dc.coverage.spatial', 8) + bean('akspRegion', 'region', 'aksp.region', 6) + bean('akspType', 'doctype', 'dc.type', 8) + bean('akspLanguage', 'language', 'dc.language')
d = d.replace('<bean id="searchFilterIssued"', new + '<bean id="searchFilterIssued"', 1)
i = d.index('<bean id="searchFilterSubject"')
j = d.index('</bean>', i)
d = d[:i] + (d[i:j].replace('HierarchicalSidebarFacetConfiguration', 'DiscoverySearchFilterFacet').replace('dc.subject.*', 'dc.subject')
             .replace('<property name="splitter" value="::"/>', '').replace('name="facetLimit" value="5"', 'name="facetLimit" value="10"')) + d[j:]
i = d.index('<bean id="defaultConfiguration"')
j = d.index('<bean id="communityConfiguration"')
blk = d[i:j]
six = ''.join(f'<ref bean="{b}"/>\n' for b in ['akspCountry', 'akspRegion', 'searchFilterSubject', 'akspType', 'akspLanguage', 'searchFilterIssued'])
blk = sub(r'<property name="sidebarFacets">.*?</property>', '<property name="sidebarFacets"><list>\n' + six
          + '<ref bean="searchFilterAuthor"/>\n<ref bean="searchFilterContentInOriginalBundle"/>\n</list></property>', blk)
blk = sub(r'<property name="searchFilters">.*?</property>', '<property name="searchFilters"><list>\n<ref bean="searchFilterTitle"/>\n<ref bean="searchFilterAuthor"/>\n' + six
          + '<ref bean="searchFilterContentInOriginalBundle"/>\n<ref bean="searchFilterFileNameInOriginalBundle"/>\n</list></property>', blk)
W('discovery.xml', d[:i] + blk + d[j:])

# 5. settings
W('local.cfg', '''# AKSP settings. Secrets and addresses come from docker-compose.yml and .env.
webui.browse.index.4 = subject:metadata:dc.subject:text
webui.browse.index.5 = country:metadata:dc.coverage.spatial:text
webui.browse.index.6 = doctype:metadata:dc.type:text
webui.browse.vocabularies.disabled = srsc
vocabulary.plugin.aksp-subjects.hierarchy.store = false
vocabulary.plugin.aksp-subjects.hierarchy.suggest = true

# Warn when a new record has the same title as an existing one
duplicate.enable = true

# Only AU staff can sign up by themselves (needs email, which is off for now)
authentication-password.domain.valid = @africanunion.org, @africa-union.org

# Everything is public, so there is no "request a copy"
request.item.type =

# No public Statistics page: view and search counts are for administrators only
usage-statistics.authorization.admin.usage = true
usage-statistics.authorization.admin.search = true
usage-statistics.authorization.admin.workflow = true

# Behind the gateway: take the visitor's real address from it
useProxies = true

# Covers large enough for the homepage
thumbnail.maxwidth = 400
thumbnail.maxheight = 560
thumbnail.blurring = false

# No LDAP here, so the health check should not look for it
management.health.ldap.enabled = false

# Names shown to browsers and other systems
websvc.opensearch.shortname = AKSP
websvc.opensearch.samplequery = peace and security
websvc.opensearch.tags = African Union knowledge
''')
# 6. submission steps: show possible duplicates before the upload
t = R('item-submission.xml')
i = t.index('<submission-process name="traditional">')
k = t.index('<!-- <step id="duplicates"/> -->', i)
W('item-submission.xml', t[:k] + '<step id="duplicates"/>' + t[k + len('<!-- <step id="duplicates"/> -->'):])

for f in ['item-submission.xml', 'aksp-subjects.xml', 'aksp-types.xml', 'submission-forms.xml', 'discovery.xml']:
    M.parse(f'{H}/{f}')
print('ok', n, 'subjects', len(TYPES), 'types', len(COUNTRY), 'countries')
