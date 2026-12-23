import sys,json,numpy as np,pyproj,warnings; warnings.filterwarnings('ignore')
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from pypdf import PdfReader
import cv2
import sys
n=sys.argv[1]; DPI=400; RES=8.; CX,CY,W,H=666524.92,4612124.58,34400.,28000.; nx,ny=int(W/RES),int(H/RES); X0,Y0=CX-W/2,CY+H/2
page=PdfReader(f'../topo/e1960/{n}.pdf').pages[0]; hgt=float(page.mediabox.height)
L=page['/LGIDict']; L=(L[0] if isinstance(L,list) else L).get_object(); a,b,c,d,e,g=[float(v) for v in L['/CTM']]
k={q[1:]:str(v) for q,v in L['/Projection'].items()}
crs=f"+proj=poly +lat_0={float(k.get('OriginLatitude',0))} +lon_0={float(k['CentralMeridian'])} +x_0={float(k.get('FalseEasting',0))} +y_0={float(k.get('FalseNorthing',0))} +ellps=clrk66 +towgs84=-8,160,176 +units=m"
UTM=pyproj.CRS.from_proj4('+proj=utm +zone=16 +ellps=GRS80 +towgs84=0,0,0 +units=m'); PC=pyproj.CRS.from_proj4(crs)
fwd=pyproj.Transformer.from_crs(UTM,PC,always_xy=True).transform; back=pyproj.Transformer.from_crs(PC,UTM,always_xy=True).transform
nd=next((v for k_,v in json.load(open('../topo/map-1960.json'))['sheets'].items() if n.replace('_81','') in k_.lower()),dict(nudge_east_m=0,nudge_north_m=0)); dx,dy=nd['nudge_east_m'],nd['nudge_north_m']
A=np.array([[a,c,e],[b,d,g],[0,0,1]]); inv=np.linalg.inv(A)
def to_px(x,y):
    mx,my=fwd(np.asarray(x)-dx,np.asarray(y)-dy); px=inv[0,0]*mx+inv[0,1]*my+inv[0,2]; py=inv[1,0]*mx+inv[1,1]*my+inv[1,2]
    return px*DPI/72-.5,(hgt-py)*DPI/72-.5
def to_utm(c_,r_):
    px,py=(np.asarray(c_)+.5)*72/DPI,hgt-(np.asarray(r_)+.5)*72/DPI; x,y=back(a*px+c*py+e,b*px+d*py+g); return x+dx,y+dy
