"""Turn the case file into what the map page needs: moments with a camera spot, dated lines, places and the two count lines.
Usage: python scripts/story.py METZ_COUNTY_JSON LAYERS_DIR ROADS_SHP"""
import json,sys,os,re,numpy as np,pyproj,shapefile
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import linemerge
HERE=os.path.dirname(os.path.abspath(__file__))+'/../'; case=json.load(open(HERE+'../src/cases/steuben/case.json')); G=json.load(open(HERE+'geo/county.json')); V=json.load(open(HERE+'story-views.json')); F=case['facts']; R=case['references']
metz=json.load(open(sys.argv[1])); LAY=sys.argv[2].rstrip('/')+'/'
CX,CY=666524.92,4612124.58; T=pyproj.Transformer.from_crs(4326,26916,always_xy=True).transform
county=Polygon(G['outline']).buffer(0)
def loc(p): a=np.asarray(p,float); e,n=T(a[:,0],a[:,1]); return np.c_[np.asarray(e)-CX,-(np.asarray(n)-CY)].round().astype(int).tolist()
one=lambda p:loc([p])[0]
C={c['id']:c for c in case['communities']}; pt={i:one(c['lonlat']) for i,c in C.items() if c.get('lonlat')}
special={'cedar_lake':[-84.915,41.72,7],'fish_creek':[-84.82,41.62,9]}
for p in case['protected_areas']:
    if p['id'].startswith('cedar') and p.get('lonlat'): special['cedar_lake']=p['lonlat']+[7]
def cam(place):
    v=V[place]
    if v=='county': return None
    if isinstance(v,str): v=special.get(v) or [*C[v]['lonlat'],7]
    return one(v[:2])+[v[2]]
def short(k):                                            # a reference in a line, for the tap
    s=R[k] if isinstance(R[k],str) else R[k].get('text',''); s=re.sub(r'\s*https?://\S+','',s); return ' '.join(q for q in re.split(r'(?<=[.])\s+(?=[A-Z])',s) if not re.match(r'(Read |Both read|A smaller scan|The maps are a record|The written histor|Sent by|Supplied by)',q)).strip()   # working remarks stay in the case file
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
NOTES=[k for k,v in R.items() if 'Research notes' in str(v) or k=='notes-palty']   # our own notes are not a source to show
M=[]; seen={}
for m in case['moments']:
    s=slug(m['title']); assert s not in seen,s; seen[s]=1; f=m['fact']; src=[]
    rs=F[f]['refs'] if f and f in F else case['series'][f.split('.')[1]].get('refs',[]) if f else []
    if m['title']=='A brass plant comes to Angola' or not rs: rs=m.get('refs',[])   # the fact covers the plant's whole life; this story needs its own list
    src=[short(r) for r in rs if r not in NOTES]
    assert src,m['title']
    if m['title'] in V.get('no_source_line',[]): src=[]  # the case file keeps the source
    M.append(dict(id=s,y=m['year'],when=m.get('when'),era=m['chapter'],place=m['place'],scale=m['scale'],title=m['title'],text=m['text'],st=m['status'],at=cam(m['place']),src=sorted(src[:6],key=lambda q:re.sub(r'^\W*(The )?','',q).lower())))
held=[e['key'] for e in case['eras'] if e['key']=='A']   # left out only by PUBLIC=1. The live page includes it
L=[]
def once(lines,d=45):                                   # one road, one line, though the source repeats it under each of its names
    out=[]; cover=None
    for g in sorted((LineString(l) for l in lines),key=lambda q:-q.length):
        r=g if cover is None else g.difference(cover)
        out+=[list(q.coords) for q in getattr(r,'geoms',[r]) if q.geom_type=='LineString' and q.length>120]
        cover=g.buffer(d) if cover is None else cover.union(g.buffer(d))
    return out
def add(id,label,lines,y0,y1,st,kind,note=''):
    out=[]
    for l in lines:
        for q in getattr(LineString(l).intersection(county.buffer(30)),'geoms',[LineString(l).intersection(county.buffer(30))]):
            if q.geom_type=='LineString' and q.length>40: out.append([[round(a),round(b)] for a,b in q.simplify(3).coords])
    assert out,id; L.append(dict(id=id,label=label,y0=y0,y1=y1,st=st,kind=kind,note=note,lines=out))
tl=[[x,41.615] for x in np.linspace(-85.25,-84.75,40)]
add('treaty','Treaty line of 1821, place inferred',[loc(tl)],1821,1841,'inferred','treaty')
sec=[]
for f in json.load(open(LAY+'survey-sections.geojson'))['features']:
    g=f['geometry']; P=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for p in P: sec.append(loc(p[0]))
