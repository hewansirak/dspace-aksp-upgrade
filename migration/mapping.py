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


# ---- subjects ----------------------------------------------------------------------------------
RULES = '''Agenda 2063: agenda 2063
Regional integration: regional integration|economic integration|\\bintegration|integracao
Regional economic communities: regional economic communit|\\brecs?\\b|communautes economiques regionales|comunidades economicas regionais|ecowas|\\bsadc\\b|\\bigad\\b|comesa
Pan-Africanism: pan-?africanis
African diaspora: diaspora
AU treaties and legal instruments: treat(y|ies)|protocols?\\b|protocole|protocolo|charters?\\b|\\bcharte\\b|legal instruments?|\\bratification
Institutional reform: institutional reform|reforme institutionnelle|reforma institucional
United Nations: united nations|security council|conseil de securite|conselho de seguranca|مجلس الامن|nations unies|nacoes unidas|au-un\\b|\\bunsc\\b|\\ba3\\b|security council members
International cooperation and partnerships: partnership|partenariat|parceria|au-eu\\b|au-las\\b|cooperation|cooperacao|ticad|unilateral coercive|sanctions|cuba|summit with
Peace and security: ceasefire|cessation of hostilities|\\bconflicts?\\b|peace and security|paix et (la |de )?securite|paz e seguranca|silencing the guns|psc\\b|faire taire les armes|silenciar as armas|\\bpeace\\b|السلم والامن|السلام
Peacekeeping: peace ?keeping|peace support operation|amisom|atmis|standby force|hybrid oper|mission in (sudan|somalia|burundi)|unamid|troop
Conflict prevention: conflict prevention|early warning|preventive diplomacy|panel of the wise|prevention des conflits
Conflict resolution and mediation: mediation|peace process|political dialogue|conflict resolution|peace agreement|political agreement|revitalized agreement|framework agreement|high-?level implementation
Post-conflict reconstruction: post-?conflict|peace ?building|reconstruction|reconciliation
Terrorism and violent extremism: terroris|extremis|boko haram|shabaab|multinational joint task force|\\bg5 sahel
Organized crime: organi[sz]ed crime|money laundering|illicit financial
Maritime security: maritime security|piracy|gulf of guinea
Arms control and disarmament: disarmament|\\barms\\b|light weapons|illicit weapons|mine action|amnesty month|\\bddr\\b
Nuclear energy and weapons: nuclear|pelindaba|mass destruction
Military and defence: military|defen[cs]e|coup d'etat|armed forces|attaque
Security sector reform: \\bssr\\b|security sector
Cybersecurity: cyber
Border issues: border|frontier[ea]
Governance: governance|gouvernance|governacao|\\baprm\\b|peer review|unconstitutional change|political transition|constitutional order|transition process
Democracy: democra
Elections: election|electoral|eleicoes|aueom
Constitutional law: constitution(?!al (change|order))
Corruption: corruption|corrupcao|asset recovery|recouvrement des avoirs|recuperacao de activos|الفساد
Human rights: human rights|droits de l'homme|direitos (do homem|humanos)|human and peoples|genocide|protection of civilians|حقوق الانسان
International criminal justice: international criminal|\\bicc\\b|penale internationale|penal internacional|hissene habre|universal jurisdiction
Courts and judiciary: african court|\\bcourt of justice|judiciary|cour africaine|tribunal africano
Human trafficking: trafficking|traite des
Civil society: civil society|ecosocc|societe civile|sociedade civil|\\bngos?\\b
Economic development: economic (development|growth|outlook|affairs)|economic analysis|\\bdevelopment goals|sustainable development|developpement durable|desenvolvimento
Trade: \\btrade\\b|commerce|comercio
African Continental Free Trade Area (AfCFTA): afcfta|continental free trade|zlecaf|libre-echange continentale|comercio livre continental
Industrialization: industriali|industrial development|\\bmsmes?\\b.*industr
Private sector and entrepreneurship: private sector|entrepreneur|\\bsmes?\\b|msmes|الموسسات الصغيرة
Investment: investment|investissement
Public finance: \\bbudget|scale of assessment|financing of the (african )?union|financement de l'union|orcamento|public finance|peace fund|الميزانية|contributions au budget
Taxation: \\btax
Debt: \\bdebt\\b|\\bdette\\b|\\bdivida\\b
Monetary policy and banking: \\bbank(s|ing)?\\b(?! group)|monetary|monetaire|microfinance
Macroeconomics: macroeconomic|inflation
Employment and labour: decent work|social justice|labou?r\\b|employment|emploi|emprego|trade union
Tourism: touris
Statistics and data: statisti|estatistic|\\bdata\\b
Agriculture and food security: agricultur|food security|caadp|\\bnepad agri|securite alimentaire|seguranca alimentar|famine|food systems|الزراعة|الغذا
Livestock and animal health: livestock|animal|veterinar|pastoral|rinderpest|\\bpoultry|\\bibar\\b|rabies|donkey
Fisheries and blue economy: fisher|aquaculture|blue economy|economie bleue
Forestry: forest
Land and rural development: \\bland\\b(?! cruiser)|rural
Climate change: climate|climati|clima|المناخ
Environment: environment|desertification|great green wall|meteorolog
Biodiversity and conservation: biodiversity|wildlife|conservation
Water: \\bwater\\b|sanitation|\\bnile\\b
Disaster risk management: disaster|humanitarian|humanitaire|humanitari|risques de catastrophe|sendai
Transport: transport|aviation|railway|air transport|yamoussoukro|\\broads?\\b
Energy: \\benerg(y|ie|ia)\\b|electricity|renewable
Natural resources and mining: mining|mineral|natural resources|\\boil and gas
Information and communication technology: \\bict\\b|digital|internet|telecommunication|information technology
Science, technology and innovation: science|innovation|research and technolog|\\btechnology
Artificial intelligence: artificial intelligence
Space and earth observation: \\bspace (agency|policy|science)|outer space|gmes|earth observation
Urban development: \\burban|\\bcities\\b|habitat
Housing: \\bhousing
Health: health|\\bsante\\b|\\bsaude\\b|africa cdc|medicine|malaria|tubercul|vaccin|الصحة|كوفيد|antimicrob
HIV/AIDS: \\bhiv|\\baids\\b|\\bsida\\b
Epidemics and public health emergencies: epidemic|pandem|ebola|covid|outbreak
Nutrition: nutrition|school feeding
Education: education|educacao|\\bschools?\\b|enseignement|التعليم
Higher education: higher education|universit(y|ies)|pan-?african university|scholarship
Skills and vocational training: vocational|\\btvet|skills|capacity (building|development)
Gender: gender|\\bgenre\\b|\\bgenero\\b
Women: \\bwom[ea]n|\\bgirls?\\b|femmes|mulher|resolution 1325
Violence against women: violence against wom|female genital|\\bfgm\\b|child marriage
Youth: youth|jeunes|juventude|الشباب
Children: child|enfant|crianca|الاطفال
Persons with disabilities: disabilit|albinism
Population: population|demographic
Migration and refugees: migra|refugee|refugie|refugiad|displaced|free movement|dadaab|\\biom\\b|deslocad|اللاجيين|الهجرة
Poverty and inequality: poverty|inequalit
Social protection: social protection|older persons|social affairs
Sport: \\bsports?\\b|football|\\bgames\\b
Culture and arts: \\bcultur(e|al)\\b|\\barts?\\b(?!\\.)|creative
Cultural heritage: heritage|patrimoine
History: \\bhistory\\b|anniversary
Colonialism and liberation movements: coloni|decoloni|liberation|self-determination|western sahara|chagos|palestin
Slavery and slave trade: slave
Languages: \\blanguages?\\b
Religion: religio|\\bislam
Media and communication: \\bmedia\\b|journalis
Libraries and archives: librar|\\barchives?\\b
African Union: statute|appointment of|election of (the (chair|deputy|member|president|comm)|one|two|three|four|five|six|seven|eight|nine|ten|eleven|fifteen|\\()|candidat|working methods|date and venue|dates? (et|and) lieu|observer status
Women: wps\\b
Foreign policy and international relations: foreign policy|international relations|diploma(cy|tic)'''
PAT = [(l.split(': ', 1)[0], re.compile(l.split(': ', 1)[1])) for l in RULES.split('\n')]
assert all(s in SUBJECTS for s, _ in PAT), [s for s, _ in PAT if s not in SUBJECTS]
# Elections and appointments inside the AU are not public elections
INTERNAL = r"(the )?(re-?)?election(s)?( and appointment)? of (?!observ)|l'election (et|du|de|des)\b|eleicao (e|d[oae]s?)\b|انتخاب"
# Names of organizations that would trigger a wrong subject
NOISE = re.compile(r"peace and security council( of the african union)?|conseil de paix et de securite( \(cps\))?|political affairs, peace and security|african union commission( department of [a-z ,]+)?|"
                   r"african capacity building foundation|chairperson of the (au )?commission|press release|economic, social and cultural council(?= \()|african charter on human and peoples' rights(?= commission)")
