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


# ---- date --------------------------------------------------------------------------------------
def date(vals, urls=()):
    for v in vals:
        v = re.sub(r'\s+', ' ', v.strip().strip('[]'))
        r = None
        if m := re.fullmatch(r'(\d{1,2})/(\d{1,2})/(\d{4})', v):      # PAPS dates are month/day/year
            a, b, y = int(m[1]), int(m[2]), int(m[3])
            if a > 12: a, b = b, a
            r = f'{y:04}-{a:02}-{b:02}'
        elif re.fullmatch(r'\d{4}(-\d\d){0,2}', v): r = v
        else:
            for f in ('%d-%B-%Y', '%d %B %Y', '%a, %d %b %Y %H:%M:%S %z', '%B %d, %Y'):
                try: r = datetime.strptime(v, f).strftime('%Y-%m-%d'); break
                except ValueError: pass
            if not r and (m := re.search(r'\b(19|20)\d\d\b', v)): r = m[0]
        if not r: continue
        p = r.split('-')
        if not 1900 <= int(p[0]) <= 2026: continue
        try: datetime(int(p[0]), int(p[1]) if len(p) > 1 else 1, int(p[2]) if len(p) > 2 else 1)
        except ValueError: r = p[0]
        if len(r) == 4:                                                # au.int links carry the exact day
            for u in urls:
                if (m := re.search(r'/((?:19|20)\d\d)(\d\d)(\d\d)/', u)) and m[1] == r and 1 <= int(m[2]) <= 12 and 1 <= int(m[3]) <= 31:
                    return f'{m[1]}-{m[2]}-{m[3]}'
        return r
    return None


# ---- type --------------------------------------------------------------------------------------
TMAP = {'Communiqué': r'communique', 'Press release or statement': r'press (release|statement)|^news$|rss feed', 'Annual report': r'annual report',
        'Programme of work': r'programme', 'Newsletter or bulletin': r'newsletter|bulletin|monthly brief', 'Thesis': r'thesis|diss',
        'Concept note': r'concept note', 'Speech or statement': r'statement|speech', 'Book chapter': r'book chapter', 'Book': r'^book',
        'Declaration': r'declaration', 'Decision': r'decision', 'Agreement or treaty': r'treat|protocol|agreement',
        'Briefing note': r'^brief|briefing note', 'Report': r'report|conclusion|summary record|field mission|lessons|executive summary',
        'Journal or magazine': r'e-journal|magazine', 'Article': r'article', 'Audio or video': r'audio|video', 'Working paper': r'working paper|discussion paper|research paper|conference paper',
        'Policy or strategy': r'policy|framework', 'Rules and procedures': r'procedures|guidance', 'Conference document': r'conference',
        'Presentation': r'presentation', 'Dataset': r'dataset', 'Image or map': r'image|map'}


def dtype(vals, num, title):
    t = plain(title)
    if any(v == 'Conference documents' for v in vals):
        k = plain(num or '')
        if re.search(r'\bdecl\b', k): return 'Declaration'
        if re.search(r'\bdec\b', k): return 'Decision'
        if re.search(r'\bres\b', k): return 'Resolution'
        if re.search(r'^(decision|decisao)|قرار|^مقرر', t): return 'Decision'
        if re.search(r'^(charter|statute|protocol|convention|treaty|constitutive act|african charter|revised constitution|agreement)\b', t): return 'Agreement or treaty'
        if re.search(r'^declara|^اعلان', t): return 'Declaration'
        if re.search(r'^resolu', t): return 'Resolution'
        if re.search(r'^recomm', t): return 'Recommendation'
        return 'Conference document'
    # the most specific old value wins: "Open Session" + "Press Statement" is a press statement
    for new, p in TMAP.items():
        if any(re.search(p, plain(v)) for v in vals): return new
    for new, p in (('Communiqué', '^communique'), ('Press release or statement', '^press'), ('Report', r'^report|\breport (of|on)\b'), ('Agreement or treaty', '^(protocol|treaty|african charter)')):
        if re.search(p, t): return new
    return 'Other'


