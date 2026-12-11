"""Attach the AU Basic Documents PDFs (downloaded by the library into work/au-basic-pdf) to their AKSP records.
Each file goes into the record's ORIGINAL bundle with a clean name and a short description. Safe to run again:
a file already attached under the same name is skipped."""
import json, os, re, uuid
from setup_roles import Api

DIR = 'D:/AKSP/work/au-basic-pdf/'
TREATY = 'Rules of Procedure of the Assembly, Executive Council, PRC & Statutes of the Commission _'
VOL = 'Rules of Procedure of the Assembly and Executive Council, Statutes of the Commission and Rules of Procedure of the PRC'
F = {  # record: [(file, name shown, description)]
    3115: [('7759-file-oau_charter_1963.pdf', 'OAU-Charter-1963-EN.pdf', 'English')],
    3116: [('37636-treaty-TREATY_ESTABLISHING_THE_AEC-compressed.pdf', 'Abuja-Treaty-1991-EN.pdf', 'English'),
           ('37636-treaty-TREATY_ESTABLISHING_THE_African_Economic_Community_French.pdf', 'Abuja-Treaty-1991-FR.pdf', 'French'),
           ('37636-treaty-0016_-_treaty_establishing_the_african_economic_community_p.pdf', 'Abuja-Treaty-1991-PT.pdf', 'Portuguese (scanned)'),
           ('37636-sl-TREATY_ESTABLISHING_THE_AFRICAN_ECONOMIC_COMMUNITY.pdf', 'Abuja-Treaty-signatures-and-ratifications-2023.pdf', 'List of countries that have signed and ratified (24 January 2023)')],
    3117: [('1999_Sirte _Decl_ E.pdf', 'Sirte-Declaration-1999-EN.pdf', 'English (scanned)')],
    3118: [('34873-file-constitutiveact_en.pdf', 'Constitutive-Act-of-the-African-Union-EN.pdf', 'English')],
    3119: [('36301-treaty-0022_-_protocol_to_the_treaty_establishing_the_african_economic_community_relating_to_the_pan-african_parliament_e.pdf', 'PAP-Protocol-2001-EN.pdf', 'English')],
    3124: [('psc-protocol-en.pdf', 'PSC-Protocol-2002-EN.pdf', 'English')],
    3125: [('35423-treaty-0025_-_PROTOCOL_ON_THE_AMENDMENTS_TO_THE_CONSTITUTIVE_ACT_OF_THE_AFRICAN_UNION_E.pdf', 'Protocol-Amendments-Constitutive-Act-2003-EN.pdf', 'English')],
    3126: [('EN_Revised ECOSOCC Statute_0.pdf', 'ECOSOCC-Statute-revised-2026-EN.pdf', 'English; adopted July 2004, as revised in February 2026')],
    3127: [('2-PROTOCOL-TO-THE-AFRICAN-CHARTER-ON-HUMAN-AND-PEOPLES-RIGHTS-ON-THE-ESTABLISHMENT-OF-AN-AFRICAN-COURT-ON-HUMAN-AND-PEOPLES-RIGHTS.pdf', 'African-Court-Protocol-1998-EN.pdf', 'English (scanned)')],
    3128: [('36396-treaty-0035_-_protocol_on_the_statute_of_the_african_court_of_justice_and_human_rights_e.pdf', 'Statute-African-Court-of-Justice-and-Human-Rights-2008-EN.pdf', 'English')],
    3129: [(f'7806-treaty-0047_-_protocol_to_the_constitutive_act_of_the_african_union_relating_to_the_pan-african_parliament_{c}.pdf', f'Malabo-PAP-Protocol-2014-{c.upper()}.pdf', l)
           for c, l in (('e', 'English'), ('f', 'French'), ('p', 'Portuguese'), ('a', 'Arabic'))],
    3130: [('EX CL 1293 XXXIX ii_E.pdf', 'Draft-Revised-AU-Financial-Rules-2021-EN.pdf', 'English. Draft Revised African Union Financial Rules, STC on Justice and Legal Affairs, 13 June 2021 (EX.CL/1293(XXXIX)ii)')],
    3131: [('42450-doc-SRR_English_Final.pdf', 'AU-Staff-Regulations-and-Rules-2010-EN.pdf', 'English. Assembly/AU/4(XV), Kampala, July 2010'),
           ('42450-doc-SRR_French_Final_2.pdf', 'AU-Staff-Regulations-and-Rules-2010-FR.pdf', 'French. Assembly/AU/4(XV), Kampala, July 2010')],
}
for h in (3120, 3121, 3122, 3123):          # one volume holds all four texts
    F[h] = [(TREATY + c + '.pdf', f'Rules-of-Procedure-and-Statutes-{c}.pdf', f'{l}. {VOL} (one volume)') for c, l in (('E', 'English'), ('F', 'French'), ('P', 'Portuguese'), ('A', 'Arabic'))]


def multipart(path, name, desc):
    b = uuid.uuid4().hex
    props = json.dumps({'name': name, 'metadata': {'dc.description': [{'value': desc}]}, 'bundleName': 'ORIGINAL'})
    body = (f'--{b}\r\nContent-Disposition: form-data; name="properties"\r\nContent-Type: application/json\r\n\r\n{props}\r\n'
            f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\nContent-Type: application/pdf\r\n\r\n').encode() \
        + open(path, 'rb').read() + f'\r\n--{b}--\r\n'.encode()
    return body, 'multipart/form-data; boundary=' + b


def attach(api, handle, files):
    item = api('GET', f'/pid/find?id=hdl:aksp/{handle}')
    bundles = api('GET', f"/core/items/{item['uuid']}/bundles")['_embedded']['bundles']
    orig = next((x for x in bundles if x['name'] == 'ORIGINAL'), None) or api('POST', f"/core/items/{item['uuid']}/bundles", {'name': 'ORIGINAL'})
    have = {x['name'] for x in api('GET', f"/core/bundles/{orig['uuid']}/bitstreams?size=50")['_embedded']['bitstreams']}
    for f, name, desc in files:
        if name in have: print('  have', name); continue
        body, ct = multipart(DIR + f, name, desc)
        api('POST', f"/core/bundles/{orig['uuid']}/bitstreams", body, ct)
        print('  added', name, os.path.getsize(DIR + f) // 1024, 'KB')


if __name__ == '__main__':
    api = Api()
    missing = [f for fs in F.values() for f, _, _ in fs if not os.path.exists(DIR + f)]
    assert not missing, missing
    for h, fs in F.items():
        print(f'aksp/{h}'); attach(api, h, fs)
