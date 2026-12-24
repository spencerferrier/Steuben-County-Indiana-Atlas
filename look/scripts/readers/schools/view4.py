import sys,json,numpy as np,cv2; sys.path.insert(0,'/home/user/steuben/work/sch')
from flag33 import g,im,S,P
F=np.load('/home/user/steuben/work/s1933/b33.npy'); M=np.load('/home/user/steuben/work/s1933/marks.npy'); print(F[:2])
q=(M[:,2]/M[:,3]<1.6)&(M[:,3]>2.6)&(M[:,2]<6.6)&(M[:,5]>.8)&(M[:,7]<85); M=M[q,:2]; print(len(M))
ex={13:(315,388,332,335),18:(878,380-0,900,312),26:(1648,402,1655,350),28:(255,912,285,965),56:(1540,915,1548,858)}
K=4;H=15;n=2*H*K
off={13:(0,0),18:(616,0),26:(1232,0),28:(0,616),56:(1232,616)}
def patch(x,y,ang): # flag direction turned to straight up
    a=np.deg2rad(ang); c,s=np.cos(a),np.sin(a); A=np.array([[c/K,-s/K,x-(c-s)*H],[s/K,c/K,y-(s+c)*H]],np.float32); return cv2.warpAffine(g,A,(n,n),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
T=[];sq=[]
for j,(a,b,c,d) in ex.items():
    ox,oy=off[j]; x0,y0=int(P[j][0])-44,int(P[j][1])-44; X,Y=x0+(a-ox)/7,y0+(b-oy)/7; ang=np.degrees(np.arctan2(d-b,c-a))+90
    i=np.argmin(np.hypot(*(M-[X,Y]).T)); e=np.hypot(*(M[i]-[X,Y])); f=np.hypot(*(F[:,:2]-[X,Y]).T).min(); print(j,round(X),round(Y),round(ang),'mark',e.round(1),'b33',f.round(1)); 
    if e<3: X,Y=M[i]
    sq.append((X,Y)); T.append(patch(X,Y,ang))
t=cv2.GaussianBlur(np.mean(T,0),(0,0),1.2); mk=np.zeros((n,n),np.float32); cv2.fillPoly(mk,[np.array([[int((H+x)*K),int((H+y)*K)] for x,y in[(-4,4),(4,4),(5,-3),(8,-4),(8,-12),(-4,-12)]])],1)
cv2.imwrite(S+'avg.png',cv2.resize(np.hstack(T+[t,t*mk])*255,None,fx=2,fy=2))
t=(t-(t*mk).sum()/mk.sum())*mk; t/=np.sqrt((t*t).sum()); tv=t.ravel(); mv=mk.ravel(); ms=mv.sum()
M=np.vstack([M,[s for s in sq if np.hypot(*(M-s).T).min()>1]]); best=np.full(len(M),-1.); arg=np.zeros(len(M))
for ang in range(0,360,12):
    for dx,dy in((0,0),(.8,0),(-.8,0),(0,.8),(0,-.8)):
        U=np.stack([patch(m[0]+dx,m[1]+dy,ang).ravel() for m in M]); s_=U@mv; r=(U@tv)/np.sqrt(np.maximum((U*U)@mv-s_**2/ms,1e-3)); k=r>best; best[k]=r[k]; arg[k]=ang
o=np.argsort(-best); L=[(float(M[i][0]),float(M[i][1]),float(best[i]),float(arg[i])) for i in o]; json.dump(L,open('/home/user/steuben/work/sch/marks_ranked.json','w'))
print([int((best>v).sum()) for v in(.5,.55,.6,.65,.7,.75,.8)]); print([min((float(np.hypot(l[0]-s[0],l[1]-s[1])),i,round(l[2],2)) for i,l in enumerate(L)) for s in sq])
w=140
for k in range(0,420,w):
    rows=[]
    for r in range(10):
        row=[]
        for c in range(14):
            i=k+r*14+c; x,y=L[i][:2]; tt=cv2.resize(im[int(y)-15:int(y)+15,int(x)-15:int(x)+15],(138,138),interpolation=cv2.INTER_CUBIC); cv2.putText(tt,str(i),(2,13),0,.45,(0,0,255),2); tt[-2:]=255; tt[:,-2:]=255; row.append(tt)
        rows.append(np.hstack(row))
    cv2.imwrite(S+f'g{k//w}.png',np.vstack(rows))
