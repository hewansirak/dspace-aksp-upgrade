"""Compares what DSpace now serves with the import package: metadata, collections and file contents."""
import json,urllib.request as u,hashlib,os,sys
import xml.etree.ElementTree as E
sys.stdout.reconfigure(encoding='utf8')
A='http://localhost:8080/server/api'
g=lambda x:json.load(u.urlopen(x if x.startswith('http') else A+x))
bad=ok=files=0
for l in open('saf/sample50.map'):
    d,h=l.split(); p=f'saf/sample50/{d}'
    it=g(f'/pid/find?id={h}'); md=it['metadata']
    want=[]
    for f,s in (('dublin_core.xml','dc'),('metadata_aksp.xml','aksp')):
        for e in E.parse(f'{p}/{f}').getroot():
            q=e.get('qualifier'); want.append((s+'.'+e.get('element')+('' if q=='none' else '.'+q),e.text))
    miss=[w for w in want if w[1] not in [v['value'] for v in md.get(w[0],[])]]
    owner=g(it['_links']['owningCollection']['href'])['handle']
    mapped=[c['handle'] for c in g(it['_links']['mappedCollections']['href']).get('_embedded',{}).get('mappedCollections',[])]
    cols=open(p+'/collections').read().split()
    names=[x.split('\t')[0] for x in open(p+'/contents',encoding='utf8').read().splitlines()]
    sums={hashlib.md5(open(f'{p}/{n}','rb').read()).hexdigest() for n in names}; got=set()
    for b in g(it['_links']['bundles']['href'])['_embedded']['bundles']:
        if b['name']=='ORIGINAL':
            for s in g(b['_links']['bitstreams']['href'])['_embedded']['bitstreams']: got.add(hashlib.md5(u.urlopen(s['_links']['content']['href']).read()).hexdigest()); files+=1
    if miss or owner!=cols[0] or set(mapped)!=set(cols[1:]) or sums!=got: bad+=1; print('PROBLEM',h,miss[:2],owner,mapped,cols,sums==got)
    else: ok+=1
    print(h,owner,md['dc.title'][0]['value'][:70],'|',[v['value'] for v in md['dc.type']],[v['value'] for v in md['dc.subject']],[v['value'] for v in md.get('dc.coverage.spatial',[])],[v['value'] for v in md['aksp.region']],[v['value'] for v in md.get('dc.date.issued',[])],len(names))
print('OK',ok,'problem',bad,'files opened and identical',files)
