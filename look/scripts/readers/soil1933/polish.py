from warp33 import *
from concurrent.futures import ThreadPoolExecutor
road=np.zeros((ny,nx),np.uint8)
for l in g['road40']: cv2.polylines(road,[pix(l)],False,255,2,cv2.LINE_AA,3)
road=cv2.GaussianBlur(road.astype(np.float32)/255,(0,0),1.2); cv2.setNumThreads(1)
P0=np.c_[gx.ravel(),gy.ravel()]; cur=np.load(W+'shift.npy').reshape(-1,2)
def interp(P,F_):   # bilinear in the saved field
    from scipy.ndimage import map_coordinates as mc
    a=[(Y0-P[:,1])/(8*R),(P[:,0]-X0)/(8*R)]; return np.stack([mc(F_[...,i],a,order=1,mode='nearest') for i in(0,1)],1)
fld=cur.reshape(*gx.shape,2); w=560; S_=12
for it in range(2):
    im=cv2.imread(W+'warped.png') if it==0 else warp(lambda P:interp(P,fld))
    mx=im.max(2).astype(np.float32); dk=np.clip((130-mx)/110,0,1); dk-=cv2.blur(dk,(41,41)); dk=cv2.GaussianBlur(dk,(0,0),1.2)
    def one(c):
        cx,cy=c; r=road[cy-w//2:cy+w//2,cx-w//2:cx+w//2]
        if r.sum()<900: return None
        m=cv2.matchTemplate(dk[cy-w//2-S_:cy+w//2+S_,cx-w//2-S_:cx+w//2+S_],r,cv2.TM_CCOEFF_NORMED); j=np.unravel_index(m.argmax(),m.shape); return (X0+cx*R,Y0-cy*R,(j[1]-S_)*R,-(j[0]-S_)*R,m.max())
    C=[(cx,cy) for cy in range(w//2+S_,ny-w//2-S_,220) for cx in range(w//2+S_,nx-w//2-S_,220)]
    with ThreadPoolExecutor(4) as ex: p=np.array([q for q in ex.map(one,C) if q])
    k=p[:,4]>.045
    for _ in range(4):
        f=RBFInterpolator(p[k,:2]/1000,p[k,2:4],smoothing=2,kernel='thin_plate_spline',neighbors=30); e=np.hypot(*(p[:,2:4]-f(p[:,:2]/1000)).T); k=(p[:,4]>.045)&(e<30)
    print('tiles',len(p),'kept',k.sum(),'shift now m: median',np.median(np.hypot(*p[k,2:4].T)).round(1),'p90',np.percentile(np.hypot(*p[k,2:4].T),90).round(1))
    d=f(P0/1000); fld=(interp(P0+d,fld)+d).reshape(fld.shape)
np.save(W+'shift.npy',fld); im=warp(lambda P:interp(P,fld)); Image.fromarray(im).save(W+'warped.png',compress_level=1)
