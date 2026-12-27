# Run with Python and numpy. Feet here are from the GNIS point; hamilton-georef.md and the table add 64 east and 90 north to put the main corner at 0, 0.
# Fit the 1880 and 1912 plans of Hamilton to today's street crossings, test other alignments, and check against marks not used in the fit.
import numpy as np, json
def Q(P): P=np.atleast_2d(np.array(P,float)); return P[:,0],-P[:,1]
def fit(P,G):
    x,y=Q(P); G=np.array(G,float); n=len(x); o,z=np.ones(n),np.zeros(n)
    return np.linalg.lstsq(np.r_[np.c_[x,-y,o,z],np.c_[y,x,z,o]],np.r_[G[:,0],G[:,1]],rcond=None)[0]
def go(c,P): x,y=Q(P); return np.c_[c[0]*x-c[1]*y+c[2],c[1]*x+c[0]*y+c[3]]
G={'Wayne x Bellefountain':(-64,-90),'Wayne x Church':(-161,-394),'Wayne x Beecher':(-258,-704),'Water x Bellefountain':(335,-208),'Water x Church':(231,-521),'Water x Beecher':(126,-813),'Renner x Bellefountain':(743,-342),'Lake x Bellefountain':(-471,42),'Lake x Church':(-565,-268),'Lake x Beecher':(-661,-587)}
P80={k:(x/1.8+130,y/1.8+1678) for k,(x,y) in {'Wayne x Bellefountain':(970.5,489.5),'Wayne x Church':(886.5,727),'Wayne x Beecher':(806,958),'Water x Bellefountain':(1268,592),'Water x Church':(1187,830),'Water x Beecher':(1105,1062),'Renner x Bellefountain':(1565.5,696),'Lake x Bellefountain':(675,386),'Lake x Church':(587,629),'Lake x Beecher':(518,861)}.items()}
P12={k:(x/4+700,y/4+560) for k,(x,y) in {'Wayne x Bellefountain':(1221,791),'Wayne x Church':(1100,1228),'Water x Church':(1655,1395),'Lake x Bellefountain':(708,622),'Lake x Church':(564,1051)}.items()}
P12.update({'Wayne x Beecher':(955.5,966.5),'Lake x Beecher':(816,926)})
def rep(P,t,show=1):
    k=[i for i in P if i in G]; p=np.array([P[i] for i in k]); g=np.array([G[i] for i in k],float); c=fit(p,g); r=np.hypot(*(go(c,p)-g).T)
    loo=[np.hypot(*(go(fit(np.delete(p,i,0),np.delete(g,i,0)),p[i])-g[i])[0]) for i in range(len(k))]
    print(t,'ft/px %.4f rot %.2f'%(np.hypot(c[0],c[1]),np.degrees(np.arctan2(c[1],c[0]))),'RMSE %.1f'%np.sqrt((r**2).mean()),'LOO %.0f/%.0f'%(np.mean(loo),max(loo)),c.round(5).tolist())
    if show: print('  ',{a:int(b) for a,b in zip(k,r.round())})
    return c
c80=rep(P80,'1880'); c12=rep(P12,'1912')
f=lambda n,c,x,y: print('   ',n,go(c,[(x,y)]).round(0).tolist()[0])
z=lambda x,y:(x/1.8+130,y/1.8+1678); q=lambda x,y:(x/4+700,y/4+560); v=lambda x,y:(x/3+560,y/3+900)
print('1880 marks'); 
for n,a in {'building south of block 13':z(825,1156),'dam or race island':z(1003,305),'road over the outlet':z(1035,345),'creek at Church line':z(1325,850),'creek at Bellefountain':z(1175,570),'dashed section line N':z(1070,40),'dashed section line S':z(1080,1400)}.items(): f(n,c80,*a)
print('1912 marks')
M={'mill':q(1355,555),'livery':q(1563,824),'bldg block14 lot6 SE':q(1168,705),'hotel? block3 lot1 NE':q(1150,835),'block3 lot1 mid':q(1122,940),'block3 lot11':q(1085,1070),'block3 lot12 N':q(1065,1095),'block3 lot12 S':q(1040,1145),'block5 lot6 NW':q(1280,875),'block5 lot7':q(1240,1055),'block4 lot1':q(990,1305),'block6 lot5':q(1125,1390),'block6 lot7':q(1100,1482),'church block 11':q(160,1000),'church block 5':q(1510,1285),'school house':q(570,380),'mark east of Gosper':v(1210,678),'depot':v(450,1330),'elevator':v(315,1367),'section corner 33/34':v(1493,1353),'railroad at Wayne St':v(800,1343),'section line N':q(1400,300),'ditch at Bellefountain':q(1740,940)}
for n,a in M.items(): f(n,c12,*a)
