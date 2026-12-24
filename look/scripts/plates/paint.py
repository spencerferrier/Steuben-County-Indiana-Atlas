# painted ground and a height grid for each plate
import pickle,json,math,sys,numpy as np,cv2,shapely
from PIL import Image,ImageDraw
from geom import T,P
p=sys.argv[1]; G=pickle.load(open('geom.pkl','rb'))[p]; W=3200; w,h=P[p]['w'],P[p]['h']; s=W/w; H=round(h*s); z=dict(region=9,state=6)[p]
import glob,os
tl={tuple(map(int,os.path.basename(f)[:-4].split('_'))):f for f in glob.glob('tiles/%d_*.png'%z)}
xs=[k[1] for k in tl]; ys=[k[2] for k in tl]; x0,y0=min(xs),min(ys); M=np.zeros(((max(ys)-y0+1)*256,(max(xs)-x0+1)*256),np.float32)
for (_,x,y),f in tl.items():
    a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32); M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
def sample(nx,ny,blur=0):
    X=(np.arange(nx)+.5)/nx*w-w/2; Y=h/2-(np.arange(ny)+.5)/ny*h; X,Y=np.meshgrid(X,Y); lo,la=T(p).transform(X,Y,direction='INVERSE'); n=2**z*256
    u=((lo+180)/360*n-x0*256-.5).astype(np.float32); v=((1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n-y0*256-.5).astype(np.float32)
    A=cv2.GaussianBlur(M,(0,0),blur) if blur else M
    return cv2.remap(A,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
Z=sample(W,H); lakes=Image.new('L',(W,H),0); d=ImageDraw.Draw(lakes)
xy=lambda c:[((x+w/2)*s,(h/2-y)*s) for x,y,*_ in c]
def poly(dr,q,**k):
    for g in getattr(q,'geoms',[q]):
        if g.geom_type=='Polygon' and not g.is_empty:
            dr.polygon(xy(g.exterior.coords),fill=255)
            for r in g.interiors: dr.polygon(xy(r.coords),fill=0)
for n,q in G['lakes']: poly(d,q)
if p=='region':                                              # the county's own lakes, from the county map
    import pyproj; cj=json.load(open('/home/user/steuben-county-indiana-atlas/look/geo/county.json')); print([k for k in cj if 'lake' in k.lower()],list(cj)[:40])
L=np.asarray(lakes)>127; Z[L]=np.median(Z[L]) if L.any() else 0
for n,q in G['lakes']:                                       # each lake flat at its own level
    m=Image.new('L',(W,H),0); poly(ImageDraw.Draw(m),q); m=np.asarray(m)>127
    if m.any(): Z[m]=float(np.median(sample(W,H)[m]))
gz=cv2.GaussianBlur(Z,(0,0),2.8 if p=='region' else 1.4); px=1000/s; gy,gx=np.gradient(gz,px); ve=dict(region=24,state=16)[p]
sh=lambda az,al:(lambda a,b:np.clip((np.sin(b)+np.cos(b)*(-(gx*ve)*np.cos(a)+(gy*ve)*np.sin(a)))/np.sqrt(1+(gx*ve)**2+(gy*ve)**2),0,1))(math.radians(az),math.radians(al))
S=.7*sh(135,45)+.3*sh(100,60); S=S/np.median(S[~L]); 
lo,hi=np.percentile(Z[~L],[2,99]); t=np.clip((Z-lo)/(hi-lo),0,1)[...,None]
rng=np.random.default_rng(4); nz=lambda f:cv2.resize(rng.normal(size=(max(2,int(H/f)),max(2,int(W/f)))).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
c1,c2,c3=[np.array(c,float) for c in((214,214,176),(232,224,196),(205,186,150))]
C=np.where(t<.45,c1+(c2-c1)*(t/.45),c2+(c3-c2)*((t-.45)/.55)); C=C+(nz(120)*3+nz(34)*2+nz(3)*1.4)[...,None]
C=C*np.clip(S,.62,1.22)[...,None]**.9
wd=cv2.distanceTransform(L.astype(np.uint8),cv2.DIST_L2,5)/W*3200; wc=np.array((126,168,182.))+(np.array((96,143,163.))-np.array((126,168,182.)))*np.clip(wd/170,0,1)[...,None]+(nz(60)*1.6)[...,None]
C=np.where(L[...,None],wc,C); im=Image.fromarray(np.clip(C,0,255).astype(np.uint8)); big=im.resize((W*2,H*2),Image.BICUBIC); d=ImageDraw.Draw(big)
def ln(q,col,wd):
    for g in getattr(q,'geoms',[q]):
        if g.geom_type in('LineString','LinearRing') and len(g.coords)>1: d.line([(a*2,b*2) for a,b in xy(g.coords)],fill=col,width=wd,joint='curve')
        elif g.geom_type in('MultiLineString','GeometryCollection'): ln(g,col,wd)
for n,q in G['lakes']: ln(q.boundary,(70,112,128),5)
rv=json.load(open('d/rivers.json'))['features']+[f for f in json.load(open('d/rivers_na.json'))['features'] if (f['properties'].get('scalerank') or 0)<(9 if p=='state' else 13)]
tr=T(p).transform; B=shapely.box(-w/2,-h/2,w/2,h/2); lk=shapely.unary_union([q for n,q in G['lakes']])
for f in rv:
    if not f['geometry']: continue
    q=shapely.geometry.shape(f['geometry']); b=q.bounds
    if b[2]<-94 or b[0]>-76 or b[3]<36.5 or b[1]>47: continue
    q=shapely.ops.transform(tr,q).intersection(B).difference(lk)
    if not q.is_empty: ln(q,(104,148,164),6 if p=='region' else 4)
if p=='region':
    for a,n,i,q in G['counties']: ln(q.boundary.difference(lk.buffer(.5)),(176,162,130),3)
sb=shapely.unary_union([q.boundary for n,q in G['states']]+[q.boundary for q in G['canada']]).difference(B.boundary.buffer(.5)).difference(lk.buffer(2))
ln(sb,(140,118,92),7 if p=='region' else 6)
im=big.resize((W,H),Image.LANCZOS); im.save(f'ground-{p}.jpg',quality=84,optimize=True)
nx=300; ny=round(nx*h/w); z2=sample(nx*4,ny*4).reshape(ny,4,nx,4).mean((1,3)); lm=np.asarray(lakes.resize((nx,ny),Image.BOX))>127
Zs=cv2.resize(Z,(nx,ny),interpolation=cv2.INTER_AREA); json.dump(dict(nx=nx,ny=ny,z=np.round(Zs).astype(int).ravel().tolist()),open(f'dem-{p}.json','w'),separators=(',',':'))
print(p,W,H,os.path.getsize(f'ground-{p}.jpg')//1024,'KB',lo,hi,Zs.min(),Zs.max())
