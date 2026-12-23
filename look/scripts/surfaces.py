"""Paint the ground for each moment: relief, water, and the cover that the period's own maps record."""
import json,sys,numpy as np,cv2,warnings; warnings.filterwarnings('ignore')
W0='/tmp/claude-0/s/501647090064/scratchpad/co/'; sys.path.insert(0,W0); import os; os.chdir(W0)
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
from georef import SEC
OUT='/home/user/claude/steuben-atlas/look/geo/'; S=np.load('surf.npz'); H=S['H']; ins=S['inside']>0; x0,z0=float(S['x0']),float(S['z0']); R=8.; nz,nx=H.shape
CX,CY=666524.92,4612124.58; geo=json.load(open(OUT+'county.json')); rng=np.random.default_rng(3)
def shade(sig,ve,az):
    h=cv2.GaussianBlur(H,(0,0),sig); gy,gx=np.gradient(h,R); gx*=ve; gy*=ve; n=np.sqrt(1+gx*gx+gy*gy); a=np.radians(az); alt=np.radians(42)
    return (np.cos(alt)*(-gx*np.sin(a)+gy*np.cos(a))+np.sin(alt))/n/np.sin(alt)
hs=.45*shade(3,9,315)+.35*shade(9,14,325)+.2*shade(3,9,20); hs=np.clip(hs,.25,1.6)
low=cv2.GaussianBlur(H,(0,0),60); tpi=np.clip((H-low)/14,-1,1)                 # hills a little lighter, hollows darker
light=np.clip(.52+.48*hs,.6,1.17)*(1+.05*tpi)
def mix(a,b,t): t=np.clip(t,0,1)[...,None]; return a*(1-t)+np.array(b,np.float32)*t
def poly(rings,v=1):
    m=np.zeros((nz,nx),np.uint8)
    for r in rings: cv2.fillPoly(m,[np.round((np.asarray(r)-[x0,z0])/R*8).astype(np.int32)],v,shift=3)
    return m
def lines(L,w):
    m=np.zeros((nz,nx),np.uint8)
    for r in L: cv2.polylines(m,[np.round((np.asarray(r)-[x0,z0])/R*8).astype(np.int32)],False,255,w,cv2.LINE_AA,3)
    return m/255.
def water(img,w,deep,edge,ink,rings):
    d=edt(w>0)*R; img=mix(img,deep,(w>0)*1.); img=mix(img,edge,(w>0)*np.exp(-d/90)*.8)
    if rings:                                                      # an engraver's water lines, closest at the shore
        s=0; gap=26.
        while s<900:
            s+=gap; gap*=1.13; img=mix(img,ink,(w>0)*np.exp(-((d-s)/5.5)**2)*max(.10,.55-s/1500))
    rim=(cv2.dilate(w,np.ones((3,3),np.uint8))-cv2.erode(w,np.ones((3,3),np.uint8)))>0
    return mix(img,ink,rim*.85),d
sec=[]; twp=[]
TW={'clearlake':((38,15),None),'fremont':((38,14),None),'jamestown':((38,13),None),'millgrove':((38,12),None),'jackson':((37,12),None),'pleasant':((37,13),None),'scott':((37,14),'w'),'york':((37,15),'e'),'salem':((36,12),None),'steuben':((36,13),None),'otsego':((36,14),None),'richland':((36,15),None)}
wash=dict(clearlake='P',fremont='G',jamestown='Y',millgrove='P',jackson='G',pleasant='Y',scott='P',york='Y',salem='Y',steuben='P',otsego='G',richland='P'); col=dict(P=(236,178,170),Y=(240,214,140),G=(190,208,164))
ids=np.zeros((nz,nx),np.uint8); names=list(TW); E1={1,12,13,24,25,36}
for (t,r,s),gs in SEC.items():
    for g in gs:
        for q in getattr(g,'geoms',[g]):
            if q.area<2e3: continue
            p=np.array(q.exterior.coords); p=np.c_[p[:,0]-CX,-(p[:,1]-CY)]; sec.append(p)
            k={35:36}.get(t,t); rr=max(12,r); n=next((n for n,((a,b),_) in TW.items() if (a,b)==(k,rr)),None)
            if (k,rr)==(37,14) and s in E1: n='york'
            cv2.fillPoly(ids,[np.round((p-[x0,z0])/R*8).astype(np.int32)],names.index(n)+1,shift=3)
