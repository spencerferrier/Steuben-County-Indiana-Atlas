import sys,json,numpy as np,cv2
from houses80 import *
from shapely.geometry import Polygon,mapping
TOWN=dict(angola=(-85.0,41.6348),fremont=(-84.9328,41.7309),orland=(-85.1716,41.7306),pleasant_lake=(-85.0155,41.5748),hamilton=(-84.9127,41.5337),hudson=(-85.0858,41.5328),steubenville=(-85.022,41.535),metz=(-84.8294,41.6148),ray=(-84.872,41.7598),flint=(-85.130,41.664))
n=sys.argv[1]; f=load(n); A=area(f); a=f.R
ink=(a<165).astype(np.uint8); k=lambda s:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(s,s))
m=cv2.morphologyEx(cv2.morphologyEx(ink,cv2.MORPH_CLOSE,k(11)),cv2.MORPH_OPEN,k(23))
N,lab,st,cen=cv2.connectedComponentsWithStats(m); T=pyproj_T=None
import pyproj; tt=pyproj.Transformer.from_crs(4326,26916,always_xy=True).transform; tw={q:np.array(tt(*v)) for q,v in TOWN.items()}
out=[]; im=Image.fromarray(a).convert('RGB'); D=ImageDraw.Draw(im,'RGBA')
for i in range(1,N):
    if st[i,4]<1100: continue
    c,_=cv2.findContours((lab==i).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(c,key=cv2.contourArea)[:,0,:]
    if len(c)<20: continue
    c=cv2.approxPolyDP(c,1.2,True)[:,0,:]; X=inv(f,c); g=Polygon(X).buffer(0).intersection(A)
    if g.is_empty or g.area<2.5e4: continue
    if g.geom_type!='Polygon': g=max(g.geoms,key=lambda q:q.area)
    # texture: lakes are fine wavy lines, plats are an even gray tone
    q=lab==i; tone=float(np.median(a[q])); near=min(tw,key=lambda t:np.hypot(*(tw[t]-np.array(g.centroid.coords[0])))); dist=float(np.hypot(*(tw[near]-np.array(g.centroid.coords[0]))))
    out.append(dict(sheet=n,i=i,area=round(g.area/4047,1),tone=tone,near=near,dist=round(dist),ring=[[round(v,1) for v in p] for p in g.exterior.coords]))
    D.polygon([tuple(p) for p in c],fill=(0,90,255,90) if dist>1100 else (255,60,0,90)); D.text(tuple(cen[i]),f"{i}",fill=(200,0,0,255))
json.dump(out,open(f'fit/{n}-areas.json','w')); y=np.array(f.c); im.crop((int(y[:,0].min())-20,int(y[:,1].min())-20,int(y[:,0].max())+20,int(y[:,1].max())+20)).save(f'fit/{n}-a.png'); print(n,[(o['i'],o['area'],o['tone'],o['near'],o['dist']) for o in out])
