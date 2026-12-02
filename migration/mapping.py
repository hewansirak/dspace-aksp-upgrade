"""Turns one old AKB record into a clean AKSP record. Used by make_sample.py (Day 2) and the full copy (Day 3)."""
import csv, re, unicodedata, collections
from datetime import datetime
from lists import COUNTRY, REGIONS, LANGS, TYPES

SUBJECTS = [r['subject'] for r in csv.DictReader(open('D:/AKSP/metadata-test/subject-list.csv', encoding='utf-8-sig'))]


def plain(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', s.replace('’', "'").replace('‐', '-').replace('‘', "'")).lower().strip()


def clean(s):
    s = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', s).replace('\xa0', ' ')
    s = re.sub(r"(?<=[A-Za-z])\ufffd(?=s\b|s? )", '’', s)
    s = re.sub(r'(?<= )[\ufffd?](?= )', '–', s)
    s = s.replace('Lom\ufffd', 'Lomé').replace('\ufffdOur Africa, Our Future\ufffd', '“Our Africa, Our Future”')
    return re.sub(r'[ \t\r\n]+', ' ', s).strip().rstrip(';').strip()


# ---- collections -------------------------------------------------------------------------------
COLL = [(r'^Conference and Pub', 9), (r'\(PAPS\)', 8), (r'\(DIC\)', 10), (r'^Bureau of the Chair', 6), (r'^Office of the Secretary', 7),
        (r'^The Executive Council', 4), (r'^Assembly', 3), (r'IBAR', 31), (r'^African Development Bank', 46), (r'ACBF', 33), (r'AHRM', 17),
        (r'SAIIA', 49), (r'Pan-African Parl', 27), (r'ETIM', 12), (r'Brussels|Representational Mission', 22), (r'APRM', 30),
        (r'^Office of Strategic', 19), (r'ESTI', 13), (r'HHS', 14), (r'^Agriculture', 11), (r'^Civil Society', 20), (r'^Women', 16),
        (r'UNISA', 54), (r'Leiden', 52), (r'COMESA', 38), (r'NEPAD', 29), (r'^Infrastructure', 15), (r'ECDPM', 51), (r'Maghreb', 37),
        (r'ACERWC', 26), (r'ACCORD', 50), (r'Legal Counsel', 18), (r'Advisory Board on Corr', 25), (r'ECOWAS', 40), (r'^Thesis', 55),
        (r'^Medical', 21), (r'ADEA', 53), (r'ACHPR', 24), (r'SADC', 42), (r'ACSRT', 34), (r'IGAD', 41), (r'ECOSOCC', 32),
        (r'East African Community', 39), (r'AU Foundation', 35)]


def coll(name):
    for p, n in COLL:
        if re.search(p, name): return f'AKSP/{n}'
    raise KeyError(name)


# ---- language ----------------------------------------------------------------------------------
LMAP = {'english': 'en', 'en': 'en', 'eng': 'en', 'french': 'fr', 'fr': 'fr', 'fre': 'fr', 'arabic': 'ar', 'ar': 'ar', 'portuguese': 'pt',
        'portugues': 'pt', 'potuguese': 'pt', 'portuguese, international': 'pt', 'pt': 'pt', 'spanish': 'es', 'swahili': 'sw', 'sw': 'sw'}


def langs(vals, title):
    out = list(dict.fromkeys(LMAP[v.lower().strip()] for v in vals if v.lower().strip() in LMAP))
    if not out:
        t = ' ' + plain(title) + ' '
        if re.search('[\u0600-\u06ff]', title): out = ['ar']
        elif re.search(r' (de l\'|des|sur les?|du|et) ', t): out = ['fr']
        elif re.search(r' (sobre|da|do|uma) ', t): out = ['pt']
        elif re.search(r' (the|of|and|on|for|in) ', t): out = ['en']
    return out