seg={}
for r in sec:
    for a,b in zip(r,r[1:]): seg[tuple(sorted((tuple(a),tuple(b))))]=1
import shapely
u=shapely.unary_union([LineString(r).simplify(12) for r in sec]); u=linemerge(u) if u.geom_type!='LineString' else u
add('survey','The federal survey grid',[list(q.coords) for q in getattr(u,'geoms',[u])],1831,1870,'documented','grid')
P31=json.load(open(HERE+'evidence/1831/trails-and-prairie.json')); NQ='When people stopped using them is not found.'
add('trail-defiance','The Defiance road, drawn by the surveyors of 1831',[P31['trails']['defiance']],1831,1870,'documented','path','The surveyors wrote the name on it.')
add('trails-1831','Trails drawn by the surveyors of 1831',[v for k,v in P31['trails'].items() if k!='defiance'],1831,1841,'documented','path',NQ+' They leave this map in 1841, when a road map takes over.')
wp=[next(v['lonlat'] for v in case['vanished_towns']['rows'] if v['name'].startswith(n)) for n in('Julius','Winchester','Jackson')]
add('pigeon-road','White Pigeon Road, joined between three towns',[loc(wp)],1835,1870,'inferred','trail')
vt=lambda n:next(v['lonlat'] for v in case['vanished_towns']['rows'] if v['name'].startswith(n)); at=lambda i:C[i]['lonlat']
add('roads-1841','Roads on a map of 1841, joined between towns',[loc(q) for q in ([at('orland'),at('fremont'),vt('Bowensburg')],[at('orland'),vt('Concord'),at('angola')],[at('fremont'),at('angola')])],1841,1870,'inferred','trail')
south=[loc(r['line']) for r in F['rail_1973']['runs']]; box=LineString(south[0]).buffer(40)
keep=[l for l in G['rail1870'] if LineString(l).difference(box).length>60]
main=[]
for l in keep:
    d=LineString(l).difference(box); main+= [list(q.coords) for q in getattr(d,'geoms',[d])]
add('rail-1870','Railroad from Fort Wayne to Michigan',main,1870,2027,'reported','rail')
add('rail-south','The same railroad, south of Steubenville',south,1870,1973,'reported','rail','Lifted sometime between about 1960 and 1973')
wab=[r['line'] for r in G['wabash']]
add('canada-southern','The railroad that was graded and never finished',wab,1873,1892,'inferred','unfinished')
add('wabash','The Wabash railroad',wab,1892,2027,'documented','rail')
xa=pt['angola'][0]; xb=pt['berlien'][0]
for st in ('documented','inferred'):
    for nm,lo,hi,y0 in (('valley-west',-1e9,xa,1907),('valley-mid',xa,xb,1911),('valley-east',xb,1e9,1915)):
        ls=[]
        for r in G['valley']:
            if (r['st']=='documented')!=(st=='documented'): continue
            g=LineString(r['line']).intersection(shapely.box(lo if lo>-1e8 else -4e4,-4e4,hi if hi<1e8 else 4e4,4e4))
            ls+=[list(q.coords) for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>20]
        if ls: add(nm+('' if st=='documented' else '-gap'),'The Valley Line',ls,y0,1918,st,'light','Its bed is still in the ground')
add('electric','Electric cars to Lake James',[r['line'] for r in G['electric']],1904,1918,'documented','light')
add('angola-streets','Railway tracks in the Angola streets',[r['line'] for r in G['streetcar']],1912,1918,'documented','light','On the atlas of 1912. The first year is not known')
import collections; hw=collections.defaultdict(list)
for l in metz['lines']:
    for k,y in(('827',1934),('327',1935),('State Rd 4',1950),('727',1968)):                              # state roads dated from Wikipedia and the 1955 history
        if l['cls']=='state' and l['name'].endswith(k): hw[(y,'highway')].append(l['pts'])
    if l['cls'] in('us20','state') and l['spans'][0][0]<=1937: hw[(l['spans'][0][0],'highway')].append(l['pts'])
    if l['cls']=='toll': hw[(1956,'toll')].append(l['pts'])
    if l['cls']=='interstate': hw[(1967,'interstate')].append(l['pts'])
