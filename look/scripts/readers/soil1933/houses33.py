"""Read the building marks (small solid black squares) on the 1933 soil map. Writes page positions and sizes."""
import sys,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
W='/home/user/steuben/work/s1933/'; K=4
im=cv2.imread(W+'map.png'); x0,x1,y0,y1=1070,6460,440,4760; cv2.setNumThreads(1)
def tile(c):
    tx,ty=c; pad=30; a=im[ty-pad:ty+400+pad,tx-pad:tx+400+pad]; up=cv2.resize(a,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC); mx=up.max(2); bk=(mx<112).astype(np.uint8)
    o=cv2.morphologyEx(bk,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); n,lab,st,cen=cv2.connectedComponentsWithStats(o,connectivity=4); out=[]
    for i in range(1,n):
        x,y,w,h,ar=st[i]; cx,cy=cen[i]
        if not(pad*K<=cx<(pad+400)*K and pad*K<=cy<(pad+400)*K) or max(w,h)>420: continue
        q=(lab[y:y+h,x:x+w]==i); yy,xx=np.nonzero(q); (ax,ay),(rw,rh),ang=cv2.minAreaRect(np.c_[xx,yy].astype(np.float32)); rw+=1; rh+=1; l,s=max(rw,rh),min(rw,rh); fillr=ar/(rw*rh)
        big=np.zeros((h+16,w+16),np.uint8); big[8:-8,8:-8]=q; ring=(cv2.dilate(big,np.ones((13,13),np.uint8))-cv2.dilate(big,np.ones((7,7),np.uint8)))>0; win=bk[y-8:y+h+8,x-8:x+w+8]
        r=win[ring].mean() if win.shape==ring.shape else 1
        out.append((tx-pad+(x+ax+.5)/K-.5,ty-pad+(y+ay+.5)/K-.5,l/K,s/K,ang if rw>=rh else ang+90,fillr,r,mx[y:y+h,x:x+w][q].mean()))
    return out
C=[(x,y) for y in range(y0,y1,400) for x in range(x0,x1,400)]
with ThreadPoolExecutor(4) as ex: P=np.array([r for t in ex.map(tile,C) for r in t])
np.save(W+'marks.npy',P); print(len(P)); print('long side',np.histogram(P[:,2],[0,2.5,3,3.5,4,4.5,5,6,7,8,10,15,100])); print('short',np.histogram(P[:,3],[0,2,2.5,3,3.5,4,4.5,5,6,8,100])); print('fill',np.percentile(P[:,5],[5,25,50,75]).round(2),'ring',np.percentile(P[:,6],[10,25,50,75,90]).round(2))
