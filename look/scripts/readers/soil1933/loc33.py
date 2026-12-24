from warp33 import *
from scipy.ndimage import map_coordinates as mc
from scipy.spatial import cKDTree
import shapely
from shapely.geometry import LineString,Polygon,Point
fld=np.load(W+'shift.npy')
def shift(P): a=[(Y0-P[:,1])/(8*R),(P[:,0]-X0)/(8*R)]; return np.stack([mc(fld[...,i],a,order=1,mode='nearest') for i in(0,1)],1)
def local(q):      # page to local metres, y up
    q=np.asarray(q,float); P=np.zeros((len(q),2))+[0,0]; J=(fwd([[CX+1000,CY]])-fwd([[CX,CY]]))[0]/1000,(fwd([[CX,CY+1000]])-fwd([[CX,CY]]))[0]/1000; Ji=np.linalg.inv(np.array(J).T)
    for _ in range(25): P=P+(q-fwd(P+shift(P)+[CX,CY]))@Ji.T
    return P
if __name__=='__main__':
    P=np.load(W+'marks.npy'); L=local(P[:,:2]); np.save(W+'marks-local.npy',L); print('check px',np.abs(fwd(L+shift(L)+[CX,CY])-P[:,:2]).max())
    b=np.array(g['b40'],float)[:,:2]*[1,-1]; rd=shapely.union_all([LineString(np.array(l)*[1,-1]) for l in g['road40'] if len(l)>1]); shapely.prepare(rd)
    cty=Polygon(np.array(g['outline'])*[1,-1]); pt=shapely.points(L); ins=shapely.contains(cty,pt); dr=shapely.distance(pt,rd); d,_=cKDTree(b).query(L); np.save(W+'aux.npy',np.c_[ins,dr,d])
    sq=(P[:,2]/P[:,3]<1.5)&(P[:,5]>.85)&ins&(P[:,3]>2.6)&(P[:,2]<6.5)
    print('squares',sq.sum(),'b40',len(b))
    for nm,v,bins in(('short',P[:,3],[2.6,3,3.3,3.6,4,4.5,5,6.5]),('ring',P[:,6],[0,.05,.1,.15,.2,.25,.3,.4,1]),('road m',dr,[0,15,25,40,60,90,150,300,9999]),('dark',P[:,7],[0,45,55,65,75,85,112])):
        print(nm,[(bins[i],int(k.sum()),round(float((d[k]<60).mean()),2)) for i in range(len(bins)-1) for k in[sq&(v>=bins[i])&(v<bins[i+1])] if k.sum()])