nm={1934:'State Road 827',1935:'State Road 327',1950:'State Road 4',1968:'State Road 727',1917:'US 20 and the road west',1918:'US 27, now State Roads 127 and 427',1930:'State Road 1',1937:'State Road 120',1956:'Indiana Toll Road',1967:'Interstate 69'}
for (y,k),ls in sorted(hw.items()): add(f'{k}-{y}',nm[y],once(ls),y,2027,'reported',k)
tr=pyproj.Transformer.from_crs(4269,26916,always_xy=True).transform; rd=[]
for s in shapefile.Reader(sys.argv[3]).iterShapeRecords():
    if s.record['MTFCC'] in('S1400','S1200'):
        a=np.array(s.shape.points); x,y=tr(a[:,0],a[:,1]); rd.append(LineString(np.c_[np.asarray(x)-CX,-(np.asarray(y)-CY)]).simplify(7))
rd=[[[round(a),round(b)] for a,b in q.coords] for q in rd if q.length>60 and q.intersects(county)]
TW=[]
for i,c in C.items():
    if not c.get('lonlat'): continue
    y=[e[0] for e in c['events'] if e[0]]; f=(c.get('first') or [None])[0] or (min(y) if y else None)
    TW.append(dict(id=i,name=c['name'],was=c.get('earlier_names') or [],group=c.get('group'),at=pt[i],y0=f,ev=[[e[0],e[1]] for e in c['events']]))
FN=json.load(open(HERE+'community-functions.json')); assert set(FN)<={t['id'] for t in TW}
for t in TW:
    ys={e[0] for e in t['ev']}; t['fn']=FN.get(t['id'],[])
    for k,p,q,*u in t['fn']: assert all(v is None or v in ys for v in (p,q,*(x for x in u if x!=1))),(t['id'],k,p,q,u)      # a year with no event behind it stops the build; 1 in fourth place means still there today
    if t['group'] in('Towns','Villages and crossroads'):                                              # a state highway or US route through the place
        near=[l['y0'] for l in L if l['kind']=='highway' and min(LineString(q).distance(Point(t['at'])) for q in l['lines'])<450]
        if near: t['fn']=t['fn']+[['road',max(min(near),t['y0'] or 0),None,1]]
VT=[dict(name=v['name'].split(',')[0]+(', the first' if v['name'].startswith('Steuben,') else ''),at=one(v['lonlat']),y0=v['platted']) for v in case['vanished_towns']['rows']]
S=case['series']; by=lambda k:{r['place']:[[y,v] for y,v in zip(S[k]['years'],r['values']) if v is not None] for r in S[k]['rows']}; PP,HH=by('township_population'),by('township_homes'); TS=[]
edge={l['name']:l['pts'] for l in metz['lines'] if l['cls']=='township'}
for t in case['townships']:                                                                          # today's boundary, the people of every census and the homes since 1990
    n=t['name'].replace(' Township',''); g=Polygon(edge[n]); c=g.representative_point(); a=g.bounds
    TS.append(dict(id=t['id'],name=t['name'],at=[round(c.x),round(c.y)],w=round(max(a[2]-a[0],(a[3]-a[1])*1.2)/1000+2,1),edge=[[round(x),round(y)] for x,y in edge[n]],y0=t['first'][0],ev=[e[:2] for e in t['events']],people=PP[n],homes=HH[n]))
assert len(TS)==12
pop=S['population']['points']; fk=next(k for k in S if k=='farms'); farms=[p[:2] for p in S[fk]['points'] if p[1]]
SC=json.load(open(HERE+'evidence/schools-1912-1933.json')); CO=json.load(open(HERE+'evidence/cottages-1923.json'))['lakes']
D=dict(range=[1821,2026],held=held,eras=[dict(k=e['key'],name=e['name'],a=e['span'][0],b=e['span'][1]) for e in case['eras']],moments=M,lines=L,towns=TW,townships=TS,vanished=VT,native=[dict(name=n,at=P31['places'][k]['at'],y0=1831,y1=1840) for k,n in(('village-salem','Native village'),('village-otsego','Native village'),('field-jackson','Native field'),('wigwam-york','Wigwam'))],pop=pop,farms=farms,schools={k:[r['at'] for r in SC['schools_'+k] if r.get('sure',True)] for k in('1912','1933')},cottages=[[round(x),round(z)] for v in CO.values() for x,z in v])
json.dump(D,open(HERE+'geo/story.json','w'),ensure_ascii=False,separators=(',',':')); json.dump(rd,open(HERE+'geo/roads-2024.json','w'),separators=(',',':'))
print(len(M),'moments',len(L),'lines',len(TW),'towns',len(TS),'townships',len(rd),'roads today',{k:os.path.getsize(HERE+'geo/'+k)//1024 for k in('story.json','roads-2024.json')})
for l in L: print(l['id'],l['y0'],l['y1'],l['st'],len(l['lines']),round(sum(LineString(q).length for q in l['lines'])/1000,1),'km')
print([t['name'] for t in TW if not t['y0']],farms)
