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

