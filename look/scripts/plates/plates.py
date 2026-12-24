# build look/geo/plates.json: the words and dates of case.json joined to paths, city counts, relief, and outlines
import shapely.ops,shapely.geometry,json,re,sys,pickle,math,numpy as np,shapely
from shapely.geometry import LineString,MultiLineString,Point,box
from shapely.ops import linemerge,unary_union,substring
import pyproj
from geom import T,P
import routes as RT
REPO=sys.argv[1]; G=pickle.load(open('geom.pkl','rb')); case=json.load(open(REPO+'/src/cases/steuben/case.json')); PL=case['plates']; R=case['references']; POP=json.load(open('citypop.json')); CG=json.load(open(REPO+'/look/geo/county.json')); ST=json.load(open(REPO+'/look/geo/story.json'))
C=RT.CITY; C.update(niles=(-86.254,41.83),shipshewana=(-85.58,41.673),bristol=(-85.817,41.721),orland=(-85.1716,41.7306),columbia_oh=(-84.77,41.6795),monroe=(-83.397,41.916),grafton=(-82.055,41.272),delphos=(-84.341,40.843),piqua=(-84.242,40.145),peru=(-86.069,40.754),albion=(-85.42,41.396),bronson=(-85.195,41.872),napoleon=(-84.125,41.392),logansport=(-86.357,40.754),plymouth=(-86.31,41.344),valparaiso=(-87.06,41.473),willard=(-82.726,41.053),walkerton=(-86.483,41.467),wakarusa=(-86.02,41.536),lagrange2=(-85.4166,41.6417),northliberty=(-86.43,41.533),montrose=(-83.94,41.55),mansfield=(-82.515,40.758),adrian2=(-84.037,41.898))
NAME={'fortwayne':'Fort Wayne','grandrapids':'Grand Rapids','southbend':'South Bend','battlecreek':'Battle Creek','annarbor':'Ann Arbor','lagrange':'LaGrange'}
KEYPOP={'fortwayne':'Fort_Wayne,_Indiana','toledo':'Toledo,_Ohio','coldwater':'Coldwater,_Michigan','hillsdale':'Hillsdale,_Michigan','jackson':'Jackson,_Michigan','kalamazoo':'Kalamazoo,_Michigan','battlecreek':'Battle_Creek,_Michigan','elkhart':'Elkhart,_Indiana','southbend':'South_Bend,_Indiana','sturgis':'Sturgis,_Michigan','lagrange':'LaGrange,_Indiana','kendallville':'Kendallville,_Indiana','auburn':'Auburn,_Indiana','bryan':'Bryan,_Ohio','montpelier':'Montpelier,_Ohio','defiance':'Defiance,_Ohio','lima':'Lima,_Ohio','adrian':'Adrian,_Michigan','annarbor':'Ann_Arbor,_Michigan','angola':'Angola,_Indiana','chicago':'Chicago','detroit':'Detroit','cleveland':'Cleveland','indianapolis':'Indianapolis','milwaukee':'Milwaukee','pittsburgh':'Pittsburgh','buffalo':'Buffalo,_New_York','cincinnati':'Cincinnati','dayton':'Dayton,_Ohio','louisville':'Louisville,_Kentucky','grandrapids':'Grand_Rapids,_Michigan','lansing':'Lansing,_Michigan'}
CITIES={'region':['angola','fortwayne','toledo','coldwater','hillsdale','jackson','kalamazoo','battlecreek','elkhart','southbend','sturgis','lagrange','kendallville','auburn','bryan','defiance','lima','adrian','annarbor'],
 'state':['angola','fortwayne','toledo','chicago','detroit','cleveland','indianapolis','milwaukee','pittsburgh','buffalo','cincinnati','dayton','louisville','grandrapids','southbend']}
utm=pyproj.Transformer.from_crs(32616,4326,always_xy=True)
def cty(L,p): # county metres to plate kilometres
    a=np.array(L,float); lo,la=utm.transform(a[:,0]+CG['frame']['cx'],CG['frame']['cy']-a[:,1]); x,y=T(p).transform(lo,la); return LineString(np.c_[x,y])
