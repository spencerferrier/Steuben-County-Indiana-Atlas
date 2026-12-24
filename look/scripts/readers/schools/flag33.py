"""Scan the 1933 soil map for the school sign: a small square with a flag."""
import numpy as np,cv2,json
from concurrent.futures import ThreadPoolExecutor
W='/home/user/steuben/work/'; S='/tmp/claude-0/s/753154322642/scratchpad/sch/'; K=3; cv2.setNumThreads(1)
im=cv2.imread(W+'s1933/map.png'); P=np.array(json.load(open(W+'sch/p33.json')))
g=im.max(2).astype(np.float32); g=np.clip((150-g)/110,0,1)
big=[]
for j in(13,18,26,8,28,12,56,7):
    x,y=P[j]; x,y=int(x),int(y); c=im[y-44:y+44,x-44:x+44]; big.append(cv2.resize(c,(616,616),interpolation=cv2.INTER_CUBIC))
cv2.imwrite(S+'ex.png',np.vstack([np.hstack(big[:4]),np.hstack(big[4:])]))
# matched filter at every building-like mark: ideal sign drawn at 24 turns
def sign(ang,half=14):
    s=8; n=half*2*K; a=np.zeros((n*s//s,n*s//s),np.float32); c=n/2
    R=np.deg2rad(ang); f=lambda x,y:(int((c+(x*np.cos(R)-y*np.sin(R))*K)*16),int((c+(x*np.sin(R)+y*np.cos(R))*K)*16))
    cv2.fillPoly(a,[np.array([f(-2.4,-2.4),f(2.4,-2.4),f(2.4,2.4),f(-2.4,2.4)])],1,shift=4)
    cv2.line(a,f(-.3,0),f(1,-9),.8,2,shift=4)
    cv2.fillPoly(a,[np.array([f(.8,-9.5),f(6,-7.8),f(1,-5.8)])],1,shift=4)
    return cv2.GaussianBlur(a,(0,0),1.6)
def mask(ang,half=14):
    n=half*2*K; a=np.zeros((n,n),np.float32); c=n/2; R=np.deg2rad(ang)
    p=[(-5,5),(5,5),(9,-3),(9,-12),(-3,-12),(-5,-3)]
    cv2.fillPoly(a,[np.array([(int(c+(x*np.cos(R)-y*np.sin(R))*K),int(c+(x*np.sin(R)+y*np.cos(R))*K)) for x,y in p])],1); return a
T=[(d,sign(d),mask(d)) for d in range(0,360,15)]
N=[(d,((t-(t*m).sum()/m.sum())*m),m) for d,t,m in T]; N=[(d,t/np.sqrt((t*t).sum()),m) for d,t,m in N]
def run(tile):
    x0,y0=tile; pad=20; a=g[y0-pad:y0+300+pad,x0-pad:x0+300+pad]; u=cv2.resize(a,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC); best=np.full(u.shape,-1,np.float32); ang=np.zeros(u.shape,np.int16)
    for d,t,m in N:
        num=cv2.filter2D(u,cv2.CV_32F,t); s=cv2.filter2D(u,cv2.CV_32F,m); q=cv2.filter2D(u*u,cv2.CV_32F,m); den=np.sqrt(np.maximum(q-s*s/m.sum(),1e-3)); r=num/den; k=r>best; best[k]=r[k]; ang[k]=d
    out=[]; b=best.copy(); b[:pad*K]=b[-pad*K:]=-1; b[:,:pad*K]=b[:,-pad*K:]=-1
    while True:
        i=np.unravel_index(b.argmax(),b.shape)
        if b[i]<.5: break
        out.append((x0-pad+i[1]/K,y0-pad+i[0]/K,float(b[i]),int(ang[i]))); cv2.circle(b,(int(i[1]),int(i[0])),9*K,-1,-1)
    return out
if __name__=='__main__':
    import time; t0=time.time()
    C=[(x,y) for y in range(440,4760,300) for x in range(1070,6460,300)]
    with ThreadPoolExecutor(4) as ex: O=sorted([r for q in ex.map(run,C) for r in q],key=lambda r:-r[2])
    json.dump(O,open(W+'sch/flags.json','w')); print(len(O),time.time()-t0,[sum(o[2]>v for o in O) for v in(.5,.55,.6,.65,.7,.75)])
    for j in(13,18,26,8,28,12,56,7): 
        d=[(np.hypot(o[0]-P[j][0],o[1]-P[j][1]),i,o[2]) for i,o in enumerate(O)]; print(j,sorted(d)[:3])