EXACT = {plain(s): s for s in SUBJECTS}


def subjects(title, keys, typ, collection):
    out = collections.Counter()
    ks = [plain(k) for k in keys]
    if typ in ('Decision', 'Resolution', 'Conference document') and re.search(INTERNAL, plain(title)): out['African Union'] += 3
    for k in ks:
        if k in EXACT and k != 'african union': out[EXACT[k]] += 4
    for txt, w in [(NOISE.sub(' ', re.sub(INTERNAL, ' ', plain(title)) if typ in ('Decision', 'Resolution', 'Conference document') else plain(title)), 3)] + [(NOISE.sub(' ', k), 2) for k in ks]:
        for s, p in PAT:
            if p.search(txt): out[s] += w
    if collection == 'AKSP/8': out['Peace and security'] += 3
    if collection == 'AKSP/31' and typ != 'Thesis': out['Livestock and animal health'] += 2
    if typ in ('Decision', 'Declaration', 'Resolution', 'Recommendation') and collection in ('AKSP/3', 'AKSP/4', 'AKSP/7', 'AKSP/9'):
        out['AU decisions and declarations'] += 5
    if typ == 'Agreement or treaty' and collection in ('AKSP/8', 'AKSP/9', 'AKSP/18'): out['AU treaties and legal instruments'] += 2
    return [s for s, _ in out.most_common(6)] or ['African Union']


