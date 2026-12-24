"""Second pass: small local shifts, found by sliding the roads and lakes of the 1940 map over the 1933 map."""
from reg33 import *; import cv2
from scipy.interpolate import RBFInterpolator
R=5.; X0,Y0=-17600,14300; nx,ny=7040,5720   # local metres, y up
E='/home/user/steuben-county-indiana-atlas/look/'; g=json.load(open(E+'geo/county.json')); rgb=np.asarray(Image.open(W+'map.png').convert('RGB'))
gx,gy=np.meshgrid(X0+(np.arange(nx//8+1)*8)*R,Y0-(np.arange(ny//8+1)*8)*R)
def mapxy(shift):
    P=np.c_[gx.ravel(),gy.ravel()]; Q=fwd(P+shift(P)+[CX,CY]).reshape(*gx.shape,2).astype(np.float32); M=[cv2.warpAffine(Q[...,i],np.float32([[8,0,0],[0,8,0]]),(nx,ny),flags=cv2.INTER_LINEAR) for i in(0,1)]; return M
def warp(shift): m=mapxy(shift); return cv2.remap(rgb,m[0],m[1],cv2.INTER_CUBIC,borderValue=(255,255,255))
pix=lambda q:np.round((np.asarray(q,float)*[1,-1]-[X0,Y0])*[1/R,-1/R]*8).astype(np.int32)
if __name__=='__main__':
    road=np.zeros((ny,nx),np.uint8)
    for l in g['road40']: cv2.polylines(road,[pix(l)],False,255,2,cv2.LINE_AA,3)
    road=cv2.GaussianBlur(road.astype(np.float32)/255,(0,0),1.2)
    c=np.asarray(Image.open(E+'evidence/1940/cover-8m.png')); F=g['frame']; lk=(c==3).astype(np.float32)
    A=np.float32([[R/8,0,(X0-F['x0'])/8],[0,R/8,(-Y0-F['z0'])/8]]); lake=cv2.warpAffine(lk,A,(nx,ny),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    sh=lambda P:np.zeros_like(P)
    for it,(win,S_) in enumerate(((520,34),(400,16),(320,10))):
        im=warp(sh).astype(np.float32); mx=im.max(2); dk=np.clip((130-mx)/110,0,1); dk-=cv2.blur(dk,(41,41)); dk=cv2.GaussianBlur(dk,(0,0),1.2)
        blue=((im[...,2]-im[...,0]>8)&(im[...,2]>200)&(im[...,1]>190)).astype(np.float32); bl=cv2.blur(blue,(9,9)); el=cv2.morphologyEx((bl>.6).astype(np.uint8),cv2.MORPH_OPEN,np.ones((15,15),np.uint8)).astype(np.float32)
        pts=[]
        for cy in range(win//2+S_,ny-win//2-S_,160):
            for cx in range(win//2+S_,nx-win//2-S_,160):
                s=np.s_[cy-win//2:cy+win//2,cx-win//2:cx+win//2]; b=np.s_[cy-win//2-S_:cy+win//2+S_,cx-win//2-S_:cx+win//2+S_]; r=road[s]
                if r.sum()<900: continue
                m=cv2.matchTemplate(dk[b],r-r.mean(),cv2.TM_CCOEFF_NORMED)
                L=lake[s]; w=L.mean()
                if .02<w<.9: m=m+.35*cv2.matchTemplate(el[b],L,cv2.TM_CCOEFF_NORMED)
                j=np.unravel_index(m.argmax(),m.shape); z=(m.max()-m.mean())/m.std(); pts.append((X0+cx*R,Y0-cy*R,(j[1]-S_)*R,-(j[0]-S_)*R,z))
        p=np.array(pts); zt=(4,3,2.6)[it]; k=p[:,4]>zt
        for _ in range(3):
            f=RBFInterpolator(p[k,:2]/1000,p[k,2:4],smoothing=3,kernel='thin_plate_spline',neighbors=40); e=np.hypot(*(p[:,2:4]-f(p[:,:2]/1000)).T); k=(p[:,4]>zt)&(e<max(25,2.5*np.median(e[k])))
        print(it,'tiles',len(p),'kept',k.sum(),'median shift m',np.median(np.hypot(*p[k,2:4].T)).round(1),'leftover m',np.median(e[k]).round(1),np.percentile(e[k],90).round(1))
        old=sh; sh=(lambda P,f=f,old=old:old(P)+f(np.asarray(P)/1000))
    P=np.c_[gx.ravel(),gy.ravel()]; np.save(W+'shift.npy',sh(P).reshape(*gx.shape,2)); Image.fromarray(warp(sh)).save(W+'warped.png',compress_level=1)
