"""Which soil each spot carries on the 1933 map, by nearest legend swatch, checked against the report's own acre table."""
import numpy as np,cv2,json
W='/home/user/steuben/work/s1933/'
def feat(im,s=3.2):
    f=im.astype(np.float32); w=(im.max(2)>150).astype(np.float32); w=cv2.erode(w,np.ones((3,3),np.uint8)); n=cv2.GaussianBlur(w,(0,0),s)+1e-3
    m=[cv2.GaussianBlur(f[...,i]*w,(0,0),s)/n for i in range(3)]; v=[np.sqrt(np.maximum(0,cv2.GaussianBlur(f[...,i]**2*w,(0,0),s)/n-m[i]**2)) for i in range(3)]; return np.dstack(m+[.8*q for q in v]),n
raw=cv2.imread(W+'map.png'); X={1701:0,1778:1,1854:2}
N=[['Bl','Cl','Ns'],['Bg','Cs','Os'],['Bc','Fs','Ps'],['Bf','Fss','Wk'],['Bfs','Gf','Wl'],['Be','Gs','Wa'],['By','Mn','Bs'],['Br','Mf','Cm'],['Bk','Mfs','Em'],['Cc','Ml','Hm'],['Co','Ms','Km'],['Cn','Mss','Rp']]
A=dict(Bl=2112,Bg=1280,Bc=11136,Bf=7168,Bfs=4800,Be=896,By=7424,Br=1152,Bk=28288,Cc=2624,Co=3072,Cn=2176+0,Cl=832,Cs=2880,Fs=10496,Fss=6144,Gf=1856,Gs=1088,Mn=512,Mf=11200,Mfs=704,Ml=32704,Ms=22720,Mss=3776,Ns=832,Os=2752,Ps=1472,Wk=448,Wl=768,Wa=1664,Bs=128,muck=19776)
P,K=[],[]
for r,row in enumerate(N):
    for x,c in X.items():
        y=152+62*r; cut=raw[(y-20)*4:(y+20)*4,(x-26)*4:(x-1)*4]; f,_=feat(cut); q=f[60:100,36:64].reshape(-1,6)
        k=row[c]; k='muck' if k in('Cm','Em','Hm','Km','Rp') else k; P.append(q.mean(0)); K.append(k)
P=np.array(P); names=sorted(set(K)); im=cv2.imread(W+'warped.png'); f,n=feat(im); f=f[::2,::2]; n=n[::2,::2]
wp=np.array([246,238,232,0,0,0],np.float32)   # open water, pale blue with rings
d=np.full((len(names)+1,)+f.shape[:2],1e9,np.float32)
for p,k in zip(P,K): i=names.index(k); d[i]=np.minimum(d[i],((f-p.astype(np.float32))**2).sum(2))
c=d.argmin(0); G=json.load(open('/home/user/steuben-county-indiana-atlas/look/geo/county.json')); o=np.array(G['outline'])*[1,-1]; M=np.zeros(c.shape,np.uint8); cv2.fillPoly(M,[np.round((o-[-17600,14300])*[.1,-.1]).astype(np.int32)],1)
c[M==0]=255; np.save(W+'soil.npy',c.astype(np.uint8)); ac=100/4046.86
for i,k in enumerate(names): print(k,int((c==i).sum()*ac),A.get(k),end=' | ')
m=(c==names.index('muck')).astype(np.uint8); m=cv2.medianBlur(m,7); np.save(W+'muck.npy',m); print('\nmuck after smoothing',int(m.sum()*ac))
v=im[::2,::2].copy(); e=cv2.dilate(m,np.ones((3,3),np.uint8))-m; v[e>0]=(200,0,160); cv2.imwrite('/tmp/claude-0/s/753154322642/scratchpad/scan/m.png',cv2.resize(v,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)[:, :])
cv2.imwrite('/tmp/claude-0/s/753154322642/scratchpad/scan/m1.png',np.hstack([v[900:1600,900:1800],v[1700:2400,2200:3100]]))
f2,n2=feat(im,2.2); q=np.clip(f2[...,:3],0,255).astype(np.uint8); hv=cv2.cvtColor(q,cv2.COLOR_BGR2HSV).astype(int); hu,sa,va=hv[...,0],hv[...,1],hv[...,2]
MM=cv2.resize(M,(im.shape[1],im.shape[0]),interpolation=0)>0
m=((hu>=17)&(hu<=24)&(sa>=135)&(va>=224)&(n2>.02)&MM).astype(np.uint8)
print('core',int(m.sum()*25/4046.86)); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(9,9))); m=cv2.medianBlur(m,9); m=cv2.dilate(m,np.ones((3,3),np.uint8))
nn,lab,st,_=cv2.connectedComponentsWithStats(m); ok=st[:,4]>=200; ok[0]=False; m=ok[lab].astype(np.uint8)
print('muck and peat acres read',int(m.sum()*25/4046.86),'report',19776); np.save(W+'muck.npy',m[::2,::2]); v=im.copy(); e=cv2.dilate(m,np.ones((5,5),np.uint8))-m; v[e>0]=(200,0,160)
cv2.imwrite('/tmp/claude-0/s/753154322642/scratchpad/scan/m1.png',np.hstack([v[2300:3300,2100:3000],v[4000:5000,2700:3600]]))
