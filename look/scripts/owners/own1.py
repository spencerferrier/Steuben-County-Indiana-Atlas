import json,re,collections as C,glob
R=[]
for x in open(glob.glob('beacon/real/*.txt')[0],encoding='latin-1').read().split('\n')[1:]:
    if len(x)<1286: continue
    g=lambda a,b:x[a-1:b].strip()
    R.append(dict(p=re.sub(r'\D','',g(1,25)),twp=g(51,54),dist=g(58,60),plat=g(61,68),cls=g(194,196),nbh=g(197,208),city=g(364,393).upper(),st=g(394,423).upper(),zip=g(424,433)[:5],date=g(437,446),water=g(452,452),sewer=g(453,453),wf=g(460,462),land=int(g(1251,1262) or 0),imp=int(g(1263,1274) or 0),ac=g(697,708),legal=g(750,1249),anon=g(1250,1250)))
json.dump(R,open('beacon/real_noname.json','w'))
c=lambda k:C.Counter(r[k] for r in R).most_common(14)
print(len(R),len({r['p'] for r in R})); 
for k in('cls','twp','wf','sewer','water','st','city','nbh','ac'): print(k,c(k))
G=json.load(open('beacon/parcels.json')); ids=C.Counter(re.sub(r'\D','',f['properties']['state_parcel_id'] or '') for f in G); I={r['p'] for r in R}
print('matched',len(I&set(ids)),'of',len(I),'dupe shapes',sum(v>1 for v in ids.values())); print([ (f['properties']['state_parcel_id'],f['properties']['parcel_id']) for f in G[1000:1004]])
print([re.sub(r'\d+','#',r['legal'])[:70] for r in R if r['cls']=='510'][:4000:400])
