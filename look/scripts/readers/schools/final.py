"""Join the country schoolhouses of the 1912 atlas to the school flags of the 1933 soil map.
Out: look/evidence/schools-1912-1933.json. Metres, x east, z south, from UTM 16N 666524.92, 4612124.58."""
import sys,os,json,numpy as np
W='/home/user/steuben/work/'; sys.path[:0]=[W+'s1933',W]; os.chdir(W+'s1933')
import loc33 as L3
A=json.load(open(W+'sch/s12.json'))
F=[('Orland',1413,966,0,None),('Flint',2017,2495,1,None),('Pleasant Lake',3594,3862,1,None),('Metz',6016,3095,0,None),('Scott Center',4793,2306,1,35),
('Clear Lake Township, section 17',6154,679,0,13),('Jackson Prairie, section 3',1837,1824,0,18),('Pleasant Township, section 10',3711,2072,0,26),('Pleasant Township, section 12',4065,2070,1,27),('Pleasant Township, section 21',3249,2352,0,28),('Helmer',1436,4591,0,56),('Jamestown Township, section 26',3706,1268,0,8),('Fremont Township, section 32',4487,1473,1,12)]
q=L3.local(np.array([[f[1],f[2]] for f in F],float)); T={}
s12=[]
for i,a in enumerate(A):
    s12.append(dict(township=a['twp'],section=a['sec'],at=[round(a['xy'][0]),round(-a['xy'][1])],sure=i!=72)); T[a['twp']]=T.get(a['twp'],0)+(i!=72)
s33=[]
for f,p in zip(F,q):
    d=None if f[4] is None else round(float(np.hypot(*(p-A[f[4]]['xy'])))); s33.append(dict(name=f[0],at=[round(float(p[0])),round(float(-p[1]))],clear=not f[3],site1912=f[4],metres_apart=d)); print(s33[-1])
print(T,sum(T.values()))
json.dump(dict(note='1912: schoolhouses drawn outside the towns on the 12 township plates of the county atlas, read by eye; one mark in Otsego section 23 is doubtful and not counted. 1933: school signs on the soil map, read by eye; clear is false where the sign touches a line, a letter, or other buildings. A school missing from a map is a lead, not proof it had closed.',schools_1912=s12,schools_1933=s33),open('/home/user/steuben-county-indiana-atlas/look/evidence/schools-1912-1933.json','w'),indent=1)
