from loc33 import *
P=np.load(W+'marks.npy'); L=np.load(W+'marks-local.npy'); ins,dr,d=np.load(W+'aux.npy').T; ins=ins>0
l,s,fl,ring=P[:,2],P[:,3],P[:,5],P[:,6]; asp=l/s
wet=np.load(W+'lakes.npy') if 0 else None
sq=ins&(asp<1.5)&(fl>.85)&(s>2.6)&(l<6.8)
import json; dl=np.load(W+'dl.npy'); dark=P[:,7]
sq=ins&(asp<1.5)&(fl>.85)&(s>=2)&(l<6.8)
farm=sq&(dr>5)&(dr<75)&(dl>40)&(((s<2.6)&(ring<.08))|((s>=2.6)&(ring<.12))|((s>=3)&(ring<.16))|((s>3.7)&(ring<.24))) | sq&(dr>=75)&(dr<260)&(s>3.7)&(ring<.08)&(dl>40)
tp=[]   # township lines carry thick dashes of the same width
for a in json.load(open('/home/user/metz-relict-crossroads-of-the-midwest/src/cases/metz/geo/county.json'))['lines']:
    if a['cls']=='township': tp.append(LineString(np.array(a['pts'])*[1,-1]))
dt=shapely.distance(shapely.points(L),shapely.union_all(tp))
town=farm.copy()                     # rows of town lots, grown outward from marks already read
for _ in range(5):
    kin=np.array([len(q) for q in cKDTree(L[town]).query_ball_point(L,130)]); town=farm|(sq&(s>2.6)&(ring<.5)&(dr<60)&(dl>40)&(kin>=5))
row=ins&(asp>=1.5)&(s>2.8)&(s<8)&(l<60)&(fl>.8)&(dr<45)&(kin>=6)&(dt>45)&(dl>40)
blk=ins&(l>=6.8)&(asp<1.5)&(kin>=8)&(dr<60)&(fl>.5)&(dl>40)
k5=np.array([len(q) for q in cKDTree(L[town]).query_ball_point(L,160)]); st=np.array(json.load(open(W+'towns.json')))*[1,-1]; core=cKDTree(st[:,:2]).query(L)[0]<1300
lot=ins&core&(k5>=6)&(s>=2.3)&(s<7.5)&(l<45)&(fl>.72)&(dark<80)&(dr<62)&(dr>4)&(dt>20)&(dl>40); print('lots',(lot&~town&~row).sum())
sh=ins&(dl>-25)&(dl<75)&(s>=2.2)&(s<5.2)&(l<40)&(fl>.8)&(ring<.42)&(dark<78)
near=np.array([len(q) for q in cKDTree(L[sh]).query_ball_point(L,110)]); sh&=near>=4
run=row|(lot&(asp>=1.4))|(sh&(asp>=1.5)); keep=farm|town|lot|row|blk|sh; keep&=~((P[:,0]>3855)&(P[:,0]<3895)&(abs(P[:,1]-2701.5)<4));   # feet of the letters in ANGOLA
np.save(W+'keep.npy',keep); print({k:int(v.sum()) for k,v in dict(farm=farm,town=town&~farm,row=row,blk=blk,shore=sh).items()})
step=np.where(sh|lot,3.7,5.6)
out=[]; mpx=6.2
for i in np.flatnonzero(keep):
    a=np.radians(P[i,4]); n=max(1,int(round(l[i]/step[i]))) if (run|blk)[i] else 1; m=max(1,int(round(s[i]/step[i]))) if blk[i] else 1
    for j in range(n):
        for k in range(m):
            u=((j+.5)/n-.5)*l[i]; v=((k+.5)/m-.5)*s[i]; out.append((P[i,0]+u*np.cos(a)-v*np.sin(a),P[i,1]+u*np.sin(a)+v*np.cos(a),(run|blk)[i]))
o=np.array(out); B=local(o[:,:2]); np.save(W+'b33.npy',B)
b=np.array(g['b40'],float)[:,:2]*[1,-1]; q,_=cKDTree(b).query(B); r,_=cKDTree(B).query(b); town=kin
print('marks',len(B),'within 60 m of a 1940 building',(q<60).mean().round(3),'1940 buildings with a 1933 mark within 60 m',(r<60).mean().round(3))
c4=np.array([len(z) for z in cKDTree(b).query_ball_point(b,170)]); print('rural 1940 buildings',(c4<4).sum(),'matched within 80 m',(r[c4<4]<80).mean().round(3)); cb=np.array([len(z) for z in cKDTree(B).query_ball_point(B,170)]); print('rural 1933 marks',(cb<4).sum(),'matched',(q[cb<4]<80).mean().round(3))
