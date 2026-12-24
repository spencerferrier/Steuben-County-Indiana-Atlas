"""Read lakes, three trails and Jackson Prairie from the laid-out plats. Run after plats1831_lay.py.
The Native places and the other trails on the plats were traced by eye afterward, in plats1831_more.py."""
import json,numpy as np,cv2,pyproj
from scipy.ndimage import label,binary_fill_holes
M=cv2.imread('mosaic.png',0); h,w=M.shape; S=4.034
ink=(M<165).astype(np.uint8); wall=cv2.dilate(ink,np.ones((5,5),np.uint8)); wall[0]=wall[-1]=1; wall[:,0]=wall[:,-1]=1
seeds=dict(pleasant_n=(540,75),george=(985,60),nr4=(1185,90),nr5=(1410,115),cedar=(1560,150),round=(1943,143),west1=(22,218),jimm_w=(560,330),gage=(445,435),james=(812,340),jimmerson=(735,395),crooked=(760,635),strip=(32,485),otter=(553,670),bass=(612,795),center=(975,800),nr22=(818,846),w23=(15,840),nr24=(172,900),nr25=(585,850),hogback=(585,985),silver=(705,930),fox=(915,950),nr30=(620,1112),golden=(720,1115),long=(895,1262),pl2=(990,1325),pl3=(1062,1315),pl4=(1110,1350),nr37=(255,1510),nr38=(495,1583),ball=(1330,1550),)
lab,n=label(wall==0); out=np.zeros((h,w),np.uint8); rep={}
for k,(x,y) in seeds.items():
    X,Y=int(x*S),int(y*S); v=0
    for d in (0,8,-8,16,-16,24,-24):
        v=lab[min(max(Y+d,0),h-1),min(max(X+d,0),w-1)]
        if v: break
    m=lab==v if v else None; a=int(m.sum())*16/1e4 if v else 0; rep[k]=round(a,1)
    if v and a<900: out|=m.astype(np.uint8)