d_,ix=edt(ids==0,return_indices=True); ids=ids[ix[0],ix[1]]; ids[~ins]=0
grain=cv2.GaussianBlur(rng.normal(0,1,(nz,nx)).astype(np.float32),(0,0),1.1)*.018+cv2.resize(rng.normal(0,1,(nz//90+2,nx//90+2)).astype(np.float32),(nx,nz),interpolation=cv2.INTER_CUBIC)*.012
def save(img,name):
    a=np.clip(img,0,255).astype(np.uint8); Image.fromarray(a).resize((4096,int(4096*nz/nx)),Image.LANCZOS).save(OUT+name,quality=86,optimize=True); print(name,os.path.getsize(OUT+name)//1024,'KB')
# ---- 1883: the county as a hand-colored atlas sheet
paper=np.ones((nz,nx,3),np.float32)*np.array([243,232,205],np.float32); img=paper
for i,n in enumerate(names,1):
    m=ids==i; e=edt(m)*R; img=mix(img,col[wash[n]],m*(.34+.5*np.exp(-e/260)))
img*=(light*(1+grain))[...,None]
img=mix(img,(104,84,62),lines(sec,1)*.30)
tb=cv2.dilate((cv2.Laplacian(ids.astype(np.float32),cv2.CV_32F)!=0).astype(np.uint8),np.ones((3,3),np.uint8)); img=mix(img,(120,58,48),cv2.GaussianBlur(tb.astype(np.float32),(0,0),.8)*.6*ins)
img=mix(img,(196,180,152),(S['plat']>0)*.9)
img,_=water(img,S['w80'],(178,199,196),(142,170,172),(62,86,96),True); save(img,'ground-1883.jpg')
# ---- about 1940: the county as a government survey sheet
sh='angola_west angola_east ashley clear_lake hamilton metz orland stroh'.split(); ok=0; wood=0; blue=0
for n in sh:
    z=np.load(f'u40/{n}.npz'); o=z['ok']; ok=np.maximum(ok,o.astype(np.float32)); wood=np.maximum(wood,z['wood']*o); blue=np.maximum(blue,z['blue']*o)
# county grid of the sheets (34.4 by 28 km) to this frame
i0=int(round((x0+17200)/R)); j0=int(round((z0+14000)/R)); cut=lambda a:a[j0:j0+nz,i0:i0+nx]; ok,wood,blue=map(cut,(ok,wood,blue))
wm=cv2.morphologyEx((cv2.GaussianBlur(wood,(0,0),1.5)>.42).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); wm[S['w40']>0]=0
mm=((cv2.GaussianBlur(blue,(0,0),3)>.055)&(S['w40']==0)).astype(np.uint8); mm=cv2.morphologyEx(cv2.morphologyEx(mm,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(9,9))),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(11,11))); mm[S['w40']>0]=0
print('wood km2',wm.sum()*64/1e6,'marsh km2',mm.sum()*64/1e6)
img=np.ones((nz,nx,3),np.float32)*np.array([240,236,212],np.float32); img=mix(img,(159,186,126),wm*.92); img=mix(img,(196,216,205),mm*.8*(1-wm*.55))
img*=(light*(1+grain*.5))[...,None]
yy,xx=np.mgrid[0:nz,0:nx]; tuft=((yy%9<1.5)&(((xx+(yy//9)*7)%16)<9)); img=mix(img,(66,120,150),mm*tuft*.8)
h=cv2.GaussianBlur(H,(0,0),1.6)/.3048; gy,gx=np.gradient(h); g=np.hypot(gx,gy)+1e-3; f=np.abs((h/20+.5)%1-.5)*20/g; idx=np.abs((h/100+.5)%1-.5)*100/g
img=mix(img,(170,112,66),np.clip(1.15-f,0,1)*.42*np.clip(g*3,0,1)); img=mix(img,(150,92,50),np.clip(1.5-idx,0,1)*.5*np.clip(g*3,0,1))
img=mix(img,(90,80,70),lines(sec,1)*.13)
img,_=water(img,S['w40'],(150,200,212),(122,182,200),(44,104,134),False)
nomap=(ok<.5)&ins; hatch=((xx+yy)%26<5)&nomap; g_=img.mean(2,keepdims=True); img=np.where(nomap[...,None],g_*.55+np.array([232,228,216])*.45,img); img=mix(img,(140,132,118),hatch*.55)
save(img,'ground-1940.jpg')
# woods as points for the drawn trees
ys,xs=np.nonzero(wm&cv2.erode(S['inside'],np.ones((9,9),np.uint8))); k=rng.choice(len(ys),min(11000,len(ys)),replace=False); json.dump((np.c_[xs[k],ys[k]]*R+[x0,z0]).round().astype(int).tolist(),open(OUT+'trees-1940.json','w'),separators=(',',':'))
