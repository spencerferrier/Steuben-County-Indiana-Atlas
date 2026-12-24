from loc33 import *
D=E+'evidence/1933/'; import os; os.makedirs(D,exist_ok=True)
F=g['frame']; nx8,nz8=int(F['w']/8),int(F['d']/8); m=np.load(W+'muck.npy').astype(np.float32)   # 10 m grid, y north
X=(F['x0']+(np.arange(nx8)+.5)*8-X0)/10-.5; Z=(Y0+(F['z0']+(np.arange(nz8)+.5)*8))/10-.5; mk=(cv2.remap(m,*np.meshgrid(X.astype(np.float32),Z.astype(np.float32)),cv2.INTER_LINEAR)>.5).astype(np.uint8); Image.fromarray(mk*255).save(D+'muck-8m.png',optimize=True); print('muck acres',mk.sum()*64/4046.86)
r=np.load(W+'roads33.npy'); on=(r[:,4]>.5)|((r[:,4]>.33)&(r[:,4]>1.25*r[:,5])); R3=[]
for i,l in enumerate(g['road40']):
    q=np.flatnonzero(r[:,0]==i)
    if not len(q): continue
    n=max(1,int(LineString(np.array(l)).length/160)); L=LineString(np.array(l)); f=np.zeros(n,bool); f[r[q,1].astype(int)]=on[q]
    # close gaps of up to three pieces between drawn stretches, drop lone pieces on long roads
    idx=np.flatnonzero(f)
    for a,b in zip(idx,idx[1:]):
        if b-a<=4: f[a:b]=True
    k=0
    while k<n:
        if not f[k]: k+=1; continue
        j=k
        while j<n and f[j]: j+=1
        if j-k>=min(3,n):
            from shapely.ops import substring
            c=np.array(substring(L,k*L.length/n,j*L.length/n).simplify(3).coords).round().astype(int).tolist()
            if len(c)>1: R3.append(c)
        k=j
print('road km 1933',sum(LineString(l).length for l in R3)/1000,'1940',sum(LineString(l).length for l in g['road40'])/1000)
B=(np.load(W+'b33.npy')*[1,-1]); rd=[LineString(l) for l in g['road40']]; from shapely.strtree import STRtree; t=STRtree(rd); nn=t.nearest(shapely.points(B)); H=[]
for p,k in zip(B,nn):
    l=rd[k]; s=l.project(Point(p)); a=np.array(l.interpolate(max(0,s-8)).coords[0]); b=np.array(l.interpolate(s+8).coords[0]); d=b-a; H.append([int(round(p[0])),int(round(p[1])),13,11,int(round(np.degrees(np.arctan2(d[1],d[0]))))])
json.dump(dict(b33=H,road33=R3),open(E+'geo/map1933.json','w'),separators=(',',':')); json.dump(dict(note='Building marks read from the soil map surveyed in 1933. Local metres east and south.',marks=[h[:2] for h in H]),open(D+'marks.json','w'),separators=(',',':')); print(len(H),'marks')