def straight(p,names): return LineString([T(p).transform(*C[n]) for n in names])
nets={}
def rail(p,names):
    N=nets.setdefault(p,RT.Net(p,.12 if p=='region' else .25)); got=[]; join=[]
    W,H=P[p]['w']/2,P[p]['h']/2
    segs,info=N.route(names)
    for c,ok in segs: (got if ok else join).append(LineString(c))
    print(' ',p,info); return got,join
def road(p,names,clip=None):
    q=unary_union([q for n,k,q in G[p]['road'] if n in names]); return [q.intersection(clip) if clip is not None else q]
RV=[f for f in json.load(open('d/rivers_na.json'))['features']+json.load(open('d/rivers.json'))['features'] if f['geometry']]
def river(p,name,a,b): # the canal beside its river, cut between two towns
    q=unary_union([shapely.ops.transform(T(p).transform,shapely.geometry.shape(f['geometry'])) for f in RV if f['properties'].get('name')==name]); q=linemerge(q) if hasattr(q,"geoms") else q; q=max(getattr(q,'geoms',[q]),key=lambda g:g.length)
    A,B=[q.project(Point(*T(p).transform(*C[n]))) for n in(a,b)]; r=substring(q,min(A,B),max(A,B)); print(name,p,round(r.length),[round(q.distance(Point(*T(p).transform(*C[n])))) for n in(a,b)]); return r
