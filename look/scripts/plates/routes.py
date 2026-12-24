# follow today's (or lately lifted) rails between towns, so that a dated line keeps its real path
import pickle,json,math,numpy as np,shapely
from scipy.spatial import cKDTree
import networkx as nx
from geom import T,P
G=pickle.load(open('geom.pkl','rb'))
CITY=dict(toledo=(-83.54,41.65),fortwayne=(-85.139,41.08),angola=(-84.9994,41.6348),fremont=(-84.9328,41.7309),jackson=(-84.401,42.247),hillsdale=(-84.631,41.92),coldwater=(-85.0005,41.9403),sturgis=(-85.419,41.799),whitepigeon=(-85.643,41.798),elkhart=(-85.977,41.682),southbend=(-86.25,41.676),kalamazoo=(-85.587,42.29),adrian=(-84.037,41.898),bryan=(-84.5525,41.4748),butler=(-84.871,41.4298),waterloo=(-85.02,41.432),kendallville=(-85.265,41.4414),ligonier=(-85.5876,41.4659),defiance=(-84.3558,41.2845),garrett=(-85.1355,41.3495),montpelier=(-84.6055,41.5845),hamilton=(-84.9128,41.5337),ashley=(-85.0655,41.5273),helmer=(-85.14,41.53),lima=(-84.105,40.7426),warsaw=(-85.853,41.238),huntington=(-85.4975,40.883),auburn=(-85.0589,41.367),stroh=(-85.2,41.585),wolcottville=(-85.367,41.525),reading=(-84.748,41.8395),pleasantlake=(-85.0165,41.576),
 chicago=(-87.63,41.88),detroit=(-83.05,42.33),cleveland=(-81.69,41.5),indianapolis=(-86.158,39.768),cincinnati=(-84.512,39.103),milwaukee=(-87.91,43.04),pittsburgh=(-79.996,40.44),buffalo=(-78.87,42.886),columbus=(-82.999,39.961),dayton=(-84.19,39.76),louisville=(-85.76,38.25),grandrapids=(-85.67,42.963),lafayette=(-86.875,40.417),marion=(-85.66,40.558),muncie=(-85.386,40.193),annarbor=(-83.743,42.281),battlecreek=(-85.18,42.32),lansing=(-84.55,42.73),lagrange=(-85.4166,41.6417),michigancity=(-86.895,41.707),erie=(-80.085,42.129),stlouis=(-90.2,38.63),evansville=(-87.55,37.97))
class Net:
    def __init__(s,p,q=.12):
        s.t=T(p).transform; s.q=q; g=nx.Graph(); 
        for n,L in G[p]['rail']:
            for l in getattr(L,'geoms',[L]):
                if l.geom_type!='LineString' or l.is_empty: continue
                c=np.array(l.coords); k=[tuple(np.round(a/q).astype(int)) for a in c[:,:2]]
                for a,b,x,y in zip(k,k[1:],c,c[1:]):
                    if a!=b: g.add_edge(a,b,w=math.hypot(*(x[:2]-y[:2])))
        s.g=g; s.n=np.array(list(g.nodes)); s.tree=cKDTree(s.n)
        # close small gaps between pieces with a dear link
        comp={}; 
        for i,c in enumerate(nx.connected_components(g)):
            for v in c: comp[v]=i
        ends=[v for v in g if g.degree(v)==1]; E=np.array(ends)
        for a,b in cKDTree(E).query_pairs(1.2/q):
            if comp[ends[a]]!=comp[ends[b]] or True: g.add_edge(ends[a],ends[b],w=8*q*math.hypot(*(E[a]-E[b])))
    def near(s,c,r=5):
        x=np.array(s.t(*CITY[c])); i=s.tree.query_ball_point(x/s.q,r/s.q); return x,[tuple(s.n[j]) for j in i]
    def route(s,names,maxratio=1.35):
        out=[]; info=[]
        for a,b in zip(names,names[1:]):
            xa,A=s.near(a); xb,B=s.near(b); D=math.hypot(*(xa-xb)); ok=False
            if A and B:
                g=s.g; S=('S',);E=('E',)
                g.add_node(S);g.add_node(E)
                for v in A: g.add_edge(S,v,w=1.5*math.hypot(v[0]*s.q-xa[0],v[1]*s.q-xa[1]))
                for v in B: g.add_edge(E,v,w=1.5*math.hypot(v[0]*s.q-xb[0],v[1]*s.q-xb[1]))
                try:
                    pth=nx.shortest_path(g,S,E,weight='w')[1:-1]; c=np.array(pth)*s.q; Lk=np.hypot(*np.diff(c,axis=0).T).sum(); ok=Lk<maxratio*D+4
                except nx.NetworkXNoPath: Lk=0
                g.remove_node(S);g.remove_node(E)
            if ok: out.append((c,True)); info.append(f'{a}-{b} {Lk:.0f}/{D:.0f}')
            else: out.append((np.array([xa,xb]),False)); info.append(f'{a}-{b} STRAIGHT {D:.0f}')
        return out,info
if __name__=='__main__':
    N=Net('region')
    for nm,r in dict(msouthern=['toledo','adrian','hillsdale','coldwater','sturgis','whitepigeon','elkhart','southbend'],airline=['toledo','bryan','butler','waterloo','kendallville','ligonier','elkhart'],fwjs=['jackson','hillsdale','reading','fremont','angola','pleasantlake','waterloo','auburn','fortwayne'],wabash=['montpelier','hamilton','ashley','helmer','wolcottville'],gri=['fortwayne','kendallville','sturgis','kalamazoo'],pfw=['lima','fortwayne','warsaw'],toledowabash=['toledo','defiance','fortwayne','huntington'],bo=['defiance','garrett'],mcrr=['annarbor','jackson','battlecreek','kalamazoo']).items(): print(nm,N.route(r)[1])
    N=Net('state',.25)
    for nm,r in dict(ls=['buffalo','erie','cleveland','toledo','bryan','elkhart','southbend','chicago'],pfw=['pittsburgh','lima','fortwayne','chicago'],mc=['detroit','annarbor','jackson','kalamazoo','michigancity','chicago'],old=['toledo','adrian','hillsdale','coldwater','elkhart'],ind=['fortwayne','muncie','indianapolis'],tw=['toledo','fortwayne','huntington','lafayette']).items(): print(nm,N.route(r)[1])