print('hectares',rep)
# lakes whose outlines run off a sheet or are broken by writing: traced by eye, in the same pixels
HAND=dict(lake_nw=[(2716,235),(2718,270),(2706,330),(2706,410),(2740,470),(2790,490),(2860,470),(2930,430),(2982,395),(2945,340),(2905,280),(2862,225),(2860,170),(2800,160),(2799,225),(2760,222)],
clear=[(7362,315),(7400,308),(7462,315),(7490,360),(7550,415),(7592,480),(7610,545),(7565,610),(7575,680),(7640,672),(7700,625),(7735,640),(7765,690),(7770,800),(7735,865),(7690,875),(7500,860),(7330,868),(7280,840),(7180,720),(7150,560),(7280,470),(7355,420)],
clear_e=[(8280,320),(8180,300),(8120,310),(8080,360),(8050,430),(8010,500),(8000,560),(8010,640),(8050,730),(8120,770),(8280,785),(8280,470),(8200,460),(8170,400),(8120,420),(8080,495),(8040,500)],
turkey=[(165,4720),(250,4770),(260,4870),(330,4940),(425,5010),(430,5120),(470,5200),(520,5265),(580,5340),(645,5375),(640,5440),(600,5510),(590,5575),(520,5545),(470,5480),(400,5440),(300,5390),(290,5280),(290,5180),(230,5080),(165,5020)],
sw=[(205,6155),(250,6160),(280,6190),(270,6230),(205,6270),(205,6300),(330,6285),(340,6320),(310,6360),(205,6360)],
hamilton=[(5992,5590),(6040,5620),(6045,5700),(6120,5760),(6220,5880),(6240,5930),(6210,5945),(6160,5930),(6140,5895),(6060,5875),(6015,5905),(6020,5950),(6025,6010),(6010,6075),(5950,6135),(5895,6150),(5920,6190),(5915,6235),(5860,6250),(5810,6225),(5780,6165),(5870,6100),(5860,6050),(5820,6040),(5780,6080),(5770,6030),(5880,5975),(5830,5910),(5825,5830),(5840,5710),(5900,5620)],
loon=[(2990,3065),(3010,3055),(3030,3085),(3055,3070),(3110,3025),(3180,3035),(3205,3060),(3200,3130),(3230,3210),(3225,3270),(3170,3310),(3090,3335),(3045,3310),(3040,3240),(2995,3160)],
nr26=[(2235,3485),(2290,3500),(2330,3560),(2310,3620),(2230,3675),(2165,3660),(2150,3620),(2175,3500)])
HAND={k:v for k,v in HAND.items() if k!='nr26' or 1}
cv2.fillPoly(out,[np.array(v) for v in HAND.values()],1)
out=cv2.dilate(out,np.ones((9,9),np.uint8)); out=cv2.morphologyEx(out,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); cv2.imwrite('lakes.png',out*255)
# marsh: many small separate dots close together, away from writing
nc,lb,st,_=cv2.connectedComponentsWithStats((M<150).astype(np.uint8),connectivity=8); a=st[:,4]; dot=(a>=2)&(a<=26)&(st[:,2]<=8)&(st[:,3]<=8); D=dot[lb].astype(np.float32); cx=np.zeros((h,w),np.float32)
c=np.nonzero(dot)[0]; xs=st[c,0]+st[c,2]//2; ys=st[c,1]+st[c,3]//2; cx[ys,xs]=1
den=cv2.GaussianBlur(cx,(0,0),14)*2*np.pi*14*14; ma=(den>7.5).astype(np.uint8); ma=cv2.morphologyEx(ma,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(17,17))); ma=cv2.morphologyEx(ma,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(31,31))); ma[out>0]=0; cv2.imwrite('marsh.png',ma*255); print('marsh km2',ma.sum()*16/1e6)
T=dict(defiance=[(86,2782),(310,2795),(542,2822),(727,2860),(850,2903),(1082,2980),(1236,3023),(1390,3057),(1545,3111),(1683,3165),(1776,3250),(1853,3412),(1945,3535),(2085,3651),(2193,3687),(2409,3744),(2470,3782),(2501,3821),(2625,3816),(2748,3836),(2794,3875),(2872,4014),(2884,4060),(3077,4199),(3200,4399),(3309,4554),(3432,4665),(3555,4750),(3648,4812),(3694,4935),(3787,5020),(3895,5143),(4003,5251),(4096,5298),(4173,5367),(4327,5437),(4450,5506),(4636,5591),(4867,5660),(5021,5730),(5237,5799),(5330,5946),(5407,6069),(5500,6162),(5638,6270),(5681,6298),(5866,6331),(6082,6362),(6236,6424),(6344,6501)],
north=[(3579,140),(3540,248),(3540,387),(3494,480),(3401,573),(3293,727),(3170,912),(3093,1051),(3039,1190),(3039,1329),(3093,1437),(3147,1545),(3147,1699),(3154,1807),(3201,1961),(3247,2100),(3324,2239),(3417,2359),(3525,2502),(3648,2610),(3710,2718),(3787,2887),(3864,2995),(3987,3080),(4065,3180),(4065,3288),(4111,3412),(4173,3535),(4234,3659),(4265,3770)],
northeast=[(4944,1730),(4852,1869),(4744,2007),(4666,2162),(4558,2378),(4512,2548),(4520,2764),(4466,2964),(4412,3134),(4342,3258),(4304,3412),(4281,3628),(4265,3782),(4227,3952),(4204,4075),(4227,4168),(4281,4353),(4373,4553),(4420,4650),(4551,4850)])
P=[(603,2122),(742,2148),(842,2210),(857,2318),(850,2347),(789,2393),(650,2440),(495,2475),(452,2409),(468,2270),(480,2194)]
json.dump(dict(lakes_by_hand=HAND,seeds=seeds,trails=T,prairie=P),open('trace.json','w'))
g=json.load(open('../geo/county.json')); F=g['frame']; e,nn=pyproj.Transformer.from_crs(4326,26916,always_xy=True).transform(-84.99941,41.63477); q=((e-666524.92-F['x0'])/4,(-(nn-4612124.58)-F['z0'])/4); print('square at',q)
from shapely.geometry import LineString,Point
for k,v in T.items(): print(k,'metres from the square',round(LineString(v).distance(Point(q))*4), 'miles long',round(LineString(v).length*4/1609,1))
v=cv2.cvtColor(cv2.erode(M,np.ones((3,3),np.uint8)),cv2.COLOR_GRAY2BGR).astype(np.float32); v[out>0]=v[out>0]*.5+np.array([220,160,60])*.5; v[ma>0]=v[ma>0]*.6+np.array([90,200,90])*.4; v=v.astype(np.uint8)
for k,L in T.items(): cv2.polylines(v,[np.array(L)],False,(0,0,255),5)
cv2.polylines(v,[np.array(P)],True,(0,140,255),6); cv2.circle(v,(int(q[0]),int(q[1])),16,(255,0,255),-1); cv2.imwrite('chk.jpg',cv2.resize(v,(2070,int(2070*h/w)),interpolation=cv2.INTER_AREA))
