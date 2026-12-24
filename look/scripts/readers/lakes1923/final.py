"""Hand corrections to the machine readings, then metres on the page's frame (x east, z south)."""
from det import *
from fit import lake
from shapely.geometry import Point
from shapely.ops import unary_union
def edit(P,views,tol):
    P=[tuple(map(float,p[:2])) for p in P]
    for (ox,oy),z,drop,add in views:
        for x,y in drop:
            q=(x/z+ox,y/z+oy); d=[np.hypot(p[0]-q[0],p[1]-q[1]) for p in P]; j=int(np.argmin(d)); 
            if d[j]<tol: P.pop(j)
            else: print('no match',(ox,oy),(x,y),round(d[j],1))
        P+=[(x/z+ox,y/z+oy) for x,y in add]
    return P
J=edit(json.load(open('james_pts.json')),[((120,1770),2.6,[(588,217),(461,799),(458,817),(448,908),(448,934),(453,958)],[]),((500,2400),4,[(630,406),(638,434)],[(1246,608)]),
 ((600,1700),2.6,[(89,308),(183,1012),(185,1036),(188,1059),(198,1142),(204,1171),(209,1205),(224,1293),(230,1316),(906,1158)],[]),
 ((1380,2200),3.2,[(286,1256),(276,1275),(241,1310),(321,1275)],[]),((1240,2740),3.6,[(721,930),(743,916),(765,898),(793,876)],[]),((940,3020),5,[(652,577)],[(202,265),(408,430),(562,424),(622,478),(662,502)]),((930,240),5,[(282,532)],[(195,1412)]),((1300,2600),5,[(243,322),(243,397),(222,487)],[])],4)
g=json.load(open('gage_raw.json')); L=unary_union(lake('gage')); M=np.array(json.load(open('gage_fit.json'))['px2m'])
g=edit(g,[((40,30),3,[(918,138),(931,142),(998,156),(1282,210),(823,638),(796,645),(447,732),(416,755),(1405,878)],[(698,650)]),((460,30),3,[(865,813),(882,900),(1206,1299),(1228,1333),(229,81)],[]),((270,540),3,[(1937,33),(1959,84),(1890,186),(2026,186),(1718,852)],[]),((40,30),3,[(676,620)],[])],3)
g=[p for p in g if p[1]>40 and not L.buffer(-25).contains(Point(M[:,:2]@p+M[:,2])) and L.distance(Point(M[:,:2]@p+M[:,2]))<230]
o=json.load(open('george_raw.json'))
def ok(p):
    x,y=p[:2]; return (800<x<965 and 320<y<842) or (130<x<240 and 380<y<480) or (185<x<430 and 930<y<1115) or (720<x<745 and 1020<y<1075) or (300<x<470 and 300<y<430)
o=[p for p in o if ok(p)]; json.dump(o,open('george_ok.json','w'))
o=edit(o,[((800,320),5,[(523,727),(557,714)],[(584,873)]),((800,540),5,[(861,231),(542,336),(672,637),(855,665),(748,744),(271,1430),(638,380)],[(606,641),(557,858),(310,1199)]),
 ((190,900),5,[(450,372),(432,396),(480,392),(488,371),(236,968),(244,1052),(256,1063),(246,1097),(165,1058)],[(878,856)]),((640,880),5,[],[(411,950)]),((150,150),3,[],[(1048,624),(1058,687),(1103,753)])],3)
im=cv2.imread(IMG['gage']); show('gage',im,g,[(40,30,560,360),(460,30,960,500),(270,540,960,850)],3)
im=cv2.imread(IMG['george']); show('george',im,o,[(800,320,970,840),(130,330,480,480),(190,900,480,1130),(640,880,840,1080),(280,280,500,440)],4)
im=cv2.imread(IMG['james']); 
for j,(a,b,c,d,z) in enumerate([(120,1770,420,2500,2.6),(1300,2600,1420,2820,5),(940,3020,1230,3230,4)]):
    t=cv2.resize(im[b:d,a:c],None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC)
    for x,y in J:
        if a<x<c and b<y<d: cv2.circle(t,(int((x-a+.5)*z),int((y-b+.5)*z)),3,(0,0,255),-1)
    cv2.imwrite(S+f'jf{j}.png',t)
O={}
for n,P in(('james',J),('gage',g),('george',o)):
    M=np.array(json.load(open(f'{n}_fit.json'))['px2m']); O[n]=[[round(float(v),1) for v in M[:,:2]@p+M[:,2]] for p in P]
O['george_michigan']=[p for p in O['george'] if p[1]<-12889]; O['george']=[p for p in O['george'] if p[1]>=-12889]
print({k:len(v) for k,v in O.items()}); json.dump(O,open('cottages.json','w'))
