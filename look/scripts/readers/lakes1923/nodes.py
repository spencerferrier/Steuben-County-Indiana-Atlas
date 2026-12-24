import sys,json,numpy as np; sys.path.insert(0,'/home/user/steuben-county-indiana-atlas/look/scripts/readers')
import grid; grid.L='/home/user/steuben/steuben-carryover/layers/'
CX,CY=666524.92,4612124.58
SEC=grid.sections(); P={}
for (t,r,s),gs in SEC.items():
    g=max(gs,key=lambda q:q.area); c=np.array(g.convex_hull.exterior.coords)
    for name,f in(('nw',lambda p:-p[:,0]+p[:,1]),('ne',lambda p:p[:,0]+p[:,1]),('sw',lambda p:-p[:,0]-p[:,1]),('se',lambda p:p[:,0]-p[:,1])):
        v=c[np.argmax(f(c))]; P[f'{t}-{r}-{s}{name}']=[round(v[0]-CX),round(CY-v[1])]
json.dump(P,open('nodes.json','w'))
if __name__=='__main__':
    print(list(P)[:3],len(P))
    for box,n in(((-11500,-8000,-7600,-5000),'gage'),((-8500,-6800,-1500,-2000),'crooked'),((-3500,-14500,1500,-9500),'george'),((-7500,-12000,0,-2500),'james')):
        print(n,sorted([(v[1],v[0],k) for k,v in P.items() if box[0]<v[0]<box[2] and box[1]<v[1]<box[3]]))
