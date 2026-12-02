import json,sys,collections as C,random
sys.stdout.reconfigure(encoding='utf8')
from mapping import *
R=[json.loads(l) for l in open('au.jsonl',encoding='utf8')]
X=[convert(r,'2026-12-02') for r in R]
print('shared',share_between_languages(X),'of',len(X))
for k in ['dc.type','dc.language','aksp.region','dc.coverage.spatial','dc.subject']: print('\n',k,C.Counter(v for x in X for v in get(x,k)).most_common(70))
print('no date',sum(not get(x,'dc.date.issued') for x in X),'no lang',sum(not get(x,'dc.language') for x in X),'only fallback subject',sum(get(x,'dc.subject')==['African Union'] for x in X),'only AU decisions',sum(get(x,'dc.subject')==['AU decisions and declarations'] for x in X),'number',sum(bool(get(x,'aksp.document.number')) for x in X))
print('other types',C.Counter(tuple(get(x,'aksp.type.original')) for x in X if get(x,'dc.type')==['Other']).most_common(15))
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
print('\nonly AU dec:');[print('  ',get(x,'dc.title')[0][:150]) for x in random.sample([x for x in X if get(x,'dc.subject')==['AU decisions and declarations']],12)]
print('\nfallback:');[print('  ',x['cols'][0],get(x,'dc.title')[0][:150],get(x,'aksp.keyword.original')[:5]) for x in random.sample([x for x in X if get(x,'dc.subject')==['African Union']],14)]
print('\nrandom:');[print('  ',x['cols'][0],get(x,'dc.title')[0][:170],'|',get(x,'dc.type'),get(x,'dc.subject'),get(x,'dc.coverage.spatial'),get(x,'aksp.region'),get(x,'dc.date.issued'),get(x,'dc.language')) for x in random.sample(X,30)]
print('bad chars left',sum('�' in v for x in X for _,v in x['md']))
print('fields',C.Counter(k for x in X for k,_ in x['md']))
