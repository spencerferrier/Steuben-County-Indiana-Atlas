"""Which of the 1940 roads does the 1933 map also draw? Ink along each road against ink beside it."""
from loc33 import *; from scipy.ndimage import map_coordinates as mc2, maximum_filter
im=cv2.imread(W+'warped.png'); dk=np.clip((140-im.max(2).astype(np.float32))/110,0,1); dk=maximum_filter(dk,3)
res=[];cty=Polygon(np.array(g['outline'])*[1,-1]).buffer(-60)
for i,l in enumerate(g['road40']):
    L=LineString(np.array(l)*[1,-1]); n=int(L.length/160)
    for k in range(max(1,n)):
        s=np.linspace(k*L.length/max(1,n),(k+1)*L.length/max(1,n),34); p=np.array([L.interpolate(a).coords[0] for a in s]); 
        if len(p)<2 or not cty.contains(Point(p[17])) if 'Point' in globals() else False: continue
        t=np.gradient(p,axis=0); t/=np.hypot(*t.T)[:,None]+1e-9; nrm=np.c_[-t[:,1],t[:,0]]
        off=np.arange(-160,161,5.); prof=np.array([mc2(dk,[(Y0-(p+nrm*o)[:,1])/R,((p+nrm*o)[:,0]-X0)/R],order=1).mean() for o in off]); c=np.abs(off)<=30; res.append((i,k,p[17][0],p[17][1],prof[c].max(),np.percentile(prof[~c],90),L.length/max(1,n)))
r=np.array(res); np.save(W+'roads33.npy',r); on=(r[:,4]>.5)|((r[:,4]>.33)&(r[:,4]>1.25*r[:,5])); print('pieces',len(r),'drawn',on.mean().round(3),'by length',(r[on,6].sum()/r[:,6].sum()).round(3)); print(np.percentile(r[:,4],[5,10,25,50,75]).round(2))
