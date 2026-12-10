"""AU Basic Documents: catalogue records written by hand from the public facts of each text (title, place and date of adoption).
au.int and archives.au.int are not read by script (their robots.txt closes them to Anthropic agents; AU Archives is not harvested).
No links or files yet: staff attach the official PDF to each record. A date left empty is for staff to confirm.
Writes migration/saf/au-basic (import into aksp/3114)."""
import re
import build_sample as bs
import build_more as bm

bm.SAF = bs.B + 'migration/saf/au-basic/'
OAU, AU = 'Organization of African Unity', 'African Union'
T, R, D = 'Agreement or treaty', 'Rules and procedures', 'Declaration'
LEGAL, AUI = 'AU treaties and legal instruments', 'African Union'
DOCS = [  # title, date, place, type, publisher, subjects, abstract
    ('Charter of the Organization of African Unity', '1963-05-25', 'Addis Ababa', T, OAU, [LEGAL, 'Pan-Africanism', 'Regional integration'],
     'Founding charter of the Organization of African Unity, signed by the independent African states at Addis Ababa. It set out the purposes, principles and institutions of the OAU, the predecessor of the African Union.'),
    ('Treaty Establishing the African Economic Community (Abuja Treaty)', '1991-06-03', 'Abuja', T, OAU, [LEGAL, 'Regional integration', 'Regional economic communities', 'Economic development'],
     'Treaty setting out the stages for an African Economic Community built on the regional economic communities, adopted by the OAU at Abuja.'),
    ('Sirte Declaration', '1999-09-09', 'Sirte', D, OAU, [AUI, 'Pan-Africanism', 'Regional integration'],
     'Declaration of the extraordinary OAU summit at Sirte calling for the establishment of the African Union.'),
    ('Constitutive Act of the African Union', '2000-07-11', 'Lomé', T, OAU, [LEGAL, AUI, 'Governance'],
     'Founding treaty of the African Union, adopted at Lomé. It sets out the objectives and principles of the Union and establishes its organs, including the Assembly, the Executive Council and the Commission.'),
    ('Protocol to the Treaty Establishing the African Economic Community Relating to the Pan-African Parliament', '2001-03-02', 'Sirte', T, OAU, [LEGAL, 'Pan-African Parliament (PAP)'],
     'Protocol establishing the Pan-African Parliament, its composition, functions and powers.'),
    ('Rules of Procedure of the Assembly of the Union', '2002-07', 'Durban', R, AU, [AUI, 'Governance'],
     'Rules governing the sessions, agenda, quorum, decision-making and officers of the Assembly of Heads of State and Government of the African Union.'),
    ('Rules of Procedure of the Executive Council', '2002-07', 'Durban', R, AU, [AUI, 'Governance'],
     'Rules governing the sessions, agenda, decision-making and officers of the Executive Council of the African Union.'),
    ('Rules of Procedure of the Permanent Representatives Committee', '2002-07', 'Durban', R, AU, [AUI, 'Governance'],
     'Rules governing the composition, functions and working methods of the Permanent Representatives Committee of the African Union.'),
    ('Statutes of the Commission of the African Union', '2002-07', 'Durban', R, AU, [AUI, 'Public administration'],
     'Statutes setting out the structure, functions and powers of the African Union Commission, its Chairperson, Deputy Chairperson and Commissioners.'),
    ('Protocol Relating to the Establishment of the Peace and Security Council of the African Union', '2002-07-09', 'Durban', T, AU, [LEGAL, 'Peace and security'],
     'Protocol establishing the Peace and Security Council as the standing decision-making organ of the African Union for the prevention, management and resolution of conflicts.'),
    ('Protocol on the Amendments to the Constitutive Act of the African Union', '2003-07-11', 'Maputo', T, AU, [LEGAL, AUI],
     'Protocol amending the Constitutive Act of the African Union.'),
    ('Statutes of the Economic, Social and Cultural Council of the African Union', '2004', 'Addis Ababa', R, AU, [AUI, 'Civil society'],
     'Statutes establishing the Economic, Social and Cultural Council (ECOSOCC) as the advisory organ of the African Union composed of civil society organisations.'),
    ("Protocol to the African Charter on Human and Peoples' Rights on the Establishment of an African Court on Human and Peoples' Rights", '1998-06-10', 'Ouagadougou', T, OAU, [LEGAL, 'Human rights', 'Courts and judiciary'],
     "Protocol establishing the African Court on Human and Peoples' Rights to complement the protective mandate of the African Commission on Human and Peoples' Rights."),
    ('Protocol on the Statute of the African Court of Justice and Human Rights', '2008-07-01', 'Sharm El-Sheikh', T, AU, [LEGAL, 'Human rights', 'Courts and judiciary'],
     "Protocol merging the African Court on Human and Peoples' Rights and the Court of Justice of the African Union into a single African Court of Justice and Human Rights."),
    ('Protocol to the Constitutive Act of the African Union Relating to the Pan-African Parliament', '2014-06-27', 'Malabo', T, AU, [LEGAL, 'Pan-African Parliament (PAP)'],
     'Protocol revising the mandate and powers of the Pan-African Parliament (the Malabo Protocol on the Pan-African Parliament).'),
    ('Financial Rules and Regulations of the African Union', '', 'Addis Ababa', R, AU, [AUI, 'Public finance'],
     'Rules and regulations governing the budget, financial management, accounting and audit of the African Union. Edition and adoption date to be confirmed when the official text is attached.'),
    ('Staff Regulations and Rules of the African Union', '', 'Addis Ababa', R, AU, [AUI, 'Public administration'],
     'Regulations and rules governing the appointment, conditions of service, rights and obligations of African Union staff. Edition and adoption date to be confirmed when the official text is attached.'),
]

if __name__ == '__main__':
    rows = []
    for title, date, place, typ, pub, subj, ab in DOCS:
        rows.append(dict(source='AU Basic Documents', collection='aksp/3114', source_id=re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:80],
                         title=title, authors=[pub], date=date, type=typ, type_original=typ, lang='en', publisher=pub, place=place,
                         subjects=subj, keywords=[], abstract=ab, countries=[], regions=['Continental'], link='', pdf='', number='', doi='', isbn=[], journal=''))
    bm.saf(rows); print('records', len(rows))