def ll(p,x0,y0,x1,y1): t=T(p).transform; return shapely.geometry.Polygon([t(x,y) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
SL=lambda i:[L for l in ST['lines'] if l['id']==i for L in l['lines']]
def paths(p):
    o={}; r=lambda n:rail(p,n); reg=p=='region'
    o['msouthern']=r(['toledo','adrian','hillsdale','coldwater','sturgis','whitepigeon','elkhart','southbend']+([] if reg else ['michigancity','chicago']))
    o['msouthern-first']=r(['toledo','adrian','hillsdale'])
    o['airline']=r(['toledo','bryan','butler','waterloo','kendallville','ligonier','elkhart'])
    o['mcentral']=r((['annarbor','jackson','battlecreek','kalamazoo'] if reg else ['detroit','annarbor','jackson','battlecreek','kalamazoo','niles','michigancity','chicago']))
    o['pfwc-first']=r(['lima','delphos','fortwayne'] if reg else ['pittsburgh','mansfield','lima','fortwayne'])
    o['pfwc']=r(['lima','delphos','fortwayne','warsaw'] if reg else ['pittsburgh','mansfield','lima','fortwayne','warsaw','plymouth','valparaiso','chicago'])
    o['fwjs']=r(['jackson','hillsdale','reading','fremont','angola','pleasantlake']); o['fwjs-south']=r(['pleasantlake','waterloo','auburn','fortwayne'])
    q=r(['napoleon','defiance','fortwayne','huntington']+([] if reg else ['peru','logansport','lafayette'])); o['twabash']=(q[0],q[1]+[straight(p,['toledo','napoleon'])])
    if reg: o['gri']=r(['fortwayne','kendallville','lagrange2','sturgis','kalamazoo']); o['bo']=r(['defiance','garrett','albion'])
    else: o['lakeshore']=r(['buffalo','erie','cleveland','grafton','toledo'])
    o['wabash']=r(['montpelier','hamilton','ashley','helmer','wolcottville'] if reg else ['toledo','montrose','montpelier','hamilton','ashley','helmer','wolcottville','wakarusa','northliberty','chicago'])
    v=[cty(L,p) for i in('valley-west','valley-mid','valley-east','valley-west-gap','valley-mid-gap','valley-east-gap') for L in SL(i)]
    o['valley']=(v,[straight(p,['elkhart','bristol','shipshewana','lagrange','orland'])]+([straight(p,['columbia_oh','fremont'])] if False else [])); o['valley-first']=([],[straight(p,['elkhart','bristol','shipshewana','lagrange'])])
    if reg: del o['valley-first']; o['valley-first']=([],[straight(p,['elkhart','bristol','shipshewana','lagrange'])])
    d=[cty(L,p) for L in SL('trail-defiance')]; e=np.array(d[0].coords); se=e[np.argmax(e[:,0])]; o['defiance-road']=(d,[LineString([se,T(p).transform(*C['defiance'])])])
    m=river(p,'Maumee','toledo','fortwayne'); w=river(p,'Wabash','huntington','peru' if reg else 'lafayette'); first=straight(p,['fortwayne','huntington'])
    o['canal-we-first']=([],[first]); o['canal-we']=([],[m,first,w]); 
    o['canal-me']=([],[straight(p,(['defiance','delphos','lima'][:2] if reg else ['defiance','delphos','piqua','dayton','cincinnati']))])
    o['us20']=([],[straight(p,['toledo','montpelier','angola','lagrange','elkhart','southbend'] )]); o['us27']=([],[straight(p,['fortwayne','auburn','angola','fremont','coldwater']+(['lansing'] if not reg else []))])
    if not reg: del o['us20'],o['us27']
    S=LineString([T(p).transform(x,41.0) for x in(-84.80,-84.81)]).bounds[0]; big=box(-2000,-2000,2000,2000); west=box(-2000,-2000,S+3,2000); east=box(S-1,-2000,2000,2000)
    o['turnpike']=(road(p,['Ohio Tpke'],east),[]); o['tollroad']=(road(p,['Indiana Toll Rd','Indiana East-West Toll Rd'] ,west),[])
    o['i69-fw']=(road(p,['I- 69'],ll(p,-85.6,40.95,-84.9,41.2)),[]); o['i69-north']=(road(p,['I- 69'],ll(p,-85.6,41.2,-84.7,42.17)),[]); o['i69-south']=(road(p,['I- 69'],ll(p,-86.3,39.7,-84.9,40.95)),[]); o['i69-mi']=(road(p,['I- 69'],ll(p,-85.6,42.17,-84.3,42.75)),[])
    if p=='state': t=T(p).transform; o['others']=([q.simplify(2) for q in road(p,['I- 94','I- 75','I- 65','I- 70','I- 71','I- 74','I- 77','I- 90','I- 96','I- 57'])],[])
    y=cty(SL('treaty')[0],p).coords; tx=T(p).transform(-87.0,41.62) ; foot=min((c for n,q in G['state']['lakes'] if n=='Lake Michigan' for g in getattr(q,'geoms',[q]) for c in g.exterior.coords),key=lambda c:c[1])
    lo,la=T('state').transform(*foot,direction='INVERSE'); o['treaty']=([],[LineString([T(p).transform(x,la) for x in np.linspace(lo,-84.81,30)])]); print('foot of the lake',lo,la)
    return o
def cut(q,p,tol): # to [x east, z south] lists inside the plate
    B=box(-P[p]['w']/2,-P[p]['h']/2,P[p]['w']/2,P[p]['h']/2); q=q.intersection(B).simplify(tol); out=[]
    for g in getattr(q,'geoms',[q]):
        if g.geom_type in('LineString','LinearRing') and g.length>.2: out.append([[round(x,2),round(-y,2)] for x,y,*_ in g.coords])
        elif hasattr(g,'geoms'): out+=cut(g,p,tol)
    return out
def rings(q,p,tol,amin):
    q=q.simplify(tol); return [[[round(x,1),round(-y,1)] for x,y,*_ in g.exterior.coords] for g in getattr(q,'geoms',[q]) if g.geom_type=='Polygon' and g.area>amin]
def src(refs): return [re.sub(r'\s*https?://\S+','',R[r]['text']).strip() for r in refs if not r.startswith('notes-')]
used=set(); out={'note':PL['key_lines']['note'],'cityNote':PL['cities']['note'],'levels':{}}
bibs=[]; bi={}
def cites(refs):
    a=[]
    for t in src(refs):
        if t not in bi: bi[t]=len(bibs); bibs.append(t)
        a.append(bi[t])
    return a
for p in('region','state'):
    D=json.load(open(f'dem-{p}.json')); w,h=P[p]['w'],P[p]['h']; tol=.12 if p=='region' else .5; path=paths(p); L=[]
    for k,r in PL['routes'].items():
        if k not in path: continue
        for part,(qs) in zip(('got','join'),path[k]):
            ln=[c for q in qs for c in cut(q,p,tol)]
            if not ln: continue
            st=r['status'] if part=='got' else 'inferred'; L.append(dict(id=k,kind=r['kind'],label=r['label'],y0=r['y0'],y1=r['y1'],st=st,note=r.get('note'),src=cites(r['refs']),lines=ln))
    cl=[]; t=T(p).transform
    for c in CITIES[p]:
        x,y=t(*C[c]); cl.append(dict(id=c,name=NAME.get(c,c.title()),at=[round(x,1),round(-y,1)],pop=POP[KEYPOP[c]]))
    pos={c['id']:c['at'] for c in cl}; a0=pos['angola']
    ties=[]
    for q in PL[p]['ties']:
        q=dict(q); to=q.pop('to')
        if q.get('off'): # beyond the map: stop at the edge, in the true direction
            far=dict(newyork=(-74.006,40.713),minneapolis=(-93.265,44.978),scottsdale=(-111.926,33.494))[to]; g=pyproj.Geod(ellps='GRS80'); az,_,_=g.inv(*C['angola'],*far); lo,la,_=g.fwd(*C['angola'],az,400000); x,y=t(lo,la); dx,dy=x-a0[0],-y-a0[1]; k=min(((w/2-12)*np.sign(dx)-a0[0])/dx if dx else 9,((h/2-12)*np.sign(dy)-a0[1])/dy if dy else 9); at=[round(a0[0]+dx*k,1),round(a0[1]+dy*k,1)]; name=q['off']
        else: at=pos[to]; name=next(c['name'] for c in cl if c['id']==to)
        q.update(city=to,name=name,at=at,st=q.pop('status'),src=cites(q.pop('refs'))); ties.append(q)
    beats=[dict(y=b['y'],title=b['title'],text=b['text'],st=b['status'],src=cites(b['refs'])) for b in PL[p]['beats']]
    if p=='region' and not any(b['src'] for b in beats): raise SystemExit('no sources')
    acts=[dict(y=a['y'],text=a['text'],st=a['status'],src=cites(a['refs'])) for a in PL[p].get('acts',[])]
    county=[q for a,n,i,q in G[p]['counties'] if i=='18151'][0]
    loc=dict(lakes=[r for n,q in G[p]['lakes'] for r in rings(q,p,.8 if p=='region' else 3,60 if p=='region' else 900)],states=cut(unary_union([q.boundary for n,q in G[p]['states'] if n in('IN','MI','OH','IL','WI','KY','PA','NY','WV','IA','MO')]).difference(unary_union([q for n,q in G[p]['lakes']]).buffer(1 if p=='region' else 4)).difference(box(-w/2,-h/2,w/2,h/2).boundary.buffer(1)),p,1 if p=='region' else 4))
    # one short path for each line the corner map may show
    key=[]
    for y,k,label in PL['key_lines'][p]:
        q=[c for part in path[k] for g in part for c in cut(g,p,1 if p=='region' else 4)] if k else []
        if p=='region' and k=='fwjs': q+=[c for part in path['fwjs-south'] for g in part for c in cut(g,p,1)]
        if p=='region' and k=='i69-north': q+=[c for z in('tollroad','i69-fw') for part in path[z] for g in part for c in cut(g,p,1)]
        if p=='state' and k=='msouthern': q+=[c for z in('lakeshore','mcentral') for part in path[z] for g in part for c in cut(g,p,4)]
        if p=='state' and k=='tollroad': q+=[c for part in path['turnpike'] for g in part for c in cut(g,p,4)]
        key.append(dict(y=y,label=label,lines=q))
    out['levels'][p]=dict(label=PL[p]['label'],w=w,h=h,dem=D,edge=rings(county,p,.15,1),lines=L,cities=cl,ties=ties,beats=beats,acts=acts,loc=loc,key=key)
    print(p,len(L),'lines',sum(len(x) for l in L for x in l['lines']),'points',len(ties),'ties')
out['src']=bibs
s=json.dumps(out,ensure_ascii=False,separators=(',',':')); assert 'Spencer' not in s and '\u2014' not in s; open(REPO+'/look/geo/plates.json','w').write(s); print(len(s)//1024,'KB')