if __name__=='__main__':
    im=np.asarray(Image.open(f'u60/{n}.ppm')); nl=np.array([float(v) for v in L['/Neatline']]).reshape(-1,2)
    ncol,nrow=nl[:,0]*DPI/72,(hgt-nl[:,1])*DPI/72; hull=cv2.convexHull(np.c_[ncol,nrow].astype(np.float32)).astype(np.int32)
    ins=np.zeros(im.shape[:2],np.uint8); cv2.fillConvexPoly(ins,hull,1)
    R,G,B=[im[:,:,i].astype(np.int16) for i in range(3)]; hi=np.maximum(np.maximum(R,G),B)
    black=(hi<118)&(ins>0); purple=(R>135)&(B>120)&(np.minimum(R,B)-G>60)&(ins>0)
    # building symbols: solid black, 7 px (10.7 m) each way, standing clear of lettering
    o=cv2.morphologyEx(black.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); m,lab,st,cen=cv2.connectedComponentsWithStats(o,connectivity=4); out=[]
    wat=cv2.blur(((B-R>14)&(G-R>10)&(hi>150)&(G-B<40)).astype(np.float32),(61,61))
    for i in range(1,m):
        x0,y0,w,h,ar=st[i]
        if max(h,w)>120 or min(x0,y0)<6: continue
        q=lab[y0:y0+h,x0:x0+w]==i; yy,xx=np.nonzero(q); (cx,cy),(rw,rh),ang=cv2.minAreaRect(np.c_[xx,yy].astype(np.float32)); rw+=1; rh+=1
        if ar/(rw*rh)<.72: continue
        # ink just outside the shape: high for a letter stem, low for a building
        big=np.zeros((h+10,w+10),np.uint8); big[5:-5,5:-5]=q; ring=(cv2.dilate(big,np.ones((9,9),np.uint8))-cv2.dilate(big,np.ones((5,5),np.uint8)))>0
        win=black[y0-5:y0+h+5,x0-5:x0+w+5]
        if win.shape!=ring.shape: continue
        r=win[ring].mean(); X,Y=x0+cx,y0+cy; wt=wat[int(Y),int(X)]
        if r>(.42 if max(rw,rh)<9 else .26) or wt>.72: continue
        if min(rw,rh)<5.5 and max(rw,rh)>9: continue            # dashes and serifs
        l,s_=max(rw,rh),min(rw,rh); t=np.radians(ang if rw>=rh else ang+90)
        k=int(round(l/11)) if (s_<10 and l>18 and wt>.12) else 1   # a run of cottages printed edge to edge
        for j in range(k):
            u=(j+.5)/k*l-l/2; out.append((X+u*np.cos(t),Y+u*np.sin(t),l/k*(.85 if k>1 else 1),s_,np.degrees(t),r,wt))
    out=np.array(out)
    # additions printed in purple, about 1981
    pp=cv2.morphologyEx(purple.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); m2,l2,s2,c2=cv2.connectedComponentsWithStats(pp,connectivity=4); pu=[]
    for i in range(1,m2):
        w,h,ar=s2[i,2:5]
        if max(w,h)>70: continue
        x0,y0=s2[i,:2]; yy,xx=np.nonzero(l2[y0:y0+h,x0:x0+w]==i); (cx,cy),(rw,rh),ang=cv2.minAreaRect(np.c_[xx,yy].astype(np.float32)); rw+=1; rh+=1
        if ar/(rw*rh)<.72 or max(rw,rh)/min(rw,rh)>4: continue
        l,s_=max(rw,rh),min(rw,rh); pu.append((x0+cx,y0+cy,l,s_,ang if rw>=rh else ang+90))
    pu=np.array(pu).reshape(-1,5); px_,py_=to_utm(pu[:,0],pu[:,1]) if len(pu) else ([],[]); np.save(f'u60/{n}-purple.npy',np.c_[px_,py_,pu[:,2:]] if len(pu) else np.zeros((0,5)))
    print(n,'purple px',int(purple.sum()),'purple buildings',len(pu))
    # areas on the county grid
    gx,gy=np.meshgrid(X0+(np.arange(nx)+.5)*RES,Y0-(np.arange(ny)+.5)*RES); pc,pr=to_px(gx.ravel(),gy.ravel()); 
    ok=(pc>8)&(pr>8)&(pc<im.shape[1]-9)&(pr<im.shape[0]-9); ok[ok]&=ins[pr[ok].astype(int),pc[ok].astype(int)]>0
    def frac(mask,size):
        f=cv2.blur(mask.astype(np.float32),(size,size)); v=np.zeros(nx*ny,np.float32); v[ok]=f[pr[ok].astype(int),pc[ok].astype(int)]; return v.reshape(ny,nx)
    light=hi>120; del black,o,lab,wat
    wood=(G-R>18)&(G-B>22)&light
    water=(B-R>14)&(G-R>10)&(hi>150)&(G-B<40)&~wood
    blue=(B-R>45)&(hi<215)
    res=dict(ok=ok.reshape(ny,nx),wood=frac(wood,7),water=frac(water,7),blue=frac(blue,25),bld=out)
    np.savez_compressed(f'u60/{n}.npz',**res)
    x,y=to_utm(out[:,0],out[:,1]); np.save(f'u60/{n}-xy.npy',np.c_[x,y])
    print(n,'symbols',len(out),'wood',(res['wood']>.5).sum()*64/1e6,'km2 water',(res['water']>.5).sum()*64/1e6)
    if 1:
        HH,WW=im.shape[:2]; r=(slice(HH//2-1500,HH//2-500),slice(WW//2+1200,WW//2+2200)) if n=='angola_west' else (slice(HH//2-500,HH//2+500),slice(WW//2-500,WW//2+500))
        v=im[r].copy()
        for q in out:
            cx,cy=q[0]-r[1].start,q[1]-r[0].start
            if 0<cx<1000 and 0<cy<1000: cv2.circle(v,(int(cx),int(cy)),11,(255,0,0),2)
        Image.fromarray(v).save(f'u60/{n}-h.png')
