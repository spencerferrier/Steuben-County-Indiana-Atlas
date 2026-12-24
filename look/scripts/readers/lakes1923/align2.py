import warnings; warnings.filterwarnings('ignore')
from align import *
C['crooked']=(C['crooked'][0],[(-7022,-4515),(-5685,-4564),(-4078,-4615),(-6967,-2903),(-5632,-2954),(-4030,-2985)])
G2=[((945,208),(937,243)),((170,630),(185,712)),((165,895),(165,966)),((535,1000),(525,1050)),((1075,1320),(1055,1380)),((1605,1597),(1620,1645)),((1785,1195),(1807,1255)),((1060,168),(1068,210)),((545,503),(545,580)),((570,1100),(565,1130))]
def aff(p,q): p=np.array(p,float); return np.linalg.lstsq(np.c_[p,np.ones(len(p))],np.array(q,float),rcond=None)[0].T
def go(n):
    px,xy=C[n]; k=1892/700 if n=='james' else 1; M=sim(np.array(px,float)*k,xy)
    if n=='gage': a=aff([p for p,_ in G2],[q for _,q in G2]); a=np.vstack([a,[0,0,1]]); d=np.diag([2,2,1.]); M=(np.vstack([M,[0,0,1]])@np.linalg.inv(d)@a@d)[:2]
    im=cv2.imread(IMG[n]); g=im.astype(int).min(2) if 0 else im[...,2].astype(int)-cv2.blur(im[...,2],(61,61)).astype(int)
    kk=max(1,round(im.shape[1]/1000)); w=(g>np.percentile(g,95))
    rings=[r for p,q in W for z in([q] if q.geom_type=='Polygon' else q.geoms) if q.area>1e5 for r in[z.exterior]]
    P=np.vstack([dens(r,10) for r in rings]); 
    if n=='george': P=P[P[:,1]>-12870]
    names={'gage':['gage'],'george':['george'],'crooked':['crooked'],'james':['james','snow']}[n]; T0=unary_union([q.buffer(3) for m in names for q in lake(m)]).boundary
    from shapely.geometry import Point
    P=np.array([p for p in P if T0.distance(Point(p))<8])
    # shoreline pixels: the heaviest line. local thickness by box sum
    ink=cv2.GaussianBlur(np.clip(g,0,None).astype(np.float32),(0,0),1.0*kk); 
    for it,rad in enumerate((22,16,12,9,7,6)):
        I=np.linalg.inv(np.vstack([M,[0,0,1]]))[:2]; q=P@I[:,:2].T+I[:,2]; d=np.gradient(q,axis=0); nrm=np.c_[-d[:,1],d[:,0]]/np.maximum(np.hypot(*d.T),1e-6)[:,None]
        ts=np.arange(-rad*kk,rad*kk+1); s=np.stack([map_coordinates(ink,[q[:,1]+t*nrm[:,1],q[:,0]+t*nrm[:,0]],order=1) for t in ts],1)
        j=s.argmax(1); v=s.max(1); ok=(v>np.percentile(v,40))&(np.hypot(*d.T)<10*kk*2); u=q+ts[j][:,None]*nrm
        wt=ok.astype(float)
        for _ in range(8):
            A=np.c_[u,np.ones(len(u))]; X=np.linalg.lstsq(A*wt[:,None],P*wt[:,None],rcond=None)[0].T; e=np.hypot(*(A@X.T-P).T); wt=ok/(1+(e/12)**2)
        M=X
    print(n,'median shore misfit m %.1f'%np.median(e[ok]),'80%% %.1f'%np.percentile(e[ok],80),'scale %.3f %.3f'%(np.hypot(*M[:,0]),np.hypot(*M[:,1])),'corners m',np.round(np.hypot(*((np.array(px)*k)@M[:,:2].T+M[:,2]-np.array(xy)).T)).astype(int))
    json.dump(dict(px2m=M.tolist(),shore=round(float(np.median(e[ok])),1)),open(f'{n}_fit.json','w'))
    I=np.linalg.inv(np.vstack([M,[0,0,1]]))[:2]; s=1.6 if n!='james' else .55; o=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
    for r in rings:
        a=(np.array(r.coords)@I[:,:2].T+I[:,2])*s
        if (a.max(0)<0).any() or (a.min(0)>[o.shape[1],o.shape[0]]).any(): continue
        cv2.polylines(o,[a.round().astype(np.int32)],True,(0,0,255),1)
    cv2.imwrite(S+n+'_ov.png',o)
for n in C: go(n)
