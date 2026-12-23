"""Paint three more grounds in the style of surfaces.py: before the railroad, between the two old maps, and today.
Usage: python scripts/grounds_more.py LAYERS_DIR   (terrain-30m.tif, water-areas.geojson, woods.geojson)"""
import json,sys,os,warnings,numpy as np,cv2,pyproj,shapely
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
from shapely.geometry import shape,Polygon,Point
import tifffile
warnings.filterwarnings('ignore')
LAY=sys.argv[1].rstrip('/')+'/'; HERE=os.path.dirname(os.path.abspath(__file__))+'/../'; GEO=HERE+'geo/'
CX,CY=666524.92,4612124.58; R=8.; g=json.load(open(GEO+'county.json')); F=g['frame']; x0,z0=F['x0'],F['z0']; nx,nz=int(F['w']/R),int(F['d']/R)
T=pyproj.Transformer.from_crs(4326,26916,always_xy=True).transform
def loc(ring): a=np.asarray(ring,float)[:,:2]; e,n=T(a[:,0],a[:,1]); return np.c_[np.asarray(e)-CX,-(np.asarray(n)-CY)]
px=lambda p:np.round((np.asarray(p)-[x0,z0])/R*8).astype(np.int32)
def fill(polys):
    m=np.zeros((nz,nx),np.uint8)
    for q in polys: cv2.fillPoly(m,[px(q[0])],1,shift=3); [cv2.fillPoly(m,[px(h)],0,shift=3) for h in q[1:]]
    return m
def lines(L,w):
    m=np.zeros((nz,nx),np.uint8)
    for r in L: cv2.polylines(m,[px(r)],False,255,w,cv2.LINE_AA,3)
    return m/255.
def rings(f):
    for q in shapely.get_parts(shapely.make_valid(shape(f['geometry']))):
        if q.geom_type=='Polygon': yield [loc(q.exterior.coords)]+[loc(i.coords) for i in q.interiors]
# terrain, read by its own tags
with tifffile.TiffFile(LAY+'terrain-30m.tif') as t:
    p=t.pages[0]; z=p.asarray().astype(np.float32); s=p.tags['ModelPixelScaleTag'].value; tp=p.tags['ModelTiepointTag'].value
bad=z<0; z[bad]=np.median(z[~bad]); z/=10
gx=x0+(np.arange(nx)+.5)*R; gz=z0+(np.arange(nz)+.5)*R
mx=((gx+CX-tp[3])/s[0]-.5).astype(np.float32); mz=((tp[4]-(CY-gz))/s[1]-.5).astype(np.float32)
H=cv2.remap(cv2.GaussianBlur(z,(0,0),.8),*np.meshgrid(mx,mz),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
D=g['dem']; d8=cv2.resize(cv2.GaussianBlur(H,(0,0),3),(D['nx'],D['nz']),interpolation=cv2.INTER_AREA); err=np.abs((d8-d8.min())-np.array(D['z']).reshape(D['nz'],D['nx'])/10); print('terrain matches county.json within',round(float(err.max()),2),'m')
def shade(sig,ve,az):
    h=cv2.GaussianBlur(H,(0,0),sig); gy,gx_=np.gradient(h,R); gx_=gx_*ve; gy=gy*ve; n=np.sqrt(1+gx_*gx_+gy*gy); a=np.radians(az); alt=np.radians(42)
    return (np.cos(alt)*(-gx_*np.sin(a)+gy*np.cos(a))+np.sin(alt))/n/np.sin(alt)
hs=np.clip(.45*shade(3,9,315)+.35*shade(9,14,325)+.2*shade(3,9,20),.25,1.6); tpi=np.clip((H-cv2.GaussianBlur(H,(0,0),60))/14,-1,1); light=np.clip(.52+.48*hs,.6,1.17)*(1+.05*tpi)
rng=np.random.default_rng(3); grain=cv2.GaussianBlur(rng.normal(0,1,(nz,nx)).astype(np.float32),(0,0),1.1)*.018+cv2.resize(rng.normal(0,1,(nz//90+2,nx//90+2)).astype(np.float32),(nx,nz),interpolation=cv2.INTER_CUBIC)*.012
def mix(a,b,t): t=np.clip(t,0,1)[...,None]; return a*(1-t)+np.array(b,np.float32)*t
def water(img,w,deep,edge,ink,engrave):
    d=edt(w>0)*R; img=mix(img,deep,(w>0)*1.); img=mix(img,edge,(w>0)*np.exp(-d/90)*.8)
    if engrave:
        s_=0; gap=26.
        while s_<900: s_+=gap; gap*=1.13; img=mix(img,ink,(w>0)*np.exp(-((d-s_)/5.5)**2)*max(.10,.55-s_/1500))
    rim=(cv2.dilate(w,np.ones((3,3),np.uint8))-cv2.erode(w,np.ones((3,3),np.uint8)))>0
    return mix(img,ink,rim*.85)
def save(img,name,q=84):
    Image.fromarray(np.clip(img,0,255).astype(np.uint8)).resize((4096,int(4096*nz/nx)),Image.LANCZOS).save(GEO+name,quality=q,optimize=True); print(name,os.path.getsize(GEO+name)//1024,'KB')
base=lambda c:np.ones((nz,nx,3),np.float32)*np.array(c,np.float32)
old=np.array(Image.open(HERE+'evidence/1880/lakes-and-plats-8m.png')); w80=((old==1)|(old==3)).astype(np.uint8)
cov=np.array(Image.open(HERE+'evidence/1940/cover-8m.png')); w40=(cov==3).astype(np.uint8)
# before the railroad: ground and water only, no township colors
img=base([238,230,206]); jp=json.load(open(HERE+'../src/cases/steuben/case.json'))['facts']['jackson_prairie_1876']['outline']
if isinstance(jp,dict): jp=jp.get('ring') or jp.get('coordinates') or next(iter(jp.values()))
m=fill([[loc(jp)]]); img=mix(img,(226,204,128),cv2.GaussianBlur(m.astype(np.float32),(0,0),4)*.7)
img*=(light*(1+grain))[...,None]; save(water(img,w80,(178,199,196),(142,170,172),(62,86,96),True),'ground-1821.jpg')
# between the two old maps: the same paper, with the lakes after the 1903 dredging
img=base([241,233,210]); img*=(light*(1+grain))[...,None]; save(water(img,w40,(168,199,203),(134,174,182),(54,92,112),False),'ground-1910.jpg')
# today: woods and water from the federal map layers
W=[r for f in json.load(open(LAY+'woods.geojson'))['features'] for r in rings(f)]; L=[r for f in json.load(open(LAY+'water-areas.geojson'))['features'] if f['properties']['kind']=='lake or pond' for r in rings(f)]
wm,lm=fill(W),fill(L); wm[lm>0]=0; print('woods km2',round(wm.sum()*64/1e6,1),'lakes km2',round(lm.sum()*64/1e6,1))
img=base([238,234,220]); img=mix(img,(150,180,128),wm*.92); img*=(light*(1+grain*.4))[...,None]; save(water(img,lm,(140,194,212),(112,174,198),(38,98,134),False),'ground-2026.jpg')
