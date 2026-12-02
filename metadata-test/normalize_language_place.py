import re,csv,sys,pycountry,collections,unicodedata
S=sys.argv[1];O=r'D:\AKSP\metadata-test'
def load(f):
    for l in open(S+'/'+f,encoding='utf8'):
        m=re.match(r'\s*(\d+) (.*)\n?$',l)
        if m: yield int(m[1]),m[2].strip()
MULTI={'mul','multilingual','bilingual','trilingual'}
AL={'portugues':'Portuguese','potuguese':'Portuguese','por':'Portuguese','farsi':'Persian','pes':'Persian','swahili':'Swahili','swa':'Swahili','en_us':'English','chinese':'Chinese','greek':'Greek','gre':'Greek','nepali':'Nepali','malay':'Malay','central khmer':'Khmer','khm':'Khmer','dutch; flemish':'Dutch','portuguese, international':'Portuguese','serbian (cyrillic)':'Serbian','azerbaijani':'Azerbaijani','kyrgyz':'Kyrgyz','pushto; pashto':'Pashto','afghan, persian, dari':'Persian','norwegian':'Norwegian','albanian':'Albanian'}
def one(v):
    k=v.lower().strip()
    if k in MULTI: return 'Multiple languages'
    if k in AL: return AL[k]
    if not re.fullmatch(r"[a-zà-ÿ ;()\-]+",k): return None
    l=None
    if re.fullmatch('[a-z]{2}',k): l=pycountry.languages.get(alpha_2=k)
    elif re.fullmatch('[a-z]{3}',k): l=pycountry.languages.get(alpha_3=k) or pycountry.languages.get(bibliographic=k)
    else:
        l=pycountry.languages.get(name=v.strip().title()) or next((pycountry.languages.get(name=p.strip().title()) for p in re.split(r'[;(]',v) if pycountry.languages.get(name=p.strip().title())),None)
    if not l: return None
    n=re.sub(r' \(.*','',l.name); n=n.split(';')[0]
    return {'Modern Greek':'Greek'}.get(n,n)
def lang(v):
    r=one(v)
    if r: return [r]
    ps=[p for p in re.split(r'\s*[|;/*]\s*',v) if p]
    rs=[one(p) for p in ps]
    return sorted(set(rs)) if len(ps)>1 and all(rs) else []
R={'Northern Africa':'Algeria Egypt Libya Mauritania Morocco Tunisia Western_Sahara','Western Africa':"Benin Burkina_Faso Cabo_Verde Côte_d'Ivoire Gambia Ghana Guinea Guinea-Bissau Liberia Mali Niger Nigeria Senegal Sierra_Leone Togo",'Central Africa':'Burundi Cameroon Central_African_Republic Chad Congo DR_Congo Equatorial_Guinea Gabon Sao_Tome_and_Principe','Eastern Africa':'Comoros Djibouti Eritrea Ethiopia Kenya Madagascar Mauritius Rwanda Seychelles Somalia South_Sudan Sudan Tanzania Uganda','Southern Africa':'Angola Botswana Eswatini Lesotho Malawi Mozambique Namibia South_Africa Zambia Zimbabwe'}
CR={c.replace('_',' '):r for r,s in R.items() for c in s.split()}
PA={'Tanzania UR':'Tanzania','United Republic of Tanzania':'Tanzania','Zaire':'DR Congo','Congo DR':'DR Congo','Democratic Republic of the Congo':'DR Congo','Cameroun':'Cameroon','Guinée':'Guinea','Libyan Arab Jamahiriya':'Libya','Cairo':'Egypt','Historic Cairo':'Egypt','Tunis':'Tunisia','Medina of Tunis':'Tunisia','Kinshasa':'DR Congo','Ksar of Ait-Ben-Haddou':'Morocco','Lake Malawi National Park':'Malawi','Carthage National Archaeological Park':'Tunisia'}
RA={'West Africa':'Western Africa','East Africa':'Eastern Africa','North Africa':'Northern Africa','NorthernAfrica':'Northern Africa'}
GEN={'Africa','Afrique','Africa South of the Sahara','French speaking Africa','English speaking Africa','Portuguese speaking Africa','Sahel','Sahara','Maghreb','Horn of Africa','Lake Chad Basin','Congo River','Niger River','Nile River','Nile River Basin','Senegal River','Mara River'}
AMB={'Arab States','Middle East','Indian Ocean Region','Islamic countries','Mediterranean countries','French speaking countries','Portuguese speaking countries','Reunion','Mayotte','Mount Nimba Strict Nature Reserve','Fante Confederation'}
def place(v):
    out=set()
    for p in re.split(r'\s*\|\s*',v):
        if p in PA: out.add(PA[p]);continue
        if p in RA: out.add(RA[p]);continue
        if p in CR or p in R: out.add(p);continue
        if p in GEN: out.add('Africa (general)');continue
        m=re.search(r'\(([^()]*)\)?$',p); hit=False
        if m:
            for q in re.split(r'\s*[/,]\s*',m[1]):
                q=PA.get(q,q)
                if q in CR: out.add(q);hit=True
        if hit: continue
        if p in AMB: out.add('REVIEW');continue
        f=[c for c in CR if len(c)>4 and re.search(r'(?<!\w)'+re.escape(c)+r'(?!\w)',p)]
        if f or re.search('Africa',p): out.add('REVIEW')
        else: out.add('NOT AFRICA')
    return sorted(out)
for f,fn,name in(('lang.txt',lang,'language'),('place.txt',place,'place')):
    rows=[];tot=ok=rev=0;T=collections.Counter()
    for n,v in load(f):
        r=fn(v);tot+=n
        bad=(not r) or 'REVIEW' in r
        if bad: rev+=n
        else: ok+=n;[T.update({x:n}) for x in r]
        rows.append((v,'; '.join(r) if r else 'REVIEW',n))
    with open(O+'/'+name+'-mapping.csv','w',newline='',encoding='utf-8-sig') as h: w=csv.writer(h);w.writerow(['old value','new value','records']);w.writerows(rows)
    print(name,'old spellings',len(rows),'-> clean values',len(T),'| entries mapped %d of %d = %.2f%%'%(ok,tot,100*ok/tot),'| review',rev)
    print(T.most_common(14)); print('review:',[(a,c) for a,b,c in rows if 'REVIEW' in b][:22])
    if name=='place': print('all clean:',sorted(T))
