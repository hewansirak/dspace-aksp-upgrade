# ISS metadata test: facts come from the page, the local AI only fills subject/country and (if missing) abstract.
import re,requests,random,time,json,csv,fitz
from bs4 import BeautifulSoup
H={'User-Agent':'metadata-check/1.0'}
SUBJ="Peace and security;Peacekeeping;Conflict prevention;Conflict resolution and mediation;Terrorism and violent extremism;Organized crime;Maritime security;Arms control and disarmament;Nuclear energy and weapons;Crime and crime prevention;Criminal justice;Policing;Prisons;Victims of crime;Courts and judiciary;International criminal justice;Human rights;Gender;Women;Youth;Children;Migration and refugees;Human trafficking;Corruption;Governance;Elections;Democracy;Constitutional law;Public finance;Economic development;Trade;Regional integration;African Union;Regional economic communities;Foreign policy and international relations;United Nations;Climate change;Environment;Natural resources and mining;Energy;Water;Agriculture and food security;Health;HIV/AIDS;Education;Technology and innovation;Cybersecurity;Urban development;Population;Poverty and inequality;Civil society;Military and defence;Private security;Security sector reform;Future studies and forecasting;Violence against women;Drugs".split(';')
AF="Algeria;Angola;Benin;Botswana;Burkina Faso;Burundi;Cabo Verde;Cameroon;Central African Republic;Chad;Comoros;Congo;DR Congo;Côte d'Ivoire;Djibouti;Egypt;Equatorial Guinea;Eritrea;Eswatini;Ethiopia;Gabon;Gambia;Ghana;Guinea;Guinea-Bissau;Kenya;Lesotho;Liberia;Libya;Madagascar;Malawi;Mali;Mauritania;Mauritius;Morocco;Mozambique;Namibia;Niger;Nigeria;Rwanda;Sao Tome and Principe;Senegal;Seychelles;Sierra Leone;Somalia;South Africa;South Sudan;Sudan;Tanzania;Togo;Tunisia;Uganda;Zambia;Zimbabwe;Africa (general)".split(';')
x=requests.get('https://issafrica.org/sitemap.xml',headers=H,timeout=90).text
P=[l for l in sorted(set(re.findall(r'<loc>(.*?)</loc>',x))) if re.search(r'/research/(papers|monographs|policy-brief|situation-reports|africa-report|west-africa-report|southern-africa-report|east-africa-report|central-africa-report)/[^/]+$',l)]
random.seed(11);out=[]
for u in random.sample(P,12):
    t0=time.time();u=u.replace('http://','https://');r=requests.get(u,headers=H,timeout=60);r.encoding='utf-8'
    s=BeautifulSoup(r.text,'html.parser')
    for t in s(['script','style','nav','header','footer']): t.extract()
    tx=re.sub(r'\s+',' ',s.get_text(' '))
    title=re.sub(r'\s*\|\s*ISS Africa.*','',(s.title.string if s.title else tx[:100])).strip()
    d=re.search(r'Published on (\d{1,2} \w+ \d{4})',tx); a=re.search(r' By (.{3,200}?) Share this',tx); b=tx.split('Share this:',1)[-1].replace(title,'',1).strip()
    pdf=next((k['href'] for k in s.find_all('a',href=True) if re.search(r'\.pdf',k['href'],re.I)),'')
    ptx='';pages=0;note=''
    if pdf:
        try:
            q=requests.get(pdf,headers=H,timeout=120)
            if q.ok and len(q.content)<40e6:
                D=fitz.open(stream=q.content,filetype='pdf');pages=len(D);ptx=re.sub(r'\s+',' ',' '.join(D[i].get_text() for i in range(min(6,pages))))
            else: note='pdf HTTP %s'%q.status_code
        except Exception as e: note='pdf '+str(e)[:60]
    ctx=(title+'\n'+b[:2500]+'\n'+ptx[:7000])
    SH=SUBJ[:];random.Random(u).shuffle(SH)
    pr='Catalogue this document. Use ONLY the text given.\nReturn JSON: {"topic":"what the document is specifically about, one sentence","subjects":[2 to 5 items copied exactly from SUBJECTS, most specific first, only those central to the topic; skip a subject that is merely mentioned],"places":[items copied exactly from PLACES that the document is mainly about],"language":"English or French or Portuguese or Arabic","summary":"2-3 sentence neutral abstract"}\nSUBJECTS: '+'; '.join(SH)+'\nPLACES: '+'; '.join(AF)+'\nTEXT:\n'+ctx
    try: j=json.loads(requests.post('http://localhost:11434/api/generate',json={'model':'qwen2.5:7b','prompt':pr,'format':{'type':'object','properties':{'topic':{'type':'string'},'subjects':{'type':'array','items':{'type':'string','enum':SH},'minItems':2,'maxItems':5},'places':{'type':'array','items':{'type':'string','enum':AF},'minItems':1,'maxItems':6},'language':{'type':'string','enum':['English','French','Portuguese','Arabic']},'summary':{'type':'string'}},'required':['topic','subjects','places','language','summary']},'stream':False,'options':{'temperature':0,'num_ctx':8192}},timeout=300).json()['response'])
    except Exception as e: j={};note+=' AI '+str(e)[:80]
    raw=j.get('subjects') or [];sub=list(dict.fromkeys(k for k in raw if k in SUBJ)); rp=['DR Congo' if str(k).startswith('Democratic Republic of') else k for k in (j.get('places') or [])];pl=[k for k in dict.fromkeys(rp) if k in AF and (k=='Africa (general)' or k.lower() in ctx.lower() or k in('DR Congo',"Côte d'Ivoire"))]
    web=len(b)>150
    rec=dict(title=title,date=d[1] if d else '',author=a[1] if a else '',abstract=(b[:600] if web else j.get('summary','')),abstract_from='ISS page' if web else 'AI',subjects='; '.join(sub),places='; '.join(pl),language=j.get('language',''),pdf=pdf,pdf_pages=pages,pdf_text_chars=len(ptx),url=u,dropped='; '.join(map(str,[k for k in raw if k not in SUBJ]+[k for k in rp if k not in pl])),note=note,seconds=round(time.time()-t0,1))
    out.append(rec);print(json.dumps({k:(v[:230] if isinstance(v,str) else v) for k,v in rec.items() if k not in('url','pdf','language')},ensure_ascii=False),flush=True);time.sleep(2)
w=csv.DictWriter(open(r'D:/AKSP/metadata-test/iss-sample-12-final.csv','w',newline='',encoding='utf-8-sig'),fieldnames=out[0].keys());w.writeheader();w.writerows(out)
print({k:sum(bool(o[k]) for o in out) for k in('title','date','author','abstract','subjects','places','pdf','pdf_pages')},'avg sec',sum(o['seconds'] for o in out)/12)
