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
n = 0
for i, (k, v) in enumerate(g.items(), 1):
    x += f'<node id="g{i}" label={quoteattr(k)}>\n<isComposedBy>\n'
    for s in v:
        n += 1
        x += f'<node id="s{n}" label={quoteattr(s)}/>\n'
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
W('submission-forms.xml', a[:i] + p1 + '<form name="traditionalpagetwo">' + b)