# ---- country and region --------------------------------------------------------------------------
ALT = {'DR Congo': r"(the )?democratic republic of (the )?congo|dr congo|\bdrc\b|republique democratique du congo|republica democratica do congo|zaire", 'Congo': r'republic of (the )?congo|congo',
       'Central African Republic': r'central african republic|republique centrafricaine|republica centro-?africana|centrafrique', "Côte d'Ivoire": r"cote d'ivoire|ivory coast|costa do marfim",
       'South Sudan': r'south sudan|soudan du sud|sudao do sul', 'Sudan': r'sudan|soudan|sudao|darfur', 'Guinea-Bissau': r'guinea[- ]bissau|guinee[- ]bissau|guine[- ]bissau',
       'Equatorial Guinea': r'equatorial guinea|guinee equatoriale|guine equatorial', 'Guinea': r'guinea|guinee|guine', 'South Africa': r'south africa|afrique du sud|africa do sul',
       'Western Sahara': r'western sahara|sahara occidental', 'Somalia': r'somalia|somalie|amisom|atmis', 'Ethiopia': r'ethiopia|ethiopie|etiopia', 'Cabo Verde': r'cabo verde|cape verde|cap-vert',
       'Eswatini': r'eswatini|swaziland', 'Sao Tome and Principe': r'sao tome( and | et | e )principe', 'Cameroon': r'cameroon|cameroun|camaroes', 'Chad': r'chad|tchad|chade', 'Libya': r'libya|libye|libia|libyan',
       'Egypt': r'egypt|egypte|egipto', 'Morocco': r'morocco|maroc|marrocos', 'Tunisia': r'tunisia|tunisie', 'Algeria': r'algeria|algerie|argelia', 'Mauritania': r'mauritania|mauritanie',
       'Mozambique': r'mozambique|mocambique', 'Kenya': r'kenya|quenia', 'Rwanda': r'rwanda|ruanda', 'Comoros': r'comoros|comores|anjouan', 'Nigeria': r'nigeria', 'Tanzania': r'tanzania|tanzanie',
       'Zambia': r'zambia|zambie', 'Gambia': r'gambia|gambie', 'Uganda': r'uganda|ouganda', 'Eritrea': r'eritrea|erythree', 'Senegal': r'senegal'}
_ORDER = ['DR Congo', 'Central African Republic', 'South Sudan', 'Guinea-Bissau', 'Equatorial Guinea', 'South Africa', 'Western Sahara']
CPAT = [(c, re.compile(r"(?<![\w-])(" + ALT.get(c, re.escape(plain(c))) + r")(?![\w])")) for c in _ORDER + [c for c in COUNTRY if c not in _ORDER]]
NOTC = re.compile(r'lake chad( basin)?|gulf of guinea|golfe de guinee|niger (delta|river|basin)|papua new guinea|congo basin|university of [a-z ]+|african american')
RPAT = {'Northern Africa': r'north(ern)? ?africa|afrique du nord|maghreb', 'Western Africa': r'west(ern)? africa|afrique de l\'ouest|ecowas',
        'Central Africa': r'central africa(?!n)|afrique centrale|africa central|lake chad', 'Eastern Africa': r'east(ern)? africa(?!n community)|horn of africa|afrique de l\'est|\bigad\b',
        'Southern Africa': r'southern africa|afrique australe|africa austral|\bsadc\b'}
_anyc = '|'.join('(?:' + (ALT.get(c) or re.escape(plain(c))) + ')' for c in COUNTRY)
VENUE = re.compile(r"(?:^|[,.–-]|\bin|\ba|\bat)\s*([a-z][a-z' -]{2,25}),? ?[,(]\s*(" + _anyc + r")(?![\w])\)?")


def places(title, keys, spatial, study=False):
    t = plain(title)
    # "..., Addis Ababa, Ethiopia" is where the meeting was held, not what the document is about
    if not study: t = VENUE.sub(lambda m: m[0] if any(p.search(m[1]) for _, p in CPAT) else ' ', t)
    text = ' | '.join([t] + [plain(k) for k in keys] + [plain(s) for s in spatial])
    regs = {r for r, p in RPAT.items() if re.search(r'(?<!\w)(?:' + p + ')', text)}
    text = NOTC.sub(' ', text)
    cs = []
    for c, p in CPAT:
        text, n = p.subn(' ', text)
        if n: cs.append(c)
    regs |= {COUNTRY[c] for c in cs}
    if len(regs) == 5 and not cs: regs = set()
    if 'abyei' in text: cs = list(dict.fromkeys(cs + ['Sudan', 'South Sudan'])); regs.add('Eastern Africa')
    return sorted(cs), sorted(regs) or ['Continental']


