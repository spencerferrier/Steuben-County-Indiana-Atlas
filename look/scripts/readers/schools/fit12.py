"""Fit the twelve township plates of the 1912 atlas to the section corners and place the schools read from them."""
import sys,json,numpy as np; sys.path.insert(0,'/home/user/steuben-county-indiana-atlas/look/scripts/readers')
import grid; grid.L='/home/user/steuben/steuben-carryover/layers/'
import georef as G
from scipy.optimize import least_squares
from scipy.ndimage import uniform_filter1d,gaussian_filter,map_coordinates
from PIL import Image
W='/home/user/steuben/work/'; CX,CY=666524.92,4612124.58
G.SEC=grid.sections(); K={k:v[1] for k,v in G.M.items()}
C={'millgrove':(15,[(152,994),(1811,1007),(1792,2172),(148,2172)]),'jamestown':(17,[(145,912),(1828,912),(1831,2092),(145,2108)]),'fremont':(23,[(159,925),(1821,927),(1817,2085),(167,2097)]),
'clearlake':(25,[(592,902),(1390,916),(1384,2039),(588,2039)]),'jackson':(27,[(244,662),(1905,669),(1894,2386),(227,2378)]),'pleasant':(29,[(170,605),(1863,609),(1845,2350),(170,2350)]),
'scott':(33,[(342,681),(1732,702),(1703,2427),(314,2416)]),'york':(35,[(528,593),(1610,593),(1585,2317),(520,2312)]),'salem':(37,[(129,671),(1785,672),(1777,2339),(129,2353)]),
'steuben':(41,[(208,658),(1869,662),(1854,2354),(192,2376)]),'otsego':(43,[(176,658),(1865,655),(1862,2373),(172,2377)]),'richland':(45,[(584,697),(1352,692),(1316,2365),(588,2379)])}
SCH={'pleasant':[(1568,613,1),(714,907,9),(1353,1169,10),(1767,1169,12),(859,1490,21),(264,1613,19),(627,1930,29),(820,2241,33)],
'millgrove':[(940,1325,21),(1398,1334,23),(1390,1681,26),(886,1927,33)],
'jamestown':[(458,1247,20),(1116,1174,15),(1665,1335,24),(156,1663,30),(1339,1795,26)],
'fremont':[(1530,1056,13),(686,1239,21),(1547,1714,25),(509,2031,32)],
'clearlake':[(1094,1139,17),(1249,1795,33),(820,2024,31)],
'jackson':[(1759,717,1),(1325,800,3),(1067,938,3),(1641,1248,13),(790,1451,16),(505,2047,29),(1051,2105,34),(1630,2032,25)],
'scott':[(855,1002,8),(555,1269,18),(1453,1258,11),(1016,1544,16),(543,1835,19),(1152,1861,27),(1351,2102,27),(689,2192,32),(335,2404,31)],
'york':[(822,864,6),(1342,943,8),(822,1466,19),(1376,1604,20),(561,1754,25),(1110,2018,29)],
'salem':[(377,808,5),(998,778,3),(1487,992,11),(992,1205,10),(519,1232,17),(1511,1488,13),(946,1521,22),(944,2054,27),(475,1798,29),(475,2200,32)],
'steuben':[(742,772,4),(1104,935,10),(1600,943,12),(463,1085,8),(652,1525,20),(464,1671,20),(1590,2056,25),(919,2087,33)],
'otsego':[(1355,666,2),(651,916,4),(989,1211,9),(406,1303,18),(1072,1498,15),(412,1820,30),(1574,2089,36),(1567,1511,23)],
'richland':[(995,708,5),(1028,1248,17),(857,1535,19),(917,1533,20),(1166,1958,28),(621,2148,31)]}
def fit(nm):
    pg,c=C[nm]; N=G.nodes(K[nm]); P=np.array(list(N.values())); o=P.mean(0); n=lambda p:(np.asarray(p,float)-o)/5000
    a=np.asarray(Image.open(W+f'a1912/p{pg}.png').convert('L')).astype(np.float32); dark=np.clip((150-a)/150,0,1)
    r0,r1=min(k[0] for k in N),max(k[0] for k in N); c0,c1=min(k[1] for k in N),max(k[1] for k in N)
    B0=np.linalg.solve(G.basis(n(np.array([N[(r0,c0)],N[(r0,c1)],N[(r1,c1)],N[(r1,c0)]])),1),np.array(c,float))
    H=uniform_filter1d(dark,61,axis=1); V=uniform_filter1d(dark,61,axis=0)
    E=[(N[p],N[q],p[0]==q[0]) for p in N for q in((p[0],p[1]+1),(p[0]+1,p[1])) if q in N]
    t=np.linspace(.04,.96,30)[:,None]; Sx=np.concatenate([p*(1-t)+q*t for p,q,_ in E]); ew=np.repeat([h for *_,h in E],30); Bs=G.basis(n(Sx),2); B=np.vstack([B0,np.zeros((4,2))]); reg=np.array([0,0,0,.6,1,1,1.6,1.6])[:,None]
    for sig in(10,5,2.5,1.3):
        Hs=gaussian_filter(H,(sig,1)); Vs=gaussian_filter(V,(1,sig)); m=max(np.percentile(Hs,99.5),np.percentile(Vs,99.5)); B1=B.copy()
        def res(x):
            q=x.reshape(8,2); p=Bs@q; k=[p[:,1],p[:,0]]; v=np.where(ew,map_coordinates(Hs,k,order=1,mode='nearest'),map_coordinates(Vs,k,order=1,mode='nearest'))/m
            return np.concatenate([1-np.clip(v,0,1),(reg*(q-B1)).ravel()*.04])
        B=least_squares(res,B.ravel(),diff_step=1e-3,max_nfev=40).x.reshape(8,2)
    off=[]
    for k,(p,q,h) in enumerate(E):
        Q=(Bs@B)[k*30:(k+1)*30]; prof=[map_coordinates(dark,[Q[:,1]+(d if h else 0),Q[:,0]+(0 if h else d)],order=1).mean() for d in range(-14,15)]; j=int(np.argmax(prof)); off.append((j-14,prof[j]))
    off=np.array(off); g=off[:,1]>.45
    fwd=lambda p:G.basis(n(p),2)@B
    J=(fwd([o+[1000,0]])-fwd([o]))[0]/1000,(fwd([o+[0,1000]])-fwd([o]))[0]/1000; Ji=np.linalg.inv(np.array(J).T)
    q=np.array([s[:2] for s in SCH[nm]],float); x=np.tile(o,(len(q),1))
    for _ in range(25): x=x+(q-fwd(x))@Ji.T
    from shapely.geometry import Point
    out=[]
    for (px,py,s),l in zip(SCH[nm],x):
        sec=[k for k,g_ in G.SEC.items() if any(x_.contains(Point(l)) for x_ in g_)]; out.append(dict(twp=nm,sec=s,at=sec[0] if sec else None,px=[px,py],xy=[round(float(v),1) for v in l-[CX,CY]]))
    return f'{nm}: edges {len(E)} clear {g.sum()} rms {np.sqrt((off[g,0]**2).mean()):.2f} max {abs(off[g,0]).max():.0f} err {np.abs(fwd(x)-q).max():.2g}',out
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(fit,C))
    A=[]
    for m,o in R: print(m); print('   ',[(s['sec'],s['at'][2] if s['at'] else None) for s in o]); A+=o
    json.dump(A,open(W+'sch/s12.json','w')); print(len(A))
