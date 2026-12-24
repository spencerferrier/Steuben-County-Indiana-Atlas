"""Lake James 1923: isolated solid squares of 4 to 12 px on the land side of the shore."""
from det import *
from shapely.geometry import Point
from fit import lake
from shapely.ops import unary_union
import shapely
im=cv2.imread(IMG['james']); r=im[...,2].astype(np.float32); u=2
G=cv2.resize(r,None,fx=u,fy=u,interpolation=cv2.INTER_CUBIC); b=(G>135).astype(np.uint8)
op=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((7,7),np.uint8)); n,lab,st,ce=cv2.connectedComponentsWithStats(op,connectivity=4)
M=np.array(json.load(open('james_fit.json'))['px2m']); L=unary_union([q.buffer(0) for q in lake('james')+lake('snow')]); 
out=[]
for i in range(1,n):
    x,y=ce[i]/u; w,h,a=st[i,2]/u,st[i,3]/u,st[i,4]/u/u
    if a<14 or a>330: continue
    q=Point(M[:,:2]@[x,y]+M[:,2]); 
    if L.boundary.distance(q)>190: continue
    if L.contains(q) and L.boundary.distance(q)>25: continue
    s=(lab[st[i,1]:st[i,1]+st[i,3],st[i,0]:st[i,0]+st[i,2]]==i); fill=s.mean()
    ys,xs=np.nonzero(s); rc=cv2.minAreaRect(np.c_[xs,ys].astype(np.float32)); lw=sorted([rc[1][0]/u+.5,rc[1][1]/u+.5]); rf=a/max(1,lw[0]*lw[1])
    if lw[0]<3.6 or lw[0]>13 or rf<.72 or lw[1]>34: continue
    k=max(1,round(lw[1]/(lw[0]+1.6))) if lw[1]>1.75*lw[0] else 1
    d=np.array([np.cos(np.radians(rc[2])),np.sin(np.radians(rc[2]))]); d=d if rc[1][0]>=rc[1][1] else np.array([-d[1],d[0]])
    for j in range(k): out.append((round(float(x+d[0]*(j-(k-1)/2)*lw[1]/k),1),round(float(y+d[1]*(j-(k-1)/2)*lw[1]/k),1),round(lw[0],1),round(lw[1],1),round(rf,2)))
print(len(out)); json.dump(out,open('james_raw.json','w'))
V=[(880,180,1230,640),(480,640,900,1100),(120,850,560,1700),(120,1650,620,2500),(380,2350,1000,2800),(600,1500,1000,2420),(1180,2050,1560,2800),(1180,2700,1700,3150),(780,2850,1300,3300),(880,2050,1330,2350)]
for j,(a,b_,c,d) in enumerate(V):
    z=2 if j in(3,5) else 2.4; t=cv2.resize(im[b_:d,a:c],None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC)
    for x,y,*_ in out:
        if a<x<c and b_<y<d: cv2.circle(t,(int((x-a)*z),int((y-b_)*z)),4,(0,0,255),-1)
    cv2.imwrite(S+f'james_d{j}.png',t)
